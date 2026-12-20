# 12: Which document types can /ingest accept?

**Status:** Decided (2026-12-20).

## What the spec says

- A.2: "accept a set of **web pages or text** about some brands".
- A.3: Corpus = "10–15 **web pages or articles**".
- B.2: each document is `{"url": ...}` (we fetch it) or `{"text": ...}` (already provided), plus `brand` and an optional `source`.
- Step 2: "copy the text into .txt files under data/ and send them as raw text".

PDF, DOCX, OCR and file upload are not mentioned anywhere.

## Options

| Option | Pros | Cons |
|---|---|---|
| **A. `url` or `text` only (the spec's B.2 contract)** | Exactly the spec; one JSON endpoint | No file upload |
| B. Also accept uploaded files (PDF/DOCX) | More realistic product | New endpoint or multipart body breaks B.2; not scored; more code to explain |

## My choice

**A.** Both `url` and `text` work, also mixed in one request. Local `.txt` files are sent as text via `scripts/make_ingest_body.py`.

## My reason (my words)

(Write one line before the video.)

## AI additions

### How does a URL become text?

In [fetch_text](../app/ingest.py), two lines do most of the work.

```python
response = await client.get(url)
response.raise_for_status()
text = await asyncio.to_thread(trafilatura.extract, response.text)
```

1. HTTPX sends an HTTP GET, follows redirects and checks the response status. For a web page, `response.text` contains the decoded HTML, including markup.
2. Trafilatura runs in a worker thread and tries to keep the main content while dropping navigation and other clutter. It reads the returned HTML without running browser JavaScript.
3. The resulting string goes to `make_records()` for chunking. With several documents, `asyncio.gather()` returns the strings in input order, so `zip(documents, texts)` pairs each string with the correct brand and source.

For example, this HTML produced just the sentence below in a local extraction check.

```html
<nav>Home</nav><article><p>Trello organizes work into boards, lists and cards.</p></article>
```

> Trello organizes work into boards, lists and cards.

### Which inputs work?

| Input | What happens |
|---|---|
| Public HTTP(S) article, review or blog | Works best when the main text is in the returned HTML. |
| Pricing page or comparison table | Check the extracted text. Headings, prices and columns can lose their relationships. |
| JavaScript-loaded reviews, login or paywall | The server may return a placeholder or login message. Even HTTP 200 can yield incomplete or unrelated text. |
| Raw text, including copied article text | Send the content in `text`. The service skips fetching and extraction. |
| Direct link to TXT, JSON, PDF, DOCX or an image | URL validation checks the address only. The service sends every response to the HTML extractor without a file-specific parser or OCR. Supply readable text in `text` instead. |

**For the demo**, [make_ingest_body.py](../scripts/make_ingest_body.py) puts the first line of each local text file in `source` and the remaining content in `text`. A URL in `source` is a citation label. Only `url` triggers a download.

Malformed URLs or supplying both `url` and `text` cause HTTP 422. A failed fetch or empty extraction causes HTTP 400 before any Pinecone writes for that request.

### Possible extension

- *Added by AI:* good "with more time" item for the video: accept PDF uploads, extract text with `pypdf`, and feed it into the same pipeline (doc_id → chunk → upsert).

## Quiz (for revision)

1. What two kinds of document does `/ingest` accept, and how does each get its text?
2. How do the `.txt` files in `data/` reach the service without a file upload?
3. Why might a review page return HTTP 200 while the extracted text contains no reviews?
