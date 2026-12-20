"""Turn data/*.txt into data/acme_ingest.json, the body for POST /tenants/acme/ingest.

Each .txt file has the source URL on line 1 and the page text below it.
Each becomes {"text": ..., "source": <URL>, "brand": ...} (spec B.2: text + source + brand).

Usage:
    python scripts/make_ingest_body.py
    curl -X POST localhost:8000/tenants/acme/ingest \
         -H "Content-Type: application/json" -d @data/acme_ingest.json
"""

import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Which brand each page is about. Head-to-head comparisons are about both.
BRANDS = {
    "01-asana-pricing.txt": "Asana",
    "02-trello-pricing.txt": "Trello",
    "03-g2-trello-vs-asana.txt": "Asana, Trello",
    "04-monday-trello-or-asana.txt": "Asana, Trello",
    "05-zapier-trello-vs-asana.txt": "Asana, Trello",
    "06-techco-asana-vs-trello.txt": "Asana, Trello",
    "07-techradar-trello-review.txt": "Trello",
    "08-techradar-asana-review.txt": "Asana",
    "09-asana-compare-asana-vs-trello.txt": "Asana, Trello",
    "10-ramp-trello-vs-asana.txt": "Asana, Trello",
    "11-teamwork-trello-alternatives.txt": "Trello",
    "12-clickup-asana-alternatives.txt": "Asana",
}

documents = []
for file in sorted(DATA_DIR.glob("*.txt")):
    url, text = file.read_text(encoding="utf-8").split("\n", 1)
    documents.append({"text": text.strip(), "source": url.strip(), "brand": BRANDS[file.name]})

out = DATA_DIR / "acme_ingest.json"
out.write_text(json.dumps({"documents": documents}, indent=2, ensure_ascii=False) + "\n")
print(f"Wrote {len(documents)} documents to {out}")
