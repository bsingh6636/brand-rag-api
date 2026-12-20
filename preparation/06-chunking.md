# 06: How do we split documents into chunks (size, overlap)?

**Status:** Decided (2026-12-20).

Spec B.4 step 3: "Choose a chunk size and overlap on purpose (for example 400 tokens with 50 overlap using `RecursiveCharacterTextSplitter`) and be ready to say in the video why." A.3: a chunk is "typically 200–500 words".

## Options

| Option | Pros | Cons |
|---|---|---|
| **A. 400 tokens / 50 overlap, counted with tiktoken (`cl100k_base`)** | Counts in the embedding model's own tokens; ~300 words, inside 200–500 | Needs `tiktoken` |
| B. 1600 characters / 200 overlap | No extra package | Characters ≠ tokens; the real size varies by text |
| C. Bigger chunks (800+ tokens) | Fewer chunks, more context each | One chunk mixes several topics, so matches get fuzzier, and the grader sees more noise |

## My choice

**A.** `RecursiveCharacterTextSplitter.from_tiktoken_encoder(encoding_name="cl100k_base", chunk_size=400, chunk_overlap=50)` in `app/ingest.py`.

## My reason (my words)

"Keep as said." (Write a fuller reason in your own words before the video.)

## AI additions

- *Added by AI:* **why tokens:** `cl100k_base` is the tokenizer of `text-embedding-3-small`, so "400" means exactly what the embedding model sees.
- *Added by AI:* **why ~400:** small enough that one chunk is about one topic (one pricing tier, one pro/con list), so a question matches it sharply; big enough to hold a full point with its context. The grader also reads each chunk, so shorter chunks are faster and cheaper to grade.
- *Added by AI:* **why 50 overlap:** a sentence cut at a boundary appears in both neighbours, so a fact isn't lost between two chunks. 50 is ~12%, enough for one or two sentences without much duplication.
- *Added by AI:* **why "recursive":** it splits on paragraph breaks first, then line breaks, then spaces, so chunks rarely end mid-sentence.
- *Added by AI:* **result on our corpus:** 12 documents → 116 chunks; tokens per chunk min 28, average 350, max 396.

## Quiz (for revision)

1. Why count tokens instead of characters?
2. What goes wrong if chunks are 2,000 tokens? And if they're 50?
3. What is the overlap for? Give an example of a fact it saves.
