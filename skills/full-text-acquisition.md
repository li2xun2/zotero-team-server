---
id: full-text-acquisition
description: 全文优先：审计缺失 PDF、按开放获取瀑布流查找、挂载到既有 Zotero 条目、验证并报告全文覆盖率
version: 1
contexts: any
activation: auto
---

# Full-text acquisition

Use this skill when the user asks to find missing PDFs, check full-text coverage, complete metadata-only Zotero items, or apply a "full-text first" rule.

## Non-negotiable rules

- **Never create a duplicate Zotero item.** Attach a found PDF to the existing parent item.
- Do not bypass paywalls, use credential-sharing sites, or download from unauthorized mirrors. Use publisher OA, arXiv/preprints, author pages, institutional repositories, subscribed library access, or interlibrary loan.
- A landing page, abstract page, or HTML full-text is not a PDF attachment. Verify the downloaded file.
- Do not replace a paper automatically. Only propose replacements when no lawful full text can be found and the user approves.
- Do not put real email addresses, API keys, or tokens into public repository files. Use placeholders in examples.
- Keep email/API lookups polite: one item at a time, cache results, and follow service limits.

## Step 1: Audit missing full text

Use `library_search` to list items without PDFs:

```json
{
  "entity": "items",
  "mode": "list",
  "filters": {
    "hasPdf": false,
    "collectionId": "<COLLECTION_ID>"
  },
  "libraryID": "<TARGET_LIBRARY_ID>",
  "limit": 100
}
```

- Resolve collection IDs with `library_search({ entity: "collections", mode: "list", view: "tree" })`.
- For team libraries, confirm the team group library ID and that the user wants shared-library writes.
- Get DOI, arXiv ID, PMID, URL, title, authors, year, venue from `library_read` or `library_retrieve`.
- Record an audit table: item ID/key, title, DOI/arXiv ID, venue, collection, current PDF status.
- Count coverage as `items_with_a_verified_pdf / total_items`. A `hasPdf:false` result only means no PDF attachment; an existing PDF may still be a corrupt or landing-page file.

## Step 2: Try Zotero's built-in Finder first

For each missing item, use the Zotero context menu **Find Available PDF** when available. This is cheap, uses Zotero's own resolver, and often attaches to the existing item.

If it fails or returns an irrelevant PDF, continue with the external waterfall.

## Step 3: Open-access acquisition waterfall

Try sources in this order and stop when a verified full PDF is found:

1. **Publisher open-access version** — check the publisher article page for "PDF", "Open Access", or "Download PDF".
2. **Unpaywall** — `https://api.unpaywall.org/v2/<DOI>?email=<EMAIL>`. Inspect `is_oa`, `best_oa_location.url_for_pdf`, and `oa_locations`.
3. **OpenAlex** — `https://api.openalex.org/works/doi:<DOI>`. Inspect `best_oa_location` and `locations[].pdf_url`.
4. **arXiv** — search title/authors with the arXiv API. Accept only when the title, authors, and year match. Label the version as a preprint.
5. **Semantic Scholar** — `https://api.semanticscholar.org/graph/v1/paper/DOI:<DOI>?fields=title,openAccessPdf,externalIds`.
6. **Europe PMC** — for biomedical/health topics; use only when relevant.
7. **Author page / institutional repository** — look for an author accepted manuscript or repository record.
8. **Conference proceedings site** — for AIED/LAK/EDM and similar venues, check the official proceedings or society pages.
9. **Library access** — use the institution's link resolver or subscribed publisher access.
10. **Interlibrary loan** — request the paper if a legal full text is still unavailable.

Prefer the **version of record** when it is open access. Otherwise record `source` and `version` (publisher OA, author accepted manuscript, preprint, repository, library).

## Step 4: Verify the PDF

Before attaching:

- File is a real PDF (`%PDF` / valid MIME), not an HTML error page.
- It has the expected title, authors, year, and DOI/arXiv ID.
- It has the expected body/figures, not just a cover page or abstract.
- For a multi-page paper, page count is plausible.
- If scanned, note that OCR may be required before using `paper_read`.

For the user's layout/figure/experiment-design use case, also check the PDF visually with `paper_read({ mode: "figures" })` or `paper_read({ mode: "visual" })`.

## Step 5: Attach to the existing item

**Do not use `library_import(kind=files)` to attach to an existing parent.** In the current plugin it imports the file as a new standalone item in My Library, not as a child attachment. Use a privileged `zotero_script` instead:

```js
(async () => {
  const parent = await Zotero.Items.getAsync(<PARENT_ITEM_ID>);
  if (!parent) throw new Error("parent item not found");
  if (parent.libraryID !== <TARGET_LIBRARY_ID>) {
    throw new Error("parent is not in the target library");
  }

  if (!parent.getAttachments().some(a => a.attachmentContentType === "application/pdf")) {
    const att = await Zotero.Attachments.importFromFile({
      file: "<LOCAL_PDF_PATH>",
      parentItemID: <PARENT_ITEM_ID>
    });
    env.recordCreatedItem(att);
  }

  env.snapshot(parent);
  parent.addTag("PDF:有");
  await parent.saveTx();
  return "attached";
})()
```

Important details:

- Use `Zotero.Items.getAsync()`, not `Zotero.Items.get()`, when loading a parent by ID.
- `Zotero.Attachments.importFromFile()` creates a child attachment when `parentItemID` is provided.
- Call `env.recordCreatedItem(att)` for the created attachment and `env.snapshot(parent)` before mutating the parent.
- Verify with `library_read({ sections: ["attachments"] })` after the script.
- Do not create duplicate PDF attachments if a valid PDF already exists.
- If the script API is unavailable, use Zotero's **Attach Stored Copy of File** and verify the parent item.

## Step 6: Update metadata/status

Suggested tags:

- `PDF:有`
- `PDF:缺`
- `状态:待补全文`
- `来源:出版社OA`
- `来源:arXiv`
- `来源:机构知识库`
- `来源:图书馆`
- `版本:作者接受稿`
- `版本:预印本`

Do not overwrite existing tags. Do not force a paper into a theme collection just because a PDF was found.

## Step 7: Report and replace only if needed

Report:

- target collection/library;
- total items and full-text coverage before/after;
- newly attached items;
- sources and versions;
- still missing item keys and reasons;
- candidates for replacement, if any.

Replacement criteria (proposal only): same research question or method, same venue tier/field, recent enough, and a verified full PDF. The user must approve the replacement.

## Do not

- Do not use Sci-Hub or unauthorized paywall bypasses.
- Do not use a PDF from a different paper just because the title is similar.
- Do not mark coverage complete when only metadata or an abstract is present.
- Do not create duplicate items when a parent already exists.
