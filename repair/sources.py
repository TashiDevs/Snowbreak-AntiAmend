"""Select stock entries needed to assemble the compatibility patch."""

import re

_PATCH = re.compile(r"Patch_(UFS|NonUFS)-WindowsNoEditor_(\d+)_P\.pak\Z")
_BASE = re.compile(r"(?:PAK|APP|App)_[A-Za-z0-9_]+-WindowsNoEditor\.pak\Z")
_RESOURCE = "Game/Content/Settings/resource/resource.txt"


def is_stock_name(name: str) -> bool:
    return bool(_PATCH.fullmatch(name) or _BASE.fullmatch(name))


def select_sources(indexes: dict[str, dict[str, int]]) -> dict[str, tuple[str, int]]:
    # Stock archives contain hundreds of thousands of unrelated entries.
    # Keep provider candidates only for paths that patch 12 actually changed.
    targets = {path for kind in ("UFS", "NonUFS")
               for path in indexes.get(f"Patch_{kind}-WindowsNoEditor_12_P.pak", {})}
    providers: dict[str, list[tuple[int, str, int]]] = {}
    patches: dict[str, dict[str, int]] = {}
    for pak, entries in indexes.items():
        match = _PATCH.fullmatch(pak)
        if not match and not _BASE.fullmatch(pak):
            continue
        rank = int(match.group(2)) + 1 if match else 0
        if match and int(match.group(2)) == 12:
            patches[match.group(1)] = entries
        for path, offset in entries.items():
            if (not path or "\\" in path or ":" in path or any(ord(c) < 32 for c in path) or
                    any(part in ("", ".", "..") for part in path.split("/")) or
                    not isinstance(offset, int) or isinstance(offset, bool) or offset < 0):
                raise ValueError(f"Unsafe path or offset in {pak}: {path!r}")
            if path in targets and path.startswith("Game/Content/") and rank <= 12:
                providers.setdefault(path, []).append((rank, pak, offset))

    result: dict[str, tuple[str, int]] = {}
    for kind in ("UFS", "NonUFS"):
        for path in patches.get(kind, {}):
            if not path.startswith("Game/Content/"):
                continue
            choices = providers.get(path, [])
            if choices:
                best = max(item[0] for item in choices)
                winners = [item for item in choices if item[0] == best]
                if len(winners) != 1:
                    raise ValueError(f"Ambiguous stock providers: {path}")
                _, pak, offset = winners[0]
                result["previous/" + path] = (pak, offset)
            if (kind == "UFS" and path.startswith("Game/Content/UI/") and
                    path.endswith((".uasset", ".uexp")) and
                    ("/Textures/" in path or ("/Frames/" in path and not choices))):
                result["december/" + path] = ("Patch_UFS-WindowsNoEditor_12_P.pak", patches[kind][path])

    for version in (5, 11):
        pak = f"Patch_NonUFS-WindowsNoEditor_{version}_P.pak"
        if pak not in indexes or _RESOURCE not in indexes[pak]:
            raise ValueError(f"Missing resource table in {pak}")
        result[f"riki/{version}-resource.txt"] = (pak, indexes[pak][_RESOURCE])
    return result
