# MCP deployment options for teams

## Current recommendation: local MCP

```text
Workstation:
  Zotero + LLM-for-Zotero local MCP (127.0.0.1)
        │
        └── sync ──> ZotPrime (company server)
```

Properties:

- Per-user token; no shared token;
- MCP endpoint is loopback-only;
- Team data is still centered on the company server;
- No inbound MCP service to secure;
- Fits Antigravity, T3 Code, DSH, Codex and other local MCP clients.

Limitations:

- Every workstation needs Zotero and the plugin;
- The AI agent runs on the workstation, so local endpoint and model configuration need governance;
- There is no central MCP audit point unless a central service is added.

## Optional: central MCP

```text
Agent client ──HTTPS/OIDC──> Team MCP service ──Zotero Web API──> ZotPrime
```

Requirements:

- server-side MCP implementation using the Zotero Web API;
- per-user or service API keys with minimum scopes;
- OIDC/SSO and authorization at the MCP gateway;
- TLS, rate limiting, audit, and network isolation;
- read/write scope separation;
- key rotation and offboarding process.

Do not expose a member's local `127.0.0.1:52777` as a team service. The built-in LLM-for-Zotero MCP is a local plugin server, not a multi-tenant server.

## Read-only vs write

- Default: read-only (`core,literature`).
- Enable write (`core,literature,write`) only for approved import, tagging, note or collection workflows.
- Central MCP should enforce the same permission boundary on the server, not only in the agent prompt.

## Token handling

- Do not put tokens into public repository files.
- Prefer an environment variable or secret store.
- Rotate tokens on member departure.
- Log token use at the gateway if central MCP is used.
