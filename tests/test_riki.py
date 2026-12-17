import unittest

from repair.riki import merge_resources


def table(*rows, marker="xxx_1", newline="\n"):
    return (newline.join([marker + "\tA", "ID\tpath", *rows]) + newline).encode()


class ResourceMergeTests(unittest.TestCase):
    def test_merge_preserves_current_additions_duplicates_and_header(self):
        base = table("1\told", "2\ta", "2\tb")
        mod = table("1\tpatched", "2\ta", "2\tb", newline="\r\n")
        current = table("1\told", "2\ta", "2\tb", "3\tnew", marker="xxx_2")
        self.assertEqual(merge_resources(base, mod, current),
                         table("1\tpatched", "2\ta", "2\tb", "3\tnew", marker="xxx_2"))

    def test_already_applied_patch_is_accepted(self):
        self.assertEqual(merge_resources(table("1\ta"), table("1\tb"), table("1\tb")), table("1\tb"))

    def test_conflict_and_missing_or_duplicate_patch_id_are_rejected(self):
        base, mod = table("1\ta"), table("1\tb")
        for current in (table("1\tc"), table("2\ta"), table("1\ta", "1\ta")):
            with self.subTest(current=current), self.assertRaises(ValueError):
                merge_resources(base, mod, current)
        with self.assertRaises(ValueError):
            merge_resources(table("1\ta", "1\tb"), table("1\tc", "1\tb"), table("1\ta", "1\tb"))

    def test_rejects_altered_patch_structure_and_other_columns(self):
        for base, mod in ((table("1\ta"), table("1\ta", "2\tb")),
                          (table("1\ta\tx"), table("1\tb\ty")),
                          (table("1\ta"), table("1\tb", marker="xxx_2"))):
            with self.subTest(mod=mod), self.assertRaises(ValueError):
                merge_resources(base, mod, base)


if __name__ == "__main__":
    unittest.main()
