# Decision log

Every design choice in brand-rag-api, who made it, and why. I (the user) make every decision and write the reason in my own words. The AI may only propose options.

Status:
- **Proposed:** the AI suggested it. I haven't chosen or explained it yet.
- **In use:** already installed or used during setup, but my reason isn't written down yet.
- **Decided:** I chose it and wrote down why.

| # | Question | Current answer | Status | File |
|---|---|---|---|---|
| 00 | Python version and environment | Python 3.14, `.venv` | Decided (my machine's Python) | — |
| 01 | Which embedding model and how many dimensions? | Pinecone-hosted OpenAI `text-embedding-3-small` @ 1536 (integrated index) | Decided | [01-embedding-model.md](01-embedding-model.md) |
| 02 | Which web framework? | FastAPI (not Django) | In use | — |
| 03 | Which LLM for answers and grading? | Claude through MWAPI, **`claude-sonnet-5-5`** (maybe Opus 5.5 later). SDK and effort still proposed | Decided (model); reason to write | [03-llm.md](03-llm.md) |
| 04 | How is each tenant kept separate in Pinecone? | One namespace per tenant (+ `tenant_id` metadata, required by B.4) | Decided | [04-tenant-isolation.md](04-tenant-isolation.md) |
| 05 | How do we make ingesting twice not create duplicates? | `doc_id` = SHA-256 of URL or text; vector ID `{doc_id}-{chunk_index}`; upsert overwrites (tested: 116 → 116) | Spec B.4 | [05-idempotent-ingest.md](05-idempotent-ingest.md) |
| 06 | How do we split documents into chunks (size, overlap)? | `RecursiveCharacterTextSplitter`, 400 tokens / 50 overlap, tiktoken `cl100k_base` | Decided (reason to write) | [06-chunking.md](06-chunking.md) |
| 07 | How does the grade node decide "relevant"? | — | Not started | — |
| 08 | How do we keep the LLM provider swappable? | One module (`app/llm.py`) + neutral env names `LLM_*` | Decided | [08-llm-module.md](08-llm-module.md) |
| 09 | What corpus, and how is it collected? | Asana vs Trello, 12 real public pages in `data/`, downloaded by a one-off script, URL on line 1 | Decided | [09-corpus.md](09-corpus.md) |
| 10 | What does the health check check? | `/health` always checks Pinecone stats + LLM model lookup (free, no auth), always 200 (spec B.2) | Decided | [10-health-check.md](10-health-check.md) |
| 11 | How do we do async? | `async def` routes, `AsyncAnthropic`, `httpx.AsyncClient` + `gather` for URLs, sync Pinecone via `asyncio.to_thread` | Decided (reason to write) | [11-async.md](11-async.md) |
| 12 | Which document types can /ingest accept? | `url` or `text` only (spec B.2); no PDF/file upload | Decided (reason to write) | [12-document-types.md](12-document-types.md) |
| 13 | What stops /ingest from fetching internal URLs (SSRF)? | Resolve host before every request and redirect; only public IPs (`is_global`); else 400 `url_not_allowed` | Decided (reason to write) | [13-ssrf-guard.md](13-ssrf-guard.md) |

## File template for each decision

```
# NN: <question>

## Options
| Option | Pros | Cons |

## My choice
<what I chose>

## My reason (my words)
<why>

## AI additions
<things I missed, labelled as added by the AI>

## Quiz (for revision)
1. …
```
