# CLAUDE.md

Rules for AI coding sessions on this repo. Read this file first, then `preparation/README.md` (the decision log).

## What this is

A take-home assignment: a **multi-tenant brand Q&A service** built on RAG. Each tenant (e.g. `acme`) ingests web pages or raw text about products and brands, then asks questions that are answered only from its own documents.

- `POST /ingest`: chunk, embed and store a tenant's documents in a vector DB (spec section B.4).
- `POST /ask`: a LangGraph graph `retrieve → grade → answer` (spec B.5), with a conditional edge when nothing relevant is found.
- `GET /health`: returns 200.
- The assignment brief goes in `_private/requirements.md`. It is gitignored and must never be committed.

## Rule 1: every decision belongs to the user

This is a graded assignment. The user must be able to **explain and defend every choice** in their own words. So:

1. **Never decide silently.** For any choice (library, model, parameter, data shape, file layout, error code, naming), present 2–3 options with short trade-offs and a recommendation, then **ask and wait**. Don't write it into code, config or docs as decided until the user has chosen.
2. **The user gives the "why".** After choosing, the user states the reason in their own words. Check it: confirm what's right, correct what's wrong, and add what's missing (labelled as added). Only then mark the decision **Decided** in `preparation/`.
3. **Quiz to confirm understanding.** After explaining a concept or finishing a step, ask 1–3 short quiz questions (why / what if / what breaks). Don't give the answers until the user has tried. If an answer shows a gap, explain again before moving on.
4. **Anything the AI already suggested is only a proposal.** See the decision log in `preparation/README.md`. Items marked **Proposed** still need the user's choice and reason.
5. **Spec requirements aren't choices**, but the user should still be able to explain them. Quiz on them too.

## Rule 2: the user writes the code

**Faster mode (chosen by the user on 2026-12-20, deadline day), which overrides the points below:**
- For each decision, give one recommendation with a one-line reason. The user answers yes or no.
- The AI may write the code. The user reviews it with `git diff` and must be able to explain it.
- Quizzes are postponed until the code is done, about 3 per step, and are used as the video script.
- Decisions are still the user's, and are still recorded in `preparation/`.

1. Go **one small step at a time**: explain what to do and why, then wait for the user's output before the next step. Never give the whole roadmap at once.
2. **Don't write or edit app code** (`app/`, `tests/`, `Dockerfile`) unless the user asks for that specific thing. Give code in the reply for them to type, and review what they write.
3. You may **check the user's state read-only** (`git status`, `pip check`, read files) instead of asking them to paste output.
4. The user comes from Node.js/Express. Compare with Node when it helps (venv ≈ node_modules, uvicorn --reload ≈ nodemon, Pydantic ≈ zod).
5. Keep the code simple enough for the user to explain every line in an interview. No clever abstractions.
6. Commit only when the user asks.

## Rule 3: build it like a real company project, sized for this project

1. Follow normal industry practice for a production backend: validate input, return clear errors, keep secrets out of logs and responses, read config from env, no blocking calls in async code, make writes idempotent, and don't let user input reach internal systems (e.g. SSRF).
2. Size it for this project, **not for 1 million users**. No queues, caches, sharding, rate limiters or extra services unless the user asks.
3. When a scale or hardening question comes up, say briefly what industry does and why, give one recommendation, and **confirm with the user** before building it. Mention the bigger-scale version as "with more time" (good material for the video's reflection).

## Spec requirements (from the brief, not optional)

1. **Tenant isolation:** one tenant never sees another tenant's chunks (spec Example 3). The isolation must happen **inside the vector query**, not by filtering results afterwards.
2. **Metadata:** vectors carry metadata that can be checked in the Pinecone console.
3. **Idempotent ingestion:** ingesting the same document twice doesn't increase the vector count.
4. **Off-topic questions** (spec Example 2) get an honest "I don't know" answer, not a made-up one.
5. **Tests:** two pytest tests (spec B.6) with the LLM mocked. Tests never call real APIs.
6. **Errors:** handle bad URLs, an empty tenant and LLM timeouts.
7. **One-command run** (Docker or a script).
8. **Never commit secrets.** `.env` stays gitignored, and keys never appear in logs or responses.

How each requirement is met (namespaces or metadata filter, the ID scheme, status codes, …) is a **decision**. Ask the user first.

## Current state of decisions

The source of truth is `preparation/README.md`. Short version:

- **Decided by the user:** Python 3.14 in `.venv/`. Branch stays `master`. Embeddings (decision 01): **Pinecone-hosted OpenAI `text-embedding-3-small`, 1536, integrated index**, so Pinecone embeds both chunks and questions. Use `upsert_records` / `search` with text, not LangChain's `PineconeVectorStore`. No Gemini key is needed.
- **In use but not yet explained by the user:** FastAPI (it's installed), LangChain + LangGraph + Pinecone (installed; the brief requires them). The Gemini packages (`google-genai`, `langchain-google-genai`) are now unused. Whether to remove them is the user's call.
- **LLM module (decision 08):** only `app/llm.py` imports `anthropic`. Everything else calls its functions (`generate_answer`, later `grade`). Config names are neutral: `LLM_API_KEY`, `LLM_BASE_URL` (MWAPI today; unset means Anthropic directly), `LLM_MODEL`.
- **LLM (decision 03):** Claude through MWAPI, model **`claude-sonnet-5-5`** for now (maybe Opus 5.5 later), set by `LLM_MODEL` in `.env`. `app/config.py` and `app/llm.py` were written by the AI on request; their SDK and settings are still proposals. The user's written reason is pending.
- **Tenant isolation (decision 04):** one Pinecone namespace per tenant, plus `tenant_id` metadata on every chunk.
- **Fixed by the spec (read 2026-12-20, private copy in `_private/requirements.md`):** routes are `POST /tenants/{tenant_id}/ingest` and `POST /tenants/{tenant_id}/ask`; vector ID `{doc_id}-{chunk_index}` with `doc_id` = SHA-256 of the URL or text; chunk metadata `tenant_id, doc_id, chunk_index, source, brand`; `async` for LLM calls and URL fetching; Pydantic models for every request and response.
- **Ingestion (decisions 05, 06, 11; built 2026-12-20):** chunks of 400 tokens / 50 overlap (tiktoken `cl100k_base`); all I/O async (`AsyncAnthropic`, `httpx.AsyncClient`, Pinecone via `asyncio.to_thread`); corpus sent as text from `data/acme_ingest.json` (built by `scripts/make_ingest_body.py`).
- **Proposed, not decided:** the 400 status for an unreachable URL, `app/schemas.py` for all Pydantic models.
- **Health (decision 10):** `/health` follows spec B.2: always 200, shows `vector_db` and `llm` status using free calls only.

Facts worth knowing before a model decision: `gemini-2.5-flash` returned 404 for new users, and `gemini-3.8-flash` / `gemini-4-hydrogen` often returned 503 (tested in another project on 2026-11-18). Whatever models are chosen, their names go in `.env`, not in code.

## Out of scope (don't build unless the user decides to)

Auth/users, a UI, streaming, chat history, PDFs/OCR and file uploads (the spec's documents are only `url` or `text`; decision 12), a re-ranker, more than one index.

## Session workflow

1. Follow the assignment steps in order: 1 setup → 2 corpus → 3 `/ingest` → 4 graph → 5 verify examples → 6 tests and errors → 7 one-command run and dry run. Work on one step per session.
2. Every decision gets a file in `preparation/` (`NN-<topic>.md`) and a row in `preparation/README.md`. Each file has: the question, the options considered, **the user's choice**, **the user's reason (in their words)**, AI additions (labelled), and 2–3 quiz questions for revision.
3. If a decision changes, update its `preparation/` file, the log, and this file in the same session.
