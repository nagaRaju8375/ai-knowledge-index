from typing import Literal, Optional
from pydantic import BaseModel, Field, model_validator


class IngestRequest(BaseModel):
    source_type: Literal["note", "url"]
    content: str = Field(..., min_length=1, description="Plain text note or URL")
    title: Optional[str] = Field(default=None, max_length=200)

    @model_validator(mode="after")
    def validate_content(self):
        cleaned = self.content.strip()
        if not cleaned:
            raise ValueError("Content cannot be empty or whitespace.")
        if self.source_type == "url" and not (
            cleaned.startswith("http://") or cleaned.startswith("https://")
        ):
            raise ValueError("URL must start with http:// or https://")
        self.content = cleaned
        return self


class ItemSummary(BaseModel):
    id: str
    source_type: Literal["note", "url"]
    title: str
    source_url: Optional[str] = None
    preview: str
    created_at: str
    chunk_count: int


class IngestResponse(BaseModel):
    item: ItemSummary
    message: str


class ItemsListResponse(BaseModel):
    items: list[ItemSummary]
    total: int


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=1000)


class Citation(BaseModel):
    item_id: str
    title: str
    source_type: Literal["note", "url"]
    source_url: Optional[str] = None
    snippet: str
    similarity_score: float


class QueryResponse(BaseModel):
    question: str
    answer: str
    citations: list[Citation]
