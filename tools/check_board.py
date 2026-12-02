#!/usr/bin/env python3
"""Check the shared task board in TASKS.md.

The board is the source of truth for planned work, so it has to stay
machine-checkable as tasks are added. This script validates the
"## Active tasks" table:

- the table has the expected header and a separator row;
- every task row has one cell per column (an unescaped "|" inside a cell
  splits it, so the row ends up with too many cells);
- every task has a name, an owner, a status, a scope and acceptance criteria;
- owners are ChatGPT, Freemilk, Repository owner, or a "+" combination;
- statuses are the ones defined under "## Status definitions";
- task names are unique.

Usage:
    python3 tools/check_board.py [TASKS.md]

Exit codes: 0 the board is valid, 1 problems found, 2 the board could not be
checked (unreadable file, missing section or table).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

DEFAULT_BOARD = Path("TASKS.md")
TASKS_HEADING = "## Active tasks"
STATUS_HEADING = "## Status definitions"
COLUMNS = ("Task", "Owner", "Status", "Files / scope", "Acceptance criteria")
OWNERS = ("ChatGPT", "Freemilk", "Repository owner")

STATUS_PATTERN = re.compile(r"\*\*(.+?)\*\*")
SEPARATOR_CELL = re.compile(r"^:?-+:?$")
HEADING = re.compile(r"^\s{0,3}#{2,6}\s")


def normalize(text: str) -> str:
    """Compare text ignoring case and runs of whitespace."""
    return " ".join(text.split()).casefold()


def section_bounds(lines: list[str], heading: str):
    """Return the first and last line index (exclusive) of a section."""
    start = None
    for index, line in enumerate(lines):
        if start is None:
            if normalize(line) == normalize(heading):
                start = index + 1
            continue
        if HEADING.match(line):
            return start, index
    if start is None:
        return None, None
    return start, len(lines)


def defined_statuses(lines: list[str], start: int, end: int) -> list[str]:
    """Return the bolded statuses listed under the status definitions."""
    statuses = []
    for line in lines[start:end]:
        for match in STATUS_PATTERN.findall(line):
            name = match.strip()
            if name and name not in statuses:
                statuses.append(name)
    return statuses


def table_rows(lines: list[str], start: int, end: int):
    """Return (line number, row text) for the first table in a section."""
    rows = []
    for index in range(start, end):
        line = lines[index]
        if line.strip().startswith("|"):
            rows.append((index + 1, line))
        elif rows:
            break
    return rows


def split_cells(row: str) -> list[str]:
    """Split a table row into cells, keeping a "\\|" as a literal pipe."""
    text = row.strip()
    if text.startswith("|"):
        text = text[1:]
    cells: list[str] = []
    current: list[str] = []
    index = 0
    while index < len(text):
        char = text[index]
        if char == "\\" and index + 1 < len(text) and text[index + 1] == "|":
            current.append("|")
            index += 2
            continue
        if char == "|":
            cells.append("".join(current).strip())
            current = []
        else:
            current.append(char)
        index += 1
    tail = "".join(current).strip()
    if tail:
        cells.append(tail)
    return cells


def owner_messages(owner: str) -> list[str]:
    """Report owners that are not a known name or a "+" combination of them."""
    parts = [part.strip() for part in owner.split("+")]
    messages = []
    if any(not part for part in parts):
        messages.append(f"owner {owner!r} has an empty part next to '+'")
    known = {normalize(name) for name in OWNERS}
    unknown = [part for part in parts if part and normalize(part) not in known]
    if unknown:
        names = ", ".join(repr(part) for part in unknown)
        messages.append(
            f"unknown owner {names}; use ChatGPT, Freemilk, Repository owner, "
            "or a '+' combination of them"
        )
    return messages


def check(text: str):
    """Return (problems, fatal): problems as (line number, message) pairs."""
    lines = text.splitlines()

    status_start, status_end = section_bounds(lines, STATUS_HEADING)
    if status_start is None:
        return [], f'missing the "{STATUS_HEADING}" section'
    statuses = defined_statuses(lines, status_start, status_end)
    if not statuses:
        return [], f'no statuses defined under "{STATUS_HEADING}"'

    tasks_start, tasks_end = section_bounds(lines, TASKS_HEADING)
    if tasks_start is None:
        return [], f'missing the "{TASKS_HEADING}" section'

    rows = table_rows(lines, tasks_start, tasks_end)
    if len(rows) < 2:
        return [], f'no table with a header and separator under "{TASKS_HEADING}"'

    problems = []

    header_line, header_row = rows[0]
    header = split_cells(header_row)
    if [normalize(cell) for cell in header] != [normalize(cell) for cell in COLUMNS]:
        problems.append((header_line, f"the header must be | {' | '.join(COLUMNS)} |"))

    separator_line, separator_row = rows[1]
    separator = split_cells(separator_row)
    if (
        len(separator) != len(COLUMNS)
        or not all(SEPARATOR_CELL.match(cell) for cell in separator)
    ):
        problems.append(
            (separator_line, "the separator row must be |---|---|---|---|---|")
        )

    known_statuses = {normalize(name): name for name in statuses}
    seen_tasks: dict[str, int] = {}

    for line_number, row in rows[2:]:
        cells = split_cells(row)
        if len(cells) != len(COLUMNS):
            hint = (
                " (an unescaped | inside a cell splits it)"
                if len(cells) > len(COLUMNS)
                else ""
            )
            problems.append(
                (
                    line_number,
                    f"the row has {len(cells)} cells, expected {len(COLUMNS)}{hint}",
                )
            )
            continue

        task, owner, status, scope, criteria = cells
        fields = (
            ("Task", task),
            ("Owner", owner),
            ("Status", status),
            ("Files / scope", scope),
            ("Acceptance criteria", criteria),
        )
        for field, value in fields:
            if not value:
                problems.append((line_number, f"{field} is empty"))

        if task:
            key = normalize(task)
            if key in seen_tasks:
                problems.append(
                    (
                        line_number,
                        f"duplicate task {task!r}, already listed on line {seen_tasks[key]}",
                    )
                )
            else:
                seen_tasks[key] = line_number

        if owner:
            for message in owner_messages(owner):
                problems.append((line_number, message))

        if status:
            defined = known_statuses.get(normalize(status))
            if defined is None:
                problems.append(
                    (
                        line_number,
                        f"unknown status {status!r}; use one of {', '.join(statuses)}",
                    )
                )
            elif defined != status:
                problems.append(
                    (line_number, f"status {status!r} must be spelled {defined!r}")
                )

    return problems, None


def main(argv: list[str]) -> int:
    path = Path(argv[1]) if len(argv) > 1 else DEFAULT_BOARD
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        print(f"{path}: error: cannot read the board: {error}", file=sys.stderr)
        return 2

    problems, fatal = check(text)
    if fatal:
        print(f"{path}: error: {fatal}", file=sys.stderr)
        return 2

    for line_number, message in problems:
        print(f"{path}:{line_number}: error: {message}")
    if problems:
        count = len(problems)
        word = "problem" if count == 1 else "problems"
        print(f"\n{count} {word} found; fix the rows above.", file=sys.stderr)
        return 1

    print(f"{path}: the task board is valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
