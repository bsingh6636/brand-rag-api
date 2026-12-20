"""Pydantic models for every request and response body (spec B.6).

Like zod schemas in Node: FastAPI validates incoming JSON against them and
shows them in /docs.
"""

from pydantic import BaseModel, Field, HttpUrl, model_validator


class HealthResponse(BaseModel):
    status: str  # "ok" if both checks pass, otherwise "degraded"
    vector_db: str  # "ok" or "error: <ErrorType>"
    llm: str  # "ok" or "error: <ErrorType>"


class IngestDocument(BaseModel):
    """One document: either a url (we fetch it) or text (already provided). Spec B.2."""

    url: HttpUrl | None = None  # HttpUrl rejects malformed URLs with a 422
    text: str | None = Field(default=None, min_length=1)
    source: str | None = None  # optional label, e.g. "manual-1" or the page URL
    brand: str = Field(min_length=1)

    @model_validator(mode="after")
    def url_or_text(self):
        if (self.url is None) == (self.text is None):
            raise ValueError("each document needs exactly one of 'url' or 'text'")
        return self


class IngestRequest(BaseModel):
    documents: list[IngestDocument] = Field(min_length=1)


class IngestResponse(BaseModel):
    documents_stored: int
    chunks_stored: int
