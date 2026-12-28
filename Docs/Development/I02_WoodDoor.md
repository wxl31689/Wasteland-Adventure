# I02 · 警局档案室木门

2026-12-28（UTC+8） · Cedar Hollow · I01 已获人工确认 · I02 等待人工试玩

双击 [PlayWoodDoor.cmd](../../PlayWoodDoor.cmd) 打开 [独立试玩地图](../../Content/Maps/Tests/L_I02_WoodDoor.umap)。出生点面向门把手。画面下方出现提示后按一次 **E**，主角会靠近、伸手、压下把手、前倾推门、松手，再把视线抬回走廊。开门后按 **W** 通过，松开 **R** 可以从原位置再试。重置只重载测试图，不写入剧情进度。

## 人工试玩建议

1. 在出生点单击 E，留意镜头靠近时是否舒适，手指弯曲是否跟上握柄，袖口有没有擦过右门框。
2. 重置后再试一次。握把期间看到 **Q 取消** 时按 Q，手应收回、把手回正、门保持关闭。门已开始转动后按 Q，开门会继续完成。
3. 斜向接近、按住或连续按 E，检查交互提示和动作次数。留意咔嗒声、回弹声与门扇停住的时刻。门开后可往返穿过，走廊末端为测试边界。

### UE5.9 实机画面

以下均来自日常工程 D3D12 PIE，保留编辑器界面。[初始视角](I02/Approach.png) 和 [打开后的门洞](I02/Open.png) 分别展示交互前后。中间帧用 0.32 倍速采图，时序和声音取自另外一次正常速度的开门。

| 伸手 | 握住 | 下压 |
| --- | --- | --- |
| [![伸手](I02/Reach.png)](I02/Reach.png) | [![握把](I02/Grip.png)](I02/Grip.png) | [![下压](I02/Turn.png)](I02/Turn.png) |

| 推门 | 收手 | 通过前 |
| --- | --- | --- |
| [![推门](I02/Push.png)](I02/Push.png) | [![收手](I02/Withdraw.png)](I02/Withdraw.png) | [![通过前](I02/Open.png)](I02/Open.png) |

## 实现边界

- [尺寸审核](I02_Design.md) 以警局原门洞和 FP09 手模为准。只在副本移除原一体式前门。墙、地坪和入口坐标沿用警局，未改动正式地图、原手模、警局剧情或医院剧情。
- [木门](../../Source/WastelandAdventure/Interaction/WAWoodDoor.cpp) 把门扇、执手和方舌拆成三个运动组件。门框和后方通道固定。角色对位、门扇转动和双侧把手的扫掠区分别检测。全程保留门扇和把手的阻挡。门锁舌在门扇内伸缩，阻挡由门板承担。
- [独立关卡控制](../../Source/WastelandAdventure/Interaction/WAWoodDoorLab.cpp) 复用原角色、I01 检测组件及 FP09 右手。仅在本图使用第一人称，按执手世界变换逐帧求解腕点。手型经过放松、张指、握紧和反向释放。未引入全身开门蒙太奇或第三人称动作。
- 交互距离从角色中心算起，最大 175 cm，视线半角 17°。先扫掠对位路径和开门范围，脱扣前再核对占位。握把阶段可撤回，脱扣只提交一次，推门中途如遇新增阻挡则停止并恢复控制，可按 R 重来。
- 现有第一章脚步、机械开关和滑门声效按动作节点重新定时并调整响度。单独生成的拟音未能保存到工程，本版使用原项目的程序声效。仅测试图内播放，没有接入剧情音轨。

### Blender 源文件与离线审图

[高模](../../ArtSource/Blender/Interaction/I02/I02_High.blend) · [游戏模型](../../ArtSource/Blender/Interaction/I02/I02_Game.blend) · [独立碰撞](../../ArtSource/Blender/Interaction/I02/I02_Collision.blend) · [导出清单](../../ArtSource/Blender/Interaction/I02/Exports/I02.json) · [Cycles 门面](../../ArtSource/Blender/Interaction/I02/Review/Door.png) · [Cycles 握柄](../../ArtSource/Blender/Interaction/I02/Review/Grip.png)

## 本轮实际执行

Windows x64，UE 5.9.0 Preview 2，CL 61469031，D3D12 SM6，GTX 1650，Blender 4.5.3 LTS。日常工程 HEAD 为 `f81bae236c517919ffe9419e743b48dd5c5990d5`，主线交付前为 `2745398d0c5bd60b24fa041aa3e56636117785c6`。日志均以各自工程 `Saved/Verification/I02/` 为基准。两份工程配置和开发模块构建方式有差异，因此各自实测本关。

| 检查 | 日常工程 | 主线工程 |
| --- | --- | --- |
| C++ 编译与链接 | Build1.txt、Build2.txt | CBuild1.txt（日志保存在日常工程） |
| 正常速度输入、慢速截图及重置 | Play02.log，PIE_20261228_091422/Result.json，20/20 | MainPlay01.log，PIE_20261228_092015/Result.json，20/20 |
| Blender 三角面回放 | Replay2.json，398 个手部姿态，其中 87 个完全握紧 | MainReplay01.json，398 个手部姿态，其中 86 个完全握紧 |
| UE 实时混音 | Audio02.json，48 kHz 双声道 | MainAudio01.json，48 kHz 双声道 |

两份回放和混音分析 JSON 均保存在日常工程。原始 WAV 各在本工程 `Saved/BouncedWavFiles/I02_<PIE目录名>.wav`，仅采集 UE 混音。各图的 SHA-256、提示、按键、形态键权重与世界变换保留在对应 Result.json。

### 运动和接触

- UE 回读 5 个网格、54,588 个三角面、15 个简单碰撞盒、3 张 2048² 贴图与 1 个材质实例。地图 SHA-256 为 `fee055332e9692af9b0c109a45875fddafd6884b9c7c167085fc9fbb2b0586d0`。门槛中心为 (-7430, 2100, -6000)，铰轴为 (-7439.6, 2154.65, -6000)，执手轴为 (-7434, 2057, -5896)，单位 cm。
- 从初始站位平滑对位 84.38 cm，约 0.62 秒。手部动作开始后约 0.83 秒握紧，1.16 秒完成下压和脱扣，1.64 秒内门扇转到 98°。把手下压 29°，锁舌回缩 2.4 cm 后复位，角色在推门时再前移 9 cm。正常速度下持续按住 E 只开门一次。
- 远距离、背向、视线遮挡和门后占位均拒绝。关门挡住胶囊，开门后用 W 走过门槛约 141 cm。左右长椅均阻挡玩家。取消、重复输入、脱扣后的 Q、R 松开重置和控制恢复均按预期执行。
- 每份记录另有 144 帧手退出画面后的机械变换及 128 个独立设计扫查点。根据实机变换和形态键重建 26,819 顶点的原手模，校验相对门框的运动组件和手对各部件的接触，未检出三角面相交。完全握紧时从拇指到小指的最近顶点间隙约为 1.34、1.50、2.54、1.94、0.85 mm。测量限于采样时刻的源网格，未测 GPU 每一帧。

### 音画时序

脚步、手掌、脱扣、开门、回弹和到位六个事件各触发一次。锁舌与门轴在同一帧启动。程序通知与对应的动作采样点已核对。下表记录实时混音中短声响的局部最强 1 毫秒均方根窗口中心相对通知的偏差，负数表示早于通知时间。铰链持续段另按四个 100 毫秒窗口检查。该方法不测耳机或扬声器的实际播放延迟。

| 偏差（毫秒） | 脚步 | 握把 | 脱扣 | 回弹 | 到位 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 日常工程 | +9.15 | +21.05 | −4.45 | +5.55 | −2.65 |
| 主线工程 | +9.17 | +1.07 | −4.43 | −15.43 | −2.73 |

### 发现和修正

- 初次 Blender 导出遇到字体网格和极小倒角退化，修正后重开各源文件。合页连接片与轴节、锁舌与门框的初始相交已通过分段连接片和真实锁孔修正。见 Door1–5.txt、Geometry3.txt、Geometry4.txt。
- 首次 UE 导入检出米到厘米的换算问题，未保存错误尺寸的门框。随后等待贴图异步编译完成再检查规格。最终回读门框高度 243.5 cm，场景缩放保持 1。给独立走廊的新长椅补齐碰撞后只重导走廊。见 Import01–04.log、Import.json。
- Play01.log 的首版动作通过输入测试，但 Replay1.json 检出 25 帧手部碰到执手或门框。修正为先张指抬手，再脱离执手向身体收回。Sweep1.txt 是 140 个离线轨迹采样点，最终判断使用两份修正后 PIE 的回放。首次离线混音时间轴与游戏不一致，未用它判定同步。
- 两份最终 PIE 启动前各有 13 条已有的 `LogAutomationTest: Error: Condition failed`，与 I01 记录相同。编译日志有 Fab 依赖和原 AnimationAssetCommands 的 API 弃用提示。仅走廊网格 SM_I02_Hall 导入提示部分切线与副法线接近零。门扇与执手未见同类提示。保留该项供人工查看走廊反光。

### 复现方法

仅当相关输入变化时执行对应步骤。已有测试图直接使用试玩入口。生成工具要求新的输出位置，地图创建脚本只在干净目标或导入回执匹配时执行。

1. 用 [MakeDoor.py](../../ArtSource/Blender/Interaction/I02/Scripts/MakeDoor.py) 生成独立模型。运行 `blender --background --factory-startup -t 6 --python-exit-code 17 --python <MakeDoor.py> -- <未使用的目录>`。贴图为 Base Color、DX Normal 和 ORM，尺寸及各组件原点在导出清单。
2. 无 UE 进程时通过 `Tests/BuildEditor.ps1` 编译。导入使用 `UnrealEditor.exe <工程> /Game/Maps/Prologue/Rooms02/L_PR02_MercerHome -NoLiveCoding -NoSplash -d3d12 -RenderOffscreen -unattended -nop4 -multiprocess -nosound -ExecutePythonScript=<工程目录>/Tests/Interaction/CreateDoor.py`。启动图仅作空闲入口，脚本用独立关卡包路径校验后再改副本。
3. 测试使用 `UnrealEditor.exe <工程> /Game/Maps/Tests/L_I02_WoodDoor -NoLiveCoding -NoSplash -d3d12 -RenderOffscreen -ResX=1600 -ResY=1000 -unattended -nop4 -multiprocess -ModelContextProtocolPort=8231 -ExecCmds="au.DisableAppVolume 1" -ABSLOG=<新日志> -ExecutePythonScript=<工程目录>/Tests/Interaction/CheckDoor.py`。后台测试进程忽略失焦静音以记录混音。试玩入口不带此参数。测试中的临时遮挡物只放在 PIE 世界并恢复。
4. 用 `blender --background --factory-startup -t 6 --python-exit-code 17 --python <CheckContact.py> -- <Result.json> <新回放.json>` 回放。用 `python -B Tests/Interaction/CheckDoorMix.py <Result.json> <对应UE日志> <新混音检查.json>` 检查实时录音。脚本见 [接触检查](../../ArtSource/Blender/Interaction/I02/Scripts/CheckContact.py)、[输入与录音](../../Tests/Interaction/CheckDoor.py)、[同步检查](../../Tests/Interaction/CheckDoorMix.py)。

## 历史测试复用

I01 已由用户确认。沿用 I01-03 的检测组件接口和 FP09-01 的既有右手网格、骨架核验。两份工程中 WAInteractionComponent.cpp 的 SHA-256 为 `312335fee499b291e3d75220469c89cef857ed9659a92ecf2895eb5d84bb1d9a`，SK_FP09_Mercer.uasset 为 `8629fceda550bcb90c322da6343c706af2be3bf3ca66e1554e294baa1f383353`。本轮开门、取消、阻挡、混音和穿行均以新实测为准。

## 本轮未执行

未重跑全项目回归、住宅或医院流程。未制作第三人称动作、关门、反向拉门或正式地图接入。未测打包版、手柄、死亡重生、转动中临时闯入门扇的动态物体及所有硬件帧率。

## 待人工验收

正常速度下的对位、手指贴合、转腕力度、袖口收回、音效听感和门后通行。验收结果由玩家确认。
