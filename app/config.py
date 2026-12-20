from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # LLM (decisions 03 and 08). The names are provider-neutral on purpose:
    # moving from MWAPI to Anthropic directly is a .env change, not a code change.
    # Only app/llm.py uses these.
    llm_api_key: str
    # Where the Anthropic-compatible API lives. Set it to https://api.mwapi.dev for MWAPI
    # (no /v1: the SDK adds /v1/messages itself). Leave it unset for Anthropic directly.
    llm_base_url: str | None = None
    llm_model: str  # e.g. claude-sonnet-5-5, set in .env
    llm_effort: str = "low"  # low | medium | high | xhigh | max
    llm_timeout_seconds: float = 30.0

    # Pinecone (decision 01). The index embeds text itself, so no embedding key is needed.
    # Only app/vector_store.py uses these.
    pinecone_api_key: str
    pinecone_index_name: str = "brand-rag"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
