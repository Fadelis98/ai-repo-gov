---
name: document-governance
description: 'Establish or repair repository documentation governance: persist local rules in GOVERNANCE.md, clarify Fact/State/Record/Deliverable responsibilities, reduce duplication and fragmentation, and preserve traceable history. Use when initializing a documentation system, auditing or restructuring existing docs, or repairing log conventions; not for routine status updates or ordinary prose edits.'
argument-hint: 'Specify the repository or documents, the goal (initialize, audit, reorganize, or repair logs), and any language or preservation constraints.'
user-invocable: true
---

# Document Governance

Use this skill when a user wants a repository or notes workspace to have a coherent documentation system instead of a pile of overlapping “current” files.

Use a governance session to install the agreed rules in the repository and in individual document headers. Routine writeback should follow those local instructions without requiring another invocation of this skill.

This skill generalizes markdown-log governance into a broader document-governance workflow:

- classify documents by lifecycle role;
- collapse overlapping active documents;
- archive or demote superseded documents;
- preserve append-only record behavior for logs;
- leave a smaller, clearer active surface for future sessions.

## When To Use

Use it for:

- documentation-system cleanups;
- consolidating too many active docs into a leaner set;
- introducing Fact / State / Record / Deliverable governance;
- separating stable rules from current state and historical logs;
- migrating markdown logs while preserving append-only audit trails;
- setting read order and archive boundaries for a repo.

Do not use it for:

- routine status/log writeback or one-off prose edits that can follow the repository and document-local rules;
- codebase refactors that do not change documentation governance;
- pure content writing where lifecycle class and document boundaries are already clear.

## What This Skill Produces

After applying this skill, the target documentation surface should have:

- an explicit document classification model;
- repository-local governance rules persisted in GOVERNANCE.md for a new documentation system, or maintained in the existing repository's rule documents;
- a small active-doc set with non-overlapping responsibilities;
- clear Fact responsibilities for stable rules and boundaries;
- a clear current-state entrypoint, with scoped detail only where needed;
- append-only Record logs that remain auditable;
- self-contained responsibility and maintenance headers on Fact, State, and Record documents;
- Deliverables explained by their content and context, with ambiguity-sensitive semantic labels rather than mandatory governance headers;
- an archive area for superseded or historical docs;
- a documented read order that does not depend on prior chat context.

## Classification Is Semantic, Not Directory-Based

Fact / State / Record / Deliverable are lifecycle roles attached to documents, not a default folder taxonomy.

- Organize files by actual usage semantics: workspace entrypoint, topic, workstream, owner, or existing repo convention.
- Identify lifecycle responsibilities; require local headers for Fact, State, and Record, but not Deliverables.
- Do not create `docs/fact/`, `docs/state/`, `docs/record/`, `docs/deliverable/` or equivalent class-named directories unless the user explicitly asks for that structure or the repository already uses it successfully.
- Physical separation is mainly for true archive boundaries or other domain-specific needs, not for mirroring the four classes.

Example default mapping:

- root `AGENTS.md` or equivalent governance file -> Fact
- root `STATES.md` or equivalent current snapshot -> State
- root `CHANGELOG.md` or project log -> Record
- topic or project documents in their natural folders -> Deliverable

## Core Classification Model

Use these four classes unless the user specifies a different scheme:

- **Fact**
	Stable rules, boundaries, and specifications. Edit only when the stable truth changes.
- **State**
	Current snapshot of a project or workspace. Overwrite as the current situation changes.
- **Record**
	Audit trail and milestone history. Append only; do not rewrite history except for formatting or repair.
- **Deliverable**
	Outputs for near-term consumption, such as plans and reports, explained by their content and context. Revise or regenerate as the working output evolves; no standard governance header is required.

### Local Maintenance Contracts

Fact, State, and Record must state their own responsibility, scope, and maintenance rules in the opening header. A bare class label or reference to global governance is not enough: a reader opening the file should know what belongs there, when it changes, and how to preserve its role.

Use the class header templates in the repository's language and adapt them to the actual document. Repository-wide governance supplies shared rules; local headers make ordinary maintenance actionable without loading this skill.

Deliverables do not need class, responsibility, or maintenance headers. Their writing must distinguish facts, analysis, proposals, open questions, and accepted decisions wherever misunderstanding is plausible. English templates use `[Fact]`, `[Analysis]`, `[Proposal]`, `[Open]`, and `[Confirmed]`; Chinese templates use `[事实]`, `[分析]`, `[提案]`, `[开放]`, and `[共识]`. Follow the repository's existing labels when defined. Do not label every paragraph mechanically; confirmed/consensus labels apply only to user-confirmed content. These semantic labels do not replace evidence or grant authorization.

### Language and Template Selection

- For a repository with GOVERNANCE.md, read and respect its language, terminology, labels, and maintenance rules before choosing or adapting templates. Reuse equivalent local rules in repositories governed elsewhere. Do not replace existing conventions merely to match this skill; change them only when explicitly in scope.
- For a new repository, follow the user's explicit language requirement; otherwise use the user's interaction language. If the intended documentation language remains ambiguous, clarify it. The English language of this skill does not determine the repository's language.
- Select one appropriate template version rather than generating duplicate English and Chinese documents by default. For bilingual or other-language requirements, adapt the templates without changing their maintenance semantics. Persist the chosen language and label conventions in GOVERNANCE.md during initialization.

| Template | English | Chinese |
|---|---|---|
| Fact/State/Record headers and Deliverable writing requirements | [English](./assets/document-class-templates.md) | [中文](./assets/document-class-templates.zh-CN.md) |
| Minute-precision Record log | [English](./assets/log-header-template.md) | [中文](./assets/log-header-template.zh-CN.md) |

## Decision Flow

### 1. Audit the Existing Surface Before Editing

Before changing files, inventory:

- which docs are currently treated as active;
- which docs are actually stable rules versus changing status;
- which files are append-only logs;
- which files are user-facing deliverables;
- where responsibilities overlap or conflict.

Consolidate overlapping responsibilities or independently maintained copies of the same information. Sharing a lifecycle class alone is not a reason to merge documents.

### 2. Classify Each Document

For each candidate file, decide whether it is Fact, State, Record, or Deliverable.

Ask these questions:

- Does this file define stable rules or boundaries? → Fact
- Is this a current snapshot that should be overwritten? → State
- Is this an audit/history surface? → Record
- Is this a human-facing plan/manual/report that may evolve? → Deliverable

If maintenance responsibilities conflict within a file, clarify them using existing sections or owners before creating new files. Separate incompatible lifecycles when needed, but do not fragment a coherent topic merely to obtain more labels. Facts, analysis, and proposals within a Deliverable are writing distinctions, not automatically separate lifecycle documents.

### 2a. Choose Placement Independently From Class

After classifying a document, choose its path based on how people will look for it later.

- Prefer existing semantic locations over inventing a new class-based tree.
- Keep workspace-wide anchors near the workspace root when that is the natural entrypoint.
- Keep topic-specific docs with the topic or subproject they belong to.
- Treat the class header as the lifecycle label; do not use the class name itself as the primary placement rule.

### 3. Decide Whether the Cleanup Is Greenfield or Migration

Use the greenfield path when a repo is adopting governance from scratch.

Use the migration path when the repo already has:

- too many active docs;
- stale “current” files;
- duplicated read-order/index documents;
- logs mixed with status notes;
- historical designs still sitting in the active surface.

### 4. Collapse the Active Surface

Keep the number of documents small while preserving information coverage and a clear reading path. Minimize duplicated maintenance, not just file count. Do not split each narrow responsibility into its own file; prefer existing topical documents or sections when they remain coherent.

Default target pattern:

- a small set of Fact documents with distinct stable responsibilities;
- one primary State entrypoint, with scoped State documents only where they remove real overload or duplicate maintenance;
- one primary Record log for milestones/history;
- only the minimum active Deliverables needed by their readers;
- specialized Fact docs only when a spec is genuinely distinct and stable.

These are document roles, not a prescription to create sibling folders for each class.

Before adding a file, identify its reader, distinct responsibility, and why an existing document or section is insufficient. Necessary summaries should point to the owning detail instead of maintaining a second independent account.

### 5. Archive or Demote Superseded Docs Physically

If a document is no longer active guidance, move it out of the active surface instead of merely saying “do not use this” while leaving it in place.

Typical archive candidates:

- old baseline manuals;
- retired design versions;
- temporary bootstrap or index docs created during a cleanup wave;
- framework spikes or evaluations once the decision has become stable history.

Archive readmes should explain:

- what kinds of documents live there;
- why they are historical only;
- what the current active surface is now.

### 6. Preserve Record Semantics Separately

For log-like documents, keep the stricter record workflow.

Use the log sub-workflow when the target file is truly a Record document such as:

- changelogs;
- engineering journals;
- experiment or verification logs;
- milestone execution logs.

For log files:

1. require new entries to use actual minute-precision timestamps and the log's declared timezone;
2. preserve existing entries, preamble, and dated-block boundaries; do not invent missing historical times;
3. use `--check` first with [normalize_markdown_logs.py](./scripts/normalize_markdown_logs.py) or [reorder_markdown_logs.py](./scripts/reorder_markdown_logs.py);
4. run modifying normalization or reordering only when that repair is in scope, and inspect the resulting diff. Preserve equal-time order unless explicitly directed otherwise.

The preferred new heading is `## YYYY-MM-DD HH:mm | Title`. Both scripts also accept existing date-only headings and ISO timestamps, preserving their written precision:

- `## 2026-09-21 18:05 | milestone title`
- `## 2026-05-15 — milestone title` (legacy date-only)
- `## 2026-05-15T13:53:39+08:00 | milestone title`

Sorting uses available hours, minutes, and seconds; explicit timezone offsets are normalized for comparison. Date-only entries retain their original text, and equal keys retain their original order by default. Do not sort a log with mixed local/offset time conventions or known clock conflicts until its ordering policy is explicitly resolved; scripts do not infer a timezone from prose.

Use the language-appropriate log template listed above when creating a fresh Record log. Timestamp syntax and script behavior are the same in both languages. Run the script regressions with `python3 -B -m unittest discover -s scripts -p 'test_*.py' -v` from the skill directory.

### 7. Rewire the Entry Chain

Install the agreed maintenance rules in GOVERNANCE.md when initializing a documentation system, and in Fact, State, and Record headers. For existing repositories, respect GOVERNANCE.md and reuse the established rule files; do not create a competing rule document merely to host the skill's wording. Daily maintenance follows these installed rules, not a requirement to reload this skill.

After consolidation, make sure the active docs explicitly tell a future reader:

- where to start;
- what each remaining active doc is responsible for;
- what is archived;
- which files are specialized exceptions.

The goal is that a future session can recover context from the active docs alone, without relying on hidden chat history.

## Greenfield Workflow

1. Select the documentation language and matching templates from the user's explicit requirement or interaction language. If GOVERNANCE.md or equivalent rules already exist, use the existing-repository path instead of initializing competing rules.
2. Create GOVERNANCE.md as a Fact document with its own responsibility, scope, and maintenance header. Persist the agreed lifecycle rules, writing and language conventions, document responsibilities, and maintenance procedures there; a reference to this skill alone is insufficient.
3. Choose or adapt the repository's entrypoint and link it to GOVERNANCE.md. Place documents by reader needs and subject, not class-named directories; keep the file count small.
4. Create a primary State snapshot with a self-contained maintenance header, and a Record log with minute-precision entries and a declared timezone if milestone history is needed.
5. Create only Deliverables with a distinct consumption need; apply ambiguity-sensitive labels without mandatory governance headers.
6. Connect a short read order and verify that repository rules plus document headers are enough for routine writeback without loading this skill.
7. Create archive storage only when material actually needs archiving; do not seed empty historical documents.

## Migration Workflow

For large-scale restructuring or simplification, follow [Refactoring-Style Governance](./references/refactoring-governance.md): establish a baseline, create a separate worktree, refactor there, and require an independent subagent to compare information coverage and internal consistency before accepting the reconstruction or merging it back.

For a bounded correction, use the Decision Flow at the relevant scope. Keep changes reviewable, preserve existing records, and install the resulting maintenance rules locally rather than turning daily writeback into repeated skill calls.

## Quality Criteria

The documentation surface is in a good state when all of the following are true:

- each document's responsibility is clear; Fact, State, and Record headers explain local scope and maintenance without relying only on global rules;
- Deliverables are understandable in context and label potential factual/analytical/proposal ambiguities without mandatory governance boilerplate;
- no two active docs independently own the same information, and file count remains small enough to avoid fragmented responsibilities;
- historical docs are archived rather than ambiguously “still here but not current”;
- Record logs remain append-only and auditable;
- the active-doc read order is short and explicit;
- document placement follows repository semantics rather than a mechanical class-folder taxonomy;
- a new session can reconstruct current intent from active docs only;
- the repo no longer depends on prior chat history to explain stable assumptions.

## Common Failure Mode To Avoid

Do not translate the four classes directly into a new folder scaffold.

- Avoid defaulting to `docs/fact/`, `docs/state/`, `docs/record/`, `docs/deliverable/`.
- Use the four classes to decide maintenance responsibilities, not directory names. Fact/State/Record carry local headers; Deliverables retain their natural presentation.
- Only introduce class-based directories when the user explicitly requests them or there is strong repository-specific evidence that this improves discoverability.

## Suggested Agent Behavior

When applying this skill as an agent workflow:

1. Audit the current documentation surface.
2. Classify each doc as Fact / State / Record / Deliverable.
3. Identify overlaps and mixed-class files.
4. Propose the lean active set.
5. Archive or demote superseded docs physically.
6. Rewrite the remaining active docs so they are self-sufficient.
7. Install repository rules and local maintenance headers; check logs without rewriting history outside the agreed repair scope.
8. Verify the active-doc chain. For refactoring-style governance, follow the separate worktree and independent-subagent acceptance gate before merging.
9. Surface any remaining ambiguity instead of silently inventing a class or role.

## Example Prompts

- `/document-governance Audit this repo's docs and collapse them into Fact / State / Record / Deliverable.`
- `/document-governance Turn these overlapping bootstrap and status docs into one Fact document and one State document.`
- `/document-governance Move superseded design docs into archive and update the active read order.`
- `/document-governance Migrate this execution log to a proper append-only Record document without disturbing same-day entries.`
- `/document-governance Review whether this workspace has too many active Deliverables and suggest a leaner set.`

## Ambiguities To Surface

Ask instead of guessing when any of these are unclear:

- whether the user wants a workspace-scoped or personal governance pattern;
- whether the user explicitly wants physical class-based directories rather than semantic placement;
- whether a given file is meant to remain append-only or be rewritten;
- whether a document is stable enough to be Fact or still just a Deliverable;
- whether an archived document should be moved physically or only demoted logically;
- whether backward-compatible aliases should be preserved when renaming an existing skill or governance surface.