# brand-rag-api

A multi-tenant brand Q&A service built on RAG. Each tenant ingests web pages or text about brands, then asks questions that are answered only from its own documents, with citations.

Built with FastAPI, LangChain, LangGraph, Pinecone (integrated embeddings, `text-embedding-3-small`) and Claude.

## Engineering approach

Built the way a real company service would be, but sized for this project:

- **Production basics, always:** input validated with Pydantic, clear error responses, config from environment variables, no secrets in logs or responses, async I/O that never blocks the event loop, idempotent ingestion, strict tenant isolation (one Pinecone namespace per tenant).
- **Not over-engineered:** no queues, caches, sharding or extra services. Those are what you add for millions of users; this service doesn't need them yet.
- **Every scale or hardening choice is explicit:** what industry does, what this project does, and what would change at bigger scale. See [`preparation/`](preparation/README.md) for each decision and its reason.

Setup, run and API docs: coming in Step 7.
