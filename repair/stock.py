"""Read the subset of Windows V12 PAK entries needed by the Steam build."""

from collections import defaultdict
from getpass import getpass
import hashlib
from io import BytesIO
from pathlib import Path
import re
import struct
import zlib

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

from .sources import is_stock_name, select_sources

PATCH_HASHES = {
    "Patch_UFS-WindowsNoEditor_12_P.pak": "06174afebcf41f745c587f6b9944ae7ff623d95f",
    "Patch_NonUFS-WindowsNoEditor_12_P.pak": "d2951b05f888eb7e50fd1a0a06cc08c1c47f7817",
    "Patch_NonUFS-WindowsNoEditor_13_P.pak": "dcfafd183453240727749a93bbcda4a2815785c5",
    "Patch_ShaderPatch-WindowsNoEditor_0_P.pak": "b4f764117e3025f69e8db826309e42cd43804f44",
}
LIMIT = 64 * 1024 * 1024


def _read(stream, size: int) -> bytes:
    if not 0 <= size <= LIMIT:
        raise ValueError(f"Invalid record size {size}")
    data = stream.read(size)
    if len(data) != size:
        raise ValueError("Truncated stock file")
    return data


def _fields(stream, fmt):
    record = struct.Struct("<" + fmt)
    return record.unpack(_read(stream, record.size))


def _string(stream) -> str:
    length, = _fields(stream, "i")
    if abs(length) > 16384:
        raise ValueError("Invalid name length")
    if length < 0:
        return _read(stream, -length * 2).decode("utf-16le").rstrip("\0")
    return _read(stream, length).decode("utf-8").rstrip("\0")


def _cipher(key: bytes, pak: Path) -> Cipher:
    # V12 derives a separate key for each stock archive from its basename.
    name = hashlib.md5(pak.stem.lower().encode("ascii")).hexdigest().encode("ascii")
    enc = Cipher(algorithms.AES(key), modes.ECB()).encryptor()
    return Cipher(algorithms.AES(enc.update(name) + enc.finalize()), modes.ECB())


def _decrypt(cipher: Cipher, data: bytes) -> bytes:
    dec = cipher.decryptor()
    return dec.update(data) + dec.finalize()


def _index(pak: Path, key: bytes) -> dict[str, int]:
    with pak.open("rb") as stream:
        end = stream.seek(-204, 2) - 17
        magic, version, offset, primary_size, digest = _fields(stream, "IIQQ20s")
        if (magic, version) != (0x5A6F12E1, 12):
            raise ValueError(f"Unsupported stock format in {pak.name}")
        offset ^= 0x1C1D1E1F
        if not 0 < primary_size <= end - offset <= LIMIT:
            raise ValueError(f"Invalid index size in {pak.name}")
        stream.seek(offset)
        data = _decrypt(_cipher(key, pak), _read(stream, end - offset))
    if hashlib.sha1(data[:primary_size]).digest() != digest:
        raise ValueError(f"Wrong key or damaged index in {pak.name}")

    index = BytesIO(data)
    mount = _string(index).lstrip("./")
    count, = _fields(index, "i")
    index.seek(52, 1)
    directory, size, digest, entries_size = _fields(index, "QQ20si")
    start = index.tell()
    if not 0 <= start + entries_size <= primary_size or not offset <= directory <= end - size:
        raise ValueError(f"Invalid directory in {pak.name}")
    index.seek(directory - offset)
    names = _read(index, size)
    if hashlib.sha1(names).digest() != digest:
        raise ValueError(f"Damaged directory in {pak.name}")

    listing = BytesIO(names)
    entries = {}
    folders, = _fields(listing, "i")
    if not 0 <= folders <= 100000:
        raise ValueError("Invalid folder count")
    for _ in range(folders):
        prefix = mount + _string(listing).lstrip("/")
        files, = _fields(listing, "i")
        if not 0 <= files <= count + 50000:
            raise ValueError("Invalid file count")
        for _ in range(files):
            path = prefix + _string(listing)
            pos, = _fields(listing, "i")
            if pos < 0:  # no encoded payload for a deletion marker
                continue
            index.seek(start + pos)
            flags, = _fields(index, "I")
            if flags & 63 == 63:
                index.seek(4, 1)
            location, = _fields(index, "I")
            if index.tell() > start + entries_size or path in entries:
                raise ValueError(f"Invalid entry in {pak.name}")
            entries[path] = location ^ 0x1F1E1D1C
    return entries


def _entry(stream, offset: int, cipher: Cipher) -> bytes:
    stream.seek(offset + 8)
    packed, size, codec, _ = _fields(stream, "QQI20s")
    if codec not in (0, 1) or max(size, packed) > LIMIT:
        raise ValueError("Unsupported file header")
    blocks = []
    if codec:
        count, = _fields(stream, "i")
        if not 1 <= count <= 1050:
            raise ValueError("Invalid compression block count")
        blocks = [_fields(stream, "QQ") for _ in range(count)]
    flags, _ = _fields(stream, "BI")
    if not codec:
        pos = stream.tell() - offset
        blocks = [(pos, pos + packed)]
    out = bytearray()
    for start, end in blocks:
        stream.seek(offset + start)
        length = end - start
        if not 0 <= length <= LIMIT:
            raise ValueError("Invalid compression block length")
        if flags & 1:
            block = _decrypt(cipher, _read(stream, (length + 15) & ~15))[:length]
        else:
            block = _read(stream, length)
        if codec:
            decoder = zlib.decompressobj()
            block = decoder.decompress(block, size - len(out) + 1)
            if not decoder.eof:
                raise ValueError("Incomplete or oversized compressed block")
        out.extend(block)
        if len(out) > size:
            raise ValueError("Oversized stock entry")
    if len(out) != size:
        raise ValueError("Incorrect stock entry size")
    return bytes(out)


def extract(paks: Path, target: Path, key: bytes | None = None) -> None:
    print("Checking Steam patches for build 27462064", flush=True)
    for name, digest in PATCH_HASHES.items():
        with (paks / name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha1").hexdigest() != digest:
                raise ValueError(f"Unexpected Steam package: {name}")
    if key is None:
        key = bytes.fromhex(getpass("Local PAK key (hex): ").strip().removeprefix("0x"))
    if len(key) != 32:
        raise ValueError("Expected a 32-byte PAK key")

    print("Indexing stock files", flush=True)
    indexes = {pak.name: _index(pak, key) for pak in sorted(paks.glob("*.pak"))
               if not pak.is_symlink() and is_stock_name(pak.name)}
    sources = select_sources(indexes)
    del indexes
    by_pak = defaultdict(list)
    for path, (pak, offset) in sources.items():
        if not re.fullmatch(r"[a-z0-9]+/(?:[A-Za-z0-9_+-]+/)*[A-Za-z0-9_+-]+\.[a-z0-9]+", path):
            raise ValueError(f"Invalid output name: {path!r}")
        by_pak[pak].append((offset, path))

    print(f"Reading {len(sources)} entries from {len(by_pak)} local packages", flush=True)
    target.mkdir(parents=True, exist_ok=False)
    for name, records in by_pak.items():
        pak = paks / name
        cipher = _cipher(key, pak)
        with pak.open("rb") as stream:
            for offset, path in sorted(records):
                output = target / path
                output.parent.mkdir(exist_ok=True, parents=True)
                with output.open("xb") as file:
                    file.write(_entry(stream, offset, cipher))
