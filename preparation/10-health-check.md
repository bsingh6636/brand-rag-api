# 10: What does the health check check?

**Status:** Decided (2026-12-20). Changed the same day after reading spec B.2.

Spec B.2: "`GET /health` returns HTTP 200 with a small JSON showing whether the vector database and the LLM provider are reachable."

## Options

| Option | Pros | Cons |
|---|---|---|
| **A. One `/health` that always checks both, always 200** | Exactly what the spec says | Each call makes two outside calls (both free) |
| B. `/health` = liveness, `/health?deep=true` = full check, 503 on failure | Fast liveness probe; 503 is what load balancers expect | Not what the spec describes (it wants the status in plain `/health`, with 200) |
| C. Two endpoints (`/health` + `/app-health`) | Each route has one job | The spec lists exactly three endpoints |

For the checks: auth (a token) vs. **only free calls** (no auth).

## My choice

**A**, using only free calls and no auth. (First I chose B; I switched to A after reading B.2.)

```
GET /health → 200 {"status": "ok", "vector_db": "ok", "llm": "ok"}
LLM down   → 200 {"status": "degraded", "vector_db": "ok", "llm": "error: TimeoutError"}
```

## My reason (my words)

I want the health check to cover the full app (DB, server and models). Without auth anyone could spam it, and LLM calls cost money, so it only uses free calls. Then the spec said `/health` itself must show DB and LLM status with 200, so I followed the spec.

## AI additions

- *Added by AI:* the LLM check (`client.models.retrieve`) proves the key and model are valid, but not that generation works (e.g. no credit left). The Pinecone check (`describe_index_stats`) proves the index is reachable, but doesn't run the embedding model.
- *Added by AI:* errors show only the exception type (e.g. `TimeoutError`), never the message, which could contain a URL or key (spec: keys never in responses).
- *Added by AI:* the response is a Pydantic model (`HealthResponse` in `app/schemas.py`), because B.6 wants Pydantic models for every response.
- *Added by AI:* each outside service has one module: `app/vector_store.py` (Pinecone) and `app/llm.py` (LLM). `main.py` only calls `check_vector_store()` and `check_llm()`.

## Quiz (for revision)

1. Pinecone is down: what status code and body does `/health` return, and why not 503?
2. `/health` says `"llm": "ok"`, but `/ask` fails. Name one way that can happen.
3. Why does the error show `TimeoutError` but not the error message?
