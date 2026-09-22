from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from datetime import UTC, date, datetime, time
from pathlib import Path

FENCE_RE = re.compile(r"^(?P<indent>\s*)(?P<fence>`{3,}|~{3,})")
STAMP_PATTERN = r"(?P<stamp>\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2})?(?:Z|[+-]\d{2}:\d{2})?)?)"
SEPARATOR_PATTERN = r"(?P<separator>—|\|)"


@dataclass(frozen=True)
class LogBlock:
    record_date: date
    sort_key: tuple[int, int, int, int, int]
    original_index: int
    lines: tuple[str, ...]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Reorder markdown log record blocks into reverse chronological order "
            "without disturbing the preamble."
        )
    )
    parser.add_argument("files", nargs="+", help="Markdown log files to reorder.")
    parser.add_argument(
        "--entry-level",
        type=int,
        default=2,
        help="Heading level used by dated log blocks. Default: 2.",
    )
    parser.add_argument(
        "--reverse-same-date",
        action="store_true",
        help="Reverse entries with equal timestamps, or equal dates for date-only headings.",
    )
    parser.add_argument(
        "--repair-inline-headings",
        action="store_true",
        help="Insert a newline before any accidentally merged dated heading on the same line.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit non-zero if any file would be rewritten.",
    )
    return parser.parse_args()


def compile_heading_patterns(entry_level: int) -> tuple[re.Pattern[str], re.Pattern[str]]:
    base = rf"#{{{entry_level}}}\s+{STAMP_PATTERN}\s+{SEPARATOR_PATTERN}\s+(?P<title>.+?)\s*$"
    line_pattern = re.compile(rf"^{base}")
    inline_pattern = re.compile(rf"(?<=[^\n])(?P<heading>{base})", re.MULTILINE)
    return line_pattern, inline_pattern


def parse_sort_datetime(stamp: str) -> tuple[date, tuple[int, int, int, int, int]]:
    if len(stamp) == 10:
        parsed_date = date.fromisoformat(stamp)
        midnight = datetime.combine(parsed_date, time.min)
        return parsed_date, (
            midnight.toordinal(),
            midnight.hour,
            midnight.minute,
            midnight.second,
            midnight.microsecond,
        )

    normalized = stamp.replace("Z", "+00:00")
    parsed_datetime = datetime.fromisoformat(normalized)
    if parsed_datetime.tzinfo is not None:
        parsed_datetime = parsed_datetime.astimezone(UTC).replace(tzinfo=None)
    return parsed_datetime.date(), (
        parsed_datetime.toordinal(),
        parsed_datetime.hour,
        parsed_datetime.minute,
        parsed_datetime.second,
        parsed_datetime.microsecond,
    )


def split_blocks(text: str, entry_level: int, repair_inline: bool) -> tuple[list[str], list[LogBlock]]:
    line_pattern, inline_pattern = compile_heading_patterns(entry_level)
    if repair_inline:
        text = inline_pattern.sub(r"\n\g<heading>", text)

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

        if fence is None and line_pattern.match(line):
            starts.append(index)

    if not starts:
        raise ValueError("No dated record headings found.")

    preamble = lines[: starts[0]]
    blocks: list[LogBlock] = []

    for block_index, start in enumerate(starts):
        end = starts[block_index + 1] if block_index + 1 < len(starts) else len(lines)
        block_lines = tuple(lines[start:end])
        match = line_pattern.match(block_lines[0])
        if match is None:
            raise ValueError(f"Malformed dated heading: {block_lines[0].rstrip()}")
        record_date, sort_key = parse_sort_datetime(match.group("stamp"))
        blocks.append(
            LogBlock(
                record_date=record_date,
                sort_key=sort_key,
                original_index=block_index,
                lines=block_lines,
            )
        )

    return preamble, blocks


def reorder_text(
    text: str,
    entry_level: int,
    reverse_same_date: bool,
    repair_inline: bool,
) -> tuple[str, int]:
    preamble, blocks = split_blocks(text, entry_level=entry_level, repair_inline=repair_inline)

    if reverse_same_date:
        ordered_blocks = sorted(
            blocks,
            key=lambda block: (block.sort_key, block.original_index),
            reverse=True,
        )
    else:
        ordered_blocks = sorted(
            blocks,
            key=lambda block: (block.sort_key, -block.original_index),
            reverse=True,
        )

    rendered_blocks = []
    for block in ordered_blocks:
        block_text = "".join(block.lines).rstrip("\n") + "\n\n"
        rendered_blocks.append(block_text)

    if preamble:
        reordered_text = "".join(preamble).rstrip("\n") + "\n\n" + "".join(rendered_blocks)
    else:
        reordered_text = "".join(rendered_blocks)

    return reordered_text.rstrip("\n") + "\n", len(blocks)


def rewrite_file(
    path: Path,
    entry_level: int,
    reverse_same_date: bool,
    repair_inline: bool,
    check_only: bool,
) -> bool:
    original_text = path.read_text(encoding="utf-8")
    reordered_text, block_count = reorder_text(
        original_text,
        entry_level=entry_level,
        reverse_same_date=reverse_same_date,
        repair_inline=repair_inline,
    )
    changed = reordered_text != original_text

    if check_only:
        status = "needs reorder" if changed else "ok"
        print(f"[{status}] {path} ({block_count} record blocks)")
        return changed

    if changed:
        path.write_text(reordered_text, encoding="utf-8")
        print(f"[reordered] {path} ({block_count} record blocks)")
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
            reverse_same_date=args.reverse_same_date,
            repair_inline=args.repair_inline_headings,
            check_only=args.check,
        )
        any_changed = any_changed or changed

    if args.check and any_changed:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())