# 13: What stops /ingest from fetching internal URLs (SSRF)?

**Status:** Decided (2026-12-20).

SSRF (server-side request forgery, OWASP Top 10): a user sends a URL that points inside our network, e.g. `http://169.254.169.254/latest/meta-data/` (cloud metadata, which can return the server's credentials) or `http://localhost:6379` (an internal database). Our server fetches it, stores the answer as chunks, and anyone can read it back with `/ask`.

## Options

| Option | Pros | Cons |
|---|---|---|
| **A. Resolve the host before every request (and every redirect hop); allow only public IPs** | ~15 lines; the industry minimum; blocks redirects to internal hosts too | DNS rebinding can slip past (see below) |
| B. Block by hostname text (`localhost`, `127.`…) | Simplest | Easy to bypass (`0.0.0.0`, `[::1]`, a domain that points to `10.x`) |
| C. Egress proxy (e.g. Stripe's Smokescreen) | What big companies do; also stops DNS rebinding | An extra service; far too big for this project |

## My choice

**A.** `block_private_addresses` in `app/ingest.py`, registered as an `httpx` request hook. Kept short; no page-size cap.

## My reason (my words)

(Write one line before the video.)

## Tested

| URL | Result |
|---|---|
| `127.0.0.1:8000`, `localhost:6379`, `[::1]`, `0.0.0.0`, `10.0.0.5`, `169.254.169.254` | 400 `url_not_allowed`, nothing fetched |
| Public page that redirects (302) to `127.0.0.1` | 400 `url_not_allowed`; the redirect is never sent |
| Host that doesn't exist | 400 `url_unreachable`, "DNS lookup failed" |
| Real public page (TechRadar) | 200, 4 chunks |

## AI additions

- *Added by AI:* `ipaddress.ip_address(ip).is_global` is False for loopback, private (10/8, 172.16/12, 192.168/16), link-local (169.254/16, where cloud metadata lives), CGNAT and reserved ranges, for IPv4 and IPv6.
- *Added by AI:* a hostname can resolve to several IPs, so **all** of them must be public.
- *Added by AI:* **known limit (DNS rebinding):** we resolve the name, then httpx resolves it again to connect. A hostile DNS server can answer "public" the first time and "private" the second. Fix with more time: connect to the exact IP we checked, or route all outgoing requests through an egress proxy.
- *Added by AI:* **not added (keep it short):** a page-size cap (e.g. 5 MB) so one huge page can't exhaust memory. Mention as "with more time".

## Quiz (for revision)

1. Why is checking the hostname text (e.g. "is it `localhost`?") not enough?
2. A public page redirects to `http://169.254.169.254/`. At what point does our guard stop it?
3. What is DNS rebinding, and why doesn't our guard fully stop it?
