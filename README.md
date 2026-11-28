# AI Repo Governance (`ai-repo-gov`)

A cross-runtime skill suite for building and maintaining **AI-native repositories**: combining Day-0 engineering guardrails, semantic documentation lifecycle governance, 5-step architectural design loops, executable verification CLIs, and two-strike error hardening.

This repository is the **single source of truth (SSOT)**. Local agent plugin/skill directories are downstream distributions generated from `skills/` and the root runtime manifests.

## Included Skills

| Skill | Lifecycle Role / Purpose | Entrypoint |
| :--- | :--- | :--- |
| **`repo-bootstrap`** | Day-0 repo foundation: minimal `AGENTS.md`, `PRINCIPLES.md`, `CONTROL.md` (`State`) + `EVIDENCE_LOG.md` (`Record`), typed `HUMAN_GATE` / `AUTO_GATE`, self-tested `lint-arch.sh`, `verify.sh --require-clean`, hooks, CI, and pinned toolchains | [skills/repo-bootstrap/SKILL.md](skills/repo-bootstrap/SKILL.md) |
| **`document-governance`** | Audit, consolidate, and restructure documentation using semantic **Fact / State / Record / Deliverable** roles, self-contained local headers, physical archive boundaries, and independent worktree review | [skills/document-governance/SKILL.md](skills/document-governance/SKILL.md) |
| **`repo-architect`** | Five-step design loop (Ground -> Code Sketches & Prototypes -> Independent Cross-Judge with epistemic labels -> Implement & Scrap Signals -> Concise ADRs) | [skills/repo-architect/SKILL.md](skills/repo-architect/SKILL.md) |
| **`repo-verify`** | Build executable runtime self-verification levers: 6-standard JSON agent CLIs, per-domain test floor, golden scenarios, `verify.sh` wiring, and live Feature Maps | [skills/repo-verify/SKILL.md](skills/repo-verify/SKILL.md) |
| **`repo-harden`** | Two-strike error-to-rule flywheel (types -> `--self-test` lints -> tests -> minimal prose), metadata anti-rot sweeps, physical archiving, and milestone cold-start recovery checks | [skills/repo-harden/SKILL.md](skills/repo-harden/SKILL.md) |

## Installation

### 1. Universal (`npx skills` / `agentskills.io`)

```bash
# Install all 5 skills
npx skills add Fadelis98/ai-repo-gov

# Or install a single skill
npx skills add Fadelis98/ai-repo-gov --skill document-governance
```

### 2. Claude Code

```text
/plugin marketplace add Fadelis98/ai-repo-gov
/plugin install ai-repo-gov
```

Or distribute skills locally via `./scripts/install.sh --target claude`.

### 3. OpenAI Codex

Codex natively reads `.codex-plugin/plugin.json` and `.agents/plugins/marketplace.json`, or you can sync skills locally:

```bash
./scripts/install.sh --target codex
```

### 4. Antigravity

Sync the Antigravity bundle (`plugin.json`, `README.md`, `assets/`, and `skills/`) cleanly to `~/.gemini/config/plugins/ai-repo-gov/`:

```bash
./scripts/install.sh --target antigravity
```

To distribute to all local targets at once (or preview with `--dry-run`):

```bash
./scripts/install.sh --target all --dry-run
```

## Repository Layout

```text
.claude-plugin/               Claude Code plugin & marketplace manifests
.codex-plugin/                Codex plugin manifest pointing to ./skills/
.agents/plugins/              Codex / .agents marketplace index
.antigravity-plugin/          Antigravity plugin manifest (deployed as plugin.json)
assets/logo.svg               Shared plugin icon
scripts/
├── install.sh                Clean distribution script (antigravity|claude|codex|agents|all)
└── verify.sh                 Self-check entrypoint (manifests, skills, links, tests, git hygiene)
skills/
├── document-governance/      Fact/State/Record/Deliverable governance, templates & log helpers
├── repo-bootstrap/           Day-0 scaffold, inverted-pyramid.md & lint-arch-template.py
├── repo-architect/           5-step design loop & adr-template.md
├── repo-verify/              6-standard verification CLI & feature-map guardrails
└── repo-harden/              Two-strike hardening, anti-rot & cold-start recovery
```

## Verification

Enable the local pre-commit gate once after cloning, then run the repository self-check before committing or distributing:

```bash
./scripts/install-hooks.sh
./scripts/verify.sh --json
./scripts/verify.sh --require-clean --json
```

## License

No license has been declared yet. Until one is added, reuse and redistribution should follow the repository owner's explicit permission.
