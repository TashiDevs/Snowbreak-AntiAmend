"""Verify a generated repair PAK against its expected contents."""

import re
import subprocess
from pathlib import Path, PurePosixPath


def _valid_path(path: str) -> bool:
    if not isinstance(path, str) or not path.startswith("Game/Content/"):
        return False
    parts = path.split("/")
    return all(part not in ("", ".", "..") for part in parts) and "\\" not in path and str(PurePosixPath(path)) == path


def verify_pak(repak: Path, pak: Path, expected: dict[str, str]) -> None:
    """Raise ValueError unless the PAK has the exact expected files and hashes."""
    seen = set()
    for path, digest in expected.items():
        if not _valid_path(path) or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError(f"Invalid expected entry: {path!r}")
        if path.casefold() in seen:
            raise ValueError(f"Duplicate expected path: {path}")
        seen.add(path.casefold())

    def run(command: str) -> str:
        try:
            result = subprocess.run([str(repak), command, str(pak)], check=True, capture_output=True, text=True, encoding="utf-8")
        except (OSError, UnicodeError, subprocess.CalledProcessError) as exc:
            raise ValueError(f"repak {command} failed") from exc
        return result.stdout

    info = run("info")
    for key, value in (("mount point", "../../../"), ("version", "V11")):
        found = [line.partition(": ")[2] for line in info.splitlines() if line.startswith(key + ": ")]
        if found != [value]:
            raise ValueError(f"Invalid PAK {key}")

    actual = {}
    seen.clear()
    for line in run("hash-list").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64}) (.+)", line)
        if not match or not _valid_path(match.group(2)):
            raise ValueError(f"Malformed hash-list entry: {line!r}")
        digest, path = match.groups()
        if path.casefold() in seen:
            raise ValueError(f"Duplicate PAK path: {path}")
        seen.add(path.casefold())
        actual[path] = digest
    if actual != expected:
        raise ValueError("PAK contents or hashes do not match expected entries")
