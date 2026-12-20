# Server control console

Team edition uses **ZotPrime Admin** as the server-side control plane.

It is a Laravel web application that talks to the ZotPrime dataserver using the server-side `API_SUPER_TOKEN`. It does not run in the Zotero client, and normal users do not receive the super token.

## What it controls

- Create Zotero users (`username`, email, password)
- Disable / enable users
- Delete users
- Manage storage quota
- Create groups
- Add / remove group members
- Assign group roles: `admin` or `member`
- Publish selected items (depending on the deployment)

The upstream admin UI currently exposes **admin/member** as Zotero group roles. Zotero does not provide a per-user read-only role at this level; read-only access is controlled by group library settings or by using a separate read-only group. Do not present the login dialog as a role selector.

## Branded login pages

The repository includes a replacement Blade theme for the console's `/login` and `/2fa` pages:

```text
web/admin-login/
  login.blade.php
  2fa.blade.php
  admin-login.css
  preview.png
```

It keeps the existing CSRF, honeypot, error and 2FA fields. Deployment and mount instructions are in [`web/admin-login/README.md`](../web/admin-login/README.md).

## Login and identity model

- The **admin UI account** is a server operator account configured by `WEBADMIN_USERNAME` / `WEBADMIN_PASSWORD` (bcrypt) in the server `.env`.
- A **Zotero user** is an ordinary account created in the admin UI. That user logs in from the Zotero client.
- A user's team permissions come from group membership and group role.
- The Zotero client login window is authentication only. It does not choose or elevate a team role.

Recommended flow:

1. Administrator creates a Zotero user in the admin UI.
2. Administrator adds that user to the team group, as `member` or `admin`.
3. User opens Zotero and logs in with that account.
4. Zotero syncs the user's access to the shared library.
5. When the user leaves, disable the account and remove it from the group.

## Enabling the admin service

The upstream compose file defines the service under the `admin` profile:

```bash
cd <ZTOPRIME_DIR>
docker compose --profile admin up -d
```

If the existing ZotPrime containers were started outside the current compose project, Compose may try to recreate dependencies and fail with container-name conflicts. In that case start only the admin service:

```bash
docker compose --profile admin up -d --no-deps zotprime-admin
```

The admin service is configured by these `.env` values:

```env
WEBADMIN_USERNAME=<ADMIN_USERNAME>
WEBADMIN_PASSWORD=<BCRYPT_HASH>
API_SUPER_TOKEN=<SERVER_SIDE_TOKEN>
APP_KEY=<APP_KEY>
APP_URL=http://<ZOTERO_SERVER_HOST>:<ADMIN_PORT>
```

`WEBADMIN_PASSWORD` must be a bcrypt hash, not a plaintext password:

```bash
cd stack/admin/app
php -r "echo password_hash('your-password', PASSWORD_BCRYPT, ['cost' => 12]) . PHP_EOL;"
```

Use a dedicated port for the admin panel. The upstream example uses `8082`, which may conflict with another service (for example GitLab in some NAS deployments). Pick a free port and set both the published port and `APP_URL` consistently.

The admin application stores settings/session-related state in `admin-data`; mount it persistently:

```yaml
volumes:
  - admin-data:/var/lib/admin-data
```

## Access

```text
http://<ZOTERO_SERVER_HOST>:<ADMIN_PORT>/login
```

For a LAN-only deployment, restrict it with firewall/VPN. Do not expose the admin console directly to the public internet.

First login may require a 2FA QR code. Store the recovery information in the organization's password/secret manager. Do not put 2FA secrets in Git or in an AI prompt.

## Security

- Keep `API_SUPER_TOKEN` only on the server.
- Protect the admin console with a separate strong password and 2FA.
- Do not give the admin URL or super token to normal users.
- Remove the admin container from a workstation or public-facing network path.
- Audit group membership and disable users during offboarding.
- Back up the admin volume and keep the backup encrypted.
- Do not share a single administrator account.

## Troubleshooting

### `Invalid URI: Host is malformed`

`APP_URL` contains a malformed `host:port` value. A common cause is an environment variable such as `SERVER_IP` that already includes a `:port`, while the compose file appends another port. Set the admin `APP_URL` explicitly and verify it:

```text
APP_URL=http://<ZOTERO_SERVER_HOST>:<ADMIN_PORT>
```

### Port 8082 already in use

Check the host port before publishing. Update both the published port and `APP_URL`. Do not stop another service just to free the upstream default port.

### Container is up but host cannot connect

Inside the container, `curl http://127.0.0.1:8080/login` should return 200. If it does but the published port fails, check the host Docker route. On a NAS or Docker host that has been upgraded repeatedly, stale bridges can leave two routes for the same Docker subnet. Identify unused networks/bridges, remove only the stale one, then verify:

```bash
ip route get <CONTAINER_IP>
docker network inspect <NETWORK>
```

Do not remove a bridge that is still used by a Docker network or container.

## Relationship to the client login window

- Admin console: controls accounts and group roles on the server.
- Zotero client: authenticates the user and syncs the library.
- Client login UI: `client/login-ui/`.
- Team portal login page template: `web/login/`.

These are separate surfaces. A client-side role dropdown would not be an authorization boundary.
