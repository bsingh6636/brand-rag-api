# 04: How is each tenant kept separate in Pinecone?

**Status:** Decided (2026-12-20).

Spec B.3 (the "most important rule"): data stored for one `tenant_id` must never be returned for another. "In Pinecone, the simplest way is one namespace per tenant; alternatively use a metadata filter on `tenant_id` in every query. You may do both. We will test this directly."

## Options

| Option | How | Pros | Cons |
|---|---|---|---|
| **A. One namespace per tenant** | Tenant `acme` writes to and searches namespace `acme` | Isolation happens inside the query; a search physically can't reach another namespace; deleting a tenant = delete its namespace | Many tenants = many namespaces (fine on Pinecone) |
| B. One shared namespace + `tenant_id` metadata filter | Every search adds `filter={"tenant_id": ...}` | One namespace | Forget the filter once and data leaks |
| C. Both | Namespace and filter | Defense in depth | The filter is redundant; more to explain |

## My choice

**A. One namespace per tenant.** Every chunk also stores `tenant_id` as metadata, because spec B.4 requires it, and it shows in the Pinecone console.

## My reason (my words)

The Documents API requires a namespace on every write and every search, so isolation happens inside the query and code can't forget it. Enable it: a nice benefit.

## AI additions

- *Added by AI:* in pinecone 11.1.0, `index.documents.upsert(namespace=...)` and `index.documents.search(namespace=...)` both **require** a non-empty namespace. With option A the tenant goes straight into that required argument, so there is no "forgot the filter" bug to make.
- *Added by AI:* tenant `globex` has never written anything, so its namespace doesn't exist yet. Searching it must give "not in corpus" (Example 3), not a crash. This is handled in Step 6 (errors).
- *Added by AI:* `tenant_id` comes from the URL path (`/tenants/{tenant_id}/...`). It should be validated (e.g. letters, digits, `-`, `_`), because it becomes a namespace name.

## Quiz (for revision)

1. Why is a namespace safer than a metadata filter if a developer makes a mistake?
2. Tenant `globex` asks a question before ingesting anything. What should happen, and why must it not crash?
3. The spec says "you may do both". Why did we store `tenant_id` as metadata even though the namespace already separates tenants?
