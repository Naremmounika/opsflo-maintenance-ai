
from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        max_length=1000,
        description="Question about industrial maintenance.",
        examples=[
            "Why does an industrial electric motor overheat?"
        ],
    )


class SourceReference(BaseModel):
    source: str
    section: str


class RetrievedChunk(BaseModel):
    chunk_id: str
    content: str
    source: str
    section: str
    chunk_index: int
    distance: float
    similarity: float


class QuestionResponse(BaseModel):
    question: str
    answer: str
    is_grounded: bool
    sources: list[SourceReference]
    retrieved_chunks: list[RetrievedChunk]
