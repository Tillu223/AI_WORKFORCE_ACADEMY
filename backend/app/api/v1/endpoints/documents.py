"""Document endpoints with RAG integration."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_session
from app.services.document import DocumentService
from app.schemas.document import (
    DocumentCreate,
    DocumentResponse,
    DocumentUploadResponse,
    DocumentChunkResponse,
    DocumentEmbeddingResponse,
    DocumentSearchRequest,
    DocumentSearchResult,
    DocumentStats,
)

router = APIRouter(prefix="/documents", tags=["documents"])


@router.get("", response_model=list[DocumentResponse])
async def list_documents(
    tenant_id: int = Query(...),
    skip: int = Query(0),
    limit: int = Query(100),
    session: AsyncSession = Depends(get_session),
):
    """List documents for tenant."""
    service = DocumentService(session)
    documents = await service.doc_repo.get_by_tenant(
        tenant_id=tenant_id, skip=skip, limit=limit
    )
    return documents


@router.post("", response_model=DocumentUploadResponse)
async def upload_document(
    tenant_id: int = Query(...),
    created_by: int = Query(...),
    data: DocumentCreate = None,
    session: AsyncSession = Depends(get_session),
):
    """Upload document to S3 and create record."""
    if not data:
        raise HTTPException(status_code=400, detail="Document data required")

    service = DocumentService(session)

    # Simulate S3 upload
    s3_key = f"documents/{tenant_id}/{data.title.replace(' ', '_')}.pdf"
    s3_url = f"https://s3.amazonaws.com/documents/{s3_key}"

    document = await service.upload_document(
        tenant_id=tenant_id,
        created_by=created_by,
        data=data,
        file_name=data.title,
        file_type="pdf",
        file_size=0,
        s3_key=s3_key,
        s3_url=s3_url,
        mime_type="application/pdf",
    )

    return DocumentUploadResponse(
        id=document.id,
        title=document.title,
        file_name=document.file_name,
        file_size=document.file_size,
        s3_url=document.s3_url,
        is_processed=document.is_processed,
        created_at=document.created_at,
    )


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: int,
    tenant_id: int = Query(...),
    session: AsyncSession = Depends(get_session),
):
    """Get document details."""
    service = DocumentService(session)
    document = await service.doc_repo.get(document_id)
    if not document or document.tenant_id != tenant_id:
        raise HTTPException(status_code=404, detail="Document not found")
    return document


@router.delete("/{document_id}")
async def delete_document(
    document_id: int,
    tenant_id: int = Query(...),
    session: AsyncSession = Depends(get_session),
):
    """Delete document and related data."""
    service = DocumentService(session)
    success = await service.delete_document(document_id, tenant_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"success": True}


@router.get("/{document_id}/chunks", response_model=list[DocumentChunkResponse])
async def get_document_chunks(
    document_id: int,
    tenant_id: int = Query(...),
    skip: int = Query(0),
    limit: int = Query(100),
    session: AsyncSession = Depends(get_session),
):
    """Get chunks for document."""
    service = DocumentService(session)
    document = await service.doc_repo.get(document_id)
    if not document or document.tenant_id != tenant_id:
        raise HTTPException(status_code=404, detail="Document not found")

    chunks = await service.chunk_repo.get_by_document(
        document_id=document_id, skip=skip, limit=limit
    )
    return chunks


@router.post("/search", response_model=list[DocumentSearchResult])
async def search_documents(
    request: DocumentSearchRequest,
    session: AsyncSession = Depends(get_session),
):
    """Search documents by similarity."""
    service = DocumentService(session)
    results = await service.search_similar(
        query=request.query,
        tenant_id=request.tenant_id,
        top_k=request.top_k,
        score_threshold=request.score_threshold,
    )

    # Convert results to response format
    return [
        DocumentSearchResult(
            document_id=r["document_id"],
            chunk_id=r["chunk_id"],
            title=r["title"],
            content=r["content"],
            score=r["score"],
            created_at=r["created_at"],
        )
        for r in results
    ]


@router.post("/{document_id}/process")
async def process_document(
    document_id: int,
    tenant_id: int = Query(...),
    session: AsyncSession = Depends(get_session),
):
    """Process document: chunk and generate embeddings."""
    service = DocumentService(session)
    document = await service.doc_repo.get(document_id)
    if not document or document.tenant_id != tenant_id:
        raise HTTPException(status_code=404, detail="Document not found")

    # Simulate document content retrieval from S3
    content = "This is simulated document content for testing."

    chunks, embeddings = await service.process_document(
        document_id=document_id, tenant_id=tenant_id, content=content
    )

    return {
        "document_id": document_id,
        "chunks_created": chunks,
        "embeddings_created": embeddings,
        "status": "processed",
    }


@router.get("/{document_id}/stats", response_model=DocumentStats)
async def get_document_stats(
    document_id: int,
    tenant_id: int = Query(...),
    session: AsyncSession = Depends(get_session),
):
    """Get document statistics."""
    service = DocumentService(session)
    stats = await service.get_document_stats(document_id, tenant_id)
    if not stats:
        raise HTTPException(status_code=404, detail="Document not found")

    return DocumentStats(
        total_documents=1,
        processed_documents=1 if stats.get("is_processed") else 0,
        total_chunks=stats.get("chunks", 0),
        total_embeddings=stats.get("embeddings", 0),
        avg_chunk_size=stats.get("file_size", 0) / max(stats.get("chunks", 1), 1),
    )


@router.get("/{document_id}/embeddings", response_model=list[DocumentEmbeddingResponse])
async def get_document_embeddings(
    document_id: int,
    tenant_id: int = Query(...),
    session: AsyncSession = Depends(get_session),
):
    """Get embeddings for document."""
    service = DocumentService(session)
    document = await service.doc_repo.get(document_id)
    if not document or document.tenant_id != tenant_id:
        raise HTTPException(status_code=404, detail="Document not found")

    embeddings = await service.embedding_repo.get_by_document(document_id)
    return embeddings
