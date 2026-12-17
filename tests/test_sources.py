import unittest

from repair.sources import select_sources

RESOURCE = "Game/Content/Settings/resource/resource.txt"
UFS12 = "Patch_UFS-WindowsNoEditor_12_P.pak"


def inputs():
    return {f"Patch_NonUFS-WindowsNoEditor_{n}_P.pak": {RESOURCE: n} for n in (5, 11)}


class SourceTests(unittest.TestCase):
    def test_selects_latest_previous_and_new_ui(self):
        indexes = inputs()
        path = "Game/Content/UI/Icon/Frames/a.uasset"
        new = "Game/Content/UI/Icon/Frames/b.uasset"
        texture = "Game/Content/UI/Icon/Textures/c.uexp"
        indexes["PAK_Game_UI_0-WindowsNoEditor.pak"] = {path: 1}
        indexes["Patch_UFS-WindowsNoEditor_5_P.pak"] = {path: 2}
        indexes[UFS12] = {path: 3, new: 4, texture: 5}
        indexes["mod.pak"] = {path: 99}
        result = select_sources(indexes)
        self.assertEqual(result["previous/" + path], ("Patch_UFS-WindowsNoEditor_5_P.pak", 2))
        self.assertNotIn("december/" + path, result)
        self.assertEqual(result["december/" + new], (UFS12, 4))
        self.assertEqual(result["december/" + texture], (UFS12, 5))

    def test_rejects_ambiguous_and_unsafe_inputs(self):
        indexes = inputs()
        path = "Game/Content/a"
        indexes[UFS12] = {path: 0}
        indexes["PAK_Game_A_0-WindowsNoEditor.pak"] = {path: 0}
        indexes["PAK_Game_B_0-WindowsNoEditor.pak"] = {path: 0}
        with self.assertRaises(ValueError):
            select_sources(indexes)
        indexes[UFS12] = {"Game/Content/../bad": 0}
        with self.assertRaises(ValueError):
            select_sources(indexes)


if __name__ == "__main__":
    unittest.main()
