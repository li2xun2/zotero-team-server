# Deployment checklist

This is a checklist and reference sequence, not a turnkey installer. ZotPrime images, compose files and Zotero client builds change over time; follow upstream release notes.

## 1. Infrastructure

- [ ] Company server or NAS with adequate CPU/RAM/disk
- [ ] Private DNS name and TLS certificate
- [ ] Reverse proxy (Caddy/Nginx/Traefik)
- [ ] Firewall: only required HTTPS/SSH ports
- [ ] Backup target outside the primary volume
- [ ] Monitoring for disk, database, container health

## 2. ZotPrime upstream

1. Follow the upstream ZotPrime deployment instructions and pin a tested image version.
2. Configure the dataserver, database, MinIO/object storage, WebDAV, Redis/Memcached and Elasticsearch components.
3. Set strong secrets in an `.env` file or secret manager; never commit them.
4. Terminate TLS at the reverse proxy; do not expose database or storage ports publicly.
5. Configure the public base URL and trusted proxy headers.
6. Test metadata CRUD, file upload/download, group membership and sync from a client.

Upstream links are in [`UPSTREAM.md`](../UPSTREAM.md).

## 3. Server control console

1. Deploy ZotPrime Admin from the upstream `admin` profile.
2. Set `WEBADMIN_USERNAME`, a bcrypt `WEBADMIN_PASSWORD`, `APP_KEY`, `API_SUPER_TOKEN` and the admin `APP_URL` in the server environment. Keep these out of Git.
3. Publish the admin console on a dedicated LAN/VPN port; do not expose it publicly.
4. Restrict the console to administrators and enable 2FA. Record the 2FA recovery secret in the organization's secret manager.
5. Use the console to create Zotero users, create the team group and add members as `admin` or `member`.
6. Verify a normal member can log in from the client but cannot perform admin-only actions.

See [`admin-console.md`](admin-console.md).

## 4. Team library

1. Create an admin account and at least one team group.
2. Create collections such as `Team Library/AI文献调研` and a staging subcollection.
3. Define member roles and read/write permissions.
4. Test that a non-admin member can see the group library but cannot change admin-only settings.
5. Record the configured library ID and collection IDs in private internal documentation.

## 5. Zotero client

- Use a ZotPrime-compatible client or managed configuration that points metadata sync at the company server.
- Configure WebDAV/attachment storage if used.
- Verify that a fresh client can download metadata and attachments.
- Decide whether client builds are centrally distributed or updated from upstream.
- Do not put a personal profile, personal notes or personal tokens into this repository.

## 6. MCP

Choose one:

- **Recommended:** local LLM-for-Zotero MCP on every workstation; no inbound MCP port.
- **Optional:** central MCP service using Zotero Web API and a separate auth/audit layer.

For the local option:

1. Install the supported Zotero plugins.
2. Enable local API and MCP.
3. Configure the client with `http://127.0.0.1:<port>/llm-for-zotero/mcp` and a per-user token.
4. Run the repository health script.
5. Rotate tokens when a member leaves.

## 7. Skills and workflow

- Copy the team skills into the Zotero plugin skill directory.
- Set the team collection and tag conventions in private documentation.
- Test the complete flow: search → candidate review → import → classification → reading note → evidence table → citation check.

## 8. Backup and recovery

- Back up the database, MinIO/object storage, configuration and encryption keys.
- Store backups off the primary volume.
- Run a restore test on a separate environment.
- Define retention and deletion policy.
- Test a recovery by a second administrator, not only by the person who created the backup.

## 9. Go-live checklist

- [ ] No public access to database, MinIO, Redis, admin console or MCP
- [ ] TLS certificate and renewal working
- [ ] Admin account protected
- [ ] Member permissions tested
- [ ] Backup and restore tested
- [ ] Member offboarding/token revocation documented
- [ ] AI model data boundary documented
- [ ] No company data or credentials in public repositories
