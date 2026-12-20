# 11: How do we do async (routes, LLM, URL fetching, Pinecone)?

**Status:** Decided (2026-12-20).

Spec B.6: "Use `async` for LLM calls and for fetching URLs." Part E grades "async used properly".

## Options

| Part | Chosen | Alternative | Why not the alternative |
|---|---|---|---|
| Routes | `async def` | `def` (FastAPI runs it in a thread pool, ~40 threads) | Each request would hold a thread while waiting on Claude |
| LLM | `anthropic.AsyncAnthropic` + `await` | Sync `Anthropic` | Blocks the event loop for every Claude call (1–5 s) |
| URL fetching | `httpx.AsyncClient` + `asyncio.gather` (all URLs in parallel) + `trafilatura` | `requests` | Blocking; one URL at a time |
| Pinecone | Sync SDK, each call in `await asyncio.to_thread(...)` | Pinecone's async client (`IndexAsyncio`) | Another client to learn; the spec doesn't require async here |

## My choice

All of the above ("yes async all").

## My reason (my words)

"Yes, async all." (Write a fuller reason in your own words before the video.)

## AI additions

- *Added by AI:* **the model:** an `async def` route runs on the event loop (one thread, like Node). At each `await` the loop serves other requests. The app spends almost all its time waiting on the network (Claude, Pinecone, web pages), so this is where async helps.
- *Added by AI:* **the rule:** never call blocking code directly inside `async def`. It freezes every user, like `fs.readFileSync` in an Express handler. That's why Pinecone calls and `trafilatura.extract` (CPU work) go through `asyncio.to_thread`.
- *Added by AI:* **the gain inside one request:** `asyncio.gather` fetches all URLs at once, and (Step 4) can grade the 5 chunks at once, so total time is about one call instead of five.
- *Added by AI:* **ingest is all-or-nothing:** all URLs are fetched before anything is written. If one fails, the request returns 400 and nothing is stored.
- *Added by AI:* tests (Step 6) mock async functions with `AsyncMock`.

## Quiz (for revision)

1. What happens to other users if a sync Pinecone call runs directly inside an `async def` route?
2. Why does `asyncio.gather` make ingesting 12 URLs faster?
3. Why is `async` worth it here, when the app does little computing?
