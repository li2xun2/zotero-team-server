---
id: paper-writing-workflow
description: 以团队 Zotero 库为证据源完成证据表、提纲、分节写作、引用核对和审稿式修改
version: 1
contexts: any
activation: auto
---

# Paper writing workflow

Use this skill when a team is drafting, revising, or reviewing a research paper and wants citations grounded in the team Zotero library.

## Ground rules

- Use only items in the team library; confirm the library ID and collection when unclear.
- Never fabricate an item, citation key, DOI, page number, quotation, or experimental result.
- Mark unsupported claims `[NEED SOURCE]`.
- Do not modify `.bib` files or citation keys unless the team lead explicitly asks.
- Keep candidate review and final citation approval human-in-the-loop.

## Step 1: Evidence table

Use `library_search`, `library_retrieve`, and `paper_read` to build:

| Claim | Zotero item | Page/step | Quote or paraphrase | Supports | Confidence |
|---|---|---|---|---|---|

Keep direct quotations separate from paraphrases.

## Step 2: Outline

For the target venue, give an outline in which each claim has:

- supporting Zotero item/citekey;
- an explicit `[NEED SOURCE]` if evidence is missing.

## Step 3: Draft section by section

Write one section or a small set of paragraphs at a time. Use only approved evidence. Do not add new references without asking the team lead.

## Step 4: Verify citations

Use `library_cite` or the corresponding citation tool to check:

- existence in the team library;
- title, authors, year and DOI;
- page/step plausibility;
- duplicate or missing citation keys.

## Step 5: Reviewer-style revision

Report unsupported claims, overstatements, missing citations, missing baselines, methodological gaps, and likely reviewer questions. Prioritize by severity and propose concrete edits. Do not invent results to close a gap.

## Final report

Report in Chinese: evidence selected, unsupported claims, citations verified, files not changed, and remaining risks.
