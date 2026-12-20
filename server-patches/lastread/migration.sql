-- Zotero 10 lastRead support for ZotPrime 3.2.0
-- Run once for every active Zotero shard.
-- The tested deployment has zotero_shard_1 and zotero_shard_2.

ALTER TABLE zotero_shard_1.itemAttachments
  ADD COLUMN lastRead INT UNSIGNED DEFAULT NULL,
  ADD INDEX lastRead (lastRead);

ALTER TABLE zotero_shard_2.itemAttachments
  ADD COLUMN lastRead INT UNSIGNED DEFAULT NULL,
  ADD INDEX lastRead (lastRead);

-- Verify:
-- SHOW COLUMNS FROM zotero_shard_1.itemAttachments LIKE 'lastRead';
-- SHOW COLUMNS FROM zotero_shard_2.itemAttachments LIKE 'lastRead';
