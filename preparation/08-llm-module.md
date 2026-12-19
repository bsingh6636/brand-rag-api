# 08: How do we keep the LLM provider swappable?

**Status:** Decided (2026-12-20).

## Options

| Option | How | Switching later | Pros | Cons |
|---|---|---|---|---|
| **A. One LLM module + neutral env names** | Only `app/llm.py` imports `anthropic`. The rest of the app calls `generate_answer()` (and later `grade()`). Env vars are `LLM_API_KEY` / `LLM_BASE_URL` / `LLM_MODEL` | MWAPI → Anthropic directly: `.env` only. Another provider: rewrite `llm.py` only, keeping the same function names | Simple, and I can explain every line. The graph never changes | A different provider still means editing one file |
| B. Provider interface + one class per provider | `LLMProvider` base class, chosen by `LLM_PROVIDER` | `.env` only, if that class exists | No code change to switch | More files and an abstraction I don't need yet |
| C. LangChain `init_chat_model` | LangChain hides the provider | Change the model string, install the provider package | Fits the LangChain theme | Another layer; new Claude features (effort, fallbacks) arrive late |

## My choice

**A.**

## My reason (my words)

MWAPI is used for the Anthropic model for now, set up by another agent. Keep it so it can be changed later if required: a separate module.

## AI additions

- *Added by AI:* the key idea for the review: "The graph only calls `generate_answer()`. It never knows which provider is behind it. Switching providers means editing one file." This is the **separation of concerns** / "depend on a function, not a vendor" idea.
- *Added by AI:* `LLM_BASE_URL` has no default in code. `.env` says where the LLM lives (`https://api.mwapi.dev`). If it's removed, the SDK goes to `api.anthropic.com`. So the switch is visible in config, not hidden in code.
- *Added by AI:* tests mock `app.llm.generate_answer` (one place), so they never call a paid API, whatever the provider.

## What changed (2026-12-20)

- `app/config.py`: `mwapi_api_key` → `llm_api_key`, `mwapi_base_url` → `llm_base_url` (default `None`).
- `app/llm.py`: uses the new names, and has a header comment saying it's the only provider-aware module.
- `.env` / `.env.example`: `MWAPI_API_KEY` → `LLM_API_KEY`, new `LLM_BASE_URL=https://api.mwapi.dev`, Pinecone lines added to the template.
- `requirements.txt`: `anthropic==2.23.0` installed.

## Quiz (for revision)

1. You switch from Claude to Gemini. Which files change, and which don't?
2. What happens if `LLM_BASE_URL` is deleted from `.env` but `LLM_API_KEY` is still an MWAPI key?
3. Why is mocking easier when only one module talks to the LLM?
