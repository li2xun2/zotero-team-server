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

Zotero 10 stores a reading timestamp on PDF attachments and includes it in the attachment upload JSON as `lastRead`. The ZotPrime 3.2.0 dataserver validates item properties against the Zotero item-field schema and rejects unknown properties, so the upload fails with HTTP 400.

This is not caused by the Zotero Admin console, the MCP server, or the custom login UI.

## Workaround in this deployment

The custom client patch removes the `lastRead` assignment from the item JSON that is uploaded. The relevant source is:

```text
app/omni_extract/chrome/content/zotero/xpcom/data/item.js
```

Inside `Zotero.Item.prototype.toJSON`, the following block is removed:

```js
if (this.libraryID == Zotero.Libraries.userLibraryID && this.attachmentLastRead) {
    obj.lastRead = this.attachmentLastRead;
}
```

All other item fields and sync behavior remain intact. The update is packaged back into `app/omni.ja`; restart Zotero after replacing it.

After applying the patch:

1. Clear any item currently stuck with `lastRead` (optional after the patch).
2. Trigger a My Library sync.
3. To test the fix, set `attachmentLastRead` on an attachment and sync again.
4. Confirm the dataserver no longer writes `Invalid property 'lastRead'` to its logs.

## Trade-off

The server still does not support or store `lastRead`, so this patch does not sync reading timestamps across devices. It prevents the retry/error loop and lets the rest of the item sync normally.

If synchronized reading timestamps are required, use a dataserver version that supports `lastRead`, or add server-side support for the field. Do not remove this client workaround while the server still rejects the property.

## Upgrades

A Zotero client update may overwrite `omni.ja` and remove the patch. Reapply it after an update and retest sync. The same applies if a future ZotPrime image adds support; at that point the client workaround may be removed.

## Not a role or account problem

`lastRead` is an attachment property. It is unrelated to Zotero group roles, ZotPrime Admin accounts, 2FA, or the MCP login token.
