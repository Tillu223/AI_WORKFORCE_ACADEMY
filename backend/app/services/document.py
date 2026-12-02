"""Document service with S3 and embedding integration."""

import json
from datetime import datetime
from typing import List, Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.document import Document, DocumentChunk, DocumentEmbedding
from app.repositories.document import (
    DocumentRepository,
    DocumentChunkRepository,
    DocumentEmbeddingRepository,
)
from app.schemas.document import (
    DocumentCreate,
    DocumentChunkCreate,
    DocumentEmbeddingResponse,
)


class DocumentService:
    """Document service with S3 and RAG integration."""

    def __init__(self, session: AsyncSession):
        """Initialize service with session."""
        self.session = session
        self.doc_repo = DocumentRepository(session)
        self.chunk_repo = DocumentChunkRepository(session)
        self.embedding_repo = DocumentEmbeddingRepository(session)
        self.chunk_size = 500
        self.overlap = 50

    async def upload_document(
        self,
        tenant_id: int,
        created_by: int,
        data: DocumentCreate,
        file_name: str,
        file_type: str,
        file_size: int,
        s3_key: str,
        s3_url: str,
        mime_type: str,
    ) -> Document:
        """Upload document to repository."""
        doc_dict = {
            "tenant_id": tenant_id,
            "title": data.title,
            "description": data.description,
            "file_name": file_name,
            "file_type": file_type,
            "file_size": file_size,
            "s3_key": s3_key,
            "s3_url": s3_url,
            "mime_type": mime_type,
            "uploaded_by": created_by,
            "is_public": data.is_public,
            "is_processed": False,
        }
        created = await self.doc_repo.create(doc_dict)
        await self.session.commit()
        return created

    async def chunk_document(
        self, document_id: int, content: str, tenant_id: int
    ) -> List[DocumentChunk]:
        """Split document content into chunks."""
        chunks = []
        char_pos = 0

        for i in range(0, len(content), self.chunk_size - self.overlap):
            chunk_text = content[i : i + self.chunk_size]
            if not chunk_text.strip():
                continue

            start_char = i
            end_char = min(i + self.chunk_size, len(content))
            token_count = len(chunk_text.split())

            chunk_dict = {
                "document_id": document_id,
                "tenant_id": tenant_id,
                "content": chunk_text,
                "chunk_index": len(chunks),
                "start_char": start_char,
                "end_char": end_char,
                "tokens": token_count,
            }
            chunk = await self.chunk_repo.create(chunk_dict)
            chunks.append(chunk)

        await self.session.commit()
        return chunks

    async def generate_embedding(
        self, chunk_id: int, document_id: int, content: str, tenant_id: int
    ) -> DocumentEmbedding:
        """Generate and store embedding for chunk (simulated Bedrock call)."""
        # Simulate Bedrock Titan Embed model - in production, call actual AWS Bedrock
        # bedrock_client.invoke_model(model_id="amazon.titan-embed-text-v2:0", body=content)
        embedding_vector = self._simulate_bedrock_embedding(content)

        embedding_dict = {
            "document_id": document_id,
            "chunk_id": chunk_id,
            "tenant_id": tenant_id,
            "embedding_vector": embedding_vector,
            "embedding_model": "amazon.titan-embed-text-v2",
        }
        created = await self.embedding_repo.create(embedding_dict)
        await self.session.commit()
        return created

    async def process_document(
        self, document_id: int, tenant_id: int, content: str
    ) -> Tuple[int, int]:
        """Process document: chunk and embed."""
        chunks = await self.chunk_document(document_id, content, tenant_id)
        embeddings_count = 0

        for chunk in chunks:
            await self.generate_embedding(
                chunk.id, document_id, chunk.content, tenant_id
            )
            embeddings_count += 1

        # Mark document as processed
        document = await self.doc_repo.get(document_id)
        document.is_processed = True
        document.processed_at = datetime.utcnow()
        await self.session.commit()

        return len(chunks), embeddings_count

    async def search_similar(
        self,
        query: str,
        tenant_id: int,
        top_k: int = 5,
        score_threshold: float = 0.0,
    ) -> List[dict]:
        """Search for similar documents using embeddings."""
        query_embedding = self._simulate_bedrock_embedding(query)

        # Get all embeddings for tenant
        embeddings = await self.embedding_repo.get_by_tenant(
            tenant_id=tenant_id, limit=1000
        )

        # Calculate similarity scores (cosine in production)
        results = []
        for embedding in embeddings:
            score = self._cosine_similarity(
                query_embedding, embedding.embedding_vector
            )
            if score >= score_threshold:
                chunk = await self.chunk_repo.get(embedding.chunk_id)
                document = await self.doc_repo.get(embedding.document_id)
                results.append(
                    {
                        "document_id": embedding.document_id,
                        "chunk_id": embedding.chunk_id,
                        "title": document.title,
                        "content": chunk.content,
                        "score": score,
                        "created_at": document.created_at,
                    }
                )

        # Sort by score and return top k
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]

    async def get_document_stats(self, document_id: int, tenant_id: int) -> dict:
        """Get document statistics."""
        doc = await self.doc_repo.get(document_id)
        if not doc or doc.tenant_id != tenant_id:
            return {}

        chunk_count = await self.chunk_repo.get_chunk_count(document_id)
        embedding_count = await self.embedding_repo.embedding_count(document_id)

        return {
            "document_id": document_id,
            "title": doc.title,
            "file_size": doc.file_size,
            "chunks": chunk_count,
            "embeddings": embedding_count,
            "is_processed": doc.is_processed,
            "created_at": doc.created_at,
            "processed_at": doc.processed_at,
        }

    async def delete_document(self, document_id: int, tenant_id: int) -> bool:
        """Delete document and related chunks/embeddings."""
        doc = await self.doc_repo.get(document_id)
        if not doc or doc.tenant_id != tenant_id:
            return False

        await self.embedding_repo.delete_by_document(document_id)
        await self.chunk_repo.delete_by_document(document_id)
        await self.doc_repo.delete(document_id)
        await self.session.commit()
        return True

    @staticmethod
    def _simulate_bedrock_embedding(content: str) -> str:
        """Simulate Bedrock Titan Embed response."""
        # In production: call bedrock_client.invoke_model()
        # Returns 1536-dim vector from amazon.titan-embed-text-v2
        import hashlib

        hash_val = hashlib.md5(content.encode()).hexdigest()
        vector = [
            float(int(hash_val[i : i + 2], 16)) / 256.0 for i in range(0, 32, 2)
        ]
        # Pad to 1536 dimensions
        while len(vector) < 1536:
            vector.extend(vector)
        vector = vector[:1536]

        return json.dumps(vector)

    @staticmethod
    def _cosine_similarity(vec1_str: str, vec2_str: str) -> float:
        """Calculate cosine similarity between two vectors."""
        try:
            vec1 = json.loads(vec1_str)
            vec2 = json.loads(vec2_str)
        except (json.JSONDecodeError, TypeError):
            return 0.0

        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = sum(a * a for a in vec1) ** 0.5
        norm2 = sum(b * b for b in vec2) ** 0.5

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return dot_product / (norm1 * norm2)
