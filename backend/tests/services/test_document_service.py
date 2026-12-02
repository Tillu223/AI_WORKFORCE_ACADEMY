"""Tests for document service."""

import pytest
from datetime import datetime
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.pool import StaticPool
from app.database import Base
from app.models.document import Document, DocumentChunk, DocumentEmbedding
from app.services.document import DocumentService
from app.schemas.document import DocumentCreate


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
async def test_upload_document(async_session):
    """Test uploading document."""
    service = DocumentService(async_session)
    data = DocumentCreate(title="Test Doc", description="Test", is_public=False)

    result = await service.upload_document(
        tenant_id=1,
        created_by=1,
        data=data,
        file_name="test.pdf",
        file_type="pdf",
        file_size=1024,
        s3_key="docs/test.pdf",
        s3_url="https://s3.com/test.pdf",
        mime_type="application/pdf",
    )

    assert result.id is not None
    assert result.title == "Test Doc"
    assert result.is_processed == False


@pytest.mark.asyncio
async def test_chunk_document(async_session):
    """Test chunking document."""
    service = DocumentService(async_session)

    doc_dict = {
        "tenant_id": 1,
        "title": "Test",
        "file_name": "test.pdf",
        "file_type": "pdf",
        "file_size": 1024,
        "s3_key": "docs/test.pdf",
        "s3_url": "https://s3.com/test.pdf",
        "mime_type": "application/pdf",
    }
    created_doc = await service.doc_repo.create(doc_dict)

    content = "This is test content. " * 50
    chunks = await service.chunk_document(created_doc.id, content, tenant_id=1)

    assert len(chunks) > 0
    assert chunks[0].chunk_index == 0


@pytest.mark.asyncio
async def test_generate_embedding(async_session):
    """Test generating embedding."""
    service = DocumentService(async_session)

    doc_dict = {
        "tenant_id": 1,
        "title": "Test",
        "file_name": "test.pdf",
        "file_type": "pdf",
        "file_size": 1024,
        "s3_key": "docs/test.pdf",
        "s3_url": "https://s3.com/test.pdf",
        "mime_type": "application/pdf",
    }
    created_doc = await service.doc_repo.create(doc_dict)

    chunk_dict = {
        "document_id": created_doc.id,
        "tenant_id": 1,
        "content": "Test chunk content",
        "chunk_index": 0,
        "start_char": 0,
        "end_char": 18,
        "tokens": 3,
    }
    created_chunk = await service.chunk_repo.create(chunk_dict)

    embedding = await service.generate_embedding(
        chunk_id=created_chunk.id,
        document_id=created_doc.id,
        content="Test chunk content",
        tenant_id=1,
    )

    assert embedding.id is not None
    assert embedding.embedding_model == "amazon.titan-embed-text-v2"


@pytest.mark.asyncio
async def test_process_document(async_session):
    """Test full document processing."""
    service = DocumentService(async_session)

    doc_dict = {
        "tenant_id": 1,
        "title": "Test",
        "file_name": "test.pdf",
        "file_type": "pdf",
        "file_size": 1024,
        "s3_key": "docs/test.pdf",
        "s3_url": "https://s3.com/test.pdf",
        "mime_type": "application/pdf",
    }
    created_doc = await service.doc_repo.create(doc_dict)

    content = "This is test content for processing. " * 20
    chunks, embeddings = await service.process_document(
        document_id=created_doc.id, tenant_id=1, content=content
    )

    assert chunks > 0
    assert embeddings > 0

    updated_doc = await service.doc_repo.get(created_doc.id)
    assert updated_doc.is_processed == True


@pytest.mark.asyncio
async def test_search_similar(async_session):
    """Test similarity search."""
    service = DocumentService(async_session)

    # Create document with embeddings
    doc_dict = {
        "tenant_id": 1,
        "title": "Test",
        "file_name": "test.pdf",
        "file_type": "pdf",
        "file_size": 1024,
        "s3_key": "docs/test.pdf",
        "s3_url": "https://s3.com/test.pdf",
        "mime_type": "application/pdf",
    }
    created_doc = await service.doc_repo.create(doc_dict)

    chunk_dict = {
        "document_id": created_doc.id,
        "tenant_id": 1,
        "content": "Machine learning is powerful",
        "chunk_index": 0,
        "start_char": 0,
        "end_char": 28,
        "tokens": 4,
    }
    created_chunk = await service.chunk_repo.create(chunk_dict)

    embedding_dict = {
        "document_id": created_doc.id,
        "chunk_id": created_chunk.id,
        "tenant_id": 1,
        "embedding_vector": "[0.1, 0.2, 0.3]",
        "embedding_model": "amazon.titan-embed-text-v2",
    }
    await service.embedding_repo.create(embedding_dict)

    results = await service.search_similar(
        query="machine learning", tenant_id=1, top_k=5
    )

    assert len(results) > 0
    assert results[0]["document_id"] == created_doc.id


@pytest.mark.asyncio
async def test_get_document_stats(async_session):
    """Test getting document stats."""
    service = DocumentService(async_session)

    doc_dict = {
        "tenant_id": 1,
        "title": "Test",
        "file_name": "test.pdf",
        "file_type": "pdf",
        "file_size": 1024,
        "s3_key": "docs/test.pdf",
        "s3_url": "https://s3.com/test.pdf",
        "mime_type": "application/pdf",
        "is_processed": True,
    }
    created_doc = await service.doc_repo.create(doc_dict)

    for i in range(3):
        chunk_dict = {
            "document_id": created_doc.id,
            "tenant_id": 1,
            "content": f"Chunk {i}",
            "chunk_index": i,
            "start_char": 0,
            "end_char": 10,
            "tokens": 2,
        }
        await service.chunk_repo.create(chunk_dict)

    stats = await service.get_document_stats(
        document_id=created_doc.id, tenant_id=1
    )

    assert stats["document_id"] == created_doc.id
    assert stats["chunks"] == 3
    assert stats["is_processed"] == True


@pytest.mark.asyncio
async def test_delete_document(async_session):
    """Test deleting document."""
    service = DocumentService(async_session)

    doc_dict = {
        "tenant_id": 1,
        "title": "Test",
        "file_name": "test.pdf",
        "file_type": "pdf",
        "file_size": 1024,
        "s3_key": "docs/test.pdf",
        "s3_url": "https://s3.com/test.pdf",
        "mime_type": "application/pdf",
    }
    created_doc = await service.doc_repo.create(doc_dict)

    success = await service.delete_document(
        document_id=created_doc.id, tenant_id=1
    )
    assert success == True

    # Verify deleted
    result = await service.doc_repo.get(created_doc.id)
    assert result is None


@pytest.mark.asyncio
async def test_cosine_similarity(async_session):
    """Test cosine similarity calculation."""
    vec1_str = "[1.0, 0.0, 0.0]"
    vec2_str = "[1.0, 0.0, 0.0]"

    similarity = DocumentService._cosine_similarity(vec1_str, vec2_str)
    assert similarity == 1.0  # Identical vectors


@pytest.mark.asyncio
async def test_cosine_similarity_orthogonal(async_session):
    """Test cosine similarity with orthogonal vectors."""
    vec1_str = "[1.0, 0.0]"
    vec2_str = "[0.0, 1.0]"

    similarity = DocumentService._cosine_similarity(vec1_str, vec2_str)
    assert similarity == 0.0


@pytest.mark.asyncio
async def test_embedding_generation(async_session):
    """Test embedding generation produces valid vector."""
    content = "Test content for embedding"
    vector_str = DocumentService._simulate_bedrock_embedding(content)

    import json

    vector = json.loads(vector_str)
    assert len(vector) == 1536
    assert all(isinstance(v, float) for v in vector)


@pytest.mark.asyncio
async def test_process_document_with_chunks_and_embeddings(async_session):
    """Test that processing creates both chunks and embeddings."""
    service = DocumentService(async_session)

    doc_dict = {
        "tenant_id": 1,
        "title": "Test",
        "file_name": "test.pdf",
        "file_type": "pdf",
        "file_size": 1024,
        "s3_key": "docs/test.pdf",
        "s3_url": "https://s3.com/test.pdf",
        "mime_type": "application/pdf",
    }
    created_doc = await service.doc_repo.create(doc_dict)

    content = "Sample document content. " * 30
    chunks, embeddings = await service.process_document(
        document_id=created_doc.id, tenant_id=1, content=content
    )

    # Verify chunks were created
    chunk_list = await service.chunk_repo.get_by_document(created_doc.id)
    assert len(chunk_list) == chunks

    # Verify embeddings were created
    embedding_list = await service.embedding_repo.get_by_document(created_doc.id)
    assert len(embedding_list) == embeddings


@pytest.mark.asyncio
async def test_search_with_threshold(async_session):
    """Test search with score threshold."""
    service = DocumentService(async_session)

    doc_dict = {
        "tenant_id": 1,
        "title": "Test",
        "file_name": "test.pdf",
        "file_type": "pdf",
        "file_size": 1024,
        "s3_key": "docs/test.pdf",
        "s3_url": "https://s3.com/test.pdf",
        "mime_type": "application/pdf",
    }
    created_doc = await service.doc_repo.create(doc_dict)

    chunk_dict = {
        "document_id": created_doc.id,
        "tenant_id": 1,
        "content": "Content here",
        "chunk_index": 0,
        "start_char": 0,
        "end_char": 13,
        "tokens": 2,
    }
    created_chunk = await service.chunk_repo.create(chunk_dict)

    embedding_dict = {
        "document_id": created_doc.id,
        "chunk_id": created_chunk.id,
        "tenant_id": 1,
        "embedding_vector": "[0.5, 0.5]",
        "embedding_model": "amazon.titan-embed-text-v2",
    }
    await service.embedding_repo.create(embedding_dict)

    # High threshold should return 0 results
    results = await service.search_similar(
        query="something", tenant_id=1, top_k=10, score_threshold=0.95
    )
    assert len(results) == 0
