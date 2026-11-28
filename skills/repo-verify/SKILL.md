---
name: repo-verify
description: >-
  Build executable runtime self-verification levers so AI agents can prove
  correctness without manual human click-testing. Use when starting core
  implementation, designing a project verification CLI, creating golden
  regression scenarios, wiring runtime checks into verify.sh, or updating the
  Feature Map.
---

# Repo Verify ("Verification Is All You Need")

Static linters cannot prove runtime behavior. Build executable verification levers alongside the core engine from the first implementation phase.

## 6 Standards for Project Verification CLIs

Every agent-facing CLI (`<app>-cli`) must implement:
1. **Deep composable modules**: Simple high-level commands hiding rich inspection, simulation, or validation machinery.
2. **Progressive subcommands**: Group by capability (`validate-data`, `run`, `replay`, `verify-determinism`, `diff`, `render shot`).
3. **`--dry-run`**: Required on any command with destructive or external side effects.
4. **Rich `--help`**: Self-documenting flags and usage examples.
5. **Machine-readable `--json`**: Stable keys (`ok`, canonical hashes, metrics, divergence step/entity).
6. **Actionable errors**: Clear `[<CLI>][ERROR]` prefix telling the agent the exact corrective next step.

## Anti-Blind-Spot Guardrails

1. **Wire levers into `scripts/verify.sh` immediately**: A CLI that is only run manually will not protect future commits. As soon as data validation, determinism checks, or smoke tests work, register fast default checks inside `scripts/verify.sh` so pre-commit hooks and CI execute them automatically.
2. **Per-domain minimum test floor**: Never rely solely on 1–2 end-to-end smoke tests. Every isolated domain module/plugin (`domains/<name>`) MUST ship with focused unit/behavioral tests verifying its core invariant, plus reusable **golden scenarios** (`scenarios/golden/`) for emergent cross-domain behavior.
3. **Keep `docs/feature-map/` alive with code**: Give feature-map documents a concise `State` maintenance header (`Responsibility` + `Maintenance`: update in the same slice as the feature/CLI it indexes; do not duplicate spec prose). Every new subsystem or CLI subcommand must register its owner path, user interaction, and exact copy-pasteable verification command in `docs/feature-map/`.
