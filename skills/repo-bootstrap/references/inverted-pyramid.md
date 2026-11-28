# AI-Native Repo Governance Provenance & Operational Criteria

Reference criteria synthesized from three foundational practices plus real-world production lessons from Open-RoN and `document-governance`.

## 1. Engineering Guardrails & Inverted Pyramid (`@poteto` / `@wquguru`)
- Sources:
  - `@wquguru` breakdown: https://x.com/wquguru/status/2123269893588152709
  - `pstack` plugin: https://github.com/cursor/plugins/tree/main/pstack
  - `/correct` skill: https://github.com/cursor/plugins/blob/main/pstack/skills/correct/SKILL.md
  - Verification CLI example: https://github.com/poteto/verification-skill-example
- Key operational rules:
  - **Restate before large changes**: Use indirect prompting so the agent restates underlying goals, boundaries, and tradeoffs in plain language before editing.
  - **Inverted Pyramid**: `Architecture & Types > Custom Lint & Tests > Minimal Prose > Human Review`.
  - **No crutch comments**: Never leave `// do not remove`, `// hack`, or unapproved suppressions; exceptions require inline `reason=...`, `expires=YYYY-MM-DD`, and `approved-by=...`.
  - **Code/prototypes over bloated plans**: Do not perform adversarial review on purely abstract prose plans; use trait/type sketches (`repo-architect`) and small throwaway prototypes, deleting temporary checklists when finished.
  - **Two-strike hardening (`repo-harden`)**: After a failure class happens twice, encode it as a type constraint or a `--self-test`ed lint rule and prune redundant prose.

## 2. Everything Is a Plugin + Spatiotemporal Composability (`deepseek-ai/deepseek-harness`)
- Source: https://github.com/deepseek-ai/deepseek-harness
- Key operational rules:
  - **Space (Plugin Isolation)**: Avoid monolithic cores. Sibling gameplay/business domains must not import each other's internals (`DEP002`); route cross-domain traffic through a minimal kernel/event bus or pure contract layer.
  - **Time (Append-Only Event Sourcing)**: Route state transitions through an immutable command/event log with deterministic state hashes so any bug is replayable, forkable, and step-diffable.

## 3. Durable Control Plane (`loopx-project/loopx`)
- Source: https://github.com/loopx-project/loopx
- Key operational rules:
  - Decouple durable state (Objective, Atomic Slices with `Owned Paths`, typed Gates, Evidence Log, Stop-Loss limits) from fragile chat transcripts.
  - Prefer native-Git markdown/scripts (`docs/CONTROL.md`) on Day 0; only add external schedulers/databases if real 24/7 multi-agent concurrency demands it.

## 4. Empirical Lessons from Open-RoN & Document Governance
1. **Never let agents downgrade a `HUMAN_GATE`**: Explicitly tag gates as `HUMAN_GATE` vs `AUTO_GATE`; agents may never self-approve a `HUMAN_GATE`.
2. **Wire runtime CLIs into `verify.sh` immediately**: Building a great `--json` CLI does not protect commits until `verify.sh` runs it by default.
3. **Enforce a per-domain test floor**: High-velocity AI coding can produce 10k+ clean lines with only a handful of smoke tests unless every isolated domain ships with focused behavioral tests.
4. **Prevent doc-metadata drift**: Check spec status headers (`Draft` vs `Frozen`) and package/crate terminology whenever milestones close.
5. **Pre-verify pinned toolchains offline**: Pinning `rust-toolchain.toml` (or equivalent) requires pre-installing that exact version and confirming offline execution inside the sandbox.
6. **Enforce atomic commit cadence & clean-tree gates**: Pre-commit hooks only guard commits that actually happen. Without a per-slice commit rule in `AGENTS.md` and a `git_hygiene` / `--require-clean` check in `verify.sh`, agents can carry multiple entire phases in a dirty working tree, losing rollback granularity and native-Git audit history.
7. **Separate State from Record & install self-contained headers**: Mixing overwriteable current snapshots (`State`) with append-only milestone history (`Record`) in `docs/CONTROL.md` bloats context across phases; keep `CONTROL.md` lean as `State`, split historical logs into a `Record`, and give Fact/State/Record docs concise `Responsibility` + `Maintenance` headers so routine updates require no skill reload.
