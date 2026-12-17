"""Assemble the Windows overlay from verified local inputs and the eight mod modules."""

import hashlib
from pathlib import Path

from .atlas import plan_atlases, redirect
from .riki import merge_resources

MEDIA = "Media-WindowsNoEditor"
ART = "2D-WindowsNoEditor"
MODEL = "Model-WindowsNoEditor"
MODULES = (ART, MODEL, "Basic-Universal", "Login-Universal", "House-Universal",
           "Plot-Universal", "Scene-Universal", "Riki-Universal")
RESOURCE = "Game/Content/Settings/resource/resource.txt"
MEDIA_FILES = {
    "Movies/_mp4/Windows/ar_girl018a_03.mp4",
    "Movies/_mp4/Windows/ar_girl021_03.mp4",
    "Script/House/House.lua",
    "Script/UMG/House/Mode/umg_dorm_modemain.lua",
    "Settings/gacha/gacha.txt",
    "Settings/resource/resource_amend/amend_CGSpine.txt",
    "Settings/resource/resource_amend/amend_Spine.txt",
}
# SHA-256 over sorted, lower-case relative names, NUL separators and binary
# SHA-256 digests of the 9,943 stock inputs to this build, before any edits.
STOCK_DIGEST = "ed76189adeb9d21a96f0da7c18eed3e8cebd9abb987ee749f1a42e8f2deca3b6"


def module_for(path: str) -> str | None:
    if not path.startswith("Game/Content/") or "/LevelTask/" in path:
        return None
    asset = path.removeprefix("Game/Content/")
    if asset in MEDIA_FILES:
        return MEDIA
    if asset.startswith(("UI/", "Spine/", "Plot/CgPlot/", "Cinematics/")):
        return ART
    if asset.startswith(("Characters/", "Blueprints/View/DataAsset/", "Blueprints/House/Furniture/",
                         "Effects/", "Props/")):
        return MODEL
    raise ValueError(f"Unclassified stock content: {path}")


def assemble(repo: Path, inputs: Path, output: Path) -> dict[str, dict[str, str]]:
    manifests = {module: {} for module in (*MODULES, MEDIA)}
    owners = set()

    def put(module: str, path: str, data: bytes) -> None:
        if path.casefold() in owners or not path.startswith("Game/Content/"):
            raise ValueError(f"Invalid or duplicate destination: {path}")
        owners.add(path.casefold())
        target = output / module / path
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as file:
            file.write(data)
        manifests[module][path] = hashlib.sha256(data).hexdigest()

    stock = {}

    def read(key: str) -> bytes:
        data = (inputs / key).read_bytes()
        stock[key.lower()] = hashlib.sha256(data).digest()
        return data

    for module in MODULES:
        root = repo / module / "RawAssets"
        for file in sorted(root.rglob("*")):
            if not file.is_file():
                continue
            path = file.relative_to(root).as_posix()
            data = file.read_bytes()
            if file.suffix == ".txt":
                data = data.replace(b"\r\n", b"\n")
            if path == RESOURCE:
                data = merge_resources(read("riki/5-resource.txt"), data, read("riki/11-resource.txt"))
            put(module, path, data)
    if len(owners) != 848 or not all(manifests[m] for m in MODULES):
        raise ValueError("Incomplete or unexpected upstream modules")

    previous = set()
    root = inputs / "previous"
    for file in sorted(root.rglob("*")):
        if not file.is_file():
            continue
        path = file.relative_to(root).as_posix()
        data = read("previous/" + path)
        previous.add(path.casefold())
        module = module_for(path)
        # 34 paths already have a dedicated mod override. Preserve those edits.
        if module and path.casefold() not in owners:
            put(module, path, data)

    for path, (dest, ref) in plan_atlases(inputs / "december", previous).items():
        data = read("december/" + path)
        put(ART, dest, redirect(data, ref) if path.endswith(".uasset") else data)

    digest = hashlib.sha256()
    for key in sorted(stock):
        digest.update(key.encode() + b"\0" + stock[key])
    if digest.hexdigest() != STOCK_DIGEST or len(owners) != 10750:
        raise ValueError("Stock files or mod coverage differ from Steam build 27462064")
    return manifests
