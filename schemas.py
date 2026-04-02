from pydantic import BaseModel, Field


class SourceChunk(BaseModel):
    document_id: int
    filename: str
    chunk_id: int
    score: float
    content: str


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=2)
    session_id: str = Field(..., min_length=1)
    top_k: int | None = None


class QueryResponse(BaseModel):
    answer: str
    session_id: str
    sources: list[SourceChunk]


class DocumentResponse(BaseModel):
    id: int
    filename: str
    content_type: str | None = None
    created_at: str


class HealthResponse(BaseModel):
    status: str
