from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from repair.atlas import plan_atlases, redirect
from repair.overlay import ART, MEDIA, MODEL, module_for


class OverlayTests(unittest.TestCase):
    def test_routes_visuals_and_excludes_gameplay(self):
        for path, target in (
            ("UI/Icon/a.uasset", ART),
            ("Characters/Girl/a.uexp", MODEL),
            ("Movies/_mp4/Windows/ar_girl018a_03.mp4", MEDIA),
            ("Blueprints/LevelTask/Level/a.umap", None),
            ("Mod/NewContent/Blueprints/LevelTask/Tasks/a.uasset", None),
        ):
            self.assertEqual(module_for("Game/Content/" + path), target)
        self.assertIsNone(module_for("Game/Config/DefaultGame.ini"))
        for path in ("Unexpected/table.txt", "Settings/gacha/other.txt", "Script/House/New.lua",
                     "Blueprints/Gameplay/Unrelated.uexp"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                module_for("Game/Content/" + path)

    def test_redirect_changes_only_a_valid_serialized_name(self):
        name = "/Game/UI/Textures/Test"
        old = b"\x17\0\0\0/Game/UI/Textures/Test\0\x7a\xa7\x8b\xfa"
        new = b"\x17\0\0\0/Game/UI/AAExtras/Test\0\xe3\xc5\x8c\x73"
        self.assertEqual(redirect(b"header" + old + b"tail", name), b"header" + new + b"tail")
        for damaged in (old[:-1], old + old, old + name.encode(), b""):
            with self.assertRaises(ValueError):
                redirect(damaged, name)

    def test_new_frames_share_one_aliased_sheet(self):
        with TemporaryDirectory() as data:
            root = Path(data)
            frames = root / "Game/Content/UI/Icon/Frames"
            frames.mkdir(parents=True)
            for name in ("old", "new", "other"):
                (frames / (name + ".uasset")).write_bytes(b"/Game/UI/Textures/Sheet\0")
            previous = {"game/content/ui/icon/frames/old.uasset"}
            with self.assertRaises(ValueError):
                plan_atlases(root, previous)
            previous.update({"game/content/ui/textures/sheet.uasset",
                             "game/content/ui/textures/sheet.uexp"})
            plan = plan_atlases(root, previous)
            self.assertEqual(len(plan), 6)
            self.assertNotIn("Game/Content/UI/Icon/Frames/old.uasset", plan)
            self.assertEqual(plan["Game/Content/UI/Textures/Sheet.uexp"],
                             ("Game/Content/UI/AAExtras/Sheet.uexp", "/Game/UI/Textures/Sheet"))
