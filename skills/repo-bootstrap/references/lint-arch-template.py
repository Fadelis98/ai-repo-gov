#!/usr/bin/env python3
"""Starter template for an AI-native architecture linter (`scripts/lint_arch.py`).

Customize ALLOWED_DEPS, SOURCE_EXTS, and domain-specific rules for the target stack.
Every new rule MUST be registered in ALL_RULES and verified inside run_self_test().
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import sys
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

ALL_RULES = ["DOC001", "DOC002", "CMT001", "FILE001"]
SKIP_DIRS = {".git", "target", "node_modules", "dist", "build", ".venv", "__pycache__"}
SOURCE_EXTS = {".rs", ".ts", ".tsx", ".py", ".go"}

AGENTS_WARN_LINES = 120
AGENTS_ERROR_LINES = 160
FILE_WARN_LINES = 500
FILE_ERROR_LINES = 800

RE_CRUTCH = re.compile(
    r"(?:(?://|#)\s*(?:do not remove|don't remove|hack\b|workaround\b|temporary fix\b)|#\[allow\(|@ts-ignore|eslint-disable)",
    re.IGNORECASE,
)
RE_ALLOW = re.compile(r"lint-allow:([A-Z0-9,]+)(.*)")
RE_KV = re.compile(r"(reason|expires|approved-by)=([^\s;]+|\"[^\"]+\")")


@dataclass
class Finding:
    severity: str
    rule_id: str
    path: str
    line: int
    why: str
    fix: str
    ref: str

    def format_human(self) -> str:
        loc = f"{self.path}:{self.line}" if self.line > 0 else self.path
        return (
            f"[ARCH][{self.severity}] {self.rule_id} {loc}\n"
            f"  Why: {self.why}\n"
            f"  Fix: {self.fix}\n"
            f"  Ref: {self.ref}"
        )


def iter_files(root: Path) -> Iterable[Path]:
    for dp, dns, fns in os.walk(root):
        dns[:] = sorted(d for d in dns if d not in SKIP_DIRS)
        for fn in sorted(fns):
            yield Path(dp) / fn


def parse_allow(line: str, rel: str, ln: int, today: datetime.date, out: list[Finding]) -> set[str]:
    m = RE_ALLOW.search(line)
    if not m:
        return set()
    rules = {r.strip() for r in m.group(1).split(",") if r.strip()}
    kvs = {k: v.strip('"') for k, v in RE_KV.findall(m.group(2))}
    missing = [k for k in ("reason", "expires", "approved-by") if k not in kvs]
    if missing:
        out.append(Finding("ERROR", "DOC002", rel, ln, f"lint-allow missing: {', '.join(missing)}.",
                           'Use `lint-allow:<RULE> reason="..." expires=YYYY-MM-DD approved-by=<handle>`.', "AGENTS.md (DOC002)"))
        return set()
    try:
        exp = datetime.date.fromisoformat(kvs["expires"])
    except ValueError:
        out.append(Finding("ERROR", "DOC002", rel, ln, f"Invalid expiry `{kvs['expires']}`.",
                           "Use ISO format `expires=YYYY-MM-DD`.", "AGENTS.md (DOC002)"))
        return set()
    if exp < today:
        out.append(Finding("ERROR", "DOC002", rel, ln, f"lint-allow expired on {exp.isoformat()}.",
                           "Fix the underlying violation or renew with explicit human approval.", "AGENTS.md (DOC002)"))
        return set()
    return rules


def run_lint(root: Path, today: datetime.date | None = None) -> list[Finding]:
    today = today or datetime.date.today()
    findings: list[Finding] = []
    for fpath in iter_files(root):
        rel = fpath.relative_to(root).as_posix()
        try:
            lines = fpath.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError):
            continue

        if rel == "AGENTS.md":
            n = len(lines)
            if n > AGENTS_ERROR_LINES:
                findings.append(Finding("ERROR", "DOC001", rel, n, f"AGENTS.md has {n} lines (limit {AGENTS_ERROR_LINES}).",
                                        "Promote prose rules into types or lint_arch.py and delete redundant text.", "AGENTS.md (DOC001)"))
            elif n > AGENTS_WARN_LINES:
                findings.append(Finding("WARN", "DOC001", rel, n, f"AGENTS.md has {n} lines (soft limit {AGENTS_WARN_LINES}).",
                                        "Trim prose or convert repeated instructions into lint rules.", "AGENTS.md (DOC001)"))

        sup_map: dict[int, set[str]] = {}
        if rel != "scripts/lint_arch.py":
            for i, l in enumerate(lines, 1):
                if "lint-allow:" in l:
                    allowed = parse_allow(l, rel, i, today, findings)
                    if allowed:
                        sup_map.setdefault(i, set()).update(allowed)
                        sup_map.setdefault(i + 1, set()).update(allowed)

        if fpath.suffix.lower() in SOURCE_EXTS and rel != "scripts/lint_arch.py":
            n = len(lines)
            if n > FILE_ERROR_LINES:
                findings.append(Finding("ERROR", "FILE001", rel, n, f"Module has {n} lines (limit {FILE_ERROR_LINES}).",
                                        f"Split `{rel}` into cohesive submodules.", "AGENTS.md (FILE001)"))
            elif n > FILE_WARN_LINES:
                findings.append(Finding("WARN", "FILE001", rel, n, f"Module has {n} lines (soft limit {FILE_WARN_LINES}).",
                                        f"Consider splitting `{rel}` before reaching {FILE_ERROR_LINES} lines.", "AGENTS.md (FILE001)"))
            for i, l in enumerate(lines, 1):
                if "CMT001" not in sup_map.get(i, set()) and RE_CRUTCH.search(l):
                    findings.append(Finding("ERROR", "CMT001", rel, i, "Crutch comment or unapproved lint suppression detected.",
                                            "Encode invariant as type/assert/test, or attach structured `lint-allow:CMT001`.", "AGENTS.md (CMT001)"))
    return findings


def run_self_test() -> int:
    today = datetime.date(2026, 11, 24)
    with tempfile.TemporaryDirectory(prefix="repo-lint-selftest-") as tmp:
        root = Path(tmp)
        (root / "AGENTS.md").write_text("# Clean\n", encoding="utf-8")
        if run_lint(root, today=today):
            print("SELF-TEST FAIL: clean fixture produced findings", file=sys.stderr)
            return 1
        (root / "AGENTS.md").write_text("x\n" * (AGENTS_ERROR_LINES + 5), encoding="utf-8")
        (root / "expired.md").write_text('# lint-allow:CMT001 reason="old" expires=2025-01-01 approved-by=dev\n', encoding="utf-8")
        (root / "bad.rs").write_text("// do not remove hack\n" + "fn f() {}\n" * (FILE_ERROR_LINES + 2), encoding="utf-8")
        found = {f.rule_id for f in run_lint(root, today=today) if f.severity == "ERROR"}
        missing = sorted(set(ALL_RULES) - found)
        if missing:
            print(f"SELF-TEST FAIL: rules did not fire: {missing}", file=sys.stderr)
            return 1
        print(json.dumps({"self_test": "PASS", "rules_verified": sorted(found)}, indent=2))
        return 0


def main() -> int:
    ap = argparse.ArgumentParser(prog="lint-arch.sh")
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    findings = run_lint(args.root.resolve())
    errors = [f for f in findings if f.severity == "ERROR"]
    warns = [f for f in findings if f.severity == "WARN"]
    if args.json:
        print(json.dumps({"ok": not errors, "error_count": len(errors), "warn_count": len(warns),
                          "rules_checked": ALL_RULES, "findings": [asdict(f) for f in findings]}, indent=2))
    else:
        for f in findings:
            print(f.format_human() + "\n")
        print(f"[ARCH][{'PASS' if not errors else 'FAIL'}] {len(errors)} error(s), {len(warns)} warning(s).")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
