"""Document schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class DocumentBase(BaseModel):
    """Base document schema."""

    title: str
    description: Optional[str] = None
    is_public: bool = False


class DocumentCreate(DocumentBase):
    """Create document schema."""

    pass


class DocumentUploadResponse(BaseModel):
    """Document upload response."""

    id: int
    title: str
    file_name: str
    file_size: int
    s3_url: str
    is_processed: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentResponse(DocumentBase):
    """Document response schema."""

    id: int
    file_name: str
    file_type: str
    file_size: int
    s3_url: str
    mime_type: str
    uploaded_by: Optional[int]
    is_processed: bool
    created_at: datetime
    updated_at: datetime
    processed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class DocumentChunkBase(BaseModel):
    """Base document chunk schema."""

    content: str
    chunk_index: int


class DocumentChunkCreate(DocumentChunkBase):
    """Create document chunk schema."""

    start_char: int = 0
    end_char: int = 0
    tokens: int = 0


class DocumentChunkResponse(DocumentChunkBase):
    """Document chunk response schema."""

    id: int
    document_id: int
    start_char: int
    end_char: int
    tokens: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentEmbeddingBase(BaseModel):
    """Base document embedding schema."""

    embedding_vector: str
    embedding_model: str = "amazon.titan-embed-text-v2"


class DocumentEmbeddingResponse(DocumentEmbeddingBase):
    """Document embedding response schema."""

    id: int
    document_id: int
    chunk_id: Optional[int] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentSearchRequest(BaseModel):
    """Document search request (tenant_id derived from JWT)."""

    query: str
    top_k: int = 5
    score_threshold: float = 0.0


class DocumentSearchResult(BaseModel):
    """Document search result."""

    document_id: int
    chunk_id: int
    title: str
    content: str
    score: float
    created_at: datetime


class DocumentStats(BaseModel):
    """Document statistics."""

    total_documents: int
    processed_documents: int
    total_chunks: int
    total_embeddings: int
    avg_chunk_size: float
