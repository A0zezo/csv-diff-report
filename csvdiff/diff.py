"""Compare two CSV files row by row, using a key column, and report what changed.

Row order does not matter: rows are matched on the key, so a file that was sorted differently shows no
changes. For a matched row the report keeps field-level differences, which is what makes the output
useful for a review rather than just a row count.
"""
from __future__ import annotations

import csv
import io


class CSVError(ValueError):
    pass


def read_rows(source, key: str) -> dict[str, dict]:
    """Read CSV text (or a file object) into {key: row}. Raises on a missing or duplicate key."""
    if hasattr(source, "read"):
        text = source.read()
    elif isinstance(source, str):
        text = source
    else:
        raise TypeError("source must be CSV text or a file object")
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames is None:
        raise CSVError("CSV has no header row")
    if key not in reader.fieldnames:
        raise CSVError(f"key column {key!r} is not in the header: {reader.fieldnames}")
    rows: dict[str, dict] = {}
    for line_number, row in enumerate(reader, start=2):
        identifier = (row.get(key) or "").strip()
        if not identifier:
            raise CSVError(f"row {line_number} has no value for the key column {key!r}")
        if identifier in rows:
            raise CSVError(f"duplicate key {identifier!r} on row {line_number}")
        rows[identifier] = {name: (value or "") for name, value in row.items() if name is not None}
    return rows


def diff(old_source, new_source, key: str = "id") -> dict:
    """Return added, removed, changed and unchanged counts between two CSV documents."""
    old_rows = read_rows(old_source, key)
    new_rows = read_rows(new_source, key)
    added = sorted(set(new_rows) - set(old_rows))
    removed = sorted(set(old_rows) - set(new_rows))
    changed = []
    unchanged = 0
    for identifier in sorted(set(old_rows) & set(new_rows)):
        before, after = old_rows[identifier], new_rows[identifier]
        fields = {}
        for name in sorted(set(before) | set(after)):
            if before.get(name, "") != after.get(name, ""):
                fields[name] = (before.get(name, ""), after.get(name, ""))
        if fields:
            changed.append({"key": identifier, "fields": fields})
        else:
            unchanged += 1
    return {
        "added": [new_rows[identifier] for identifier in added],
        "removed": [old_rows[identifier] for identifier in removed],
        "changed": changed,
        "unchanged": unchanged,
    }


def render(report: dict) -> str:
    lines = [
        f"added: {len(report['added'])}",
        f"removed: {len(report['removed'])}",
        f"changed: {len(report['changed'])}",
        f"unchanged: {report['unchanged']}",
    ]
    for row in report["added"]:
        lines.append(f"  + {row.get('id', '?')}")
    for row in report["removed"]:
        lines.append(f"  - {row.get('id', '?')}")
    for entry in report["changed"]:
        fields = ", ".join(f"{name}: {before!r} -> {after!r}"
                           for name, (before, after) in entry["fields"].items())
        lines.append(f"  ~ {entry['key']}: {fields}")
    return "\n".join(lines)
