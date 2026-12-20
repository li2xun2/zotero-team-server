# lastRead server backport

This directory documents the server-side compatibility patch applied to ZotPrime 3.2.0 for Zotero 10 `lastRead`.

## Background

The custom Zotero 10 client sends `lastRead` in My Library attachment JSON. ZotPrime 3.2.0 ships an older dataserver that validates the field as invalid and returns HTTP 400.

Upstream Zotero Data Server added native support in:

- `604fb14 Add lastRead attachment property` (2026-03-16)
- `29aa20d Fix lastRead not being saved for new items and make it clearable` (2026-03-18)

The migration directory upstream is `misc/db-updates/2026-03-12/addAttachmentLastRead`.

## Files

```text
upstream-lastread.patch   # upstream source diff for Item.inc.php and Items.inc.php
migration.sql             # ALTER TABLE for the two tested shards
```

## Deployment summary

1. Back up the dataserver container files, host bind mounts and entrypoint script.
2. Apply `upstream-lastread.patch` to the matching dataserver source files.
3. Remove the schema-version gate in `Item.inc.php` if the server schema is still 41 and the client is schema 44:
   - remove `&& (!$schemaVersion || $schemaVersion >= 42)` from the `toJSON` lastRead block.
4. Add `lastRead` to every active shard using `migration.sql` (adjust shard names if needed).
5. Deploy the patched `Item.inc.php` and `Items.inc.php`.
6. In this deployment, the files are stored under the dataserver data mount and copied into `/var/www/zotero/model/` by `entrypoint.patched.sh` on every container start.
7. Restart/reload dataserver, then test a PDF read and sync round trip.

## Important constraints

- Do not recreate the custom dataserver container from a compose file until its existing custom bind mounts and entrypoint are preserved.
- Back up the database before schema changes; the migration is additive and can be rolled back by dropping the column and index.
- The client-side workaround should be removed after the server accepts `lastRead`.
- No client role, admin console or MCP authorization logic is changed by this patch.

## Verification

```sql
SELECT TABLE_SCHEMA, TABLE_NAME, COLUMN_NAME
FROM information_schema.COLUMNS
WHERE TABLE_NAME = 'itemAttachments' AND COLUMN_NAME = 'lastRead';
```

After syncing an attachment with a known `lastRead`, query the shard's `itemAttachments.lastRead` and confirm it is non-null. Also confirm the dataserver log contains no `Invalid property 'lastRead'`.
