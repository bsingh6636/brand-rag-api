from typing import Annotated

from fastapi import FastAPI, HTTPException, Path

from app.ingest import FetchError, ingest_documents
from app.llm import check_llm
from app.schemas import HealthResponse, IngestRequest, IngestResponse
from app.vector_store import check_vector_store

app = FastAPI(title="brand-rag-api")

# tenant_id becomes a Pinecone namespace, so allow only safe characters.
TenantId = Annotated[str, Path(pattern=r"^[A-Za-z0-9_-]{1,64}$")]


@app.get("/health", response_model=HealthResponse)
async def health():
    # Spec B.2: always HTTP 200, with JSON showing whether Pinecone and the LLM are reachable.
    # Both checks are free (index stats, model lookup), so calling this often costs nothing.
    try:
        await check_vector_store()
        vector_db = "ok"
    except Exception as error:
        # Only the error type: the message could contain a URL or a key.
        vector_db = f"error: {type(error).__name__}"

    try:
        await check_llm()
        llm = "ok"
    except Exception as error:
        llm = f"error: {type(error).__name__}"

    status = "ok" if vector_db == "ok" and llm == "ok" else "degraded"
    return HealthResponse(status=status, vector_db=vector_db, llm=llm)


@app.post("/tenants/{tenant_id}/ingest", response_model=IngestResponse)
async def ingest(tenant_id: TenantId, request: IngestRequest):
    try:
        documents_stored, chunks_stored = await ingest_documents(tenant_id, request.documents)
    except FetchError as error:
        # Spec B.6: a clear error for an unreachable URL (url_unreachable), or a blocked
        # internal one (url_not_allowed, decision 13). Nothing was stored.
        raise HTTPException(
            status_code=400,
            detail={"error": error.error_code, "url": error.url, "reason": error.reason},
        )
    return IngestResponse(documents_stored=documents_stored, chunks_stored=chunks_stored)
