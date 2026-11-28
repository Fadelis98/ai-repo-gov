#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

JSON_MODE=0
DRY_RUN=0
REQUIRE_CLEAN=0

usage() {
  cat <<'EOF'
Usage: ./scripts/verify.sh [OPTIONS]

Single verification entrypoint for ai-repo-gov. Validates cross-runtime plugin
manifests, SKILL.md metadata and links, installer/log unit tests, and git hygiene.

Options:
  --json           Emit machine-readable JSON summary.
  --dry-run        Print planned verification stages without executing them.
  --require-clean  Fail if the git working tree has uncommitted or untracked changes.
  -h, --help       Show this help message.
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --json) JSON_MODE=1; shift ;;
    --dry-run) DRY_RUN=1; shift ;;
    --require-clean) REQUIRE_CLEAN=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *)
      echo "[VERIFY][ERROR] Unknown argument: $1. Run './scripts/verify.sh --help'." >&2
      exit 2
      ;;
  esac
done

if [[ "${DRY_RUN}" -eq 1 ]]; then
  if [[ "${JSON_MODE}" -eq 1 ]]; then
    python3 - <<'PY'
import json
print(json.dumps({
    "dry_run": True,
    "planned_stages": ["manifests_sync", "skills_validation", "script_tests", "git_hygiene"],
}, indent=2))
PY
  else
    echo "[VERIFY][DRY-RUN] Planned stages:"
    echo "  1. manifests_sync (validate .claude-plugin, .codex-plugin, .agents, .antigravity-plugin parity)"
    echo "  2. skills_validation (validate skills/*/SKILL.md frontmatter and local markdown links)"
    echo "  3. script_tests (bash -n, install.sh --dry-run, document-governance log unit tests)"
    echo "  4. git_hygiene (warn on >=15 uncommitted/untracked changes; enforce clean tree with --require-clean)"
  fi
  exit 0
fi

exec python3 - "${REPO_ROOT}" "${JSON_MODE}" "${REQUIRE_CLEAN}" <<'PY'
import json
import re
import subprocess
import sys
from pathlib import Path

repo_root = Path(sys.argv[1]).resolve()
json_mode = sys.argv[2] == "1"
require_clean = sys.argv[3] == "1"

results = []
overall_ok = True

# Stage 1: manifests_sync
manifest_errors = []
manifest_paths = [
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    ".codex-plugin/plugin.json",
    ".agents/plugins/marketplace.json",
    ".antigravity-plugin/plugin.json",
]
parsed = {}
for rel in manifest_paths:
    p = repo_root / rel
    if not p.is_file():
        manifest_errors.append(f"Missing manifest: {rel}")
        continue
    try:
        parsed[rel] = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        manifest_errors.append(f"Invalid JSON in {rel}: {exc}")

if len(parsed) == len(manifest_paths):
    names = {
        ".claude-plugin/plugin.json": parsed[".claude-plugin/plugin.json"].get("name"),
        ".claude-plugin/marketplace.json": (parsed[".claude-plugin/marketplace.json"].get("plugins") or [{}])[0].get("name"),
        ".codex-plugin/plugin.json": parsed[".codex-plugin/plugin.json"].get("name"),
        ".agents/plugins/marketplace.json": (parsed[".agents/plugins/marketplace.json"].get("plugins") or [{}])[0].get("name"),
        ".antigravity-plugin/plugin.json": parsed[".antigravity-plugin/plugin.json"].get("name"),
    }
    if len(set(names.values())) != 1 or not next(iter(names.values())):
        manifest_errors.append(f"Plugin name mismatch across manifests: {names}")

    versions = {
        ".claude-plugin/plugin.json": parsed[".claude-plugin/plugin.json"].get("version"),
        ".claude-plugin/marketplace.json": (parsed[".claude-plugin/marketplace.json"].get("plugins") or [{}])[0].get("version"),
        ".codex-plugin/plugin.json": parsed[".codex-plugin/plugin.json"].get("version"),
        ".antigravity-plugin/plugin.json": parsed[".antigravity-plugin/plugin.json"].get("version"),
    }
    if len(set(versions.values())) != 1 or not next(iter(versions.values())):
        manifest_errors.append(f"Version mismatch across manifests: {versions}")

    ag = parsed[".antigravity-plugin/plugin.json"]
    allowed_ag_keys = {
        "name",
        "displayName",
        "version",
        "description",
        "logo",
        "suggestedPrompts",
        "author",
        "homepage",
        "repository",
        "disabled",
    }
    extra_ag = sorted(set(ag.keys()) - allowed_ag_keys)
    if extra_ag:
        manifest_errors.append(f"Unsupported top-level fields in .antigravity-plugin/plugin.json: {extra_ag}")
    prompts = ag.get("suggestedPrompts", [])
    if not isinstance(prompts, list) or len(prompts) > 3:
        manifest_errors.append(".antigravity-plugin/plugin.json suggestedPrompts must be a list of <= 3 items")
    ag_logo = ag.get("logo")
    if not ag_logo or not (repo_root / ag_logo).is_file():
        manifest_errors.append(f".antigravity-plugin/plugin.json logo does not exist: {ag_logo}")

    cx = parsed[".codex-plugin/plugin.json"]
    cx_skills = cx.get("skills")
    if not cx_skills or not (repo_root / cx_skills).is_dir():
        manifest_errors.append(f".codex-plugin/plugin.json skills path missing: {cx_skills}")
    cx_logo = (cx.get("interface") or {}).get("logo")
    if not cx_logo or not (repo_root / cx_logo).is_file():
        manifest_errors.append(f".codex-plugin/plugin.json interface.logo missing: {cx_logo}")

manifests_ok = len(manifest_errors) == 0
overall_ok = overall_ok and manifests_ok
results.append({
    "stage": "manifests_sync",
    "ok": manifests_ok,
    "detail": {"error_count": len(manifest_errors), "errors": manifest_errors},
})

# Stage 2: skills_validation
skill_errors = []
skills_dir = repo_root / "skills"
kebab_re = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
frontmatter_re = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
discovered_skills = []

if not skills_dir.is_dir():
    skill_errors.append("Missing skills/ directory at repository root.")
else:
    for entry in sorted(skills_dir.iterdir()):
        if not entry.is_dir():
            continue
        discovered_skills.append(entry.name)
        if not kebab_re.match(entry.name):
            skill_errors.append(f"Skill directory '{entry.name}' is not valid kebab-case.")
        skill_md = entry / "SKILL.md"
        if not skill_md.is_file():
            skill_errors.append(f"Missing SKILL.md in skills/{entry.name}/")
            continue
        text = skill_md.read_text(encoding="utf-8")
        fm = frontmatter_re.match(text)
        if not fm:
            skill_errors.append(f"skills/{entry.name}/SKILL.md is missing YAML frontmatter.")
            continue
        fm_text = fm.group(1)
        m_name = re.search(r"^name:\s*(.+)$", fm_text, re.MULTILINE)
        if not m_name:
            skill_errors.append(f"skills/{entry.name}/SKILL.md frontmatter missing 'name'.")
        else:
            parsed_name = m_name.group(1).strip().strip("'\"")
            if parsed_name != entry.name:
                skill_errors.append(
                    f"skills/{entry.name}/SKILL.md name '{parsed_name}' does not match directory '{entry.name}'."
                )
        if not re.search(r"^description:\s*\S+", fm_text, re.MULTILINE):
            skill_errors.append(f"skills/{entry.name}/SKILL.md frontmatter missing 'description'.")

md_link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
inline_code_re = re.compile(r"`[^`]*`")
for md_path in sorted(repo_root.rglob("*.md")):
    if ".git" in md_path.parts:
        continue
    in_fence = False
    for line_no, raw_line in enumerate(md_path.read_text(encoding="utf-8").splitlines(), start=1):
        stripped = raw_line.lstrip()
        if stripped.startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        cleaned = inline_code_re.sub("", raw_line)
        for target in md_link_re.findall(cleaned):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            clean_target = target.split("#", 1)[0].strip()
            if not clean_target:
                continue
            resolved = (md_path.parent / clean_target).resolve()
            if not resolved.exists():
                rel_md = md_path.relative_to(repo_root).as_posix()
                skill_errors.append(f"Broken local link in {rel_md}:{line_no} -> `{target}`")

skills_ok = len(skill_errors) == 0
overall_ok = overall_ok and skills_ok
results.append({
    "stage": "skills_validation",
    "ok": skills_ok,
    "detail": {"skills": discovered_skills, "error_count": len(skill_errors), "errors": skill_errors},
})

# Stage 3: script_tests
script_cmds = [
    ("shell_syntax", ["bash", "-n", "scripts/install.sh", "scripts/install-hooks.sh", "scripts/verify.sh", ".githooks/pre-commit"]),
    ("install_dry_run", ["./scripts/install.sh", "--dry-run", "--target", "antigravity"]),
    (
        "markdown_log_tests",
        ["python3", "-B", "-m", "unittest", "discover", "-s", "skills/document-governance/scripts", "-p", "test_*.py", "-v"],
    ),
]
script_errors = []
script_runs = []
for label, cmd in script_cmds:
    proc = subprocess.run(cmd, cwd=repo_root, capture_output=True, text=True)
    ok = proc.returncode == 0
    script_runs.append({"check": label, "ok": ok, "returncode": proc.returncode})
    if not ok:
        tail = (proc.stderr or proc.stdout).splitlines()[-15:]
        script_errors.append({"check": label, "tail": tail})

scripts_ok = len(script_errors) == 0
overall_ok = overall_ok and scripts_ok
results.append({
    "stage": "script_tests",
    "ok": scripts_ok,
    "detail": {"checks": script_runs, "errors": script_errors},
})

# Stage 4: git_hygiene
gproc = subprocess.run(["git", "status", "--porcelain"], cwd=repo_root, capture_output=True, text=True)
if gproc.returncode != 0:
    git_ok = True
    git_detail = {"status": "NOT_A_GIT_REPO"}
else:
    staged = 0
    unstaged = 0
    untracked = 0
    lines = [line for line in gproc.stdout.splitlines() if line]
    for line in lines:
        if line.startswith("?? "):
            untracked += 1
        else:
            if len(line) >= 1 and line[0] != " ":
                staged += 1
            if len(line) >= 2 and line[1] != " ":
                unstaged += 1
    total_dirty = len(lines)
    uncommitted_drift = unstaged + untracked
    git_detail = {
        "staged": staged,
        "unstaged": unstaged,
        "untracked": untracked,
        "total_dirty": total_dirty,
        "require_clean": require_clean,
    }
    if require_clean:
        git_ok = total_dirty == 0
        if not git_ok:
            git_detail["error"] = (
                f"Working tree is dirty ({total_dirty} changes: {staged} staged, "
                f"{unstaged} unstaged, {untracked} untracked). Commit or clean before releasing."
            )
    else:
        git_ok = True
        if uncommitted_drift >= 15:
            git_detail["warning"] = f"{uncommitted_drift} unstaged/untracked changes accumulated."

overall_ok = overall_ok and git_ok
results.append({"stage": "git_hygiene", "ok": git_ok, "detail": git_detail})

if json_mode:
    print(json.dumps({"ok": overall_ok, "stages": results}, indent=2, ensure_ascii=False))
else:
    for r in results:
        tag = "PASS" if r["ok"] else "FAIL"
        print(f"[VERIFY][{tag}] {r['stage']}")
        if r["stage"] in {"manifests_sync", "skills_validation"} and not r["ok"]:
            for err in r["detail"].get("errors", []):
                print(f"  - {err}")
        elif r["stage"] == "script_tests" and not r["ok"]:
            for err in r["detail"].get("errors", []):
                print(f"  - {err['check']}: " + " | ".join(err["tail"]))
        elif r["stage"] == "git_hygiene":
            if not r["ok"]:
                print(f"  - {r['detail'].get('error', 'Working tree is not clean.')}")
            elif "warning" in r["detail"]:
                print(f"  [VERIFY][WARN] git_hygiene: {r['detail']['warning']}")
    final_tag = "PASS" if overall_ok else "FAIL"
    print(f"\n[VERIFY][{final_tag}] All active checks {'passed' if overall_ok else 'failed'}.")

sys.exit(0 if overall_ok else 1)
PY
