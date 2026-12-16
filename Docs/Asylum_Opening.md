# 《本人在場》第一章 · 从院门到旧处置室

2026-12-17　UE 5.9 Preview 2　主线地图 `/Game/Maps/Asylum/L_Asylum_Arrival_01`

## 玩家路线

1. 在院门听完报案，或者直接往前走。字幕按入场时间连续播放。靠近铁门按 E 调查撕开的封条。漏看后，进入西翼前仍可返回检查。F 开关手电筒，V 切换视角。
2. 沿湿鞋印走到榕树旁。风声短暂停下，听到额外两步。面向主楼时按右手边的门诊箭头走。为保留原灰盒布局，西翼仍在负 X 方向。
3. 穿过候诊区，看挂号台和吊牌。灯光短暂闪动。沿管线和绿色墙裙找到琥珀色灯下的「舊處置室」。在门口按 E 喊话，听到「有」后等门打开。
4. 房内右侧是诊疗床。面向百叶窗下病历旁的金属盘，靠近按 E。黑屏后等出勤簿出现，按 E 重返院门。

## 关卡与实现

沿用第一章地图，未改动灰盒、默认地图、角色或战斗系统。新增 44 组静态网格、1 个管灯材质、3 条离线合成临时对白，位于 `/Game/BenRenZaiChang/GateStudy/Arrival/Opening`。铁门、挂号台、门扇、导视、墙砖、诊疗床和五孔反光灯用三维几何搭建。灯管有局部冷光和短暂明暗变化。室外灯杆保持熄灭。参考图用作美术方向。

第一章 GameMode 控制风声、脚步、门响应、手电筒、镜头和托盘。关门期间角色碰撞生效，滑门在问话后约 4.84 秒启动，6.48 秒时完成 204 cm 行程。金属盘先滑离台面，随后倒地镜头和撞击在同一时间线上推进，黑屏后留白。

## 复测

直接打开已保存的地图即可。首次制作脚本 `Tests/Asylum/Opening.py` 仅适用于未安装本轮布置的第一版地图，有重复生成保护。`Tests/Asylum/OpeningVoices.ps1` 供重建临时音轨使用，依赖 Windows 已装的本地中文语音。正常试玩无需运行上述脚本。

执行 `Tests/BuildEditor.ps1`。再单独启动编辑器，用实际工程路径替换尖括号部分。测试结束会关闭该测试进程。

```text
UnrealEditor.exe <工程>/WastelandAdventure.uproject /Game/Maps/Asylum/L_Asylum_Arrival_01 -ExecutePythonScript=<工程>/Tests/Asylum/ArrivalWalk.py -RenderOffscreen -d3d12 -unattended -nop4 -nosplash -NoLiveCoding -multiprocess
```

本机记录位于 `Saved/Verification`，原始波形由 UE 写入 `Saved/BouncedWavFiles`，均不提交。

- `EditorBuild-20261217-031849.log` 记录修订版 Win64 Development Editor C++ 编译和链接成功。
- `Arrival/Opening1.log` 记录最初落地阴影缺少高度参数。修正两处参数与材质路径后，`Opening2.log`、`Opening3.log` 记录两次真实保存。后一次替换重叠门扇，补充诊疗床细节及照明。
- `Arrival/WalkOpening1.log` 首次走通。第二轮加入背对托盘、折返调查和黑屏检查。第一次离屏音频采样全零，见 `Arrival/WalkOpening2.log`。
- `Arrival/WalkOpening3.log` 仅在测试进程启用 `au.DisableAppVolume 1`，从 UE 混音总线获得非零波形。高分辨率截图产生的帧停顿暴露了音效断续，原有的短缓冲无法覆盖停顿。改为倒地时一次排入完整的两秒音轨，保留三次弹跳的时间点。编译和链接见 `EditorBuild-20261217-033929.log`。

## 最终结果

- `Arrival/WalkOpening4.log` 和 `Arrival/20261217-034301/Walk.json` 显示 D3D12 离屏 PIE 通过。同目录保留 17 张 1600 × 900 原图，包括门扇开合、手电筒照射、倒地和黑屏。关卡 MapCheck 为 0 错误、0 警告。启动时仍有已有的 13 条 LogAutomationTest 条件错误，未改动或屏蔽。
- 实际角色通过移动输入走过 14 个采样点，封条调查、略过后折返、榕树、候诊区、处置室都触发。关门时持续前进 1.1 秒，停在 Y = −212.9 cm，开门位移 204 cm。远处喊话和背对托盘都没有误触。手电筒开关、托盘从 Z = 98.875 cm 落至 3 cm、黑屏和重开均通过。
- 通过 `python Tests/Asylum/ArrivalAudio.py Saved/BouncedWavFiles/Impacts_20261217-034301.wav` 检测 48 kHz UE 总线音频。三次金属共振峰出现在录音第 1.09、1.47 和 1.73 秒，间隔 0.38 和 0.26 秒。旧的断续录音未通过同一检测。问答录音在 `Exchange_20261217-034301.wav`。导出的是引擎混音，不含麦克风。
- 高分辨率截图会让当帧动画停顿。附加 `-ArrivalTiming` 跳过弹跳中的截图再次走通，见 `Arrival/WalkOpening5.log`、`Arrival/20261217-034710/Walk.json`。三次动画事件相对倒地开始分别为 0.689、1.066、1.312 秒。`Impacts_20261217-034710.wav` 实测间隔仍为 0.38、0.26 秒。
- 第一章地图 SHA-256 为 `1a5efdcc67676345ec851081a1cf0f8ae9bfe3c68ac2ac95ad19141f031cd92c`。

## 尚需人工验收

实机验证使用 PIE 移动和增强输入命令。实体键鼠体验、不同显示器暗部、字幕排版、耳机音量与空间感、全屏性能和打包运行仍需人工评估。高分辨率截图不含 Slate 字幕。对白是 Windows 本地合成试音，正式发行前需替换和复核。袭击以声音、镜头和道具动作呈现，尚无真人角色表演。外景树木、室内器具的造型与材质精度仍低于参考图。