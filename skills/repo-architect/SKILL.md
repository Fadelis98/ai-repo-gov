---
name: repo-architect
description: >-
  Five-step architectural design and modularization workflow for AI-native
  codebases. Use before introducing a new package/crate, domain plugin,
  cross-layer contract, or major refactor. Enforces type/trait sketches and
  throwaway prototypes over bloated prose plans, plugin isolation, epistemic
  honesty labels, empirical scrap-and-redesign criteria, and concise ADR
  recording.
---

# Repo Architect

Design hard-to-reverse module boundaries using code sketches, empirical prototypes, epistemic honesty, and independent critique. Use [references/adr-template.md](./references/adr-template.md) for irreversible decisions.

## Five-Step Loop

1. **Ground the problem**:
   - Read `docs/CONTROL.md`, `docs/PRINCIPLES.md`, and relevant `docs/adr/` records.
   - Restate the goal, `Owned Paths`, constraints, and key tradeoffs in plain language before editing code.
2. **Sketch contracts (code over prose)**:
   - Draft 2+ candidate interface sketches covering caller usage, core types/traits, public signatures, and dependency seams—avoid sprawling implementation essays.
   - Apply **Everything is a Plugin**: isolate peer domains so siblings never import each other's internals (`DEP002`); route cross-domain traffic via a minimal kernel/event bus or pure contract package.
   - Apply **Event-Sourced Time** where state fidelity matters: immutable command/event log + deterministic state checkpoints for replay and step-diffing.
   - Answer genuine UX/perf/rendering unknowns with throwaway prototypes; delete temporary plans once done.
3. **Independent cross-judge & epistemic honesty**:
   - Delegate a read-only reviewer (e.g., `research` subagent) to critique candidate sketches for:
     - Leaky abstractions or shallow pass-through wrappers
     - Sibling domain coupling or circular dependencies
     - Hardcoded tuning/config values that belong in external data
     - Missing headless verification path
   - **Epistemic discipline**: In candidate sketches, tradeoff notes, and review reports, distinguish facts, interpretation, proposals, open questions, and user-confirmed decisions (`[Fact]`/`[Analysis]`/`[Proposal]`/`[Open]`/`[Confirmed]`, or `[事实]`/`[分析]`/`[提案]`/`[开放]`/`[共识]` where ambiguity is plausible). Never treat a proposal as an accepted decision, an observation as verified evidence, or stale-version results as current acceptance; `[Confirmed]` applies only to what the user explicitly confirmed.
4. **Implement against sketch & enforce empirical scrap signals**:
   - **Empirical proof the architecture sketch is wrong**:
     - The same ad-hoc workaround appears across unrelated call sites, OR
     - Fitting modules together forces type escape hatches (`unsafe`, `any`, casts, unapproved lint suppressions).
   - If triggered, stop patching, scrap the boundary, and redesign.
5. **Sync governance & verify**:
   - Record irreversible decisions in a 20–40 line ADR under `docs/adr/` (with a concise `Fact` header) and index it in `docs/adr/README.md`.
   - Whenever adding a new package, crate, or CLI binary, update `DEP001` in `scripts/lint_arch.py` AND sync wording in `AGENTS.md` / ADRs (preventing package-count drift).
   - Run `./scripts/verify.sh --json`.
