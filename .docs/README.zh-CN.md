# Snowbreak-AntiAmend

本分支用于测试 [ahalpha/Snowbreak-AnitAmend](https://github.com/ahalpha/Snowbreak-AnitAmend) 的 Windows Steam 版兼容补丁。

尘白禁区反和谐模组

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

**简体中文** | [English](../README.md)

## 信息

### 平台
依据文件命名：

- Universal - 全版本通用
- WindowsNoEditor - 仅期望在 Windows 环境中使用

### 修补类型

#### Basic - 基本修补
内置一个必要的 [`.lua`](https://github.com/ahalpha/Snowbreak-AnitAmend/blob/master/Basic-Universal/ExtractedAssets/Game/Content/Script/Resource/ResourceAmend.lua) 文件，用于修补一些变量以启用基本的资源映射与限制解除。

- [x] 包含较新的皮肤修补
- [x] 包含大多数的立绘修补
- [x] 解除互动等界面限制
- [x] 解除臀部、乳摇限制

#### Model - 模型修补
在使用基础修补之上，该补丁在精简体积的同时，能几乎的让所有角色的 3D 模型复原。

- [x] 包含原皮、皮肤的模型修补
- [x] 包含宿舍、浴巾的模型修补
- [x] 包含角色技能、大招模型修补

#### 2D - 立绘修补
在使用基础修补之上，修补了剩余的静态图含教程图、插图等，与 Live2D 立绘。

- [x] 包含立绘、静态 CG 修补
- [x] 包含 Live2D 立绘修补
- [x] 包含教程图修补
- [x] 包含进入游戏时的静态图修补

#### Login - 登录界面修补
用于将静态登录界面改为动态。

- [x] 包含 3.6 登录界面修补

#### Plot - 剧情修补
用于修补剧情的相关内容。

- [x] 包含主线剧情修补
- [x] 包含角色剧情修补
- [x] 包含好感剧情修补
- [x] 支持多语言文本

#### Scene - 互动场景修补
用于修补互动场景的相关内容。

- [x] 包含但不限于 `某些不能转动视角的场景` 等修补

#### House - 宿舍修补
用于修补宿舍的相关内容。

- [x] 包含洗澡事件修补
- [x] 包含温泉中心的衣服修补
- [x] 包含薇蒂雅家具动画修补

#### Riki - 图鉴修补
用于修补图鉴的相关内容。

- [x] 包含部分皮肤静态立绘修补
- [x] 包含部分剧情 CG 、插画、 Live2D 修补
- [!] 该修补易随着版本更新而出现问题

#### Media - Windows 视频与宿舍兼容补丁
包含两个未压缩视频、两个宿舍脚本，以及更新前的视频选择和立绘映射表。

## Windows Steam 版构建

此测试分支适用于 Steam 版本 **27462064**。请保留完整游戏及十二月更新的四个官方 PAK 文件。构建工具会直接读取当前客户端中保留的旧资源，无需旧版备份。输出位于 `.dist/`，不会自动安装。

建议使用较短的项目路径，准备 Python 3.11 或更高版本、[repak 0.2.3](https://github.com/trumank/repak/releases/tag/v0.2.3) 及约 18 GB 可用空间。请在仓库根目录打开 PowerShell，替换下方路径并按提示输入本地 PAK 密钥。工具不会保存密钥。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\.venv\Scripts\python.exe build.py --paks "D:\SteamLibrary\steamapps\common\SNOWBREAK\Game\Content\Paks" --repak "C:\Tools\repak.exe"
```

构建工具会校验官方补丁，应用上游的八个模块，保留当前关卡任务、活动排期、着色器及版本设置，最后校验所有输出资源及压缩包。再次构建前请先移走旧的输出目录。

## 本地测试

1. 关闭游戏，将已有的 `Game\Content\Paks\~ix` 文件夹移到游戏目录外备份。
2. 将 `.dist\AntiAmend-1.0.0-rc1-Steam-27462064` 下的整个 `~ix` 文件夹复制到 `Game\Content\Paks`。ZIP 内含相同的九个补丁。
3. 测试所用的 Steam 版本在 `steamapps\common\localization.txt` 中设置了 `localization = 1`。修改前请备份原设置。
4. 从 Steam 直接启动游戏。旧版模组管理器可能会替换这些补丁。请检查立绘、图鉴、宿舍互动、相机和视频播放。

如需还原，请关闭游戏，移出新的 `~ix`，恢复原文件夹及原设置。请保留全部官方 PAK。

两个旧版宿舍脚本可能影响其他宿舍功能。Garden Mayhem 活动立绘与个别头像仍需实机确认。详见[更新记录](../CHANGELOG.md)。
