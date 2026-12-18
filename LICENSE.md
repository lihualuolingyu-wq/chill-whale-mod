# 许可

## 模型与配音署名

- **3D 模型制作** `@Akazure` · **策划 / 委托** `@银月风尘` · **形象设计** `@ZipZipPipe`。见 [B 站模型原视频 BV1CX1VzVEMh](https://www.bilibili.com/video/BV1CX1VzVEMh/)。请遵循原作者的非商用等使用约定。
- **声音模型（yu1 音色）** `@铭言Sir`。见 [B 站声音模型原视频 BV1Q4kpz3Eh3](https://www.bilibili.com/video/BV1Q4kpz3Eh3/)。声音模型采用 [CC BY-NC-SA 4.0（署名、非商业性使用、相同方式共享）](https://creativecommons.org/licenses/by-nc-sa/4.0/) 许可。
- **合成工具** [GPT-SoVITS](https://github.com/RVC-Boss/GPT-SoVITS)。完整版包含使用 yu1 音色合成并调校的中文台词，不包含模型权重、参考录音或合成工具。

## v1.2 和 v1.3 角色模型与转换工具

本 MOD 对原模型和贴图进行了游戏适配，包括骨骼、动作和服饰调整。模型与贴图遵循作者使用约定：请勿商用、制作付费内容或制作含色情、血腥、暴力等破坏角色形象的内容；作者允许修改、完善模型。角色形象设计来自 ZipZipPipe。作者原帖：https://www.bilibili.com/video/BV1CX1VzVEMh/ 。下文 v1.1 模型的 CC 许可只适用于上一代模型。

独立 PMX 读取器位于 akazure/mmd_tools，来自 MMD Tools 4.5.14，版权所有 MMD Tools authors，按 GPL-3.0-or-later 提供；完整许可随源文件提供。Python、NumPy、SciPy、Pillow、UnityPy 及 uv 使用各自的上游许可。

## 项目代码与 v1.1 模型许可

本仓库的源码（`src/`、`installer/`）以及自制 MOD 程序和 v1.1 的模型补丁以
**知识共享 署名—非商业性使用—相同方式共享 4.0 国际许可协议（CC BY-NC-SA 4.0）** 发布：
https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.zh-hans

- 署名：转载或改编请注明本仓库及下列原作者。
- 非商业性使用：不得用于商业目的（包括付费下载、付费转售）。
- 相同方式共享：改编后的作品须以相同许可发布。

v1.1 模型改编自 DeepSeek 角色 Blender 模型：3D 模型作者 B 站 UP 主 @大鹅追鸭（GitHub xxxxxxur，https://github.com/xxxxxxur/deepseek-blender-model ，CC BY-NC-SA 4.0）；角色形象作者 B 站 @ZipZipPipe。

## 第三方内容

下表中 RVC、IndexTTS 及其合成组件为历史版本的配音记录。

| 内容 | 来源 | 许可 / 条款 |
|------|------|-------------|
| 中文配音的声线 | 肥鱼 RVC 声库（Esmerubphire），原声 B 站 UP 主 星落落_oi | 仅限非商业使用；本 MOD 只含生成的台词语音，不含声库 |
| 中文配音的合成 | bilibili IndexTTS-2.5 | 《bilibili 模型使用许可协议》，全文随 Release 压缩包附在 `LICENSES/` |
| 合成用到的组件 | Amphion MaskGCT 语义编码器 / facebook w2v-bert-2.0 / CAMPPlus / NVIDIA BigVGAN | CC BY-NC 4.0 / MIT / Apache-2.0 / MIT |
| 补丁工具 `hpatchz.exe` | HDiffPatch（housisong） | MIT，全文附在 `LICENSES/` |

旧版中文配音是使用 IndexTTS 生成的衍生内容，对原模型所作的任何改动与原模型原始权利人无关，原始权利人对该衍生品不承担任何责任。

## 游戏

《Chill with You : Lo-Fi Story》© Nestopi。游戏本身、台词文本及其翻译的权利归原权利人所有。
本 MOD 为玩家自制，与 Nestopi 无关，不包含任何游戏文件，需要正版游戏。


整合包随附的 CPython 3.12.10 Windows x64 嵌入式运行环境由 Python Software Foundation 提供，许可证位于 runtime/LICENSE.txt。
