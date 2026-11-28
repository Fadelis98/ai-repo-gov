---
name: repo-harden
description: >-
  Two-strike error-to-rule hardening flywheel and anti-rot sweep. Use after
  fixing a recurring bug, reverting a bad agent edit, spotting repeated review
  feedback, auditing lint-allow exceptions, or closing a milestone to convert
  lessons into types, self-tested lint-arch rules, tests, clean archives, and
  synchronized docs.
---

# Repo Harden (Two-Strike Hardening & Anti-Rot Flywheel)

Turn recurring failures into permanent machine-enforced guardrails and keep documentation surfaces lean and truthful as the repository grows.

## Procedure

1. **Harvest failure signals**:
   - Inspect `git log -n 20 --stat`, recent reverts, CI failures, inline `lint-allow:` exceptions, and milestone audit findings.
   - Group by root cause. Promote any pattern that hits **2 occurrences** (or any severe security, determinism, or compliance breach).
2. **Climb the Inverted Pyramid**:
   1. **Architecture / Language Types**: Make the invalid state unrepresentable at compile time.
   2. **Custom Lint (`scripts/lint_arch.py`)**: Add a rule with 4-line actionable diagnostics (`Why` + exact `Fix` naming replacement module/type + `Ref`).
   3. **Behavioral / Golden Test**: Lock down runtime regressions.
   4. **Prose (`AGENTS.md`)**: Last resort only, respecting `DOC001`.
3. **Prove every new lint rule fires**:
   - Register the rule in `ALL_RULES` and add a synthetic reproducer in `run_self_test()` inside `scripts/lint_arch.py`.
   - Run `./scripts/lint-arch.sh --self-test` and confirm 100% pass.
   - For legacy debt, scope the rule to block *new* violations while paying down old ones cleanly.
4. **Anti-Rot, Archive & Cold-Start Sweep**:
   - Delete redundant prose in `AGENTS.md` once types/lints enforce the rule.
   - Check doc-metadata sync: ensure spec headers (`Draft` vs `Frozen`), package/crate counts, and `docs/feature-map/` match reality and `docs/CONTROL.md`.
   - Verify no `HUMAN_GATE` in `docs/CONTROL.md` was downgraded without explicit user sign-off, and never mistake proposals or stale-version test runs for current acceptance.
   - **ADR gap review**: Check whether the closing phase introduced any new build/delivery target, data packaging seam, cross-layer contract, or engine workaround not covered by existing `docs/adr/` entries; if so, record a concise 20–40 line ADR with explicit `Revisit Conditions`.
   - **Physical archive boundary**: Move superseded plans, retired baseline docs, and closed-phase tables out of `docs/CONTROL.md` / active directories into `docs/archive/` (or an append-only `Record` log) rather than leaving "do not use" files in active folders.
   - **Cold-start recovery check** (at milestone closes): Verify that a fresh session reading only active docs (`AGENTS.md` → `docs/CONTROL.md` → linked owners) can reconstruct the goal, current state, open blockers, and next action without prior chat history. For large-scale doc restructuring, delegate to `document-governance` (separate worktree + independent full-source comparative review).
   - Audit test density across recently added domains/modules.
5. **Verify end-to-end**:
   - Run `./scripts/lint-arch.sh --self-test && ./scripts/verify.sh --require-clean --json` (or `--json` before committing) and attach concrete proof to the commit.
