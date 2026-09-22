from __future__ import annotations

import argparse
import re
from pathlib import Path

STAMP_PATTERN = r"(?P<stamp>\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2})?(?:Z|[+-]\d{2}:\d{2})?)?)"
SEPARATOR_PATTERN = r"(?P<separator>—|\|)"
DATE_HEADING_RE = re.compile(
    rf"^(?P<indent>\s*)#{{1,6}}\s+{STAMP_PATTERN}\s+{SEPARATOR_PATTERN}\s+(?P<title>.+?)\s*$"
)
ANY_HEADING_RE = re.compile(r"^(?P<indent>\s*)#{1,6}\s+(?P<title>.+?)\s*$")
FENCE_RE = re.compile(r"^(?P<indent>\s*)(?P<fence>`{3,}|~{3,})")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Normalize markdown log heading levels while preserving the preamble "
            "and dated block boundaries."
        )
    )
    parser.add_argument("files", nargs="+", help="Markdown log files to normalize.")
    parser.add_argument(
        "--entry-level",
        type=int,
        default=2,
        help="Heading level for top-level dated log blocks. Default: 2.",
    )
    parser.add_argument(
        "--body-level",
        type=int,
        default=3,
        help="Heading level for in-block subheadings. Default: 3.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit non-zero if any file would be rewritten.",
    )
    return parser.parse_args()


def split_blocks(text: str) -> tuple[list[str], list[list[str]]]:
    lines = text.splitlines(keepends=True)
    starts: list[int] = []
    fence: str | None = None

    for index, line in enumerate(lines):
        fence_match = FENCE_RE.match(line)
        if fence_match is not None:
            marker = fence_match.group("fence")
            if fence is None:
                fence = marker[0]
            elif marker[0] == fence[0]:
                fence = None

        if fence is None and DATE_HEADING_RE.match(line):
            starts.append(index)

    if not starts:
        raise ValueError("No dated record headings found.")

    preamble = lines[: starts[0]]
    blocks: list[list[str]] = []

    for block_index, start in enumerate(starts):
        end = starts[block_index + 1] if block_index + 1 < len(starts) else len(lines)
        blocks.append(lines[start:end])

    return preamble, blocks


def normalize_block(block_lines: list[str], entry_level: int, body_level: int) -> str:
    first_match = DATE_HEADING_RE.match(block_lines[0])
    if first_match is None:
        raise ValueError(f"Malformed dated heading: {block_lines[0].rstrip()}")

    normalized_lines = [
        f"{'#' * entry_level} {first_match.group('stamp')} {first_match.group('separator')} {first_match.group('title')}\n"
    ]
    fence: str | None = None

    for line in block_lines[1:]:
        fence_match = FENCE_RE.match(line)
        if fence_match is not None:
            marker = fence_match.group("fence")
            if fence is None:
                fence = marker[0]
            elif marker[0] == fence[0]:
                fence = None
            normalized_lines.append(line)
            continue

        if fence is None:
            heading_match = ANY_HEADING_RE.match(line)
            if heading_match is not None:
                normalized_lines.append(
                    f"{'#' * body_level} {heading_match.group('title')}\n"
                )
                continue

        normalized_lines.append(line)

    return "".join(normalized_lines).rstrip("\n") + "\n\n"


def normalize_text(text: str, entry_level: int, body_level: int) -> tuple[str, int]:
    preamble, blocks = split_blocks(text)
    normalized_blocks = [normalize_block(block, entry_level, body_level) for block in blocks]

    if preamble:
        normalized_text = "".join(preamble).rstrip("\n") + "\n\n" + "".join(normalized_blocks)
    else:
        normalized_text = "".join(normalized_blocks)

    return normalized_text.rstrip("\n") + "\n", len(blocks)


def rewrite_file(path: Path, entry_level: int, body_level: int, check_only: bool) -> bool:
    original_text = path.read_text(encoding="utf-8")
    normalized_text, block_count = normalize_text(original_text, entry_level, body_level)
    changed = normalized_text != original_text

    if check_only:
        status = "needs normalization" if changed else "ok"
        print(f"[{status}] {path} ({block_count} record blocks)")
        return changed

    if changed:
        path.write_text(normalized_text, encoding="utf-8")
        print(f"[normalized] {path} ({block_count} record blocks)")
    else:
        print(f"[unchanged] {path} ({block_count} record blocks)")
    return changed


def main() -> int:
    args = parse_args()
    any_changed = False

    for file_name in args.files:
        changed = rewrite_file(
            Path(file_name),
            entry_level=args.entry_level,
            body_level=args.body_level,
            check_only=args.check,
        )
        any_changed = any_changed or changed

    if args.check and any_changed:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())