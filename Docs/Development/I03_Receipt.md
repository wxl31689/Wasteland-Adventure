# I03 取货单与 I02 木门的第一人称掌心动作

2026-12-28 至 29 日 · [交互设计](I03_Design.md) · [木门手型](I02_Hand.md) · 两张独立测试图

## 试玩

| 入口 | 操作 | 观察位置 |
| --- | --- | --- |
| [取货单](../../PlayReceipt.cmd) | 看向桌面按 E 拿起，再按 E 翻面。R 切换远近，Q 放回。 | 背面保持在正常距离，观察拇指根部、掌纹和两根外侧手指。翻回正面时确认手指松开。 |
| [木门](../../PlayWoodDoor.cmd) | 从初始位置按 E。开门后按下再松开 R 重置，也可以在开锁前按 Q 取消。 | 从拇指一侧接近执手，握紧时手背朝上，松开后手掌朝向自己，再退到画面右下。 |

I03 演示的是默瑟家早餐桌上的一个线索。正面是 11 月 10 日上午 9 点取蛋糕，背面是莎拉写的 Tomorrow。翻面时有中文释义。只记录本次试玩看过的面和拿起次数。离开关卡后不持久化。

## 动作和资源

- 保留 FP10 木门手模、门把枢轴、握点和声音时序。改变接近角度，脱把后降低收手速度，让前臂旋转时手指有时间展开。门的状态机、碰撞和地图未改。
- 在独立住宅副本中复用 I01 检测和角色。近景阅读期间暂时接管输入，放回后恢复原视线和移动。正式场景中的杯子和电话交互未改。测试图里的咖啡杯处于移开状态。
- [手模](../../ArtSource/Blender/Interaction/I03/PaperHand.blend) 沿用 FP10 的手型、腕骨、袖口和材质，独立保存 Relax、Slide、Tuck、Paper、Cradle 五个形态。食指和中指压纸，拇指探到纸下。翻面时无名指、小指和小鱼际向内收，反向翻动则逐步放松。远景阅读给掌根留空间，近景优先看清字迹。
- [游戏纸单](../../ArtSource/Blender/Interaction/I03/Receipt_Game.blend) 和 [细分源文件](../../ArtSource/Blender/Interaction/I03/Receipt_High.blend) 分开。16 × 8.4 cm，416 个三角形，卷边后最低至最高约 0.022–0.417 cm。印刷面与手写面分区展开。2048 × 2048 底色、法线及 ORM 独立导入。手和薄纸不新增阻挡碰撞。

## 第一人称画面

来自日常工程的 UE5.9 D3D12 玩家视口，原始 PNG。纸单在正常速度下检查正反面，捏取、翻到一半和收回另用 0.36 倍速取帧。门的连续细节以 0.27 倍速取帧。两张图均另做正常速度输入验证。

| 捏住纸边 | 正面阅读 | 翻面途中 |
| --- | --- | --- |
| ![捏纸](I03/Pinch.png) | ![取货日期](I03/Front.png) | ![翻腕](I03/Turn.png) |

![背面阅读与掌心托握](I03/Reverse.png)

| 拉近看字 | 转回正面放回 |
| --- | --- |
| ![背面近看](I03/BackClose.png) | ![放回](I03/Return.png) |

| 靠近执手 | 握住 | 退离执手 |
| --- | --- | --- |
| ![接近](I03/Offer.png) | ![握柄](I03/Grip.png) | ![松手](I03/Withdraw.png) |

![开门后张指收手](I03/OpenPalm.png)

### Blender Cycles 审图

| 双面印刷 | 捏取姿态 | 掌心托握姿态 |
| --- | --- | --- |
| ![纸单](../../ArtSource/Blender/Interaction/I03/BothSides.png) | ![捏取](../../ArtSource/Blender/Interaction/I03/Pinch.png) | ![掌心](../../ArtSource/Blender/Interaction/I03/Cradle.png) |

这三张图只检查纸面和手型，手部单独布光，未同时放置纸单。接触间隙由下方 UE 轨迹与源网格核对。

## 本轮实际执行

Win64，UE 5.9.0 Preview 2 CL 61469031，D3D12 SM6，GTX 1650，Blender 4.5.3 LTS。日常工程基准 HEAD 为 `f81bae236c517919ffe9419e743b48dd5c5990d5`，main 为 `1f37304b334b3e587266c52c4abc1662e47b12db`。两者都有既存工作区改动，配置文件哈希也存在差异，分别编译和验收。

除表中特别说明外，日志和测量文件在日常工程 `Saved/Verification/I03/`。各树自己的 UE 日志在同树同名目录。截图和轨迹位于 `Saved/Verification/<表中轨迹目录>` 下，轨迹文件名为 `Result.json`。

### T0 与 T1

- 两树 `Before.json` 的 SHA-256 为 `a6b8cd0639a90089c7fb0dc61251eb11884ee517d602d3465fcc0422ca367e4a`。对比日常工程 126 项、main 131 项输入。其中变动的既有文件为 WAWoodDoorLab.cpp、CheckDoor.py 和追加的 TestBaseline.md，其余 123 和 128 项未变。包括原木门地图、住宅、警局、医院、I01 核心和 FP10。新增与修改的交付文件哈希见 `Delivery.json`，不含测试基线自身。
- `Slip1.txt` 和 `Receipt.json` 记录纸张完整性、朝向、UV、尺寸及两版源文件重开。初版 `Hand1.txt` 经 Blender 生成并重开。历史轨迹试算 `ContactOld1.json` 没采到完整握持，修正采样范围后的 `ContactOld2.json` 只作初版预检。
- 第一次增加托握时无名指侧出现自交，见 `PalmSet1/Topology.json`。修正手指变形边界后，`Palm2.txt` 和 [Topology.json](../../ArtSource/Blender/Interaction/I03/Topology.json) 记录基形、静态姿态和过渡共 18 个皮肤采样，未检出非相邻三角面交叠。甲片和衣袖不属于这项皮肤自检。重新布光的掌面图记录在 `RenderPalm.txt`。
- `PalmTravel.py` 和 `PalmTravel.json` 单独核对了捏纸与托握两种姿态。以基形每个指尖最后 4.5 mm 的皮肤顶点为样本，取其质心位移。无名指 23.820 mm，小指 29.201 mm，其余三指在记录精度内为零。该项测量的是形态变化，未计前臂整体转动。

### 编译与引擎导入

- 初版 `Build1.txt`、`CBuild1.txt` 通过。调整掌心后 `Build2.txt` 记录 C4459，局部名称与开门标识冲突。改为 Supination 后，`Tests/BuildEditor.ps1` 实际编译及链接通过，见 `Build3.txt`、`CBuild2.txt`。
- `Import01.log` 记录通过 UE 的 `-ExecutePythonScript=Tests/Interaction/CreateReceipt.py` 创建独立关卡及七个包。首轮 `Play01.log` 的 12 项状态检查通过，但手掌在近景背面被裁掉大半。首版封存在 `BeforePalm/`。只重导本轮手部网格及配套骨架，见 `Import02.log` 和 `Import.json`。原独立图和另外五个包未变。导入时有 FBX 绑定姿势缺少父节点的警告，随后引擎记录有效绑定姿势，重开后实测了五个形态。
- `L_I03_Receipt.umap` 的 SHA-256 为 `67c58cdecf0c5cdab478619101b784fae268d86db02aa7e467501aafaf6fb9b5`。手部源文件为 `e0af362443f4aa5c6fd83347f00815d1fa2789ab6eb42b7711f56a9be52604cd`，UE 骨骼网格为 `32e9fac485e0102b127165af5b0c809e913d7c3e452ad42eadfc5d7e664cd8c4`。

### T3 实机与 T2 接触

| 工程及动作 | UE 日志 | 轨迹目录 | 交互检查 | 可见姿态 | 完整握持 | Blender 回放 |
| --- | --- | --- | --- | --- | --- | --- |
| 日常取货单 | Play02.log | I03/PIE_20261229_004045 | 15/15 | 908 | 649 | Replay02.json |
| main 取货单 | MainPlay01.log | I03/PIE_20261229_004408 | 15/15 | 860 | 601 | MainReplay01.json |
| 日常木门 | Door01.log | I02Hand/PIE_20261229_004246 | 8/8 | 433 | 94 | DoorReplay01.json |
| main 木门 | MainDoor01.log | I02Hand/PIE_20261229_004526 | 8/8 | 433 | 94 | MainDoorReplay01.json |

- 通过 UE 玩家输入触发取单、转开视线、半途取消、持续按键、拉近、翻面、忽略连按、反向翻回、放回、再次取单和翻面中途放回。复核了视线、纸张和输入恢复。木门验证了按键、开锁前取消、握紧、开门、恢复、重置和收手。检查回放输入、原始截图和 Result.json 的 SHA-256。
- 用手部局部 +Z 代表手背法向，和从相机指向掌内采样点的单位向量做点积。接近 +1 表示掌面朝向相机。日常取货单由正面 −0.9473 转为背面 +0.9527，再回到 −0.9473。木门从握紧 −0.4241 转为收手 +0.9691，收手时 Relax 权重约 0.77。两树截图都能看到手掌。放大阅读时背面左下角有少量裁切，字迹完整。
- 将实测世界变换和形态权重施加到 Blender 源网格。取货单每树各有 48 个完全托握采样。手与纸、手或纸与咖啡杯、蜡烛盒、蜡烛未测到三角面相交，手和纸相对桌面平面的最低距离分别约 1.675、0.218 mm。完整捏持时三指最近顶点间隙 0.508–1.307 mm。木门回放未测到手与执手、锁舌、门框、门板相交。握紧时五指间隙范围 0.855–2.537 mm。两者锚点偏差在记录精度内均为 0 mm。结论限于采样到的姿态，不保证帧间和其他关卡。
- 四次最终运行日志各有 13 条 `LogAutomationTest: Error: Condition failed`，均在对应脚本输出目录日志之前，旧 I02 记录中也存在。上表只统计本轮交互断言，未将引擎启动检查计为通过。

## 历史测试复用

沿用 I02-H01 已核对的 FP10 皮肤、服装、材质和基础拓扑，FP10_Game.blend 的 SHA-256 为 `b683036832b6c93c0d2f04c5b1b19b772465f095b8561c505e199810efde2051`。沿用 I02-02 门体结构和 I02-04 未改动的音效时序。原桌面与道具源件采用 [FP09](../World/FP09_Grip.md) 的 PR01_Game.blend，SHA-256 为 `8bcf5fb7f47b5eb2bc4230f39e5f1c0168f8ac64c73af88cd953d25cf9c59026`。未用旧轨迹代替新版手势的实测。

## 本轮未执行

未在正式序章或医院部署，未修改剧情、角色蓝图、存档或其他物件动作。测试使用 `-nosound`，未复测听感。未运行打包、完整回归、其他帧率和宽高比的专项检查。

## 待人工验收

按正常速度体验。检查木门脱把后露掌的时机、取货单翻面时腕部转动与指腹力度，以及中文提示与背面字迹。保留手感和写实程度供人工判断。

## 复核命令

在各工程根目录运行。使用已安装的 Blender 和 UE5.9，`$room` 为保留的 PR01 游戏源文件。导入只在首次生成独立图时运行，验收使用已保存的测试图。以下示例中的新输出目录和日志名需未占用。

```powershell
$art = 'ArtSource/Blender/Interaction/I03'
$test = 'Saved/Verification/I03'
$room = 'Saved/Verification/Prologue_Breakfast01/Release/Morning01/PR01_Game.blend'
& "$art/Scripts/Lettering.ps1" -OutputFile "$test/NewPrint.bmp"
blender --background --factory-startup -t 6 --python-exit-code 17 --python "$art/Scripts/Receipt.py" -- $room "$test/NewPrint.bmp" "$test/NewPaper"
blender --background --factory-startup -t 6 --python-exit-code 17 --python "$art/Scripts/PaperHand.py" -- "$test/NewGrip"
.\Tests\BuildEditor.ps1
$proj = (Resolve-Path 'WastelandAdventure.uproject').Path
$options = @('-NoLiveCoding','-NoSplash','-d3d12','-RenderOffscreen','-ResX=1920','-ResY=1200','-unattended','-nop4','-multiprocess','-nosound','-ModelContextProtocolPort=8231')
$check = (Resolve-Path 'Tests/Interaction/CheckReceipt.py').Path
$door = (Resolve-Path 'Tests/Interaction/CheckDoor.py').Path
UnrealEditor.exe $proj /Game/Maps/Tests/L_I03_Receipt @options "-ExecutePythonScript=$check" "-ABSLOG=$PWD/$test/NewReceipt.log"
UnrealEditor.exe $proj /Game/Maps/Tests/L_I02_WoodDoor @options -I02HandReview "-ExecutePythonScript=$door" "-ABSLOG=$PWD/$test/NewDoor.log"
# $paperRun 和 $doorRun 分别取两份日志中 I03 output 和 I02 output 打印的目录。
blender --background --factory-startup -t 6 --python-exit-code 17 --python "$art/Scripts/Contact.py" -- $room "$paperRun/Result.json" "$test/NewReplay.json"
blender --background --factory-startup -t 6 --python-exit-code 17 --python ArtSource/Blender/Interaction/I02/Scripts/CheckContact.py -- "$doorRun/Result.json" "$test/NewDoorReplay.json" ArtSource/Blender/Interaction/I02Hand/FP10_Game.blend
```
