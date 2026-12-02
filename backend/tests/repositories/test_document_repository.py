"""Tests for document repositories."""

import pytest
from datetime import datetime
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.pool import StaticPool
from app.models.base import Base
from app.models.document import Document, DocumentChunk, DocumentEmbedding
from app.repositories.document import (
    DocumentRepository,
    DocumentChunkRepository,
    DocumentEmbeddingRepository,
)


@pytest.fixture
async def async_session():
    """Create in-memory database session."""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session_local = AsyncSession(engine, expire_on_commit=False)
    yield async_session_local
    await async_session_local.close()


@pytest.mark.asyncio
async def test_create_document(async_session):
    """Test creating document."""
    repo = DocumentRepository(async_session)
    document = Document(
        tenant_id=1,
        title="Test Doc",
        file_name="test.pdf",
        file_type="pdf",
        file_size=1024,
        s3_key="docs/test.pdf",
        s3_url="https://s3.com/test.pdf",
        mime_type="application/pdf",
        uploaded_by=1,
    )
    result = await repo.create(document)
    assert result.id is not None
    assert result.title == "Test Doc"
    assert result.tenant_id == 1


@pytest.mark.asyncio
async def test_get_document(async_session):
    """Test getting document."""
    repo = DocumentRepository(async_session)
    document = Document(
        tenant_id=1,
        title="Test",
        file_name="test.pdf",
        file_type="pdf",
        file_size=1024,
        s3_key="docs/test.pdf",
        s3_url="https://s3.com/test.pdf",
        mime_type="application/pdf",
    )
    created = await repo.create(document)
    result = await repo.get(created.id)
    assert result.id == created.id
    assert result.title == "Test"


@pytest.mark.asyncio
async def test_get_by_tenant(async_session):
    """Test getting documents by tenant."""
    repo = DocumentRepository(async_session)

    for i in range(3):
        doc = Document(
            tenant_id=1,
            title=f"Doc {i}",
            file_name=f"doc{i}.pdf",
            file_type="pdf",
            file_size=1024,
            s3_key=f"docs/doc{i}.pdf",
            s3_url=f"https://s3.com/doc{i}.pdf",
            mime_type="application/pdf",
        )
        await repo.create(doc)

    result = await repo.get_by_tenant(tenant_id=1)
    assert len(result) == 3


@pytest.mark.asyncio
async def test_get_public_documents(async_session):
    """Test getting public documents."""
    repo = DocumentRepository(async_session)

    public = Document(
        tenant_id=1,
        title="Public",
        file_name="public.pdf",
        file_type="pdf",
        file_size=1024,
        s3_key="docs/public.pdf",
        s3_url="https://s3.com/public.pdf",
        mime_type="application/pdf",
        is_public=True,
    )
    private = Document(
        tenant_id=1,
        title="Private",
        file_name="private.pdf",
        file_type="pdf",
        file_size=1024,
        s3_key="docs/private.pdf",
        s3_url="https://s3.com/private.pdf",
        mime_type="application/pdf",
        is_public=False,
    )
    await repo.create(public)
    await repo.create(private)

    result = await repo.get_public(tenant_id=1)
    assert len(result) == 1
    assert result[0].is_public


@pytest.mark.asyncio
async def test_get_unprocessed_documents(async_session):
    """Test getting unprocessed documents."""
    repo = DocumentRepository(async_session)

    processed = Document(
        tenant_id=1,
        title="Processed",
        file_name="processed.pdf",
        file_type="pdf",
        file_size=1024,
        s3_key="docs/processed.pdf",
        s3_url="https://s3.com/processed.pdf",
        mime_type="application/pdf",
        is_processed=True,
    )
    unprocessed = Document(
        tenant_id=1,
        title="Unprocessed",
        file_name="unprocessed.pdf",
        file_type="pdf",
        file_size=1024,
        s3_key="docs/unprocessed.pdf",
        s3_url="https://s3.com/unprocessed.pdf",
        mime_type="application/pdf",
        is_processed=False,
    )
    await repo.create(processed)
    await repo.create(unprocessed)

    result = await repo.get_unprocessed(tenant_id=1)
    assert len(result) == 1
    assert result[0].is_processed == False


@pytest.mark.asyncio
async def test_get_by_s3_key(async_session):
    """Test getting document by S3 key."""
    repo = DocumentRepository(async_session)
    document = Document(
        tenant_id=1,
        title="Test",
        file_name="test.pdf",
        file_type="pdf",
        file_size=1024,
        s3_key="docs/unique.pdf",
        s3_url="https://s3.com/unique.pdf",
        mime_type="application/pdf",
    )
    created = await repo.create(document)
    result = await repo.get_by_s3_key(s3_key="docs/unique.pdf", tenant_id=1)
    assert result.id == created.id


@pytest.mark.asyncio
async def test_create_chunk(async_session):
    """Test creating document chunk."""
    repo = DocumentChunkRepository(async_session)
    chunk = DocumentChunk(
        document_id=1,
        tenant_id=1,
        content="Chunk content here",
        chunk_index=0,
        start_char=0,
        end_char=18,
        tokens=3,
    )
    result = await repo.create(chunk)
    assert result.id is not None
    assert result.chunk_index == 0


@pytest.mark.asyncio
async def test_get_chunks_by_document(async_session):
    """Test getting chunks by document."""
    repo = DocumentChunkRepository(async_session)

    for i in range(3):
        chunk = DocumentChunk(
            document_id=1,
            tenant_id=1,
            content=f"Chunk {i}",
            chunk_index=i,
            start_char=i * 10,
            end_char=(i + 1) * 10,
            tokens=2,
        )
        await repo.create(chunk)

    result = await repo.get_by_document(document_id=1)
    assert len(result) == 3
    assert result[0].chunk_index == 0


@pytest.mark.asyncio
async def test_chunk_count(async_session):
    """Test getting chunk count."""
    repo = DocumentChunkRepository(async_session)

    for i in range(5):
        chunk = DocumentChunk(
            document_id=1,
            tenant_id=1,
            content=f"Chunk {i}",
            chunk_index=i,
            start_char=0,
            end_char=10,
            tokens=2,
        )
        await repo.create(chunk)

    count = await repo.get_chunk_count(document_id=1)
    assert count == 5


@pytest.mark.asyncio
async def test_delete_chunks_by_document(async_session):
    """Test deleting chunks by document."""
    repo = DocumentChunkRepository(async_session)

    for i in range(3):
        chunk = DocumentChunk(
            document_id=1,
            tenant_id=1,
            content=f"Chunk {i}",
            chunk_index=i,
            start_char=0,
            end_char=10,
            tokens=2,
        )
        await repo.create(chunk)

    deleted = await repo.delete_by_document(document_id=1)
    assert deleted == 3

    result = await repo.get_by_document(document_id=1)
    assert len(result) == 0


@pytest.mark.asyncio
async def test_create_embedding(async_session):
    """Test creating embedding."""
    repo = DocumentEmbeddingRepository(async_session)
    embedding = DocumentEmbedding(
        document_id=1,
        chunk_id=1,
        tenant_id=1,
        embedding_vector="[0.1, 0.2, 0.3]",
        embedding_model="amazon.titan-embed-text-v2",
    )
    result = await repo.create(embedding)
    assert result.id is not None
    assert result.embedding_model == "amazon.titan-embed-text-v2"


@pytest.mark.asyncio
async def test_get_embeddings_by_document(async_session):
    """Test getting embeddings by document."""
    repo = DocumentEmbeddingRepository(async_session)

    for i in range(3):
        embedding = DocumentEmbedding(
            document_id=1,
            chunk_id=i + 1,
            tenant_id=1,
            embedding_vector=f"[0.{i}, 0.{i + 1}]",
            embedding_model="amazon.titan-embed-text-v2",
        )
        await repo.create(embedding)

    result = await repo.get_by_document(document_id=1)
    assert len(result) == 3


@pytest.mark.asyncio
async def test_get_embedding_by_chunk(async_session):
    """Test getting embedding by chunk."""
    repo = DocumentEmbeddingRepository(async_session)
    embedding = DocumentEmbedding(
        document_id=1,
        chunk_id=1,
        tenant_id=1,
        embedding_vector="[0.1, 0.2]",
        embedding_model="amazon.titan-embed-text-v2",
    )
    created = await repo.create(embedding)
    result = await repo.get_by_chunk(chunk_id=1)
    assert result.id == created.id


@pytest.mark.asyncio
async def test_embedding_count(async_session):
    """Test embedding count."""
    repo = DocumentEmbeddingRepository(async_session)

    for i in range(4):
        embedding = DocumentEmbedding(
            document_id=1,
            chunk_id=i + 1,
            tenant_id=1,
            embedding_vector="[0.1]",
            embedding_model="amazon.titan-embed-text-v2",
        )
        await repo.create(embedding)

    count = await repo.embedding_count(document_id=1)
    assert count == 4


@pytest.mark.asyncio
async def test_delete_embeddings_by_document(async_session):
    """Test deleting embeddings by document."""
    repo = DocumentEmbeddingRepository(async_session)

    for i in range(2):
        embedding = DocumentEmbedding(
            document_id=1,
            chunk_id=i + 1,
            tenant_id=1,
            embedding_vector="[0.1]",
            embedding_model="amazon.titan-embed-text-v2",
        )
        await repo.create(embedding)

    deleted = await repo.delete_by_document(document_id=1)
    assert deleted == 2


@pytest.mark.asyncio
async def test_multi_tenant_isolation(async_session):
    """Test multi-tenant isolation."""
    repo = DocumentRepository(async_session)

    t1_doc = Document(
        tenant_id=1,
        title="T1 Doc",
        file_name="t1.pdf",
        file_type="pdf",
        file_size=1024,
        s3_key="docs/t1.pdf",
        s3_url="https://s3.com/t1.pdf",
        mime_type="application/pdf",
    )
    t2_doc = Document(
        tenant_id=2,
        title="T2 Doc",
        file_name="t2.pdf",
        file_type="pdf",
        file_size=1024,
        s3_key="docs/t2.pdf",
        s3_url="https://s3.com/t2.pdf",
        mime_type="application/pdf",
    )
    await repo.create(t1_doc)
    await repo.create(t2_doc)

    t1_result = await repo.get_by_tenant(tenant_id=1)
    t2_result = await repo.get_by_tenant(tenant_id=2)

    assert len(t1_result) == 1
    assert len(t2_result) == 1
    assert t1_result[0].tenant_id == 1
    assert t2_result[0].tenant_id == 2


@pytest.mark.asyncio
async def test_pagination(async_session):
    """Test pagination."""
    repo = DocumentRepository(async_session)

    for i in range(5):
        doc = Document(
            tenant_id=1,
            title=f"Doc {i}",
            file_name=f"doc{i}.pdf",
            file_type="pdf",
            file_size=1024,
            s3_key=f"docs/doc{i}.pdf",
            s3_url=f"https://s3.com/doc{i}.pdf",
            mime_type="application/pdf",
        )
        await repo.create(doc)

    page1 = await repo.get_by_tenant(tenant_id=1, skip=0, limit=2)
    page2 = await repo.get_by_tenant(tenant_id=1, skip=2, limit=2)

    assert len(page1) == 2
    assert len(page2) == 2
