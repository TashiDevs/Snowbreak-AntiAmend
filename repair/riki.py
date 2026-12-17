"""Apply an upstream resource-table patch to a newer game table."""

from collections import Counter


def _table(data: bytes) -> tuple[list[str], list[list[str]]]:
    try:
        lines = data.decode("utf-8-sig").splitlines()
    except UnicodeDecodeError as exc:
        raise ValueError("Table is not UTF-8") from exc
    if len(lines) < 2 or lines[1].split("\t")[:2] != ["ID", "path"]:
        raise ValueError("Invalid resource table header")
    rows = [line.split("\t") for line in lines[2:]]
    if any(len(row) < 2 or not row[0] for row in rows):
        raise ValueError("Invalid resource table row")
    return lines[:2], rows


def merge_resources(base: bytes, mod: bytes, current: bytes) -> bytes:
    """Apply only verified path changes, retaining the current table and headers.

    Conflicts and ambiguous modified IDs are errors rather than guesses.
    """
    bh, before = _table(base)
    mh, modified = _table(mod)
    ch, result = _table(current)
    if bh != mh or bh[1] != ch[1]:
        raise ValueError("Resource table headers do not match")
    if [r[0] for r in before] != [r[0] for r in modified]:
        raise ValueError("Patch source has added, removed, or reordered IDs")

    base_counts = Counter(r[0] for r in before)
    current_counts = Counter(r[0] for r in result)
    current_rows = {r[0]: r for r in result}
    for old, new in zip(before, modified):
        if old == new:
            continue
        key = old[0]
        if base_counts[key] != 1 or current_counts[key] != 1:
            raise ValueError(f"Ambiguous or missing patched ID: {key}")
        if old[:1] + old[2:] != new[:1] + new[2:]:
            raise ValueError(f"Patch changes fields other than path: {key}")
        target = current_rows[key]
        if target != old and target != new:
            raise ValueError(f"Conflicting current row: {key}")
        target[1] = new[1]

    return ("\n".join(ch + ["\t".join(row) for row in result]) + "\n").encode("utf-8")
