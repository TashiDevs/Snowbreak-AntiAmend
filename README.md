# Snowbreak AntiAmend

[Install with SBUL](https://github.com/TashiDevs/scz-uncensor-launcher/releases/latest) · [Download the mod](https://github.com/TashiDevs/Snowbreak-AntiAmend/releases/latest) · [简体中文](.docs/README.zh-CN.md)

Windows mod for Snowbreak: Containment Zone. Based on [ahalpha’s AntiAmend](https://github.com/ahalpha/Snowbreak-AnitAmend).

## Manual installation on Steam

1. Close Snowbreak. Move any existing `Game\Content\Paks\~ix` folder outside the game.
2. Create a new `~ix` folder there and copy all nine `.pak` files into it. Keep the official PAKs in place.
3. Set `localization = 1` in `steamapps\common\localization.txt` and launch through Steam.

To uninstall, close the game, remove the new `~ix` folder and restore your previous folder and localization setting.

<details>
<summary>Build from source</summary>

Use Steam build `27462064`, Python 3.11+, [repak 0.2.3](https://github.com/trumank/repak/releases/tag/v0.2.3) and 18 GB of free space. Adjust the paths and enter your PAK key when prompted.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\.venv\Scripts\python.exe build.py --paks "D:\SteamLibrary\steamapps\common\SNOWBREAK\Game\Content\Paks" --repak "C:\Tools\repak.exe"
```

Output goes to `.dist/`. Move an existing build aside before rebuilding.

</details>
