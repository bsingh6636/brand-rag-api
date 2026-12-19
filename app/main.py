from fastapi import FastAPI

app = FastAPI(title="brand-rag-api")


@app.get("/health")
def health():
    # Liveness check: the process is up and answering HTTP. It doesn't call Pinecone or the LLM.
    return {"status": "ok"}
