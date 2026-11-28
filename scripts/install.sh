#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

TARGET="antigravity"
DEST=""
SKILL_FILTER=""
DRY_RUN=0

usage() {
  cat <<'EOF'
Usage: ./scripts/install.sh [OPTIONS]

Distribute ai-repo-gov from this SSOT repository to local agent runtimes.

Options:
  --target <name>   Target runtime: antigravity | claude | codex | agents | all (default: antigravity)
  --dest <dir>      Override destination directory (single target only)
  --skill <name>    Install only a specific skill (applies to claude, codex, agents targets)
  --dry-run         Show planned sync operations without writing or deleting files
  -h, --help        Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)
      [[ $# -ge 2 ]] || { echo "[INSTALL][ERROR] --target requires a value." >&2; exit 2; }
      TARGET="$2"; shift 2 ;;
    --dest)
      [[ $# -ge 2 ]] || { echo "[INSTALL][ERROR] --dest requires a value." >&2; exit 2; }
      DEST="$2"; shift 2 ;;
    --skill)
      [[ $# -ge 2 ]] || { echo "[INSTALL][ERROR] --skill requires a value." >&2; exit 2; }
      SKILL_FILTER="$2"; shift 2 ;;
    --dry-run)
      DRY_RUN=1; shift ;;
    -h|--help)
      usage; exit 0 ;;
    *)
      echo "[INSTALL][ERROR] Unknown argument: $1. Run './scripts/install.sh --help'." >&2
      exit 2 ;;
  esac
done

case "${TARGET}" in
  antigravity|claude|codex|agents|all) ;;
  *)
    echo "[INSTALL][ERROR] Invalid --target '${TARGET}'. Choose antigravity, claude, codex, agents, or all." >&2
    exit 2 ;;
esac

if [[ -n "${DEST}" && "${TARGET}" == "all" ]]; then
  echo "[INSTALL][ERROR] --dest cannot be combined with --target all." >&2
  exit 2
fi

exec python3 - "${REPO_ROOT}" "${TARGET}" "${DEST}" "${SKILL_FILTER}" "${DRY_RUN}" <<'PY'
import os
import shutil
import sys
from pathlib import Path

repo_root = Path(sys.argv[1]).resolve()
target = sys.argv[2]
dest_override = sys.argv[3]
skill_filter = sys.argv[4]
dry_run = sys.argv[5] == "1"

home = Path.home()
skip_names = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
skip_suffixes = {".pyc", ".pyo"}


def should_skip(path: Path) -> bool:
    return path.name in skip_names or path.suffix in skip_suffixes


def sync_tree(src: Path, dst: Path) -> tuple[int, int]:
    """Mirror src directory into dst cleanly, pruning stale entries inside dst."""
    copied = 0
    removed = 0

    expected_dirs: set[Path] = {Path(".")}
    expected_files: set[Path] = set()

    for root, dirs, files in os.walk(src):
        dirs[:] = sorted(d for d in dirs if d not in skip_names)
        rel_root = Path(root).relative_to(src)
        for d in dirs:
            expected_dirs.add(rel_root / d)
        for f in sorted(files):
            fp = Path(root) / f
            if not should_skip(fp):
                expected_files.add(rel_root / f)

    if not dry_run:
        dst.mkdir(parents=True, exist_ok=True)
        for d in sorted(expected_dirs):
            (dst / d).mkdir(parents=True, exist_ok=True)

    # Prune stale files/dirs inside dst
    if dst.exists():
        for root, dirs, files in os.walk(dst, topdown=False):
            rel_root = Path(root).relative_to(dst)
            for f in files:
                rel_f = rel_root / f
                if rel_f not in expected_files:
                    removed += 1
                    if not dry_run:
                        (dst / rel_f).unlink()
            for d in dirs:
                rel_d = rel_root / d
                if rel_d not in expected_dirs:
                    removed += 1
                    if not dry_run:
                        shutil.rmtree(dst / rel_d)

    for rel_f in sorted(expected_files):
        copied += 1
        if not dry_run:
            target_f = dst / rel_f
            target_f.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src / rel_f, target_f)

    return copied, removed


def install_antigravity(dest: Path) -> None:
    if str(dest) in {"", "/", str(home)}:
        raise SystemExit(f"[INSTALL][ERROR] Refusing unsafe destination: {dest}")
    if not dest_override and dest.name != "ai-repo-gov":
        raise SystemExit(f"[INSTALL][ERROR] Expected destination ending with 'ai-repo-gov', got: {dest}")

    allowed_top = {"plugin.json", "README.md", "assets", "skills"}
    removed = 0
    copied = 0

    if not dry_run:
        dest.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        for child in sorted(dest.iterdir()):
            if child.name not in allowed_top:
                removed += 1
                if not dry_run:
                    if child.is_dir():
                        shutil.rmtree(child)
                    else:
                        child.unlink()

    # Copy top-level plugin.json (from .antigravity-plugin/plugin.json) and README.md
    file_pairs = [
        (repo_root / ".antigravity-plugin" / "plugin.json", dest / "plugin.json"),
        (repo_root / "README.md", dest / "README.md"),
    ]
    for src_f, dst_f in file_pairs:
        copied += 1
        if not dry_run:
            shutil.copy2(src_f, dst_f)

    for folder in ("assets", "skills"):
        c, r = sync_tree(repo_root / folder, dest / folder)
        copied += c
        removed += r

    tag = "DRY-RUN" if dry_run else "DONE"
    print(f"[INSTALL][{tag}] antigravity -> {dest} (copied {copied} files, pruned {removed} stale entries)")


def install_skills_dir(name: str, base_dest: Path) -> None:
    skills_root = repo_root / "skills"
    available = sorted(p.name for p in skills_root.iterdir() if p.is_dir() and (p / "SKILL.md").is_file())
    if skill_filter:
        if skill_filter not in available:
            raise SystemExit(
                f"[INSTALL][ERROR] Unknown skill '{skill_filter}'. Available: {', '.join(available)}"
            )
        selected = [skill_filter]
    else:
        selected = available

    total_copied = 0
    total_removed = 0
    for sk in selected:
        c, r = sync_tree(skills_root / sk, base_dest / sk)
        total_copied += c
        total_removed += r

    tag = "DRY-RUN" if dry_run else "DONE"
    print(
        f"[INSTALL][{tag}] {name} ({', '.join(selected)}) -> {base_dest} "
        f"(copied {total_copied} files, pruned {total_removed} stale entries)"
    )


targets = ["antigravity", "claude", "codex", "agents"] if target == "all" else [target]
for t in targets:
    if t == "antigravity":
        dest_dir = Path(dest_override).expanduser().resolve() if dest_override else home / ".gemini" / "config" / "plugins" / "ai-repo-gov"
        install_antigravity(dest_dir)
    elif t == "claude":
        dest_dir = Path(dest_override).expanduser().resolve() if dest_override else home / ".claude" / "skills"
        install_skills_dir("claude", dest_dir)
    elif t == "codex":
        dest_dir = Path(dest_override).expanduser().resolve() if dest_override else home / ".codex" / "skills"
        install_skills_dir("codex", dest_dir)
    elif t == "agents":
        dest_dir = Path(dest_override).expanduser().resolve() if dest_override else home / ".agents" / "skills"
        install_skills_dir("agents", dest_dir)
PY
