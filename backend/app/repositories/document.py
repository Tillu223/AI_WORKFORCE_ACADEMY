"""Document repositories."""

from typing import Optional, List
from sqlalchemy import func, select
from sqlalchemy.orm import joinedload
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.document import Document, DocumentChunk, DocumentEmbedding
from app.repositories.base import BaseRepository


class DocumentRepository(BaseRepository[Document]):
    """Document repository."""

    def __init__(self, session: AsyncSession):
        """Initialize document repository."""
        super().__init__(session, Document)

    async def get_by_tenant(
        self, tenant_id: int, skip: int = 0, limit: int = 100
    ) -> List[Document]:
        """Get documents by tenant."""
        query = (
            select(self.model)
            .where(self.model.tenant_id == tenant_id)
            .offset(skip)
            .limit(limit)
            .order_by(self.model.created_at.desc())
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_public(self, tenant_id: int) -> List[Document]:
        """Get public documents for tenant."""
        query = select(self.model).where(
            (self.model.tenant_id == tenant_id) & (self.model.is_public == True)
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_unprocessed(self, tenant_id: int) -> List[Document]:
        """Get unprocessed documents."""
        query = select(self.model).where(
            (self.model.tenant_id == tenant_id)
            & (self.model.is_processed == False)
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_with_chunks(self, document_id: int) -> Optional[Document]:
        """Get document with chunks eager loaded."""
        query = (
            select(self.model)
            .where(self.model.id == document_id)
            .options(joinedload(self.model.chunks))
        )
        result = await self.session.execute(query)
        return result.unique().scalar_one_or_none()

    async def get_by_s3_key(self, s3_key: str, tenant_id: int) -> Optional[Document]:
        """Get document by S3 key."""
        query = select(self.model).where(
            (self.model.s3_key == s3_key) & (self.model.tenant_id == tenant_id)
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()


class DocumentChunkRepository(BaseRepository[DocumentChunk]):
    """Document chunk repository."""

    def __init__(self, session: AsyncSession):
        """Initialize document chunk repository."""
        super().__init__(session, DocumentChunk)

    async def get_by_document(
        self, document_id: int, skip: int = 0, limit: int = 100
    ) -> List[DocumentChunk]:
        """Get chunks by document."""
        query = (
            select(self.model)
            .where(self.model.document_id == document_id)
            .offset(skip)
            .limit(limit)
            .order_by(self.model.chunk_index.asc())
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_by_tenant(
        self, tenant_id: int, skip: int = 0, limit: int = 100
    ) -> List[DocumentChunk]:
        """Get chunks by tenant."""
        query = (
            select(self.model)
            .where(self.model.tenant_id == tenant_id)
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_chunk_count(self, document_id: int) -> int:
        """Get total chunks for document."""
        query = select(func.count(self.model.id)).where(
            self.model.document_id == document_id
        )
        result = await self.session.execute(query)
        return result.scalar() or 0

    async def delete_by_document(self, document_id: int) -> int:
        """Delete all chunks for document."""
        query = select(self.model).where(self.model.document_id == document_id)
        result = await self.session.execute(query)
        chunks = result.scalars().all()
        for chunk in chunks:
            await self.session.delete(chunk)
        return len(chunks)


class DocumentEmbeddingRepository(BaseRepository[DocumentEmbedding]):
    """Document embedding repository."""

    def __init__(self, session: AsyncSession):
        """Initialize document embedding repository."""
        super().__init__(session, DocumentEmbedding)

    async def get_by_document(self, document_id: int) -> List[DocumentEmbedding]:
        """Get embeddings by document."""
        query = select(self.model).where(self.model.document_id == document_id)
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_by_chunk(self, chunk_id: int) -> Optional[DocumentEmbedding]:
        """Get embedding by chunk."""
        query = select(self.model).where(self.model.chunk_id == chunk_id)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_by_tenant(
        self, tenant_id: int, skip: int = 0, limit: int = 100
    ) -> List[DocumentEmbedding]:
        """Get embeddings by tenant."""
        query = (
            select(self.model)
            .where(self.model.tenant_id == tenant_id)
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    async def delete_by_document(self, document_id: int) -> int:
        """Delete all embeddings for document."""
        query = select(self.model).where(self.model.document_id == document_id)
        result = await self.session.execute(query)
        embeddings = result.scalars().all()
        for embedding in embeddings:
            await self.session.delete(embedding)
        return len(embeddings)

    async def embedding_count(self, document_id: int) -> int:
        """Get total embeddings for document."""
        query = select(func.count(self.model.id)).where(
            self.model.document_id == document_id
        )
        result = await self.session.execute(query)
        return result.scalar() or 0
