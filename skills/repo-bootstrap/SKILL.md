---
name: repo-bootstrap
description: >-
  Bootstrap a language-agnostic AI-native engineering and documentation
  foundation for a new or early-stage repository (Day 0). Establishes a concise
  AGENTS.md with a rule-to-enforcement map, first-principles PRINCIPLES.md,
  semantic Fact/State/Record headers, lightweight ADRs, native-Git CONTROL.md
  with HUMAN_GATE vs AUTO_GATE typing, self-tested lint-arch.sh, unified
  verify.sh, pre-commit hooks, CI, and pinned toolchains.
---

# Repo Bootstrap (Day 0)

Stand up a self-enforcing, low-context-overhead engineering and documentation foundation before writing feature code. For provenance and starter linter code, see [references/inverted-pyramid.md](./references/inverted-pyramid.md) and [references/lint-arch-template.py](./references/lint-arch-template.py). For consolidating messy existing docs, use the sibling `document-governance` skill.

## Non-Negotiable Principles

1. **Inverted Pyramid**: Enforce invariants in strict order: **Architecture & Types > Custom Lint & Tests > Minimal Prose > Human Review**. Keep `AGENTS.md` under 120 lines (hard error at 160 via `DOC001`); delete prose once types or lint enforce a rule.
2. **Separate Contract from Philosophy**:
   - `AGENTS.md`: Always-loaded operational contract + Rule-to-Enforcement Map only.
   - `docs/PRINCIPLES.md`: On-demand North Star, provenance, and decision heuristic for uncovered gaps.
   - `docs/references/`: Original URLs, concrete checklists, and explicit "Adopted vs Deliberately Not Adopted" boundaries.
3. **Semantic Document Lifecycle & Self-Contained Headers**:
   - Treat `Fact` (stable rules/specs), `State` (overwriteable current snapshot), `Record` (append-only history), and `Deliverable` (near-term plans/reports) as **semantic maintenance roles**, NEVER directory names (`docs/fact/`, `docs/state/`, etc.).
   - Keep `docs/CONTROL.md` strictly as **State** (current objective, active phase slices, typed gates). Split frozen phase slices and completed milestone logs into a dedicated **Record** (e.g., `docs/EVIDENCE_LOG.md`) or `docs/archive/` once a phase closes so `CONTROL.md` stays lean.
   - Give every Fact, State, and Record doc a 2–3 line self-contained `Responsibility` + `Maintenance` header (using `AGENTS.md` as the rule anchor rather than creating a competing `GOVERNANCE.md`).
4. **Hard Gate Typing (`HUMAN_GATE` vs `AUTO_GATE`)**:
   - Every gate in `docs/CONTROL.md` MUST explicitly declare `HUMAN_GATE` or `AUTO_GATE`.
   - **An agent may NEVER downgrade or self-approve a `HUMAN_GATE`.** Only `AUTO_GATE` may be cleared via independent subagent audit + `./scripts/verify.sh`.
5. **Every Lint Rule Proves Itself**:
   - `scripts/lint-arch.sh` emits a fixed 4-line actionable diagnostic (`[ARCH][ERROR|WARN] <RULE> <path>:<line>`, `Why`, `Fix` naming the exact replacement type/module, `Ref`) and supports `--json` and `--self-test`.
   - `--self-test` must inject synthetic violations in a temp directory and prove **every registered rule fires**.
6. **Physical Enforcement, Pinned Toolchain & Atomic Commit Cadence**:
   - Wire `.githooks/pre-commit` (+ `scripts/install-hooks.sh`) and CI (`.github/workflows/ci.yml`) to `./scripts/verify.sh` (and `--self-test` whenever the linter changes).
   - Pin compiler/formatter versions (e.g., `rust-toolchain.toml`, `.nvmrc`, `.editorconfig`), make `verify.sh` prepend user toolchain paths for non-interactive shells, and verify offline execution inside the sandbox.
   - Codify in `AGENTS.md` and `docs/CONTROL.md` that every completed atomic slice produces one verified local commit (referencing the slice ID; never `git push` unless requested).
   - Include a `git_hygiene` stage in `scripts/verify.sh`: warn when unstaged/untracked drift piles up (without blocking staged pre-commit hooks) and expose `--require-clean` as a hard check before crossing any `HUMAN_GATE`/`AUTO_GATE` or starting a new Phase.

## Procedure

1. **Clarify 3 baselines before writing**: target stack/language, license, and top 2–3 domain invariants (e.g., determinism, plugin isolation, security/Clean-Room boundaries).
2. **Scaffold the minimal Day 0 repository**:
   - Root hygiene: `LICENSE`, `.gitignore`, `.editorconfig`, pinned toolchain & formatter config, concise `README.md`.
   - Governance docs (each Fact/State/Record with a 2–3 line local maintenance header): `AGENTS.md`, `docs/PRINCIPLES.md`, `docs/adr/README.md`, `docs/adr/0000-template.md`, `docs/adr/0001-core-architecture.md`, `docs/CONTROL.md` (State: `Owned Paths`, active slices, typed gates, 3-strike stop-loss), `docs/EVIDENCE_LOG.md` (Record: append-only verification log), and `docs/feature-map/README.md`.
   - Executable harness:
     - `scripts/lint-arch.sh` + `scripts/lint_arch.py` adapted from [references/lint-arch-template.py](./references/lint-arch-template.py) (baseline rules: `DOC001`, `DOC002`, `CMT001`, `FILE001`, `DEP001`, plus domain-specific rules).
     - `scripts/verify.sh` supporting `--json`, `--dry-run`, `--require-clean`, `--help`, markdown link/governance checks, `git_hygiene`, auto-armed language fmt/lint/test stages, and an explicit hook slot for the Phase 1 verification CLI.
   - Physical gates: `.githooks/pre-commit`, `scripts/install-hooks.sh`, `.github/workflows/ci.yml`.
3. **Verify & Hand Off**:
   - Run `./scripts/lint-arch.sh --self-test` and `./scripts/verify.sh --json`.
   - Record concrete verification proof in the Evidence Log (`docs/EVIDENCE_LOG.md` or `docs/CONTROL.md`).
   - Stop at `HUMAN_GATE: G0-DAY0` for human review and initial commit.
