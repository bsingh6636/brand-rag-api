# 05: How do we make ingesting twice not create duplicates?

**Status:** Fixed by the spec (B.2 rule, B.4 steps 2 and 5). Tested 2026-12-20.

Spec: "Compute a stable `doc_id` (for example a SHA-256 hash of the URL or the text) and use it to overwrite instead of duplicate", and use `{doc_id}-{chunk_index}` as the vector ID.

## How it works

- `doc_id = sha256(url)` for a URL document, `sha256(text)` for a text document (`make_doc_id` in `app/ingest.py`).
- Each chunk's ID is `{doc_id}-{chunk_index}`, e.g. `570d06a8…742037-0`.
- Pinecone **overwrites** a record whose `_id` already exists in the namespace. Same document → same IDs → overwrite.

## Tested

```
1st POST /tenants/acme/ingest (12 docs) → {"documents_stored": 12, "chunks_stored": 116}   index: acme = 116
2nd POST, same body                     → {"documents_stored": 12, "chunks_stored": 116}   index: acme = 116
```

## AI additions (known limits, good for the video's "rough edges")

- *Added by AI:* a **text** document whose text changes gets a new `doc_id`, so the old version's chunks stay. A **URL** document keeps its `doc_id`, but if the page gets shorter (fewer chunks), the old extra chunks (`…-14`, `…-15`) stay. Fix with more time: delete the `doc_id`'s chunks (filter `{"doc_id": ...}`) before upserting.
- *Added by AI:* `chunks_stored` counts chunks written in this request (overwrites included), not new ones. That's why it says 116 both times while the index count stays 116.
- *Added by AI:* Pinecone applies upserts asynchronously, so the console count can lag a few seconds behind the response.
- *Added by AI:* the hash doesn't include the tenant, and doesn't need to: the namespace (decision 04) already keeps tenants apart, so `acme` and `globex` can hold the same `doc_id` without clashing.

## Quiz (for revision)

1. Why does ingesting the same URL twice not double the count?
2. You fix a typo in a text document and ingest it again. What happens to the old chunks?
3. Why is `doc_id` a hash and not a random UUID?
