# Data governance

## Data locations

| Data | Where it lives | Notes |
|---|---|---|
| Metadata, collections, tags, notes | ZotPrime dataserver + database | Company infrastructure |
| PDFs and attachments | MinIO/object storage and/or WebDAV | Company infrastructure |
| Client cache | Member workstation | Local copy remains on endpoint |
| Backups | Company backup target | Protect and test restore |
| AI prompts and retrieved excerpts | Depends on model endpoint | External API may leave company network |
| Agent logs/traces | Client or team MCP service | Define retention/access |
| Admin console credentials and 2FA secret | Server `.env`, `admin-data` volume | Restricted to administrators; back up encrypted |

“Data is on the company server” is not the same as “no data leaves the company.” Define this explicitly for your organization.

## AI data boundary

Before using an external model, decide:

- which document parts are sent as context;
- whether full PDFs or only selected passages are sent;
- whether data may be stored or used for model training;
- whether the model provider has a compliant contract;
- whether a private/on-prem model is required;
- whether secret material and personal data must be redacted.

If all research content must stay on company infrastructure, prefer a locally hosted model or an approved private deployment. The MCP layer alone does not enforce that boundary.

## Access and roles

- Use company SSO/OIDC where available.
- Keep the ZotPrime Admin console on a LAN/VPN-only port and protect it with 2FA.
- Separate admin, librarian, researcher and reviewer roles.
- Do not share one service token across the whole team.
- Revoke access and rotate tokens during offboarding.
- Review group membership and collection permissions periodically.

## Backup and retention

- Back up database, object storage, configuration and encryption keys.
- Store backups off the primary server.
- Use encryption at rest for backups.
- Test restore into an isolated environment.
- Define retention for deleted items, notes, logs and backups.
- Do not rely on Zotero trash as a backup.

## Public repository hygiene

Never commit:

- company domains, internal IPs, VPN addresses;
- database passwords, Zotero API keys, MCP tokens;
- Zotero profile, `prefs.js`, `extensions.json`, `zotero.sqlite`;
- actual PDFs, notes, papers, evaluation outputs or teacher/student records;
- logs or screenshots containing private data.

Use placeholders such as:

```text
<ZOTERO_SERVER_HOST>
<ZOTERO_SERVER_PORT>
<ZOTERO_LIBRARY_ID>
<ZOTERO_MCP_TOKEN>
<COMPANY_DOMAIN>
```
