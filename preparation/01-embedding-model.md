# 01: Which embedding model, and how many dimensions?

**Status:** Decided (2026-12-20): **F**, Pinecone-hosted OpenAI `text-embedding-3-small`, 1536. Changed from A the same day, before the index was created.

My requirements (already given): **free**, about **1500 dimensions**.

## Background: what an embedding model does here

It turns a piece of text into a fixed-length list of numbers (a vector). Texts with similar meaning get vectors that point in similar directions.

1. **/ingest:** every chunk becomes a vector and is stored in Pinecone.
2. **/ask:** the question becomes a vector, and Pinecone returns the closest chunks.

Both sides must use the **same model and the same dimension**, and the Pinecone index must be created with that dimension. An index's dimension can't be changed later.

## Options

| Option | Dims | Free? | Pros | Cons |
|---|---|---|---|---|
| **A. Gemini `gemini-embedding-001`** | 3072 native; 1536 and 768 officially supported | Yes (free tier, rate-limited) | Top-ranked retrieval quality at launch (MTEB multilingual). Same API key as a Gemini LLM. Separate task types for documents and queries. Accepts up to 2048 tokens per text. | Free-tier rate limits. On the free tier, Google may use the data to improve its products (fine for public web pages). |
| B. OpenAI `text-embedding-3-small` | 1536 native | No (paid account needed) | Very cheap, widely used, 1536 by default. | Not free. Adds a second provider and key. |
| C. Cohere `embed-v4.0` | 1536 supported | Trial key only | Good quality. | Trial key is rate-limited and not for production. Another provider. |
| D. Local model (e.g. `bge-large`, 1024) | 384–1024 | Yes (runs on my laptop) | No API, no rate limits, offline. | No 1536 size, lower quality, and it needs PyTorch, so the Docker image gets much bigger. |
| E. Pinecone hosted `llama-text-embed-v2` | 1024 default; also 384, 512, 768, 2048. **No 1536** | Free allowance on the Starter plan, then paid | No extra provider: the same Pinecone key stores and embeds. With an "integrated" index, Pinecone embeds the text automatically on upsert and search, so there's less code. | Can't do 1536 (closest are 1024 and 2048). Ties the embedding step to Pinecone. Integrated indexes take text records instead of vectors, which is a different API from the usual LangChain vector store flow. |
| F. Pinecone hosted OpenAI `text-embedding-3-small` (integrated) | **1536 native** | Yes: Starter plan includes 5M embedding tokens/month (10M through 2026-12-31). From the Pinecone console, 2026-12-20 | Free **and** 1536. No Google key needed. Pinecone embeds the text on upsert and on query, so it's always the same model on both sides. The same field also supports full-text and hybrid search. | The embedding step is hidden inside Pinecone, so there's less to show. Different API: you upsert text records and search with text, instead of LangChain's `PineconeVectorStore` with an embeddings object. Ties embeddings to Pinecone. The index must be created *with* this model. |

**AI recommendation:** A, if ~1500 dimensions is a firm requirement: it's the only option that is free, supports 1536, and has top quality. If having one fewer provider matters more than 1536, E at 1024 or 2048 is a fair choice. (Note: if the LLM is Claude, see decision 02, then A no longer shares a key with the LLM.)

**Note on the brief:** Pinecone is the **vector database**. The brief says "one index (dimension must match your embedding model)", so the embedding model is my choice and the index dimension follows from it. Pinecone can also *be* the embedding provider (option E), but then its model fixes the dimension.

### Why 1536 and not 3072 or 768 (if I choose A)

- The model was trained with **Matryoshka Representation Learning**: the first N numbers of its vector are a good embedding by themselves. Google's recommended sizes are 768, 1536 and 3072.
- 1536 compared with 3072: half the storage, faster search, small quality loss.
- 1536 compared with 768: keeps more detail, which helps when pages describe different brands in similar words.

## My choice

**F. Pinecone-hosted OpenAI `text-embedding-3-small` (1536 dimensions)**, through an **integrated index**: Pinecone embeds the chunk text on upsert and the question text on search.

*History:* I first chose A (Gemini at 1536). I switched to F when I saw that Pinecone's Starter plan hosts `text-embedding-3-small` for free (5M tokens a month, 10M until 2026-12-31).

## My reason (my words)

"No Gemini rate limits. Let's go with Pinecone's embedding model: it's more suitable and reliable, one ecosystem with the DB." Free, 1536, and embeddings and storage live in one service with one key.

## AI additions

- *Added by AI:* **Same model on both sides is guaranteed.** Pinecone embeds both the chunks and the questions with the model set on the index, so the "wrong dimension" or "mixed models" bug can't happen.
- *Added by AI:* **One key fewer.** `GOOGLE_API_KEY` is no longer needed. The keys are now Pinecone (DB + embeddings) and MWAPI (LLM).
- *Added by AI:* **Free allowance:** a corpus of 10–15 pages is roughly 50–150k tokens, so even many re-ingests stay far below 5M a month. Pinecone's limits still apply, so handle a 429 from Pinecone too.
- *Added by AI:* **The cost of this choice:** the embedding step is no longer visible in my code. In the review, explain it as: "The index is configured with `text-embedding-3-small` on the `chunk_text` field; Pinecone embeds the text on write and on query."
- *Added by AI:* **API change:** the index has a *document schema* (fields like `chunk_text` with `embed` on them), so reads and writes go through Pinecone's **Documents API**: you send text, not vectors. The classic vector upsert is rejected with "This index has a document schema, so writes must go through the documents API." Check the exact SDK method names (pinecone 11.x) in Step 3. LangChain's `PineconeVectorStore` isn't used. LangChain is still used for splitting, and LangGraph for `/ask`.
- *Added by AI:* **The dimension can't be changed after the index is created.** Changing the model or dimension means deleting and recreating the index (fine while it's empty).
- *Added by AI:* the dimension (1536) and metric come from the model. I don't set them by hand when creating an integrated index.

## Text field name

**`chunk_text`**. My reason: "it's a chunk of text." *Added by AI:* it's also the name Pinecone's docs use, so their examples match my code. The ingest code must put the chunk in a field with exactly this name, because that's the field Pinecone embeds.

## Long text: no silent truncation

**My choice:** no truncation: a text that's too long should fail with an error, not be silently cut. **Deferred:** the index still uses `truncate: END`; I'll change it later.
*Added by AI:* the index was created with `truncate: END` on both write and read (the console default). To match this choice, set **Long documents** and **Long queries** to the "error" option (`truncate: NONE`). The code should also keep every chunk well under the model's input limit (decision 06), and turn an error for a too-long question into a clear 4xx.

## Later (my note)

Rate-limit handling, and reusing the structure from my existing project, come later. Look at it again in Step 6 (errors).

## Notes for coding (only if A had been chosen, kept for comparison)

- Same `model` and `output_dimensionality` for ingestion and questions, read from `.env`.
- Task type `RETRIEVAL_DOCUMENT` when embedding chunks, `RETRIEVAL_QUERY` when embedding a question.
- Only the full 3072-size vector comes out normalized. With the `cosine` metric this doesn't matter. With `dotproduct` the vectors would have to be normalized first.
- Embed in batches and retry on HTTP 429 (rate limit).

## My answer, if asked: why can't models be mixed?

"Every model uses its own map to create vectors. The same vector means something different in a different model." So re-ingest everything into a new index when the model changes.

## Quiz (for revision)

1. What happens if the index is 1536 but one embedding call forgets `output_dimensionality` and returns 3072 numbers?
2. Why can 3072 be cut down to 1536 for this model, but not for most older embedding models?
3. Why use a different task type for the question than for the document chunks?
