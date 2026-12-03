"""Document endpoints with RAG integration.

Phase 9A Security Remediation:
- All endpoints require authentication via JWT token
- Tenant identity derived from get_current_user dependency
- Document ownership verified via tenant isolation
- Admin/instructor role required for upload/delete operations
- Never trust client-supplied tenant_id or created_by
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_session
from app.services.document import DocumentService
from app.auth.dependencies import get_current_user
from app.models.user import User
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


def require_content_manager(current_user: User = Depends(get_current_user)) -> User:
    """Verify user has role that can manage documents."""
    allowed_roles = ("admin", "hr", "instructor", "mentor")
    has_role = any(role.name in allowed_roles for role in current_user.roles)
    if not has_role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin, HR, or Instructor role required for document management",
        )
    return current_user


@router.get("", response_model=list[DocumentResponse])
async def list_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """List documents for authenticated user's tenant.

    Security: Requires authentication. Tenant ID derived from JWT.
    """
    service = DocumentService(session)
    documents = await service.doc_repo.get_by_tenant(
        tenant_id=current_user.tenant_id, skip=skip, limit=limit
    )
    return documents


@router.post("", response_model=DocumentUploadResponse)
async def upload_document(
    data: DocumentCreate,
    current_user: User = Depends(require_content_manager),
    session: AsyncSession = Depends(get_session),
):
    """Upload document to S3 and create record.

    Security: Requires admin/instructor role. Tenant and creator derived from JWT.
    """
    service = DocumentService(session)

    # Simulate S3 upload (will be replaced with real S3 in Phase 9B)
    s3_key = f"documents/{current_user.tenant_id}/{data.title.replace(' ', '_')}.pdf"
    s3_url = f"https://s3.amazonaws.com/documents/{s3_key}"

    document = await service.upload_document(
        tenant_id=current_user.tenant_id,
        created_by=current_user.id,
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
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get document details.

    Security: Requires authentication. Tenant isolation enforced.
    """
    service = DocumentService(session)
    document = await service.doc_repo.get(document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    # Tenant isolation
    if document.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: document belongs to different tenant",
        )
    return document


@router.delete("/{document_id}")
async def delete_document(
    document_id: int,
    current_user: User = Depends(require_content_manager),
    session: AsyncSession = Depends(get_session),
):
    """Delete document and related data.

    Security: Requires admin/instructor role. Can only delete from own tenant.
    """
    service = DocumentService(session)

    # Verify document exists and belongs to user's tenant
    document = await service.doc_repo.get(document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    if document.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: document belongs to different tenant",
        )

    success = await service.delete_document(document_id, current_user.tenant_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"success": True}


@router.get("/{document_id}/chunks", response_model=list[DocumentChunkResponse])
async def get_document_chunks(
    document_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get chunks for document.

    Security: Requires authentication. Tenant isolation enforced.
    """
    service = DocumentService(session)
    document = await service.doc_repo.get(document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    if document.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: document belongs to different tenant",
        )

    chunks = await service.chunk_repo.get_by_document(
        document_id=document_id, skip=skip, limit=limit
    )
    return chunks


@router.post("/search", response_model=list[DocumentSearchResult])
async def search_documents(
    request: DocumentSearchRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Search documents by similarity.

    Security: Requires authentication. Searches only within user's tenant.
    """
    service = DocumentService(session)
    results = await service.search_similar(
        query=request.query,
        tenant_id=current_user.tenant_id,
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
    current_user: User = Depends(require_content_manager),
    session: AsyncSession = Depends(get_session),
):
    """Process document: chunk and generate embeddings.

    Security: Requires admin/instructor role. Can only process own tenant's documents.
    """
    service = DocumentService(session)
    document = await service.doc_repo.get(document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    if document.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: document belongs to different tenant",
        )

    # Simulate document content retrieval from S3 (will be replaced in Phase 9B)
    content = "This is simulated document content for testing."

    chunks, embeddings = await service.process_document(
        document_id=document_id, tenant_id=current_user.tenant_id, content=content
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
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get document statistics.

    Security: Requires authentication. Tenant isolation enforced.
    """
    service = DocumentService(session)

    # Verify document belongs to user's tenant
    document = await service.doc_repo.get(document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    if document.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: document belongs to different tenant",
        )

    stats = await service.get_document_stats(document_id, current_user.tenant_id)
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
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Get embeddings for document.

    Security: Requires authentication. Tenant isolation enforced.
    """
    service = DocumentService(session)
    document = await service.doc_repo.get(document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    if document.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: document belongs to different tenant",
        )

    embeddings = await service.embedding_repo.get_by_document(document_id)
    return embeddings
