import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

from repair.verify import verify_pak


PATH = "Game/Content/Test/a.uasset"
DIGEST = "a" * 64
INFO = "mount point: ../../../\nversion: V11\n"


class VerifyTests(unittest.TestCase):
    def verify(self, listing, info=INFO, expected=None):
        outputs = [subprocess.CompletedProcess([], 0, info, ""),
                   subprocess.CompletedProcess([], 0, listing, "")]
        with patch("repair.verify.subprocess.run", side_effect=outputs):
            verify_pak(Path("repak"), Path("test.pak"), {PATH: DIGEST} if expected is None else expected)

    def test_exact_contents(self):
        self.verify(f"{DIGEST} {PATH}\n")

    def test_rejects_mismatch_missing_extra_and_malformed(self):
        for listing in ("", f"{'b' * 64} {PATH}\n", f"{DIGEST} {PATH}\n{DIGEST} Game/Content/extra\n",
                        f"{DIGEST} {PATH}\n{DIGEST} {PATH.upper()}\n", "bad line\n",
                        f"{DIGEST} Game/Content/../bad\n"):
            with self.subTest(listing=listing), self.assertRaises(ValueError):
                self.verify(listing)

    def test_rejects_bad_metadata(self):
        for info in (INFO.replace("V11", "V8B"), INFO.replace("../../../", "../"), INFO + "version: V11\n"):
            with self.subTest(info=info), self.assertRaises(ValueError):
                self.verify(f"{DIGEST} {PATH}\n", info)

    def test_rejects_invalid_expected(self):
        for expected in ({PATH: "A" * 64}, {"Game/Content/../bad": DIGEST},
                         {PATH: DIGEST, PATH.lower(): DIGEST}):
            with self.subTest(expected=expected), self.assertRaises(ValueError):
                self.verify("", expected=expected)

    def test_repak_failure(self):
        with patch("repair.verify.subprocess.run", side_effect=subprocess.CalledProcessError(1, "repak")):
            with self.assertRaises(ValueError):
                verify_pak(Path("repak"), Path("test.pak"), {PATH: DIGEST})


if __name__ == "__main__":
    unittest.main()
