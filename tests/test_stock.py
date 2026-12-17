from io import BytesIO
from pathlib import Path
import secrets
import struct
import unittest
import zlib

from repair.stock import _cipher, _entry, _string


def record(size, blocks):
    pos = 57 + 16 * len(blocks)
    index = bytearray()
    for block in blocks:
        index.extend(struct.pack("<QQ", pos, pos + len(block)))
        pos += len(block)
    payload = b"".join(blocks)
    return BytesIO(struct.pack("<QQQI20si", 0, len(payload), size, 1, bytes(20), len(blocks))
                   + index + struct.pack("<BI", 0, 65536) + payload)


class StockTests(unittest.TestCase):
    def test_utf16_name_and_truncated_string(self):
        self.assertEqual(_string(BytesIO(struct.pack("<i", -2) + "图\0".encode("utf-16le"))), "图")
        with self.assertRaises(ValueError):
            _string(BytesIO(struct.pack("<i", 10) + b"x"))

    def test_uncompressed_entry_at_nonzero_offset(self):
        source = b"prefix" + struct.pack("<QQQI20sBI", 0, 5, 5, 0, bytes(20), 0, 0) + b"hello"
        self.assertEqual(_entry(BytesIO(source), 6, None), b"hello")

    def test_encrypted_payload_uses_declared_length(self):
        cipher = _cipher(secrets.token_bytes(32), Path("Sample.pak"))
        enc = cipher.encryptor()
        encrypted = enc.update(b"hello" + bytes(11)) + enc.finalize()
        header = struct.pack("<QQQI20sBI", 0, 5, 5, 0, bytes(20), 1, 0)
        self.assertEqual(_entry(BytesIO(header + encrypted), 0, cipher), b"hello")
        with self.assertRaises(ValueError):
            _entry(BytesIO(header + encrypted[:-1]), 0, cipher)

    def test_compressed_blocks_and_size_limits(self):
        blocks = [zlib.compress(b"first"), zlib.compress(b"second")]
        self.assertEqual(_entry(record(11, blocks), 0, None), b"firstsecond")
        for size in (2, 10, 12, 1 << 30):
            with self.assertRaises(ValueError):
                _entry(record(size, blocks), 0, None)
        with self.assertRaises(ValueError):
            _entry(record(11, [blocks[0], blocks[1][:-1]]), 0, None)
