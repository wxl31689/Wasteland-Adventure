# FP13 | 住宅四项交互与拇指修正

本版用真人采样重定向部分动作，并根据原有道具约束完成转腕、贴合和退出。**四项都还缺少与剧情道具及全程动作匹配的独立真人录制。** 动画仍由 C++ 驱动形态键与道具变换。未将四段动作标为完整演员原片。

## 试玩与实机帧

运行 `PlayPrologue.cmd`。走到早餐桌，视线朝下按 **E** 入座。每次动作结束后再按一次 **E**，依次移杯、取单、起身。先到餐边柜拿起座机听筒，再到玄关开门。电话仍可跳过。观察拇指甲是否突然改变长度或翻面，虎口、杯沿、纸角、电话支架及门框附近有无穿插。

| 动作 | 实录来源和适配范围 | 未实录的目标动作 | UE 关键帧 |
| --- | --- | --- | --- |
| 杯子 | 右侧移杯实录，从伸手到接触，再到准备提起。握持和离手时参考另一段搬放轨迹。 | 同一只杯子横移 17 cm、落桌及松手的后半程 | [收握](FP13/CupWrap.png) · [提杯](FP13/Cup.png) · [翻掌](FP13/CupPalm.png) |
| 取货单 | 翻动证件的手部标记，辅以薄纸夹持的手指变化。用纸角约束拇指和食指。 | 从桌面搓起本单据、读正反面和收单的连续表演 | [托角](FP13/SlipTuck.png) · [正面](FP13/Slip.png) · [背面](FP13/SlipBack.png) |
| 座机 | 圆柱握持、搬放时的抬腕及手机静握变化。托架上方先竖直避让。 | 拿起这种听筒、贴耳和挂回的真人全程 | [扣指](FP13/PhoneCatch.png) · [提起](FP13/Phone.png) · [松手](FP13/PhonePalm.png) |
| 玄关门 | 球形电子元件的抓握与放手。用实际门钮轴限制旋转、门扇角度与回弹。 | 对真实机械门钮施力、转动、拉门和释放的连续录制 | [合指](FP13/DoorSeat.png) · [转动](FP13/DoorTurn.png) · [撤手](FP13/DoorPalm.png) |

## 数据来源与处理

- [Grasp-Dataset，Reyhaneh Sabbagh，采集 Dimitar Valkov](https://github.com/Reyhaneh-Sabbagh/Grasp-Dataset/tree/83fa3bdcdda37b5f80978fc7f8c17a1de04dfc7b)，MIT。Task1 的 Reaching 与 Grasped 原始 CSV，User0、right、move、trial 0，取 cup 和 bottle。腕点、掌点、五指近节与指尖 12 个位置传感器。移杯 580 + 164 帧，瓶身 526 + 358 帧。原始握持记录到提起或松开时终止。
- [Alexander Fabisch，Motion Capture Data for Hand Motion Embodiment，v2](https://doi.org/10.5281/zenodo.20180859)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。Qualisys 100 Hz，每帧三个手背标记和每指两个标记。取 passport_set0 的 [792, 1218)、inescop_pair_of_protector_grasp_point_c_spherical_set1 的 [156, 773) 和 electronic_set0 的 [177, 974)。范围为文件内从 0 起算的数据行。使用其中的翻页、提放和球形抓握。移杯与门钮的后段共用电子元件记录作为节奏参考。
- [Shubham Yadav，RGB-HJK v3](https://doi.org/10.34740/kaggle/dsv/16123762)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。依据[数据说明](https://www.mdpi.com/2306-5729/11/6/142)及发布顺序，取清洗后 Subject01 第 3、4 组的首个抓握区间。手机与薄纸的 11 个关节角只用来调整握持中的手指节奏。这些数据来自视频估计，缺少手腕空间坐标与过渡段。
- [Capture.py](../../ArtSource/Blender/Prologue/Hands13/Scripts/Capture.py) 核验原始文件 SHA-256，按时间戳滤波、重采样，将指尖与近节转换到掌坐标系，计算各指相对运动、手腕路径和旋转差。结果 [Tracks.json](../../ArtSource/Blender/Prologue/Hands13/Tracks.json) 与 [运行时采样表](../../Source/WastelandAdventure/Prologue/WAHomeSamples.inl) 经过裁剪、组合、限幅和时间缩放。每动作 4 段，每段 25 个采样点。仅分发处理后的曲线。
- 腕部旋转来自标记点估计。游戏保留原始物件轴心、触碰时刻和路径端点，握持时让手和道具共享变换。各指依照轨迹生成合握及松开形状，单据沿用夹角约束。没有新增逐骨骼的演员动画序列。

## 模型与制作检查

[独立手模](../../ArtSource/Blender/Prologue/Hands13/HomeHand.blend) 复用 FP12 与 I03 一致的基础网格，34,101 个顶点、1 套 UV。住宅从 2 套运行时手模收敛为 1 套。拇指甲和末节指腹一起做刚性拟合，过渡区域只在关节附近融合。转动幅度大的六段各增加三个中间手型。仅在局部修正折叠，保留持物握点。原测试地图与旧手模均未覆盖。

Cycles 单手检查图供检查关节轮廓。分别为 [杯子](../../ArtSource/Blender/Prologue/Hands13/CupLoad.png)、[夹纸](../../ArtSource/Blender/Prologue/Hands13/Paper.png)、[听筒预握](../../ArtSource/Blender/Prologue/Hands13/Hook.png)、[门钮](../../ArtSource/Blender/Prologue/Hands13/Knob.png)。UE 实际表现见上方的 12 张游戏截图。

## 本轮实际执行

2026-12-29，Windows x64，UE 5.9.0-61469031、D3D12、Blender 4.5.3 LTS。测试前日常工程 HEAD `f81bae236c517919ffe9419e743b48dd5c5990d5`，主线 HEAD `b6863dc79190f8b7c46ce2751c580f2485e44a8e`。日志相对各工程 `Saved/Verification/FP13/`，两次编译的副本、几何回放和制作证据都在日常工程。

**FP13-01 · T0/T1**　原始输入和变更清单见 Before.json、Synced.json、Import.json 和 Delivery.json。Capture1.txt 核验数据，Extract.txt、Original.json 记录旧源模型和轨迹测量。Study1 发现末节刚性约束延伸至指根导致交叠，Study2 缩小影响区域并避让杯沿。Bake1 的中间帧仍有两处局部折叠，TestWeb.txt 定位到拇指和中指、无名指指缝，采用局部拓扑平滑后 Bake2 通过 175 组插值与静态检查。甲面直径、末节顶点分布和不相邻皮肤三角形均有检查。保存并重新打开源文件，生成 4 张 Cycles 图。见 Bake2.txt、Review1.txt、Topology.json 与 Import1.log。UE 导入 42 个形态目标，2 个原生资源包。

**FP13-02 · 编译及 T3**　Build1.txt、CBuild1.txt 均实际编译通过。Play1.log 与 PIE_20261229_125855/Result.json、主线 MainPlay1.log 与 PIE_20261229_185723/Result.json 各 16 项交互状态检查通过，并记录各 23 张截图。检查远距阻挡、坐下和取消、交互输入、握持次序、放杯、夹单、座机复位、门钮回弹、携单到警局、接听与签字。定向脚本用 0.14 倍时间加密动作采样，出动作后恢复正常速度。两次脚本开始前各有 13 条 LogAutomationTest Condition failed，与上版同类。这些未定位的启动错误单独记录，不计入通过项。

**FP13-03 · T2**　日常 Replay1.json 与主线 MainReplay1.json 分别回放 5590 和 5590 个采样帧。握紧时世界握点偏差均小于 0.01 mm。拇指和食指的采样最近间距均低于 2.5 mm。所测源网格未发现手与指定道具、邻近餐具、电话底座、柜面与门扇门框等相交。

| 动作 | 日常帧 | 主线帧 | FP12 甲长 mm | FP13 日常甲长 mm | FP13 主线甲长 mm | 日常拇指 / 食指间隙 mm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 杯子 | 958 | 956 | 11.58–15.20 | 14.77–15.14 | 14.77–15.14 | 0.55 / 1.12 |
| 取货单 | 2131 | 2137 | 14.23–17.57 | 15.12–15.14 | 15.12–15.14 | 1.45 / 0.56 |
| 听筒 | 1531 | 1525 | 11.50–14.32 | 15.01–15.14 | 15.01–15.14 | 1.14 / 0.67 |
| 门钮 | 970 | 972 | 11.66–14.32 | 15.05–15.14 | 15.05–15.14 | 1.24 / 1.40 |

以甲面同一圈的对向顶点测长宽，基础手型约 15.14 × 14.08 mm，逐帧检查两个方向相对变化均小于 4%。表格按 UE 记录的形态权重和变换回放 Blender 源网格。未逐帧读取 GPU 顶点，也不涵盖所有帧间连续运动。

**原件保护**　日常工程与主线分别核对 208 和 213 个已有文件，涉及 6 个实现或验证文件及基线增量。头文件快照先前只记录了校验值，同步时从未修改的主线补齐并对两份旧哈希核验。TestBaseline.md 保留两树各自原文。

## 复核命令

`<制作>` 指 `ArtSource/Blender/Prologue/Hands13`，目录以工程根为起点。外部数据按 Capture.py 中的校验值命名并单独存放。新输出目录必须独立。命令行参数使用本机绝对路径。导入仅用于无同名包的新目录，已有包的试玩无需重新导入。

```text
python -B -X utf8 <制作>/Scripts/Capture.py <日志>/Ref <新曲线目录>
blender --background --factory-startup -t 6 --python-exit-code 17 --python <制作>/Scripts/Sculpt.py -- <新模型目录>
blender --background --factory-startup -t 6 --python-exit-code 17 --python <制作>/Scripts/Review.py -- <新渲染目录>
.\Tests\BuildEditor.ps1
UnrealEditor.exe <工程.uproject> /Game/Maps/Prologue/Rooms02/L_PR02_MercerHome -NoLiveCoding -NoSplash -d3d12 -RenderOffscreen -ResX=1920 -ResY=1200 -unattended -nop4 -multiprocess -nosound -ModelContextProtocolPort=8231 -ABSLOG=<新日志> -ExecutePythonScript=<工程>/Tests/Prologue/CheckHome.py
blender --background --factory-startup -t 6 --python-exit-code 17 --python <工程>/ArtSource/Blender/Prologue/Hands11/Scripts/Contact.py -- <PR01_Game.blend> <PR02_Game.blend> <本次PIE目录>/Result.json <新回放.json>
```

模型脚本读取已核验的 Tracks.json，预览和导入读取制作目录中的独立模型。首次导入使用相同 UE 命令并将脚本换成 `<制作>/Scripts/ImportUE.py`，另设日志。主线使用同一对已导入的包，编译使用临时英文路径入口。回放场景源文件取自日常工程 `Saved/Verification/Prologue_Breakfast01/Release/Morning01/` 及 `Saved/Verification/Prologue_Rooms02/Export/Rooms02/`。

## 历史测试复用

FP12-01 提供旧手模、材质和道具依据。两树改动前均匹配 FP12 交付清单 32 项。FP12 的 PIE_20261229_100053 仅用于量化旧手型和早期姿态试算。新动作均已重新运行。

## 本轮未执行

没有进行 T4、打包、音频或医院流程验收。没有改动地图、碰撞、触发和配置。未录制新的真人表演。

## 待人工验收

以正常速度检查拇指与手掌连接、翻掌、手指着力和松开时机。四条与实物匹配、包含手腕和五指且从伸手持续到收手的真人采集仍缺失。

## Grasp-Dataset 许可

```text
MIT License

Copyright (c) 2025 Reyhaneh-Sabbagh

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
