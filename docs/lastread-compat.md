# Zotero 10 `lastRead` compatibility

## Symptom

Zotero 10.0.6 may fail to sync My Library with:

```text
Error 400 for item <ITEM_KEY> in 我的文库:
ZoteroObjectUploadError: Invalid property 'lastRead'
```

It is often followed by:

```text
Made no progress during upload -- stopping
```

Zotero may retry the same item repeatedly.

## Cause

Zotero 10 stores a reading timestamp on PDF attachments and includes it in the attachment upload JSON as `lastRead`. ZotPrime 3.2.0 ships an older dataserver that validates item properties against a schema that does not include `lastRead`, so the upload fails with HTTP 400.

This is not caused by the Zotero Admin console, the MCP server, or the custom login UI.

## Server-side resolution

The correct fix is server-side support for `lastRead`, not repeated client-side clearing.

This deployment backported the upstream Zotero dataserver support:

- `604fb14 Add lastRead attachment property`
- `29aa20d Fix lastRead not being saved for new items and make it clearable`

The backport adds:

1. `itemAttachments.lastRead` column and index in both Zotero shards.
2. `model/Item.inc.php` support for loading, saving, clearing and returning `lastRead`.
3. `model/Items.inc.php` validation and assignment for user-library attachments.
4. A compatibility gate removal so `lastRead` is returned even while the server schema header is still 41 (the client is schema 44).

The patched files are deployed from the dataserver data mount and copied into the model directory by the dataserver entrypoint, so a normal container restart preserves the fix.

The custom client's temporary workaround was removed; the original `lastRead` upload behavior is restored.

## Verification

- Both shards have `itemAttachments.lastRead`.
- A test attachment (`<ITEM_KEY>`) successfully wrote a timestamp and synced.
- The server database stored a non-null `lastRead`.
- MCP health check passed with 19 tools.
- No new `Invalid property 'lastRead'` server error logs appeared.
- A PDF attachment missing `contentType` was separately repaired.

## Updating

A future ZotPrime/dataserver image that already contains upstream `lastRead` support can replace this backport. When upgrading:

1. Back up the dataserver model files and `entrypoint.patched.sh`.
2. Confirm the new image has `lastRead` in `Item.inc.php` and `Items.inc.php`.
3. Run the database migration for every Zotero shard.
4. Remove the entrypoint copy step only after confirming native support.
5. Retest a PDF read + sync round trip.

If the dataserver image is recreated from a compose definition, preserve the existing custom bind mounts and entrypoint; do not replace the running custom dataserver blindly.

## Backport artifacts

See [`server-patches/lastread/`](../server-patches/lastread/):

- upstream patch for `Item.inc.php` and `Items.inc.php`
- SQL migration for the two tested shards
- deployment notes

## Not a role or account problem

`lastRead` is an attachment property. It is unrelated to Zotero group roles, ZotPrime Admin accounts, 2FA, or the MCP login token.
