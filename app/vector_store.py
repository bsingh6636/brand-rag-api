"""The only module that talks to Pinecone.

The rest of the app calls these functions and never imports pinecone itself
(same idea as app/llm.py, decision 08).

Tenant isolation (decision 04): every write and search goes to the tenant's own
namespace. The Pinecone SDK requires a namespace on every call, so it can't be forgotten.

The Pinecone SDK is synchronous. Each call runs in a worker thread with
asyncio.to_thread, so it never blocks the event loop (decision 11).
"""

import asyncio

from pinecone import Pinecone

from app.config import settings

pc = Pinecone(api_key=settings.pinecone_api_key)
index = pc.Index(name=settings.pinecone_index_name)

# How many chunks to send per upsert request. Pinecone limits a request by count and
# size, and the limit is lower on an index that embeds text itself.
UPSERT_BATCH_SIZE = 50


async def check_vector_store() -> int:
    """Health check: read the index stats. Free, no embedding or search.

    Returns the total number of vectors. Raises if Pinecone can't be reached.
    """
    stats = await asyncio.to_thread(index.describe_index_stats)
    return stats.total_vector_count


async def upsert_chunks(tenant_id: str, records: list[dict]) -> None:
    """Write chunk records into the tenant's namespace.

    Each record has an "_id" ({doc_id}-{chunk_index}). Pinecone overwrites a record
    whose _id already exists, so ingesting the same document again does not add records.
    Pinecone embeds each record's chunk_text itself (integrated index, decision 01).
    """
    for start in range(0, len(records), UPSERT_BATCH_SIZE):
        batch = records[start : start + UPSERT_BATCH_SIZE]
        await asyncio.to_thread(index.documents.upsert, namespace=tenant_id, documents=batch)
