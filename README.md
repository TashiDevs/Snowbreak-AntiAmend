# Snowbreak-AntiAmend

Windows Steam test branch of [ahalpha/Snowbreak-AnitAmend](https://github.com/ahalpha/Snowbreak-AnitAmend). [Build and test](#build-for-steam-on-windows)

Snowbreak: Containment Zone Anti Amend / Censorship Mod

> [!IMPORTANT]
> Please assess and assume any potential risk of account suspension yourself.
>
> 请自行评估并承担可能的封号风险。
> 
> To avoid unnecessary impact, it is not recommended to promote or advertise any mods on official public platforms.
>
> 为避免不必要的影响，不建议在正式的公开平台进行宣传或推广模组。
>
> This mod is fan-made unofficial content and is not directly affiliated with the game’s official developers/publisher.
>
> 此模组为玩家自制的非官方内容，与游戏官方无直接关联。

---

**English** | [简体中文](/.docs/README.zh-CN.md)

## Info

### Platform
Please refer to the mod file name:

- **Universal** — Compatible with all platforms
- **WindowsNoEditor** — Intended for use on Windows only

### Patch Types

#### Basic — Basic Patch
Includes a necessary [`.lua`](https://github.com/ahalpha/Snowbreak-AnitAmend/blob/master/Basic-Universal/ExtractedAssets/Game/Content/Script/Resource/ResourceAmend.lua) file used to patch certain variables in order to enable basic resource mapping and remove restrictions.

- [x] Includes newer skin patches
- [x] Includes most portrait/illustration patches
- [x] Includes buttock and breasts physics effect patches
- [x] Removes restrictions in interaction and other interfaces

#### Model — Model Patch
Used on top of the Basic Patch. This patch keeps the file size reduced while restoring almost all character 3D models.

- [x] Includes model patches for default outfits and skins
- [x] Includes model patches for dormitory and bath towel outfits
- [x] Includes model patches for character skill and ultimate models

#### 2D — Illustration Patch
Used on top of the Basic Patch. Patches necessary static images, including tutorial images, illustrations, and Live2D portraits.

- [x] Includes CG & illustration patches
- [x] Includes Live2D portrait patches
- [x] Includes tutorial image patches
- [x] Includes game entry loading image patches

#### Login — Login Screen Patch
Used to change the static login screen into a dynamic one.

- [x] Includes the 3.6 login screen patch

#### Plot — Story Patch
Used to patch story-related content.

- [x] Includes patches for some main story content
- [x] Includes patches for some character stories
- [x] Includes patches for some affection stories
- [x] Supports multilingual text

#### Scene — Interactive Scene Patch
Used to patch content related to interactive scenes.

- [x] Includes patches for, but not limited to, `certain scenes where the camera cannot be rotated`

#### House — Dormitory Patch
Used to patch dormitory-related content.

- [x] Includes bath event patches
- [x] Includes spa model patches
- [x] Includes Vidya furniture animation patches

#### Riki — Gallery Patch
Used to patch riki-related content.

- [x] Includes patches for some static skin portraits
- [x] Includes patches for some story CGs, illustrations, and Live2D
- [!] This patch may encounter issues with future version updates

#### Media — Windows playback and dorm compatibility
Contains two uncompressed videos, two dorm scripts, the pool video choices and two illustration mapping tables from the preceding client data.

## Build for Steam on Windows

This test branch targets build **27462064**. It reads a complete local installation, including the four official December packages. An older client backup is unnecessary. The builder writes only to `.dist/` and never installs a mod.

Use a short checkout path, Python 3.11 or newer, [repak 0.2.3](https://github.com/trumank/repak/releases/tag/v0.2.3) and about 18 GB of free space. Run these commands from the repository root in PowerShell, adjusting both paths. Enter your local PAK key when prompted. The builder does not store it.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\.venv\Scripts\python.exe build.py --paks "D:\SteamLibrary\steamapps\common\SNOWBREAK\Game\Content\Paks" --repak "C:\Tools\repak.exe"
```

The builder checks the official patch hashes, reads earlier revisions still present in the stock archives and applies the eight upstream modules. It preserves current level tasks, schedules, shaders and version settings. It checks every generated PAK entry and the ZIP before publishing the local output folder. Move an existing output folder aside before rebuilding.

## Local test

1. Close the game and move any existing `Game\Content\Paks\~ix` folder outside the game. Keep your backup.
2. Copy the complete `~ix` folder from `.dist\AntiAmend-1.0.0-rc1-Steam-27462064` into `Game\Content\Paks`. The ZIP contains the same nine packs.
3. For the tested Steam layout, keep `localization = 1` in `steamapps\common\localization.txt`. Save the original setting before editing.
4. Launch through Steam. An older mod manager may replace these files. Check portraits, gallery, dorm interactions, camera and video playback.

To undo the test, close the game, move the new `~ix` folder out and restore your previous folder and localization setting. Leave all official PAKs in place.

The two earlier dorm scripts may also affect other dorm behavior. Garden Mayhem artwork and individual avatar fixes still need visual confirmation. See the [change log](CHANGELOG.md).
