# FP12 | Mercer 住宅第一人称抓握

2026-12-29 · 仅改手部表现。早餐顺序、取货单、住宅电话的可选性、门轴、碰撞和携单到警局的规则保持原样。

## 试玩

运行 `PlayPrologue.cmd`。走近早餐桌，看向桌面，按 **E** 入座。每次动作收完再按一次 **E**，依次拿杯、取单、起身。起身后先试侧柜上的座机，再到玄关按 **E**。住宅电话可跳过。验收时请用正常游戏速度看下面四个细节。

| 位置 | 人工观察重点 | UE 实机关键帧 |
| --- | --- | --- |
| 杯子 | 先张手，靠近时减速。各指分开合拢，托稳杯身才提起。落桌后先松指再翻掌。 | [半握](FP12/CupWrap.png) · [提起](FP12/Cup.png) · [收手](FP12/CupPalm.png) |
| 取货单 | 指腹搓出纸边，拇指托住一角。翻读时掌心转向镜头，停读时手腕有小幅调整。 | [夹起纸角](FP12/SlipTuck.png) · [正面](FP12/Slip.png) · [背面](FP12/SlipBack.png) |
| 听筒 | 握住中段，先向上避开支座，再转向耳边。挂回后手掌摊开，听筒留在原处。 | [扣指](FP12/PhoneCatch.png) · [提起](FP12/Phone.png) · [放回](FP12/PhonePalm.png) |
| 门钮 | 指尖绕过门框，握稳后腕部带动门钮。门扇开始动后卸力，手指松开，门钮自行回弹。 | [合指](FP12/DoorSeat.png) · [转腕](FP12/DoorTurn.png) · [松手](FP12/DoorPalm.png) |

## 制作依据和范围

[CD PROJEKT RED 的动捕访谈](https://www.cdprojektred.com/en/blog/186/capturing-movement-performance-and-motion-capture-transcript-included)介绍了为表演者提供与游戏中相符的道具。[顽皮狗的《神秘海域 4》开发回顾](https://www.naughtydog.com/blog/uncharted_4_climbing_legacy_of_thieves_collection_pc)介绍了攀爬时如何随目标距离与角度控制伸手。本次借鉴这两点，沿用住宅实际道具尺寸，给杯身、纸角、听筒与球形门钮分别设置握点和进出方向。没有提取商业游戏动画或角色资源。

- 数据来自 [Reyhaneh Sabbagh 的 Grasp-Dataset，固定修订版](https://github.com/Reyhaneh-Sabbagh/Grasp-Dataset/tree/83fa3bdcdda37b5f80978fc7f8c17a1de04dfc7b)。选取 0、1、4、5、6 号参与者 Task 1 中左右两种目标方向的 20 次移杯。只使用 10 份特征表提取统计量。输入 SHA-256、署名与结果见 [Profile.json](../../ArtSource/Blender/Prologue/Hands12/Profile.json)。未分发原始采样表。
- 伸手与握持分段，按真实时间间隔积分腕速，对归一化路程取中位数。伸手段时长中位数 762 ms，腕速峰值在该段约 35% 处，抓握段中位数 191 ms。住宅桌面短距离伸手用 660 ms，保留 191 ms 收握时间。前段快、末段慢，落桌后留给手指足够时间再撤腕。
- 用拇指到四指的间距分别估算收拢量。例如在握持段的四分之一处，食指约 24%，中指约 46%，无名指约 33%，小指约 41%。Blender 在各道具预张与握紧形状之间生成三档过渡，拇指对掌按食、中指加权近似。三组 9 个过渡形状中重做 3 个、新增 6 个。UE 对相邻形态交叉插值，放开时走独立指形。
- 移杯测量只提供节奏和指距统计。听筒与门钮在各自形状上适配，纸张沿用 I03 夹取手型，调整腕部和纸张轨迹。这里没有四个动作的演员逐指骨骼录制，也没有改变视角控制。

## 本轮实际执行

测试机为 Windows x64，Blender 4.5.3 LTS，UE 5.9.0-61469031，D3D12。日常工作树测试前 HEAD `f81bae236c517919ffe9419e743b48dd5c5990d5`，主线测试前 HEAD `78e7fa6a2e26f5140e455537366179c252aac95a`。各工程日志目录为 `Saved/Verification/FP12/`。编译副本、导入、建模及两组几何回放日志统一保存在日常工作树。 前后校验按 Before.json、Synced.json、Import.json 与 Delivery.json 分列。Delivery 不自包含基线条目，基线按各自原件附加。工作树保留的本地内容不随条目提交。

### T0 与 T1

道具、旧手模、场景、脚本与配置按 SHA-256 保护。日常工作树原有 180 个输入中，4 个实现或验证文件变动，加基线共 5 项。主线原有 185 个输入同样只允许这 5 项变化。新增 WAHomeReach.h、独立 Hands12 资源和报告。对应目录见 [Blender 源文件](../../ArtSource/Blender/Prologue/Hands12/HomeHand.blend) 与 [UE 资源](../../Content/BenRenZaiChang/CedarHollow/Prologue/Hands12/)。

Measure.txt、Make1.txt、Review1.txt、Import01.log 与 Import.json 记录从统计到入库。新手模保留 34,101 个顶点及 1 套 UV，源文件可重开，48 组指定皮肤插值采样未检出非相邻三角面自交。导入得到 20 个形态目标，沿用 M_FP10_Mercer。未新增物理资产。

交付前按仓库的 LF 规则重新生成 Profile.json。LF/MeasureLF.txt 记录统计脚本复测。除换行外与首次统计逐字节一致，Shapes.json 的来源校验值已同步，模型和动作数值未变。Synced.json 保留首次同步结果，最终文件以 Delivery.json 为准。

### 编译与 T3

日常 Build1.txt、Build2.txt 与主线 CBuild1.txt 编译成功。日常 Play3.log、PIE_20261229_100053/Result.json 和主线 MainPlay1.log、PIE_20261229_100513/Result.json，均完成 16 项状态检查、23 张截图。涵盖远处阻挡、起身与取消、动作中输入锁定、指形先后、放杯位置、收单状态、可选座机、门钮回弹、携单到警局及签字。门扇开至 14° 后转场。页面上方选取日常工作树 12 张原始 PNG。

两次最终 PIE 在脚本启动前各出现 13 条 LogAutomationTest 的 Condition failed，与 FP11 同类。单列为未定位的启动错误，不计为通过项。住宅测试以其自身断言、PLAY_OK、退出码和记录文件为准。

### T2 接触回放和动作对照

Replay3.json 和 MainReplay1.json 分别复核 5577 和 5548 帧。所测网格未检出相交。握紧时计算手部与物体局部锚点在世界空间的偏差，阈值 0.25 mm。两次回放最大值小于 0.01 mm。此数值反映挂点跟随精度，指腹与表面的距离另列。拇指、食指在握紧采样中的最近距离均小于 2.5 mm。

| 动作 | 日常帧 | 主线帧 | 日常最大握点偏差 mm | 主线最大握点偏差 mm | 日常拇指 / 食指间隙 mm | 峰速 cm/s | 最长停腕 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 杯子 | 960 | 945 | 0.000014 | 0.000012 | 0.79 / 1.12 | 242.8 → 153.7 | 85 → 206.4 |
| 取货单 | 2132 | 2118 | 0.000200 | 0.000214 | 1.31 / 0.56 | 194.6 → 143.6 | 864.5 → 172.9 |
| 听筒 | 1523 | 1524 | 0.000270 | 0.000270 | 0.61 / 0.67 | 175.7 → 153.8 | 102 → 215.6 |
| 门钮 | 962 | 961 | 0.000075 | 0.000019 | 1.73 / 1.40 | 208.2 → 169.5 | 291.6 → 0 |

后两列为 FP11 → FP12 日常工作树样本。Metrics.py 读取 FP11/PIE_20261229_055328 与本轮的 Result.json，输出 Metrics3.json 和 MainMetrics1.json。用游戏时钟和手部组件原点相邻采样计算速度，连续低于 0.01 cm/s 计作停腕。两次采样密度不同，数字只作观察。杯子落桌和挂回电话时手腕刻意留在原处让手指先展开。停腕期间手指仍在运动。

### 失败记录和修正

首次 Play1.log 在握杯截图读回时跨过约 95 ms，漏掉半握峰值。调整测试慢放与截图时点，保留原断言阈值和正常试玩速度。Play2 的状态检查完成，Replay2.json 发现握听筒前约 0.780–0.791 秒有 6 帧相交。Consider2.txt 用 1 ms 步长在源模型比较三条路径。住宅接近段的横移终点从局部时刻 0.577 提前到 0.535，保留垂直落手与收指节奏。该段按 0.86 倍动作时钟推进，实际提前约 49 ms。修正后重新编译和实测，没有移动电话或取消碰撞。

## 复核方法

以工程根目录为起点。下列路径中的 `<...>` 由本机实际绝对路径替换。`<目录>` 指 `ArtSource/Blender/Prologue/Hands12`，`<日志>` 指日常工作树 `Saved/Verification/FP12`。每个新输出目录或文件须单独命名。只想试玩时无需制作、导入或编译。

```text
python -B -X utf8 <目录>/Scripts/Measure.py <日志>/Reference <新统计文件.json>
blender --background --factory-startup -t 6 --python-exit-code 17 --python <目录>/Scripts/Fingers.py -- <新建模目录>
blender --background --factory-startup -t 6 --python-exit-code 17 --python <目录>/Scripts/Review.py -- <新渲染目录>
.\Tests\BuildEditor.ps1
UnrealEditor.exe <工程.uproject> /Game/Maps/Prologue/Rooms02/L_PR02_MercerHome -NoLiveCoding -NoSplash -d3d12 -RenderOffscreen -ResX=1920 -ResY=1200 -unattended -nop4 -multiprocess -nosound -ModelContextProtocolPort=8231 -ABSLOG=<新日志.log> -ExecutePythonScript=<工程>/Tests/Prologue/CheckHome.py
blender --background --factory-startup -t 6 --python-exit-code 17 --python <工程>/ArtSource/Blender/Prologue/Hands11/Scripts/Contact.py -- <PR01_Game.blend> <PR02_Game.blend> <当次PIE目录>/Result.json <新回放.json>
```

1. 统计脚本依赖 NumPy。源特征表使用 Profile 列出的版本、文件名及校验值。建模读旧源文件和当前 Profile，导出独立副本。渲染读 Hands12 已保存的源文件。三张 [接触](../../ArtSource/Blender/Prologue/Hands12/CupTouch.png)、[握听筒](../../ArtSource/Blender/Prologue/Hands12/Catch.png)、[转门钮前](../../ArtSource/Blender/Prologue/Hands12/KnobLoad.png) 为 Cycles 单手检查图。
2. 首次在没有 Hands12 包的工作树导入时，用上面 UE 命令换成 `-ExecutePythonScript=<目录>/Scripts/ImportUE.py`，另取独立日志。UE 骨骼网格与骨架只导入一次。主线按导入清单校验同一对原生包，无需二次导入。已有成品的工作树直接使用已验证的包。
3. 主线通过临时英文路径入口执行同一编译脚本。PIE 用两份工程各自的模块和住宅场景。动作期间仅测试脚本用 `slomo 0.14` 加密采样，之后复位。截图来自 UE 游戏视口。每次游戏使用独立的 `PIE_日期_时间` 目录。
4. 几何回放所用两个场景源文件位于日常工作树 `Saved/Verification/Prologue_Breakfast01/Release/Morning01/`、`Saved/Verification/Prologue_Rooms02/Export/Rooms02/`。按帧重建手的形态权重与世界变换，检查杯、纸、听筒、门钮与周围餐具、烛台道具、电话座、柜面、门框、门扇等指定网格。回放用源网格三角面，不覆盖 GPU 最终顶点、所有场景表面或帧间连续运动。纸单的环指与小指允许离纸，验收指距看拇、食两指。

## 历史测试复用

FP11-01 仅复用原手模、材质、夹单与分件门的既有资产依据。改动前两树与 FP11 交付清单各 39 项匹配。沿用原室内道具与交互碰撞。历史轨迹只用于数值对照。新手型、接触和实际运行全部重新验证。

## 本轮未执行

未做完整序章回归、医院流程、打包、T4 或音频验收。定向 PIE 用 `-nosound`，警局通话检查只确认状态推进。未修改地图、正式碰撞、剧情内容或配置。

## 待人工验收

按本页开头路线试玩。请留意指腹贴合、纸背停读、接听时耳边遮挡、放下物品后的翻掌幅度，以及正常速度下手腕动作是否仍显生硬。
