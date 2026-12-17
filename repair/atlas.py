"""Keep newly introduced sprite frames paired with their December textures."""

import re
import struct
import zlib
from pathlib import Path

TEXTURE = re.compile(rb"/Game/[A-Za-z0-9_/.+-]+/Textures/[A-Za-z0-9_+-]+")


def _crc_entry(index: int) -> int:
    crc = index << 24
    for _ in range(8):
        crc = ((crc << 1) ^ (0x04C11DB7 if crc & 0x80000000 else 0)) & 0xFFFFFFFF
    return crc


_CRC_TABLE = [_crc_entry(i) for i in range(256)]


def _name_entry(name: str) -> bytes:
    # UE4's legacy case-insensitive CRC and case-sensitive string CRC.
    legacy = 0
    for byte in name.upper().encode("ascii"):
        legacy = (legacy >> 8) ^ _CRC_TABLE[(legacy ^ byte) & 255]
    case = zlib.crc32(name.encode("utf-32le"))
    return (struct.pack("<i", len(name) + 1) + name.encode("ascii") + b"\0"
            + struct.pack("<HH", legacy & 65535, case & 65535))


def redirect(header: bytes, old: str) -> bytes:
    """Replace one complete name-table record without shifting UE package offsets."""
    new = old.replace("/Textures/", "/AAExtras/")
    if old == new or header.count(_name_entry(old)) != 1 or header.count(old.encode("ascii")) != 1:
        raise ValueError(f"Unexpected texture reference in package header: {old}")
    return header.replace(_name_entry(old), _name_entry(new))


def plan_atlases(root: Path, previous: set[str]) -> dict[str, tuple[str, str]]:
    """Map original paths to (destination, atlas reference) for each affected pair."""
    result = {}
    textures = set()
    for header in sorted((root / "Game/Content/UI").rglob("Frames/*.uasset")):
        path = header.relative_to(root).as_posix()
        if path.casefold() in previous:
            continue
        refs = TEXTURE.findall(header.read_bytes())
        if len(refs) != 1:
            raise ValueError(f"Expected a single texture import in {path}")
        ref = refs[0].decode("ascii")
        if ".." in ref or "//" in ref or not ref.startswith("/Game/UI/"):
            raise ValueError(f"Invalid atlas reference in {path}")
        textures.add(ref)
        result[path] = (path, ref)
        export = path.removesuffix(".uasset") + ".uexp"
        result[export] = (export, ref)

    for ref in sorted(textures):
        for ext in (".uasset", ".uexp"):
            path = "Game/Content/" + ref.removeprefix("/Game/") + ext
            if path.casefold() not in previous:
                raise ValueError(f"Missing original texture: {path}")
            result[path] = (path.replace("/Textures/", "/AAExtras/"), ref)
    return result
