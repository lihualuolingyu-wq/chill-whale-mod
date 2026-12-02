# 蓝色大肥鱼 MOD · Chill with You : Lo-Fi Story

**v1.2 正式版**支持 Windows x64 上的 Steam Build **26941692**。本版采用 Akazure／银月风尘的大肥鱼模型，沿用玩家实机确认的第十一版动作和头发效果。角色形象设计来自 ZipZipPipe。

## 下载与安装

1. 在 [v1.2 下载页](https://github.com/lihualuolingyu-wq/chill-whale-mod/releases/tag/v1.2) 选一个安装包。想听中文配音选 **full**；想保留游戏原声选 **model-only**。两者的模型和头发效果相同。
2. 从 [Akazure 的 B 站原帖](https://www.bilibili.com/video/BV1CX1VzVEMh/) 下载并解压 **PMX 版**大肥鱼，保留贴图文件夹。
3. 退出游戏，解压 MOD 安装包，双击 **install.cmd**，在弹窗中选择作者包中的 **大肥鱼.pmx**。首次安装需要联网准备转换工具。安装器会识别 Steam 库，用你的游戏文件和模型生成定版资源，核对 SHA-256 后写入游戏。
4. 看到安装完成后启动游戏。低头看书、伸展和转身时最容易看到后发的滞后与回摆。配音版请打开游戏的语音音量。

卸载时退出游戏，运行同一安装包中的 **uninstall.cmd**。备份在游戏数据目录的 `.whale-v1.2` 文件夹。若 Steam 已更新，卸载器会跳过旧版本的大型资源，请在 Steam 中验证游戏文件完整性。

从 **v1.1** 升级前，请让 Steam 更新到指定 Build 并验证游戏文件完整性，再运行新安装器。如果已经更新游戏，请直接使用 Steam 验证，避免运行 v1.1 的旧卸载器恢复旧版资源。旧游戏 Build 26586283 的用户可取用 [v1.1 发行页](https://github.com/lihualuolingyu-wq/chill-whale-mod/releases/tag/v1.1)。

## 本版效果

- 眼睛、眨眼、口型、肩部和手指均按新模型适配，隐藏了原角色的眼镜和耳机。
- 288 个发骨驱动刘海、侧发、后发和呆毛。两侧鬓发连续弯曲，后发会随着动作倾斜、滞后和回摆。部分姿势下发丝可能轻微接触肩部或椅背。
- 完整版包含 1298 条中文配音，与 v1.1 使用同一套配音。部分语气声保留游戏原声。仅模型包保留电脑上已有的语音设置和文件。

## 作者与使用

本 MOD 免费，仅限非商业使用，需要正版游戏。模型由 Akazure／银月风尘制作，角色形象参考 ZipZipPipe 的设计。模型由玩家从作者原帖取得，请遵守作者关于非商业用途、内容及角色形象的使用约定。[模型发布视频](https://www.bilibili.com/video/BV1CX1VzVEMh/) · [Akazure 主页](https://space.bilibili.com/1736815)

本项目使用 MMD Tools 读取 PMX。声库、语音合成工具、游戏及第三方程序的署名和许可见 [许可说明](LICENSE.md)。游戏由 Nestopi 开发，本项目为玩家制作。上一代模型的署名与发布说明见 [v1.1 说明](docs/v1.1.md)。

## 构建与校验

`akazure/build.py` 将本地 PMX 适配到指定 Build；`akazure/version.json` 记录定版哈希。`src/AkazureHair.cs` 是头发动态源码。安装器会在本地生成发骨数据并写入组件模板，生成的文件与确认过的第十一版一致。支持指定目录，例如在 PowerShell 中运行：

```powershell
.\installer\setup.ps1 -Model "D:\模型\大肥鱼.pmx" -GameData "D:\SteamLibrary\steamapps\common\Chill with You Lo-Fi Story\Chill With You_Data"
```
