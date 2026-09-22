# Document Class Header Templates

English version. Use [the Chinese version](document-class-templates.zh-CN.md) for Chinese documentation. Existing GOVERNANCE.md rules take precedence; for a new repository, follow the user's explicit language requirement or interaction language. Select and adapt one version rather than duplicating files by default.

Fact, State, and Record documents must explain their responsibility, scope, and maintenance rules in their own opening header. A class label or a link to repository-wide governance alone is insufficient. Adapt the wording to the document; do not paste unexplained placeholders.

These are lifecycle rules, not directory names. Deliverables have no mandatory governance header; see their writing requirements below.

## Fact

```markdown
# File Title

> Fact document. Update only when stable rules, boundaries, or specifications change.
> Responsibility: Define [stable subject] for [scope]; route [excluded subject] to [owner or reference].
> Maintenance: Change this document when [specific stable facts or rules] change. Keep transient status and event history in their designated documents; update affected references when the boundary changes.
```

## State

```markdown
# File Title

> State document. Overwrite as the current snapshot changes.
> Responsibility: Describe the current [project or workfront] state, relevant blockers, and next decisions within [scope].
> Maintenance: Replace superseded status when new supported information arrives. Keep current conclusions and their evidence boundaries here; put event sequences and superseded observations in the relevant Record. Do not maintain a second copy of details owned elsewhere.
```

## Record

```markdown
# File Title

> Record document. Append only; keep entries in reverse chronological order.
> Responsibility: Preserve [events, decisions, or observations] for [scope]; current rules and current status belong in [designated documents].
> Maintenance: Preserve existing entries. Add dated corrections or follow-ups rather than silently changing their original meaning. For logs, use `## YYYY-MM-DD HH:mm | Title`, state the timezone, and preserve unknown historical times instead of inventing them.
```

## Deliverable Writing Requirements

Deliverables are outputs for near-term consumption, explained by their content and context. Do not require a class, responsibility, or maintenance header, or add boilerplate merely to match the other three classes. Use the recipient's natural format.

Use `[Fact]`, `[Analysis]`, `[Proposal]`, `[Open]`, `[Confirmed]`, or the repository's established labels wherever a reader could otherwise confuse established facts, interpretation, recommendations, open questions, or accepted decisions. Labels are not required on every paragraph. A label does not establish evidence or authorization; `[Confirmed]` applies only to what the user actually confirmed.

For example, distinguish an observed test result (`[Fact]`) from an explanation of its cause (`[Analysis]`) and a proposed change (`[Proposal]`). Neither a recommendation nor a model's self-report becomes an accepted decision or verified result by being included in a Deliverable.

## Recommended Mapping

- a small number of Fact documents with distinct stable responsibilities
- a primary State entrypoint, with additional scoped State documents only when they remove real duplication or overload
- one primary Record log for milestone history
- as few active Deliverables as possible, each with a unique human-facing purpose
- place documents by repository semantics and reader expectations, not by class-name directories

Keep the total file count small. Prefer a section or an existing topical document over splitting each narrow responsibility into its own file.
