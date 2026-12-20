# Reference architecture

## Components

```text
                         Company network / VPN
                                 │
                      Reverse proxy (TLS, OIDC)
                                 │
        ┌────────────────────────┴────────────────────────┐
        │                                                 │
  ZotPrime dataserver                              Zotero WebDAV
  (metadata API)                                   (attachments)
        │                                                 │
  ZotPrime Admin (account/role console)            MinIO / storage
        │
   Database (MariaDB/PostgreSQL)
        │
  Redis / Memcached / Elasticsearch

Member workstation
  Zotero client (managed or configured build)
    ├─ local cache (PDF, notes, reading state)
    └─ LLM-for-Zotero local MCP (127.0.0.1)
         └─ agent client / optional team automation
```

## What must be self-hosted

For a company-owned deployment, plan for:

- Zotero-compatible metadata server (ZotPrime dataserver);
- ZotPrime Admin account/role console (optional profile, recommended for teams);
- relational database;
- attachment/object storage (MinIO or equivalent) and WebDAV;
- reverse proxy with TLS;
- authentication/SSO and role policy;
- backup and restore;
- a supported Zotero client distribution/configuration that can point to the self-hosted server.

The official Zotero client points metadata sync to zotero.org by default. A team that requires all metadata to reside on company infrastructure needs a ZotPrime-compatible client or managed client configuration. Do not assume installing a WebDAV service alone is enough.

## MCP placement

### Per-workstation local MCP (recommended)

- Zotero + LLM-for-Zotero runs on each member's workstation.
- MCP listens on `127.0.0.1`; the bearer token is per user.
- The team library is synchronized through ZotPrime.
- No inbound MCP port is exposed to the LAN or internet.
- Simplest security boundary; highest compatibility.

### Central MCP (optional)

- A server-side MCP service talks to Zotero's Web API on the self-hosted server.
- It needs service API keys, OIDC/SSO, scoped read/write permissions, TLS and audit.
- The MCP server becomes a new trust boundary and must be treated as production infrastructure.
- The built-in MCP in LLM-for-Zotero is a local plugin server; it is not a ready-made central team service.

## Data flow

1. Member searches references (Zotero MCP local or literature data source).
2. Member confirms and imports records into the team group library.
3. Zotero client syncs metadata to ZotPrime; attachments go to MinIO/WebDAV.
4. Members read PDFs and write notes locally; notes sync back.
5. AI evidence work stays in the selected team library; citations are verified against real items.
6. Backups snapshot database, object storage, configuration and metadata.

## Roles and collections

Suggested minimum:

- `Team Admin`: server and group administration;
- `Librarian/Lead`: collection and ingestion policy;
- `Researcher`: read, annotate, import to staging;
- `Reviewer`: read-only review of selected collections.

Suggested collections:

```text
Team Library
  AI文献调研/
    待审
    <theme>/
  Projects/
  Reviews/
```

Adapt names to the organization; do not hard-code a personal collection in shared skills.
