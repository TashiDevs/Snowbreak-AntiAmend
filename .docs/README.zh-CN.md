# Snowbreak AntiAmend

[使用 SBUL 安装](https://github.com/TashiDevs/scz-uncensor-launcher/releases/latest) · [下载模组](https://github.com/TashiDevs/Snowbreak-AntiAmend/releases/latest) · [English](../README.md)

《尘白禁区》Windows 版反和谐模组，基于 [ahalpha 的 AntiAmend](https://github.com/ahalpha/Snowbreak-AnitAmend)。

## Steam 版手动安装

1. 关闭游戏。若已有 `Game\Content\Paks\~ix` 文件夹，请先将其移到游戏目录外备份。
2. 在原位置新建 `~ix` 文件夹，将下载的全部 9 个 `.pak` 文件放入其中。保留所有官方 PAK 文件。
3. 在 `steamapps\common\localization.txt` 中设置 `localization = 1`，然后从 Steam 启动游戏。

卸载时，关闭游戏，移除新的 `~ix` 文件夹，恢复原文件夹和原来的 localization 设置。

<details>
<summary>从源码构建</summary>

需要 Steam 版本 `27462064`、Python 3.11 或更高版本、[repak 0.2.3](https://github.com/trumank/repak/releases/tag/v0.2.3) 和 18 GB 可用空间。请修改下方路径，按提示输入 PAK 密钥。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\.venv\Scripts\python.exe build.py --paks "D:\SteamLibrary\steamapps\common\SNOWBREAK\Game\Content\Paks" --repak "C:\Tools\repak.exe"
```

输出目录为 `.dist/`。再次构建前请移走已有的构建结果。

</details>
