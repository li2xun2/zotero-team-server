---
id: team-library-ai-workflow
description: 在课题组/科研公司共享 Zotero 团队库中做文献调研、候选确认、导入、分类和阅读笔记
version: 1
contexts: any
activation: auto
---

# Team library AI workflow

Use this skill when the user asks to survey a field, find papers, and organize them in a **team/shared Zotero library** for a research group or company.

## Destination and safety

- Use the team/shared library the user identifies. Confirm the library ID and collection with `library_search` before writing.
- Example collection names are `AI文献调研` and staging subcollection `待审`. Use the team's actual names; do not assume they are identical.
- Do not modify existing collections, tags, or items unless the user explicitly asks. Never delete or merge existing items.
- Do not import or move items until the user/team lead approves the candidate list, unless explicitly told to import directly.
- Team libraries are shared: a write affects other members. Keep changes reviewable.
- Never alter or delete plugin-owned metadata such as an `Addon Item` or reading-time notes.

## Search and screening

- Use `literature_search` for academic papers (OpenAlex, arXiv, Europe PMC).
- Run several query variants: field terms, synonyms, methods, task names, venues.
- Use `library_search` with the team library ID to check duplicates before proposing candidates.
- Deduplicate by DOI, arXiv ID, and normalized title, within results and against the team library.
- Default to 15 candidates unless the user specifies otherwise.
- Present a compact table: title, authors, year, venue, DOI/arXiv ID, relevance, proposed theme. Do not import yet.

## Import

- Use `library_import` with DOI or arXiv identifiers. Do not pass a page URL when an identifier is available.
- Import in batches. Skip duplicates already in the team library and within the batch. Report unresolved identifiers and failures.
- Import unclassified papers into the approved staging collection (for example `待审`); import to a theme collection only after approval.
- Add tags only after the import succeeds:
  - `AI调研`
  - `状态:待读`
  - `年份:<year>`
  - `来源:<OpenAlex|arXiv|Europe PMC>`
  - `相关性:高` or `相关性:中`
- Keep existing tags on existing items unchanged.

## Classification

- Propose 2-4 theme subcollections based on abstracts and the team's research question.
- Ask the team lead to confirm grouping before moving items.
- Move only newly imported items. Apply `主题:<theme>` and, when reliable, `方法:<method>`.
- Leave items in staging when evidence is weak; do not force a theme.

## Reading notes

- Use `paper_read` / `library_retrieve` for content; include page/step references.
- Use `note_write` for notes; separate direct claims from summaries.
- Do not fabricate page numbers, quotations, or citations.
- Suggested status tags: `状态:待读`, `状态:在读`, `状态:已读`.

## Final report

Report in Chinese: candidates found, selected/imported items, duplicates skipped, failures/unverified metadata, destination collection, subcollections created, and tags applied. Include item/collection keys where available. Summarize incomplete coverage rather than claiming an exhaustive survey.
