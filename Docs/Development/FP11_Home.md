# FP11 · Mercer 住宅第一人称抓握与收手

2026-12-29　·　[设计与实测坐标](FP11_Design.md)　·　[本轮索引](TestBaseline.md)　·　[住宅入口](../../PlayPrologue.cmd)

沿用序章住宅的第一人称操作、家人对白、取货单携带状态和警局出勤流程。进屋走到早餐桌前，面向桌子按 **E**。每次提示恢复再按一次。翻看取货单会自动完成。起身后可接听左手边餐边柜上的电话，也可以直接走向身后的入户门。

| 交互 | 连续动作 | 试玩观察点 |
| --- | --- | --- |
| 移杯 | 张开虎口，中指、无名指先收，拇指对压。举起后侧移 17 cm，放稳后由小指侧松开。 | 手指与杯沿、放杯后的掌纹、桌上露出的第八根蜡烛 |
| 取货单 | 食指压纸，拇指探入纸下，捏起并翻面。余指托纸，回转收入口袋。 | 正面领取时间、背面手写 Tomorrow、收好后才可起身 |
| 接电话 | 握紧听筒后竖直提起，转腕朝耳侧停留，回座后松指。 | 始末落点一致，餐边柜电话可重复接听，警局报案不提前触发 |
| 开门 | 在携单状态接近入户门。手绕过门框，握圆钮，拧转约 26°，向内拉开约 14°，松开并淡出。 | 手随圆钮运动，门扇绕铰侧移动。淡出后到警局，保留携单状态 |

## UE 5.9 住宅实拍

日常工程 D3D12 PIE，原图 1526 × 1030，按行从左到右为接近、抓握与松开或翻面。截图选自本次运行的 23 张原图，未做图像合成。点击查看原图。

| 接近与预握 | 持物 | 掌心与收手 |
| --- | --- | --- |
| [![手指合拢](FP11/CupWrap.png)](FP11/CupWrap.png) | [![抬杯](FP11/Cup.png)](FP11/Cup.png) | [![放杯松手](FP11/CupPalm.png)](FP11/CupPalm.png) |
| [![捏起纸角](FP11/SlipTuck.png)](FP11/SlipTuck.png) | [![正面](FP11/Slip.png)](FP11/Slip.png) | [![翻看背面](FP11/SlipBack.png)](FP11/SlipBack.png) |
| [![扣住听筒](FP11/PhoneCatch.png)](FP11/PhoneCatch.png) | [![提起听筒](FP11/Phone.png)](FP11/Phone.png) | [![放回后松指](FP11/PhonePalm.png)](FP11/PhonePalm.png) |
| [![绕开门框](FP11/DoorOpen.png)](FP11/DoorOpen.png) | [![拧动门钮](FP11/DoorTurn.png)](FP11/DoorTurn.png) | [![开门后收手](FP11/DoorPalm.png)](FP11/DoorPalm.png) |

## 实现范围

- [住宅动作](../../Source/WastelandAdventure/Prologue/WAHomeGestures.cpp) 由 [序章角色](../../Source/WastelandAdventure/Prologue/WAPrologue.cpp) 在原场景中驱动。抓紧与松开分用不同的中间手形，配合掌面旋转、腕部弧线和物体局部握点。以手工设定的形态键与时间曲线驱动，适用于这四件道具。交互期间锁定动作重入，松手后清空形态权重。
- [HomeHand.blend](../../ArtSource/Blender/Prologue/Hands11/HomeHand.blend) 沿用 FP10 皮肤、指甲和衣袖，34,101 顶点，14 个动作形态。纸单使用 I03 的双面票据及五个手形。住宅电话复用 FP08 分件，原相机对位规则和听筒轨迹仅在住宅分支调整。住宅整机原网格只在运行时隐藏，保留其碰撞，静止和运动均显示分件，避免拾起时跳位。警局仍使用原接报时序。
- [HomeDoor.blend](../../ArtSource/Blender/Prologue/Hands11/HomeDoor.blend) 从住宅门源件拆出框、扇、圆钮，分别 176、628、120 三角面，各两套 UV。门边为门框留缝。原门仅在开门转场中隐藏，保留原阻挡和出口。没有新建门外可步行空间。
- Blender 4.5.3 LTS，Metric，1 BU = 1 m。Cycles 造型复核见 [抓杯](../../ArtSource/Blender/Prologue/Hands11/Wrap.png)、[听筒](../../ArtSource/Blender/Prologue/Hands11/Catch.png)、[圆钮](../../ArtSource/Blender/Prologue/Hands11/Knob.png)。新资源仅置于 Hands11，五个 UE 包由引擎导入，未覆盖旧资产。

## 本轮实际执行

2026-12-29，Windows x64，UE `5.9.0-61469031+++UE5+Release-5.9`。基于日常工作树 `f81bae236c517919ffe9419e743b48dd5c5990d5` 和 main `8c5b7ea8dcb76f37c3f336fd138f2db3405eb024`。下表中的日常、main 均以各自工程的 `Saved/Verification/FP11/` 为根目录。Blender 记录与编译控制台输出归档在日常工程。

| 级别 | 范围与结果 | 记录 |
| --- | --- | --- |
| T0 | 两树初始清单 144、149 项。除 WAPrologue.h、WAPrologue.cpp、VisualWalk.py 和追加的基线，原有 140、145 项哈希一致。原住宅、警局、医院地图及配置保留。 | Before.json、Synced.json、Delivery.json。交付哈希表不包含基线本身 |
| T1 | 原场景只读定位、建模、FBX、源件重开、Cycles 预览、UE 导入核对。两轮圆钮指缝自交修正后，63 项静态与形态插值皮肤检查未发现自交。Python 语法通过。旧巡检常规路线改为识别新收据、等待收手。用实测时长模拟正常与超时退出。 | Read01.log、Room.json、Geo.txt、Make1–3.txt、Set3/Topology.json、Review1.txt、Import01.log、Import.json、Scripts.json、Scripts2.json |
| 编译 | 日常首轮遇到 C4458，局部变量遮蔽角色成员。改名后编译成功。轨迹修正后日常与 main 均实际编译、链接成功。 | Build1.txt、Build2.txt、Build3.txt、CBuild1.txt。引擎编译日志见各文件末行 |
| T3 | D3D12 定向 PIE，真实按键、16 个状态检查、每次 23 张截图。含远距拒绝、Q 取消、持键不连跳、动作中锁定、起身、接听、回门、携单转场、警局接报和签字。 | 日常 Play02.log、PIE_20261229_055328/Result.json。main MainPlay02.log、PIE_20261229_060224/Result.json |
| T2 | Blender 逐帧回放两份 PIE 的组件变换和手形权重。检查接触间隙、握点漂移与三角面相交。两次最终回放均通过。 | Replay02.json、MainReplay02.json。每份记录输入 SHA-256、全握样本数与各手指间隙 |

主线首次 MainPlay01 成功完成住宅四项动作和携单转场。测试角色在警局距电话 190.36 cm，超出 190 cm 检测范围，接报断言失败。两份巡检脚本的目标 X 从 −6750 改为 −6734，在 CheckHome 增加按键前的距离断言。复测按键前实测 173.10 cm，游戏阈值及编译产物未变。日常 Play02 使用修改前的巡检脚本，main 的最终实测使用修改后的脚本。两版输入哈希见 Synced.json 和 Synced2.json，旧脚本在日常验证目录 TestV1。

第一次运行 Play01 的按键和转场成功，几何回放未通过。Replay01.json 记录了伸手时擦门框 8 帧和听筒与底座重叠 215 帧。Probe.txt 对比门框前不同横移结束时刻，改为 0.42 秒完成横向对位、0.52 秒完成向前接近。原听筒竖直抬升约 4.198 cm 才与承托面分离，住宅落位取 4.23 cm，靠耳目标不变。收手增加腕部旋转留在画面中的时间。

| 动作 | 日常帧数 | main 帧数 | 日常全握样本的拇指 / 食指最近间隙，mm | 检查对象 |
| --- | ---: | ---: | --- | --- |
| 杯子 | 286 | 295 | 0.79 / 1.12 | 杯体、取货单、蜡烛、蜡烛盒、餐具、桌面 |
| 取货单 | 813 | 820 | 1.31 / 0.56 | 票据、移开的杯子、蜡烛、蜡烛盒、餐具、桌面 |
| 听筒 | 556 | 566 | 0.61 / 0.67 | 听筒、支架、餐边柜 |
| 门钮 | 318 | 327 | 1.73 / 1.40 | 圆钮、门扇、门框、门口墙体 |

计入手与物品的相对运动及松开过程。全握段要求握点误差低于 0.25 mm，代表姿态的拇指、食指到目标表面各小于 2.5 mm。间隙取形态顶点至源网格表面的最短距离。纸张翻面另测托握。手部检测包含整只手及其衣袖，未将衣袖、指甲和手掌分别统计。采样使用游戏时间，动作段以 `slomo 0.34` 提高时域分辨率，结束后恢复 1。接触复核采用源网格与实测变换，不覆盖 GPU 最终顶点、两帧之间的位置、电话线缆或任意其他物体。

两份最终 PIE 日志各有 13 条 `LogAutomationTest: Error: Condition failed`，均在本次脚本启动之前出现，I03 也有相同记录。以上结论限本次交互断言和指定几何检查。编译器原有 Fab 插件依赖提示、引擎头文件顺序提示和 AnimationAssetCommands.cpp 的 C4996 保留。

### 复现方式

日常工程中，PR01、PR02 源件分别位于 `Saved/Verification/Prologue_Breakfast01/Release/Morning01/PR01_Game.blend`、`Saved/Verification/Prologue_Rooms02/Export/Rooms02/PR02_Game.blend`。下列 PowerShell 命令从工程根目录运行，`$UE` 为现有 UnrealEditor.exe，`$Blender` 为 Blender 4.5.3。关闭编辑器再编译。脚本自动为新 PIE 创建目录。

```powershell
.\Tests\BuildEditor.ps1
$project = (Resolve-Path .\WastelandAdventure.uproject).Path
$check = (Resolve-Path .\Tests\Prologue\CheckHome.py).Path
$art = (Resolve-Path .\ArtSource\Blender\Prologue\Hands11\Scripts).Path
$logs = (Resolve-Path .\Saved\Verification\FP11).Path
$tag = Get-Date -Format yyyyMMdd_HHmmss
$map = '/Game/Maps/Prologue/Rooms02/L_PR02_MercerHome'
& $UE $project $map -NoLiveCoding -NoSplash -d3d12 -RenderOffscreen -ResX=1920 -ResY=1200 -unattended -nop4 -multiprocess -nosound -ModelContextProtocolPort=8231 "-ABSLOG=$logs/Check_$tag.log" "-ExecutePythonScript=$check" | Out-Host
$run = Get-ChildItem $logs -Directory -Filter 'PIE_*' | Sort-Object Name -Descending | Select-Object -First 1
$pr01 = (Resolve-Path .\Saved\Verification\Prologue_Breakfast01\Release\Morning01\PR01_Game.blend).Path
$pr02 = (Resolve-Path .\Saved\Verification\Prologue_Rooms02\Export\Rooms02\PR02_Game.blend).Path
& $Blender --background --factory-startup -t 6 --python-exit-code 17 --python "$art/Contact.py" -- $pr01 $pr02 "$($run.FullName)/Result.json" "$logs/Replay_$tag.json"
```

制作时分别以同样的 Blender 后台参数执行 `--python Home.py -- <PR02> <新目录>` 与 `--python Review.py -- <新预览目录>`。UE 导入为 `-ExecutePythonScript=<Hands11/Scripts/ImportUE.py>`，仅用于目标包尚不存在的首次导入。两个工程各自的动作验证使用同一份脚本，main 的 Blender 复核读取日常工程的两份原始源件。

## 历史测试复用

- I03-01 的双面纸张资产与托握手形。I03 交付清单 44 项在两树匹配。保留 I02-H01 的 FP10 基形、贴图和衣袖，以及 FP09-01 的原手型和早餐桌源件。旧版角色代码与测试条件已有差异，未沿用历史动作测试结论。
- 源件 SHA-256 在两份回放报告。初始清单 Before.json 的 SHA-256 为 `19f2c8cee9b7c300a0f44aae76962e0f3bdec25d33ae3c027288a8fd589ba00c`。住宅地图为 `88a41c9c2d5be75b460514305dfb312d9f535c0b8ca2ab620afb5bcbdbf57367`，警局地图为 `a55ce8942d289119c4e39cf57e94c7320d3e0dc86a7e87a62abb7b84b64a82bb`。

## 本轮未执行

未运行整条 VisualWalk 或旧版 Hands09 专项，未跑医院、战斗及 T4 完整回归。定向 PIE 使用静音，未验证音效、发布包烹饪或其他分辨率。

## 待人工验收

在正常速度下观察小指跟随、翻纸时掌心、听筒回落重量感和圆钮转腕。重点看快速放手时有没有指节跳变、袖口遮挡或动作停顿。可选电话不影响离开住宅。
