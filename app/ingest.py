"""The ingestion pipeline behind POST /tenants/{tenant_id}/ingest (spec B.4).

For each document: get its text (fetch the URL, or use the text given), compute
doc_id, split into chunks, attach metadata, then upsert into the tenant's namespace.
"""

import asyncio
import hashlib
import ipaddress
import socket

import httpx
import trafilatura
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app import vector_store
from app.schemas import IngestDocument

# Decision 06: 400 tokens per chunk, 50 tokens overlap, counted with tiktoken's
# cl100k_base, the tokenizer text-embedding-3-small uses. 400 tokens ≈ 300 words.
# The splitter tries paragraph breaks first, then lines, then spaces, so chunks rarely
# end mid-sentence.
splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
    encoding_name="cl100k_base",
    chunk_size=400,
    chunk_overlap=50,
)

FETCH_TIMEOUT_SECONDS = 20
# Some sites reject requests with no browser-like User-Agent.
FETCH_HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; brand-rag-api/0.1)"}


class FetchError(Exception):
    """A document URL could not be fetched, or had no readable text."""

    error_code = "url_unreachable"  # shown to the client in the 400 response

    def __init__(self, url: str, reason: str):
        super().__init__(f"{url}: {reason}")
        self.url = url
        self.reason = reason


class BlockedURLError(FetchError):
    """The URL points at this machine or a private network (SSRF guard)."""

    error_code = "url_not_allowed"


async def block_private_addresses(request: httpx.Request) -> None:
    """SSRF guard (decision 13): refuse URLs that resolve to a non-public IP.

    httpx runs this before every request, including each redirect hop, so a public
    page can't redirect us to e.g. 169.254.169.254 (cloud metadata) or localhost.
    """
    url = str(request.url)
    port = request.url.port or (443 if request.url.scheme == "https" else 80)
    try:
        addresses = await asyncio.get_running_loop().getaddrinfo(request.url.host, port)
    except socket.gaierror as error:
        raise FetchError(url, "DNS lookup failed") from error
    for *_, sockaddr in addresses:
        if not ipaddress.ip_address(sockaddr[0]).is_global:
            raise BlockedURLError(url, "private or internal address")


async def fetch_text(client: httpx.AsyncClient, url: str) -> str:
    """Download a page and keep only its readable text (async, spec B.6)."""
    try:
        response = await client.get(url)
        response.raise_for_status()  # 4xx / 5xx -> HTTPStatusError
    except httpx.HTTPStatusError as error:
        raise FetchError(url, f"HTTP {error.response.status_code}") from error
    except httpx.HTTPError as error:  # DNS failure, refused connection, timeout, ...
        raise FetchError(url, type(error).__name__) from error

    # trafilatura drops menus, ads and footers. It is CPU work, so run it in a thread.
    text = await asyncio.to_thread(trafilatura.extract, response.text)
    if not text:
        raise FetchError(url, "no readable text on the page")
    return text


def make_doc_id(document: IngestDocument) -> str:
    """Stable id: SHA-256 of the URL, or of the text (spec B.4).

    Same document -> same doc_id -> same vector ids -> overwrite, not duplicate.
    """
    key = str(document.url) if document.url else document.text
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def make_records(tenant_id: str, document: IngestDocument, text: str) -> list[dict]:
    """Split one document into chunk records, each with the metadata from spec B.4."""
    doc_id = make_doc_id(document)
    source = document.source or str(document.url or "") or doc_id
    records = []
    for chunk_index, chunk in enumerate(splitter.split_text(text)):
        records.append(
            {
                "_id": f"{doc_id}-{chunk_index}",
                "chunk_text": chunk,  # the field Pinecone embeds
                "tenant_id": tenant_id,
                "doc_id": doc_id,
                "chunk_index": chunk_index,
                "source": source,
                "brand": document.brand,
            }
        )
    return records


async def ingest_documents(tenant_id: str, documents: list[IngestDocument]) -> tuple[int, int]:
    """Run the pipeline. Returns (documents_stored, chunks_stored).

    All URLs are fetched first, in parallel. If any fetch fails, FetchError is raised
    and nothing is stored, so a request never half-succeeds.
    """
    async with httpx.AsyncClient(
        timeout=FETCH_TIMEOUT_SECONDS,
        headers=FETCH_HEADERS,
        follow_redirects=True,
        event_hooks={"request": [block_private_addresses]},
    ) as client:

        async def get_text(document: IngestDocument) -> str:
            if document.url:
                return await fetch_text(client, str(document.url))
            return document.text
            

        texts = await asyncio.gather(*(get_text(document) for document in documents))

    records = []
    for document, text in zip(documents, texts):
        records.extend(make_records(tenant_id, document, text))

    await vector_store.upsert_chunks(tenant_id, records)
    return len(documents), len(records)
