"""Pydantic request/response models for the chat API."""
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    question: str = Field(..., max_length=2000, examples=["What are the subjects in III Year I Semester?"])
    # default 5 = same default as the existing rag_simple()
    top_k: int = Field(5, ge=1, le=20, description="Number of document chunks to retrieve")

    @field_validator("question")
    @classmethod
    def question_not_blank(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("question must not be empty")
        return v


class Source(BaseModel):
    source_file: str
    page: Optional[int] = None            # 1-based page number shown to the student
    similarity_score: float


class ChatResponse(BaseModel):
    answer: str
    sources: List[Source]
