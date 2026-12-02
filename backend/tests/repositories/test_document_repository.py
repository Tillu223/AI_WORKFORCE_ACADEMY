"""Tests for document repositories."""

import pytest
from datetime import datetime
from sqlalchemy import delete
from app.models.document import Document, DocumentChunk, DocumentEmbedding
from app.repositories.document import (
    DocumentRepository,
    DocumentChunkRepository,
    DocumentEmbeddingRepository,
)


@pytest.fixture
async def clean_documents(test_session):
    """Clear document data before test and create necessary hierarchy."""
    from app.models.organization import Tenant

    await test_session.execute(delete(DocumentEmbedding))
    await test_session.execute(delete(DocumentChunk))
    await test_session.execute(delete(Document))
    await test_session.commit()

    # Reuse tenant 1 from conftest (ID=1), create tenant 2 for multi-tenant tests
    tenant_id = 1
    user_id = 1

    # Create tenant 2
    tenant2 = Tenant(
        organization_id=1,
        name="Test Tenant 2",
        slug="test-tenant-2",
        is_active=True,
    )
    test_session.add(tenant2)
    await test_session.flush()
    tenant2_id = tenant2.id

    # Create a document for chunk/embedding tests
    document = Document(
        tenant_id=tenant_id,
        title="Test Document",
        file_name="test.pdf",
        file_type="pdf",
        file_size=1024,
        s3_key="docs/test.pdf",
        s3_url="https://s3.com/test.pdf",
        mime_type="application/pdf",
        uploaded_by=user_id,
    )
    test_session.add(document)
    await test_session.flush()

    # Create a chunk for embedding tests
    chunk = DocumentChunk(
        document_id=document.id,
        tenant_id=tenant_id,
        content="Test chunk content",
        chunk_index=0,
        start_char=0,
        end_char=18,
        tokens=3,
    )
    test_session.add(chunk)
    await test_session.commit()

    return {
        "session": test_session,
        "tenant1_id": tenant_id,
        "tenant2_id": tenant2_id,
        "document_id": document.id,
        "chunk_id": chunk.id,
        "user_id": user_id,
    }


@pytest.mark.asyncio
async def test_create_document(clean_documents):
    """Test creating document."""
    ctx = clean_documents
    repo = DocumentRepository(ctx["session"])
    document_dict = {
        'tenant_id': ctx["tenant1_id"],
        'title': "Test Doc",
        'file_name': "new_test.pdf",
        'file_type': "pdf",
        'file_size': 1024,
        's3_key': "docs/new_test.pdf",
        's3_url': "https://s3.com/new_test.pdf",
        'mime_type': "application/pdf",
        'uploaded_by': ctx["user_id"],
    }
    result = await repo.create(document_dict)
    assert result.id is not None
    assert result.title == "Test Doc"
    assert result.tenant_id == ctx["tenant1_id"]


@pytest.mark.asyncio
async def test_get_document(clean_documents):
    """Test getting document."""
    ctx = clean_documents
    repo = DocumentRepository(ctx["session"])
    document_dict = {
        'tenant_id': ctx["tenant1_id"],
        'title': "Test",
        'file_name': "get_test.pdf",
        'file_type': "pdf",
        'file_size': 1024,
        's3_key': "docs/get_test.pdf",
        's3_url': "https://s3.com/get_test.pdf",
        'mime_type': "application/pdf",
    }
    created = await repo.create(document_dict)
    result = await repo.get(created.id)
    assert result.id == created.id
    assert result.title == "Test"


@pytest.mark.asyncio
async def test_get_by_tenant(clean_documents):
    """Test getting documents by tenant."""
    ctx = clean_documents
    repo = DocumentRepository(ctx["session"])

    for i in range(3):
        doc_dict = {
            'tenant_id': ctx["tenant1_id"],
            'title': f"Doc {i}",
            'file_name': f"doc{i}.pdf",
            'file_type': "pdf",
            'file_size': 1024,
            's3_key': f"docs/doc{i}.pdf",
            's3_url': f"https://s3.com/doc{i}.pdf",
            'mime_type': "application/pdf",
        }
        await repo.create(doc_dict)

    # Fixture creates 1 document + we created 3 = 4 total
    result = await repo.get_by_tenant(tenant_id=ctx["tenant1_id"])
    assert len(result) == 4


@pytest.mark.asyncio
async def test_get_public_documents(clean_documents):
    """Test getting public documents."""
    ctx = clean_documents
    repo = DocumentRepository(ctx["session"])

    public_dict = {
        'tenant_id': ctx["tenant1_id"],
        'title': "Public",
        'file_name': "public.pdf",
        'file_type': "pdf",
        'file_size': 1024,
        's3_key': "docs/public.pdf",
        's3_url': "https://s3.com/public.pdf",
        'mime_type': "application/pdf",
        'is_public': True,
    }
    private_dict = {
        'tenant_id': ctx["tenant1_id"],
        'title': "Private",
        'file_name': "private.pdf",
        'file_type': "pdf",
        'file_size': 1024,
        's3_key': "docs/private.pdf",
        's3_url': "https://s3.com/private.pdf",
        'mime_type': "application/pdf",
        'is_public': False,
    }
    await repo.create(public_dict)
    await repo.create(private_dict)

    result = await repo.get_public(tenant_id=ctx["tenant1_id"])
    assert len(result) == 1
    assert result[0].is_public


@pytest.mark.asyncio
async def test_get_unprocessed_documents(clean_documents):
    """Test getting unprocessed documents."""
    ctx = clean_documents
    repo = DocumentRepository(ctx["session"])

    processed_dict = {
        'tenant_id': ctx["tenant1_id"],
        'title': "Processed",
        'file_name': "processed.pdf",
        'file_type': "pdf",
        'file_size': 1024,
        's3_key': "docs/processed.pdf",
        's3_url': "https://s3.com/processed.pdf",
        'mime_type': "application/pdf",
        'is_processed': True,
    }
    unprocessed_dict = {
        'tenant_id': ctx["tenant1_id"],
        'title': "Unprocessed",
        'file_name': "unprocessed.pdf",
        'file_type': "pdf",
        'file_size': 1024,
        's3_key': "docs/unprocessed.pdf",
        's3_url': "https://s3.com/unprocessed.pdf",
        'mime_type': "application/pdf",
        'is_processed': False,
    }
    await repo.create(processed_dict)
    await repo.create(unprocessed_dict)

    # Fixture creates 1 unprocessed document + we created 1 unprocessed = 2
    result = await repo.get_unprocessed(tenant_id=ctx["tenant1_id"])
    assert len(result) == 2
    assert all(r.is_processed == False for r in result)


@pytest.mark.asyncio
async def test_get_by_s3_key(clean_documents):
    """Test getting document by S3 key."""
    ctx = clean_documents
    repo = DocumentRepository(ctx["session"])
    document_dict = {
        'tenant_id': ctx["tenant1_id"],
        'title': "Test",
        'file_name': "s3key_test.pdf",
        'file_type': "pdf",
        'file_size': 1024,
        's3_key': "docs/unique.pdf",
        's3_url': "https://s3.com/unique.pdf",
        'mime_type': "application/pdf",
    }
    created = await repo.create(document_dict)
    result = await repo.get_by_s3_key(s3_key="docs/unique.pdf", tenant_id=ctx["tenant1_id"])
    assert result.id == created.id


@pytest.mark.asyncio
async def test_create_chunk(clean_documents):
    """Test creating document chunk."""
    ctx = clean_documents
    repo = DocumentChunkRepository(ctx["session"])
    chunk_dict = {
        'document_id': ctx["document_id"],
        'tenant_id': ctx["tenant1_id"],
        'content': "Chunk content here",
        'chunk_index': 10,  # Different from fixture's chunk_index=0
        'start_char': 100,
        'end_char': 118,
        'tokens': 3,
    }
    result = await repo.create(chunk_dict)
    assert result.id is not None
    assert result.chunk_index == 10


@pytest.mark.asyncio
async def test_get_chunks_by_document(clean_documents):
    """Test getting chunks by document."""
    ctx = clean_documents
    repo = DocumentChunkRepository(ctx["session"])

    for i in range(3):
        chunk_dict = {
            'document_id': ctx["document_id"],
            'tenant_id': ctx["tenant1_id"],
            'content': f"Chunk {i}",
            'chunk_index': i + 1,  # Start at 1 since fixture has index 0
            'start_char': i * 10,
            'end_char': (i + 1) * 10,
            'tokens': 2,
        }
        await repo.create(chunk_dict)

    # Fixture creates 1 chunk + we created 3 = 4 total
    result = await repo.get_by_document(document_id=ctx["document_id"])
    assert len(result) == 4
    assert result[0].chunk_index == 0  # Fixture's chunk


@pytest.mark.asyncio
async def test_chunk_count(clean_documents):
    """Test getting chunk count."""
    ctx = clean_documents
    repo = DocumentChunkRepository(ctx["session"])

    for i in range(5):
        chunk_dict = {
            'document_id': ctx["document_id"],
            'tenant_id': ctx["tenant1_id"],
            'content': f"Chunk {i}",
            'chunk_index': i + 1,  # Start at 1 since fixture has index 0
            'start_char': 0,
            'end_char': 10,
            'tokens': 2,
        }
        await repo.create(chunk_dict)

    # Fixture creates 1 chunk + we created 5 = 6 total
    count = await repo.get_chunk_count(document_id=ctx["document_id"])
    assert count == 6


@pytest.mark.asyncio
async def test_delete_chunks_by_document(clean_documents):
    """Test deleting chunks by document."""
    ctx = clean_documents
    repo = DocumentChunkRepository(ctx["session"])

    for i in range(3):
        chunk_dict = {
            'document_id': ctx["document_id"],
            'tenant_id': ctx["tenant1_id"],
            'content': f"Chunk {i}",
            'chunk_index': i + 1,
            'start_char': 0,
            'end_char': 10,
            'tokens': 2,
        }
        await repo.create(chunk_dict)

    # Fixture creates 1 chunk + we created 3 = 4 total to delete
    deleted = await repo.delete_by_document(document_id=ctx["document_id"])
    assert deleted == 4

    result = await repo.get_by_document(document_id=ctx["document_id"])
    assert len(result) == 0


@pytest.mark.asyncio
async def test_create_embedding(clean_documents):
    """Test creating embedding."""
    ctx = clean_documents
    repo = DocumentEmbeddingRepository(ctx["session"])
    embedding_dict = {
        'document_id': ctx["document_id"],
        'chunk_id': ctx["chunk_id"],
        'tenant_id': ctx["tenant1_id"],
        'embedding_vector': "[0.1, 0.2, 0.3]",
        'embedding_model': "amazon.titan-embed-text-v2",
    }
    result = await repo.create(embedding_dict)
    assert result.id is not None
    assert result.embedding_model == "amazon.titan-embed-text-v2"


@pytest.mark.asyncio
async def test_get_embeddings_by_document(clean_documents):
    """Test getting embeddings by document."""
    ctx = clean_documents
    repo = DocumentEmbeddingRepository(ctx["session"])

    # Create embedding for the fixture's chunk
    embedding_dict = {
        'document_id': ctx["document_id"],
        'chunk_id': ctx["chunk_id"],
        'tenant_id': ctx["tenant1_id"],
        'embedding_vector': "[0.1, 0.2]",
        'embedding_model': "amazon.titan-embed-text-v2",
    }
    await repo.create(embedding_dict)

    result = await repo.get_by_document(document_id=ctx["document_id"])
    assert len(result) == 1


@pytest.mark.asyncio
async def test_get_embedding_by_chunk(clean_documents):
    """Test getting embedding by chunk."""
    ctx = clean_documents
    repo = DocumentEmbeddingRepository(ctx["session"])
    embedding_dict = {
        'document_id': ctx["document_id"],
        'chunk_id': ctx["chunk_id"],
        'tenant_id': ctx["tenant1_id"],
        'embedding_vector': "[0.1, 0.2]",
        'embedding_model': "amazon.titan-embed-text-v2",
    }
    created = await repo.create(embedding_dict)
    result = await repo.get_by_chunk(chunk_id=ctx["chunk_id"])
    assert result.id == created.id


@pytest.mark.asyncio
async def test_embedding_count(clean_documents):
    """Test embedding count."""
    ctx = clean_documents
    repo = DocumentEmbeddingRepository(ctx["session"])

    # Create embedding for the fixture's chunk
    embedding_dict = {
        'document_id': ctx["document_id"],
        'chunk_id': ctx["chunk_id"],
        'tenant_id': ctx["tenant1_id"],
        'embedding_vector': "[0.1]",
        'embedding_model': "amazon.titan-embed-text-v2",
    }
    await repo.create(embedding_dict)

    count = await repo.embedding_count(document_id=ctx["document_id"])
    assert count == 1


@pytest.mark.asyncio
async def test_delete_embeddings_by_document(clean_documents):
    """Test deleting embeddings by document."""
    ctx = clean_documents
    repo = DocumentEmbeddingRepository(ctx["session"])

    # Create embedding for the fixture's chunk
    embedding_dict = {
        'document_id': ctx["document_id"],
        'chunk_id': ctx["chunk_id"],
        'tenant_id': ctx["tenant1_id"],
        'embedding_vector': "[0.1]",
        'embedding_model': "amazon.titan-embed-text-v2",
    }
    await repo.create(embedding_dict)

    deleted = await repo.delete_by_document(document_id=ctx["document_id"])
    assert deleted == 1


@pytest.mark.asyncio
async def test_multi_tenant_isolation(clean_documents):
    """Test multi-tenant isolation."""
    ctx = clean_documents
    repo = DocumentRepository(ctx["session"])

    # Fixture already creates 1 doc for tenant 1, create 1 more for each tenant
    t1_dict = {
        'tenant_id': ctx["tenant1_id"],
        'title': "T1 Doc",
        'file_name': "t1.pdf",
        'file_type': "pdf",
        'file_size': 1024,
        's3_key': "docs/t1.pdf",
        's3_url': "https://s3.com/t1.pdf",
        'mime_type': "application/pdf",
    }
    t2_dict = {
        'tenant_id': ctx["tenant2_id"],
        'title': "T2 Doc",
        'file_name': "t2.pdf",
        'file_type': "pdf",
        'file_size': 1024,
        's3_key': "docs/t2.pdf",
        's3_url': "https://s3.com/t2.pdf",
        'mime_type': "application/pdf",
    }
    await repo.create(t1_dict)
    await repo.create(t2_dict)

    # Fixture creates 1 doc for tenant 1 + we created 1 = 2 for tenant 1
    t1_result = await repo.get_by_tenant(tenant_id=ctx["tenant1_id"])
    t2_result = await repo.get_by_tenant(tenant_id=ctx["tenant2_id"])

    assert len(t1_result) == 2
    assert len(t2_result) == 1
    assert all(r.tenant_id == ctx["tenant1_id"] for r in t1_result)
    assert t2_result[0].tenant_id == ctx["tenant2_id"]


@pytest.mark.asyncio
async def test_pagination(clean_documents):
    """Test pagination."""
    ctx = clean_documents
    repo = DocumentRepository(ctx["session"])

    for i in range(5):
        doc_dict = {
            'tenant_id': ctx["tenant1_id"],
            'title': f"Doc {i}",
            'file_name': f"pagdoc{i}.pdf",
            'file_type': "pdf",
            'file_size': 1024,
            's3_key': f"docs/pagdoc{i}.pdf",
            's3_url': f"https://s3.com/pagdoc{i}.pdf",
            'mime_type': "application/pdf",
        }
        await repo.create(doc_dict)

    # Fixture creates 1 doc + we created 5 = 6 total
    page1 = await repo.get_by_tenant(tenant_id=ctx["tenant1_id"], skip=0, limit=2)
    page2 = await repo.get_by_tenant(tenant_id=ctx["tenant1_id"], skip=2, limit=2)

    assert len(page1) == 2
    assert len(page2) == 2
