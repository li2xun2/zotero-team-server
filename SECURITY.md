# Security

## Do not commit

- Zotero MCP tokens or Zotero Web API keys
- Database passwords, MinIO keys, WebDAV credentials
- `.env`, `prefs.js`, `extensions.json`, `zotero.sqlite`
- Company domains, internal IPs, VPN addresses, hostnames
- Member names, emails, PDFs, notes, papers or evaluation data
- Logs, backups and screenshots containing private data

## Deployment

- Keep ZotPrime, database, MinIO, Redis and WebDAV off the public internet.
- Terminate TLS at a hardened reverse proxy.
- Use SSO/OIDC and least-privilege roles where possible.
- Do not share a single MCP token across the whole team.
- Revoke tokens and access during offboarding.
- Test backup restore, not only backup creation.
- Treat a central MCP service as a production trust boundary.

## AI data boundary

External model APIs can receive library content. If policy requires all research data to remain on company infrastructure, use an approved private/local model or a compliant deployment. The MCP layer alone does not enforce this.

## Reporting

Report security issues privately to the repository owner; do not include real credentials or private data in public issues.
