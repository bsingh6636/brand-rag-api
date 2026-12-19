# Decision log

Every design choice in brand-rag-api, who made it, and why. I (the user) make every decision and write the reason in my own words. The AI may only propose options.

Status:
- **Proposed:** the AI suggested it. I haven't chosen or explained it yet.
- **In use:** already installed or used during setup, but my reason isn't written down yet.
- **Decided:** I chose it and wrote down why.

| # | Question | Current answer | Status | File |
|---|---|---|---|---|
| 00 | Python version and environment | Python 3.14, `.venv` | Decided (my machine's Python) | — |
| 01 | Which embedding model and how many dimensions? | Pinecone-hosted OpenAI `text-embedding-3-small` @ 1536 (integrated index) | Decided | [01-embedding-model.md](01-embedding-model.md) |
| 02 | Which web framework? | FastAPI (not Django) | In use | — |
| 03 | Which LLM for answers and grading? | Claude through MWAPI, **`claude-sonnet-5-5`** (maybe Opus 5.5 later). SDK and effort still proposed | Decided (model); reason to write | [03-llm.md](03-llm.md) |
| 04 | How is each tenant kept separate in Pinecone? | — | Not started | — |
| 05 | How do we make ingesting twice not create duplicates? | — | Not started | — |
| 06 | How do we split documents into chunks (size, overlap)? | — | Not started | — |
| 07 | How does the grade node decide "relevant"? | — | Not started | — |
| 08 | How do we keep the LLM provider swappable? | One module (`app/llm.py`) + neutral env names `LLM_*` | Decided | [08-llm-module.md](08-llm-module.md) |
| 09 | What corpus, and how is it collected? | Asana vs Trello, 12 real public pages in `data/`, downloaded by a one-off script, URL on line 1 | Decided | [09-corpus.md](09-corpus.md) |

## File template for each decision

```
# NN: <question>

## Options
| Option | Pros | Cons |

## My choice
<what I chose>

## My reason (my words)
<why>

## AI additions
<things I missed, labelled as added by the AI>

## Quiz (for revision)
1. …
```
