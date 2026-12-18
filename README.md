# 蓝色大肥鱼 MOD · Chill with You : Lo-Fi Story

**[v1.3.0-rc9 预发布版](https://github.com/lihualuolingyu-wq/chill-whale-mod/releases/tag/v1.3.0-rc9)** · Windows x64 · Steam Build **27492737**

本版适配游戏本体和 DLC 的全身动作。进入扩展场景需要拥有并安装对应 DLC。安装包不含游戏原始文件、DLC 或语音模型权重。

| 下载 | 内容 |
| --- | --- |
| [完整版 full](https://github.com/lihualuolingyu-wq/chill-whale-mod/releases/download/v1.3.0-rc9/WhaleMOD-v1.3.0-rc9-full.zip) | 模型、动作适配和 1,759 条中文配音 |
| [模型版 model-only](https://github.com/lihualuolingyu-wq/chill-whale-mod/releases/download/v1.3.0-rc9/WhaleMOD-v1.3.0-rc9-model-only.zip) | 仅更新模型与动作，保留现有配音 |

请下载其中一个 ZIP。GitHub 自动生成的 Source code 缺少安装运行环境。

## RC9 沙发场景修复

- 在书架旁的沙发上拿起或放下笔记本电脑时，手臂移动不再误触发收腿动作的裙形修正，减少整条裙摆突然弹起的情况。
- 调整白围裙与蓝色长裙之间的间距，让裙面在电脑下方保持分层。裙面单独平滑，保留原有腿部和鞋子的位置。
- **已经安装 RC8 的玩家推荐下载 model-only**。本次没有更换中文配音，完整版沿用 RC8 的 1,759 条配音。

## v1.3 系列更新

- 修复低头时的头颈断开，恢复手指骨骼比例，调整白色领饰与颈部的贴合。
- 书桌前的裙摆随坐高和侧倾调整，减少桌沿闪烁。楼梯坐姿、迈步、擦拭和离座动作分别适配。
- 床边使用笔记本和放回电脑时调整裙面。收腿、听音乐、玩玩具和起身时，围裙与蓝裙随膝盖和手掌位置调整。
- 完整版采用 GPT-SoVITS-5 与 yu1 大肥鱼音色（B3 方案）重新制作中文配音。与 v1.2.1 相比新增 474 个语音文件名，移除 13 个旧文件名，净增 461 条。

## 安装与还原

1. 退出游戏。使用 v1.3.0-rc1 至 rc8 的玩家可以直接升级。若以前使用 v1.2 或 v1.2.1 安装器，请先用配套卸载器清理安装记录，随后在 Steam 验证游戏文件。在旧版 v1.1 已经被游戏更新覆盖时，不要用 v1.1 的卸载器恢复旧资源。
2. 完整解压一个压缩包。full 包含中文配音，model-only 不包含语音，也不会清除已有的配音。双击 install.cmd，看到安装完成后再启动游戏。请不要混合解压两个版本。
3. 卸载时退出游戏，运行同一包中的 uninstall.cmd。保留游戏目录下的 .whale-v1.3 备份目录。游戏再次更新后卸载器会跳过已换版的大型资源，必要时请使用 Steam 验证游戏文件。
4. 已用独立 Unity 副本和 Blender 检查 204 段动作的 2,812 个采样姿势。床边仍有 3 个过渡姿势出现围裙与蓝裙局部重叠。动态头发、手部与道具、家具遮挡仍可能在个别镜头发生穿插。

## 本版效果

- 眼睛、眨眼、口型、肩部和手指均按新模型适配，隐藏了原角色的眼镜和耳机。
- 288 个发骨驱动刘海、侧发、后发和呆毛。两侧鬓发连续弯曲，后发会随着动作倾斜、滞后和回摆。部分姿势下发丝可能轻微接触肩部或椅背。
- 完整版包含 1759 条中文配音，涵盖本体和扩展内容，部分语气声和旧版未配音台词保留原声。仅模型包保留电脑上已有的语音设置和文件。

## 模型与配音署名

- **3D 模型制作** `@Akazure` · **策划 / 委托** `@银月风尘` · **形象设计** `@ZipZipPipe`。见 [B 站模型原视频 BV1CX1VzVEMh](https://www.bilibili.com/video/BV1CX1VzVEMh/)。请遵循原作者的非商用等使用约定。
- **声音模型（yu1 音色）** `@铭言Sir`。见 [B 站声音模型原视频 BV1Q4kpz3Eh3](https://www.bilibili.com/video/BV1Q4kpz3Eh3/)。声音模型采用 [CC BY-NC-SA 4.0（署名、非商业性使用、相同方式共享）](https://creativecommons.org/licenses/by-nc-sa/4.0/) 许可。
- **合成工具** [GPT-SoVITS](https://github.com/RVC-Boss/GPT-SoVITS)。完整版包含使用 yu1 音色合成并调校的中文台词，不包含模型权重、参考录音或合成工具。

本 MOD 免费，仅限非商业使用，需要正版游戏。禁止商用或制作付费内容，请勿制作含色情、血腥、暴力等破坏角色形象的内容。

本项目使用 MMD Tools 读取 PMX。声库、语音合成工具、游戏及第三方程序的署名和许可见 [许可说明](LICENSE.md)。游戏由 Nestopi 开发，本项目为玩家制作。上一代模型的署名与发布说明见 [v1.1 说明](docs/v1.1.md)。

## 构建与校验

安装器使用 HDiffPatch 对本机原版文件应用补丁，并检查资源和组件的 SHA-256。版本记录在 akazure/version.json，语音清单在 akazure/voice-hashes.json。
