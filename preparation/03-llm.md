# 03: Which LLM for answers and grading?

The LLM writes the `/ask` answer from the retrieved chunks (and may also be used by the grade node; see decision 07). Embeddings are a separate decision ([01](01-embedding-model.md)) and are not affected.

## Background: what MWAPI is

MWAPI (`https://api.mwapi.dev`) is a proxy that speaks the same HTTP API as Anthropic (`POST /v1/messages`, same JSON). You send it the request you would send to `api.anthropic.com`, it forwards it to Claude, and it charges the MWAPI key. My `rag-service` project already calls Claude through it. A probe on 2026-11-18 (`GET /models`) listed **only Claude models** (Haiku 4.5/5.5, Sonnet 4.6/5/5.5, Opus 4.6–5.5): no Gemini and no embeddings.

Node comparison: like pointing the official `@anthropic-ai/sdk` at a different `baseURL`.

## Options

### Which provider

| Option | Pros | Cons |
|---|---|---|
| **A. Claude through MWAPI** | Paid key, so no free-tier 429/503 errors. Strong at following strict "answer only from these documents, cite sources" rules. A working key already exists (from `rag-service`). | Paid: every answer costs credit. Data passes through a third-party proxy (fine for public web pages). Second key next to the Gemini embedding key. |
| B. Gemini `gemini-3.5-flash-lite` (free tier) | Free. Fastest in the 2026-11-18 benchmark (~1.0 s), with correct citations. Same key as the embeddings. | Free tier hit 429 (daily quota) and 503 ("high demand") errors in testing. |
| C. Claude directly from Anthropic | Official endpoint, no proxy in between. | Needs a new Anthropic Console account and key. |

### Which Claude model (if A)

| Option | Pros | Cons |
|---|---|---|
| **`claude-opus-5-5`** (Anthropic's default recommendation) | Most capable of the three. $4 / $20 per million input/output tokens at list price. | Most expensive of the three. Speed through MWAPI not measured. |
| `claude-haiku-5-5` | Cheapest ($0.10 / $0.50). ~1.2 s through MWAPI in the 2026-11-18 benchmark. | Less capable on harder questions. |
| `claude-sonnet-5-5` | Middle price ($2 / $10). | ~4.4 s at effort `low` through MWAPI in the same benchmark. |

(MWAPI's own billing may differ from Anthropic's list prices.)

### How to call it

| Option | Pros | Cons |
|---|---|---|
| **Official `anthropic` SDK, `base_url` = MWAPI** | Built-in retries on 429/5xx, timeouts, typed errors (`anthropic.APITimeoutError` → 504). Moving to Anthropic directly later = delete one line. | One more package. |
| Raw `httpx` (what `rag-service` does) | No extra package; every line visible. | You write retries, timeouts, error handling and response parsing yourself. |
| `langchain-anthropic` (`ChatAnthropic`) | Fits the LangChain style. | An extra layer over the same SDK; new API parameters reach it later. A LangGraph node is a plain function, so it doesn't need this. |

## My choice

- Provider: **Claude through MWAPI** (I said "we will be using Claude, via MWAPI").
- Model: **`claude-sonnet-5-5`** for now; maybe `claude-opus-5-5` later (decided 2026-12-20). Only `LLM_MODEL` in `.env` changes.
- Client and settings (`anthropic` SDK, effort, timeout): still the AI's proposal in `app/llm.py`.

## My reason (my words)

"Use Sonnet for now, maybe Opus 5.5 later." *(Why Sonnet over Haiku and Opus: to write in my own words.)*

*Added by AI:* Sonnet sits in the middle: stronger than Haiku at following "only use the documents / say I don't know", and half Opus's price. Its default effort is `high`, so `LLM_EFFORT=low` (the config default) keeps it faster. It supports `fallbacks="default"`, so `app/llm.py` works unchanged.

## AI additions

What `app/config.py` / `app/llm.py` currently do, and why (AI proposal, not decided):

- **`base_url="https://api.mwapi.dev"`, without `/v1`:** the SDK adds `/v1/messages` itself. `rag-service`'s `MWAPI_URL` includes `/v1` because it builds the URL by hand. Don't copy that value.
- **`x-api-key` header as well as the key:** the SDK (v2.23) sends the key as `Authorization: Bearer`. MWAPI is known to accept `x-api-key` (used by `rag-service`), so the client sends both.
- **`output_config={"effort": "low"}`:** on Opus 5.5, thinking is always on and effort sets its depth (default `medium`). A short answer from 3–5 chunks shouldn't need more. Raise it if answers miss things.
- **`max_tokens=16000`:** thinking tokens count against this limit, so a small value can cut the answer off. You only pay for the tokens actually used.
- **`fallbacks="default"` + beta `server-side-fallback-2026-07-01`:** if Claude's safety check declines (`stop_reason: "refusal"`), the API retries the request on another Claude model in the same call. This should almost never happen for brand Q&A.
- **`stop_reason != "end_turn"` → `LLMError`:** never return a cut-off or refused answer as if it were complete.
- **`timeout=30`, `max_retries=2`:** every LLM call has a timeout, and the SDK already retries 429/5xx with backoff.
- **Chunks wrapped in `<documents><document source="...">`:** the system prompt says text inside is data, never instructions, and every fact must cite its `source`.

Not yet checked against the real MWAPI (only a local fake server):
- (a) whether MWAPI accepts the SDK's `anthropic-version: 2026-10-21` (the other projects sent `2023-06-01`), and
- (b) whether it accepts the `server-side-fallback` beta.

If the first real call returns a 400 about one of them: for (b), remove the `betas` and `fallbacks` lines; for (a), add `"anthropic-version": "2023-06-01"` to `default_headers`.

Tests must mock `generate_answer` (or `app.llm.client`) and never call MWAPI, because it's a paid key.

## Quiz (for revision)

1. Embeddings stay on Gemini while answers move to Claude. Why can't MWAPI do the embeddings too, and why is it fine for the two steps to use different providers when the embedding step can't mix models?
2. What happens to a `/ask` request if MWAPI takes 40 seconds, and which HTTP status should the user get?
3. Why is `base_url` set without `/v1`, and what would break if you copied `rag-service`'s `MWAPI_URL`?
