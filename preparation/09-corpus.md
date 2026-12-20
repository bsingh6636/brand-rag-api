# 09: What corpus do we ingest, and how do we collect it?

**Status:** Decided (2026-12-20).

## Options

| Option | Pros | Cons |
|---|---|---|
| **A. Real public pages, downloaded by a one-off script** | Real wording and real sources to cite; quick; can be re-run | JS-only pages come back half empty, and some sites block scripts (403) |
| B. Real pages, copy-pasted by hand | Works on every site | Slow (12 pages × ~2 min), easy to paste menus and ads by mistake |
| C. Made-up documents | Clean, controlled facts | The brief asks for public web pages, and citations would point at nothing real |

## My choice

**A.** Topic: **Asana vs Trello** (project-management tools). 12 pages in `data/`, one `.txt` per page, with the source URL on line 1.

| Kind | Files |
|---|---|
| Official pricing | 01 Asana, 02 Trello |
| Comparison articles | 03 G2, 04 monday.com, 05 Zapier, 06 Tech.co |
| Reviews | 07 TechRadar (Trello), 08 TechRadar (Asana) |
| Feature comparisons | 09 Asana's own compare page, 10 Ramp |
| Alternatives | 11 Teamwork (Trello alternatives), 12 ClickUp (Asana alternatives) |

## My reason (my words)

The topic was suggested by Codex, and I agreed. Real-world pages, downloaded by a script rather than written by hand or by AI.

## AI additions

- *Added by AI:* the script (not in the repo) used `curl` plus `trafilatura`, which keeps a page's main text and drops menus and footers. 7 of the first 12 URLs failed (403 bot checks on TechRepublic, G2 compare, Software Advice; 404/410 on removed pages), so they were swapped for pages of the same kind that do download.
- *Added by AI:* both pricing pages load their **annual** prices with JavaScript, so the files contain only the monthly prices (Asana $13.49 / $30.49, Trello $12.50). The comparison articles have the annual prices ($10.99 / $24.99, $5 / $10 / $17.50). Different sources disagree, which is realistic and a good test of citations.
- *Added by AI:* 9, 4 and 12 are written by vendors (Asana, monday.com, ClickUp), so they are biased. That's fine for a demo, and the citations show where each claim comes from.
- *Added by AI:* about 28,700 words in total, enough for a few hundred chunks.
- *Added by AI:* the text was not cleaned ("Do not polish this", says the brief). Before ingesting, it was checked for instruction-like text ("ignore previous…"): none found. `llm.py` also tells Claude to treat documents as data.

## Sending the corpus to /ingest (decided 2026-12-20)

`scripts/make_ingest_body.py` turns `data/*.txt` into `data/acme_ingest.json`: one `{"text", "source": <line-1 URL>, "brand"}` per file. Then:

```bash
curl -X POST localhost:8000/tenants/acme/ingest -H "Content-Type: application/json" -d @data/acme_ingest.json
```

- Brand per file: pricing, reviews and alternatives get their one brand; head-to-head comparisons (03–06, 09, 10) get `"Asana, Trello"`.
- *Added by AI:* text rather than URLs, so the video demo doesn't depend on 12 websites answering that day. The URL path is shown with one URL plus a bad URL.

## Quiz (for revision)

1. Why is the source URL on line 1 of each file, and where does it end up?
2. The Asana pricing file has no annual price. Ask "How much is Asana Starter billed annually?": which files can still answer it?
3. Why are made-up documents a worse choice than real pages for this assignment?
