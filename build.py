"""Build the Windows candidate in .dist, leaving the game installation untouched."""

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

from repair.overlay import MEDIA, assemble
from repair.verify import verify_pak

VERSION = "1.0.0-rc1"
NAME = f"AntiAmend-{VERSION}-Steam-27462064"
ROOT = Path(__file__).resolve().parent
DIST = ROOT / ".dist"


def sha256(file: Path) -> str:
    with file.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def package(repak: Path, inputs: Path, work: Path) -> None:
    print("Preparing modules and verifying stock inputs", flush=True)
    source = work / "src"
    manifests = assemble(ROOT, inputs, source)
    result = work / NAME
    mods = result / "~ix"
    mods.mkdir(parents=True)
    sums = {}
    for module, expected in manifests.items():
        pak = mods / f"Patch_Xpand_AntiAmend_{module}_100_P.pak"
        print(f"Packing and checking {module} ({len(expected)} entries)", flush=True)
        args = [str(repak), "pack", "--version", "V11"]
        # The game seeks within the video streams, so keep this module uncompressed.
        if module != MEDIA:
            args.extend(["--compression", "Zlib"])
        # Parallel repak writes follow worker completion order, changing the
        # package hash even when every embedded file is identical.
        subprocess.run([*args, source / module, pak], check=True,
                       env={**os.environ, "RAYON_NUM_THREADS": "1"})
        verify_pak(repak, pak, expected)
        sums[f"~ix/{pak.name}"] = sha256(pak)

    archive = result / (NAME + ".zip")
    print("Verifying ZIP", flush=True)
    with ZipFile(archive, "x") as dest:
        for path in sums:
            pak = result / path
            # Use a fixed timestamp so rebuilding does not change the ZIP digest.
            entry = ZipInfo(path)
            entry.file_size = pak.stat().st_size
            with pak.open("rb") as src, dest.open(entry, "w") as dst:
                shutil.copyfileobj(src, dst, length=1024 * 1024)
    with ZipFile(archive) as check:
        if check.namelist() != list(sums):
            raise ValueError("ZIP verification failed")
        for path, expected_hash in sums.items():
            with check.open(path) as entry:
                if hashlib.file_digest(entry, "sha256").hexdigest() != expected_hash:
                    raise ValueError(f"ZIP entry differs from its verified PAK: {path}")
    sums[archive.name] = sha256(archive)
    lines = "".join(f"{digest}  {path}\n" for path, digest in sums.items())
    (result / "SHA256SUMS").write_text(lines, encoding="utf-8", newline="\n")
    result.rename(DIST / NAME)
    print(f"Verified package in {DIST / NAME}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repak", type=Path, required=True, help="Path to repak 0.2.3")
    locations = parser.add_mutually_exclusive_group(required=True)
    locations.add_argument("--inputs", type=Path, help="Existing extracted input directory")
    locations.add_argument("--paks", type=Path, help="Steam Game/Content/Paks folder")
    args = parser.parse_args()
    if (DIST / NAME).exists():
        parser.error(f"Move the previous output first: {DIST / NAME}")
    if not args.repak.is_file():
        parser.error("repak executable not found")
    DIST.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=DIST, prefix="build-") as temp:
        work = Path(temp)
        inputs = args.inputs
        if args.paks:
            from repair.stock import extract
            inputs = work / "inputs"
            extract(args.paks, inputs)
        package(args.repak.resolve(), inputs, work)


if __name__ == "__main__":
    main()
