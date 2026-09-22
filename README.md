# Document Governance

An agent skill for establishing and repairing repository documentation governance.

The skill helps an agent turn an overlapping documentation surface into a small, understandable system with explicit responsibilities, durable local rules, and traceable history. It is intended for governance work rather than routine status updates or ordinary prose editing.

## What It Covers

- Classifying documents as **Fact**, **State**, **Record**, or **Deliverable**.
- Persisting repository-specific rules in `GOVERNANCE.md` when initializing a documentation system.
- Requiring self-contained responsibility and maintenance headers for Fact, State, and Record documents.
- Using ambiguity-sensitive semantic labels in Deliverables without imposing governance boilerplate.
- Reducing duplicated maintenance and avoiding both oversized files and fragmented document surfaces.
- Preserving historical records and distinguishing them from current rules and state.
- Rewiring active reading paths and physically archiving superseded material when appropriate.
- Supporting a separate worktree and independent comparative review for large refactoring-style governance work.

## When To Use It

Use the skill when you need to:

- initialize documentation governance in a new repository;
- audit or consolidate overlapping active documents;
- separate stable rules, current state, history, and near-term deliverables;
- establish an archive boundary and a reliable reading order.

Do not use it for a routine status update, a one-off prose edit, or a code refactor that does not change documentation governance.

## Repository Initialization

For a new documentation system, the skill creates and persists the agreed rules in `GOVERNANCE.md`. It also installs local maintenance headers in Fact, State, and Record documents so routine updates do not depend on loading the skill again.

The skill chooses one template language for a new repository from the user's explicit requirement or interaction language. This repository contains both English and Simplified Chinese templates:

- [English document-class templates](assets/document-class-templates.md)
- [中文文档类别模板](assets/document-class-templates.zh-CN.md)
- [English log header template](assets/log-header-template.md)
- [中文日志文件头模板](assets/log-header-template.zh-CN.md)

For an existing repository, its `GOVERNANCE.md` and established terminology take precedence. The skill should adapt to those rules instead of replacing them with a competing convention.

## Installation

Copy this directory into the skills directory used by your agent runtime. For example:

```sh
cp -R document-governance ~/.claude/skills/document-governance
```

Other runtimes may use a repository-local `.github/skills/` directory or another configured skills path. Keep `SKILL.md` at the skill directory root and preserve the `assets/`, `references/`, and `scripts/` subdirectories.

## Repository Layout

```text
SKILL.md                                  Agent-facing workflow and decision rules
assets/document-class-templates.md       English Fact/State/Record templates
assets/document-class-templates.zh-CN.md  Simplified Chinese templates
assets/log-header-template.md             English Record log template
assets/log-header-template.zh-CN.md      Simplified Chinese Record log template
references/refactoring-governance.md      Large-scale governance refactoring workflow
scripts/                                 Optional helpers and tests for the supplied Record log format
```

### Template-Specific Helpers

The bundled scripts support only the Markdown Record logs defined by this skill's log templates: a preamble followed by timestamped record headings and subordinate body headings. They are maintenance helpers for repositories adopting that convention, not general log formatters or validators. Other logs and changelog formats are outside their intended scope; recognizing a date does not establish compatibility.

Before using them, confirm the document follows that structure and its local rules permit the intended repair. Start with `--check` and inspect any resulting diff. Script regressions: `python3 -B -m unittest discover -s scripts -p 'test_*.py' -v`.

## License

No license has been declared yet. Until one is added, reuse and redistribution should follow the repository owner's explicit permission.
