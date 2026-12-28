# I02 木门交互 · Mercer 的右手

2026-12-28 · Cedar Hollow · 第一人称独立测试图 `/Game/Maps/Tests/L_I02_WoodDoor`。沿用 [尺寸审核](I02_HandDesign.md) 和 [I02 木门交互](I02_WoodDoor.md) 的腕点与门把行程。

## 试玩

运行项目根目录 [PlayWoodDoor.cmd](../../PlayWoodDoor.cmd)。从初始位置按 E，观察食指和拇指包住执手、手背随下压转动、手指张开收回的过程。开门后按下并松开 R 重置。也可在按 E 后、门扇开始转动之前按 Q，看手是否自然退回。

## 本轮范围

- 只将 `WAWoodDoorLab.cpp` 内的手部资源路径切至 `/Game/BenRenZaiChang/CedarHollow/Interaction/I02Hand/SK_FP10_Mercer`。原有第一人称角色、门的碰撞与声音、输入、握点和时间曲线均保留。未替换序章住宅、警局正式关卡或医院场景中的资产。
- [游戏模型](../../ArtSource/Blender/Interaction/I02Hand/FP10_Game.blend) 与 [细分源文件](../../ArtSource/Blender/Interaction/I02Hand/FP10_High.blend) 分开保存。Metric，1 BU = 1 m，基形腕点至最长指尖 18.52 cm。连同衣袖的整体长度约 70.62 cm。34,101 个源顶点、67,430 个三角形、一个材质槽，保留腕骨与 Relax、Hook、Phone 三个变形目标。Phone 是旧握姿的通道名。
- 手背骨点和肌腱高低错开。修整虎口、小指与无名指的指蹼、弯曲时的指腹褶皱，用三角形上的重心坐标把薄甲片贴在五指指床上。袖口收窄，增加折边、压线、褶皱和扣眼。沿用原角色蓝衬衫的配色。
- 贴图为 2048 × 2048 的 BaseColor、DirectX Normal 与 ORM。颜色区分关节、掌面和血管，法线与粗糙度表现皮纹、甲面和布纹。游戏材质使用常规 PBR。图集按部位投影，部分 UV 共用，不能直接用作唯一烘焙 UV。

## 画面

### UE5.9 实机

日常工程 D3D12 PIE 的玩家视口，1526 × 1030，原始截图。取景时使用 `slomo .27`。另在正常速度下完整执行一次开门与一次取消操作。下列时间是动作时钟中发出截图请求的时刻。

| 伸手 0.360 s | 接近 0.606 s | 握紧 0.849 s |
|---|---|---|
| ![伸手](I02Hand/Reach.png) | ![接近](I02Hand/Hook.png) | ![握紧](I02Hand/Grip.png) |

![下压 1.106 s](I02Hand/Turn.png)

| 推门 1.356 s | 松开 1.667 s | 收手 1.793 s |
|---|---|---|
| ![推门](I02Hand/Push.png) | ![松开](I02Hand/Release.png) | ![收手](I02Hand/Withdraw.png) |

### Blender Cycles 近景

以下为游戏源网格的离线审图，1120 × 800，24 采样。使用独立棚灯，未放门体。

| 伸手 | 握持 | 侧面 |
|---|---|---|
| ![Relax](../../ArtSource/Blender/Interaction/I02Hand/Reach.png) | ![Phone](../../ArtSource/Blender/Interaction/I02Hand/Grip.png) | ![Hook](../../ArtSource/Blender/Interaction/I02Hand/Turn.png) |

## 本轮实际执行

本地测试目录为各工作树的 `Saved/Verification/I02Hand/`。两份工程的基准提交分别是日常 `f81bae236c517919ffe9419e743b48dd5c5990d5` 和 main `daec871777f5808f4ee485caa851c9005eeb6a45`，均含本轮未提交输入。Win64，UE 5.9.0 Preview 2 CL 61469031，D3D12 SM6，GTX 1650，Blender 4.5.3 LTS。前置检查见 `Saved/Verification/I02/Probe.txt`。

- **T0**　检查 HEAD、差异和 SHA-256。输入见 `Before.json`，SHA-256 为 `0f8fda001e6d603703c52b3676600596d69d8c1ae89de443bdcbc408c62700a4`。交付文件逐项哈希见 `Delivery.json`。两树分别核对原有 82 与 87 个输入，预期变动限于木门测试模式、两份检测脚本及追加的测试基线。其余 78 与 83 个受检输入保持不变，含两树中的所有受检地图、FP09 和配置。
- **T1**　原手模 SHA-256 为 `28b8a3973bab64edaefcf9a9e4a533fdea71c7ac905bb0f1296795e65c0b5c10`。检查网格有效性、封闭边、面朝向、UV 数值、贴图打包、变形目标、高模和游戏版重开结果。初版贴图边界错误见 `Make1.err`。第二版出现指蹼、拇指和指节折叠，见 `Topo2.json`。沿网格邻接关系平滑原姿态并保留接触半径后，`Make3.txt`、`Topo3.json` 记录最终结果。基形及弯指过程共 10 个采样，皮肤 43,810 个三角形未检出非邻接面相交。嵌入皮肤的甲片与衣物缝线未纳入这项皮肤自检。
- **导入和编译**　`Import01.log` 记录独立的网格、骨架、材质及三张贴图。FBX 提示绑定姿势未存齐父节点，UE 导入了单骨骼、67,430 三角形和三个变形。第一次 PIE 发现材质槽没有持久化，见 `Play01.log` 及 `PIE_20261228_183011/Result.json`，判为失败。改为复制材质槽、显式写回数组再保存，见 `Bind01.log`。重新启动后在玩家组件上核对了实际网格、材质和三个变形通道。两个工作树分别通过 `Tests/BuildEditor.ps1` 编译，日常工程的 `Build1.txt` 与 `CBuild1.txt` 记录实际构建。
- **T3**　重开 UE 后核验手部网格、材质及变形通道。按键触发取消和完整交互，检查可见性、下压时握姿权重、开门后解锁、按住与松开 R 以及慢速录图后收手。两树分别 8 项断言通过。各自的成功日志仍有 13 条 PIE 前的 `LogAutomationTest: Error: Condition failed`，与此前 I02 启动记录一致。未判定这些引擎启动检查通过。
- **T2**　按该轮玩家的视口采样，用实际变形权重、手和门的世界位置与旋转驱动源网格，检查手与执手、锁舌、门板及门框。核对了 PIE 完成标志和报告中的文件哈希。完整握持时局部握点偏差在记录精度内为 0.0000 mm。

| 工程 | UE 日志及轨迹 | 可见手部姿态 | 其中完整握持 | 收回后门体姿态 | 检出相交 | 几何报告 |
|---|---|---:|---:|---:|---:|---|
| 日常 | Play02.log · PIE_20261228_183212/Result.json | 415 | 94 | 164 | 0 | Replay02.json |
| main | MainPlay01.log · PIE_20261228_183555/Result.json | 408 | 94 | 165 | 0 | MainReplay01.json |

UE 日志和轨迹各存于对应工作树，两个几何报告都存于日常工程测试目录。门体游戏网格两树 SHA-256 相同。下表为 188 个完整握持采样中，各手指最近顶点至执手三角面的间隙范围，单位 mm。目标为 0 至 3 mm。

| 拇指 | 食指 | 中指 | 无名指 | 小指 |
|---:|---:|---:|---:|---:|
| 1.1031–1.1034 | 1.4520–1.4524 | 2.5373–2.5376 | 1.9892–1.9896 | 0.8548–0.8549 |

该测量覆盖离散源网格姿态，未逐像素检查 GPU 蒙皮结果，也无法排除相邻采样之间的瞬时穿插。实机截图中手背和袖扣随腕部转动，握把、推门及收回各阶段可辨。近镜头下袖子后段布纹仍有拉长感。

## 复现与文件核对

从项目根目录执行。Blender 的输出目录及 JSON 报告须使用新路径，避免覆盖任何审图版本。导入脚本只适用于尚未创建 I02Hand 包且准备好了 FBX 和贴图的工程。已安装的工程直接运行专项检查。

```powershell
$art = 'ArtSource/Blender/Interaction/I02Hand'
$door = 'ArtSource/Blender/Interaction/I02'
$test = 'Saved/Verification/I02Hand'
$project = (Resolve-Path 'WastelandAdventure.uproject').Path
$level = '/Game/Maps/Tests/L_I02_WoodDoor'
# Blender 4.5.3 与 UnrealEditor 为本机已有的可执行程序。
blender --background --factory-startup -t 6 --python-exit-code 17 --python "$art/Scripts/Author.py" -- ArtSource/Blender/Prologue/Hands09/FP09_Right.blend "$test/NewSet"
blender --background --factory-startup -t 6 --python-exit-code 17 --python "$art/Scripts/Inspect.py" -- "$art/FP10_Game.blend" "$test/NewTopology.json"
# 初次制作使用 $art/Scripts/ImportUE.py 导入六个独立包，不保存关卡。
.\Tests\BuildEditor.ps1
$script = (Resolve-Path 'Tests/Interaction/CheckDoor.py').Path
UnrealEditor.exe $project $level -NoLiveCoding -NoSplash -d3d12 -RenderOffscreen -ResX=1920 -ResY=1200 -unattended -nop4 -multiprocess -nosound -I02HandReview "-ExecutePythonScript=$script" "-ABSLOG=$PWD/$test/NewPlay.log"
$run = (Get-ChildItem $test -Directory -Filter PIE_* | Sort-Object Name | Select-Object -Last 1).FullName
blender --background --factory-startup -t 6 --python-exit-code 17 --python "$door/Scripts/CheckContact.py" -- "$run/Result.json" "$test/NewContact.json" "$art/FP10_Game.blend"
```

| 项目 | SHA-256 |
|---|---|
| L_I02_WoodDoor.umap | `fee055332e9692af9b0c109a45875fddafd6884b9c7c167085fc9fbb2b0586d0` |
| FP10_Game.blend | `b683036832b6c93c0d2f04c5b1b19b772465f095b8561c505e199810efde2051` |
| SK_FP10_Mercer.uasset | `faaf16343c736240f03fcb3ae1eef4dbc41cfddcc475b12af5adf37c0eaeae36` |
| WAWoodDoorLab.cpp | `c15f72b0489c0e092f1495eb9529cccb5e801eaff754ae1a9a9e8ce0ec5c43f0` |

## 历史测试复用

按原始文件哈希和两树各自的配置快照核对。沿用 I02-02 已确认的门体源网格和碰撞结构、I02-03 中未变的距离与遮挡等检测结果、I02-04 中未改动的音效时序记录。旧测试使用 FP09，未拿来判定 FP10 手势、材质和穿插。用旧轨迹单独试算 FP10 的结果见 `OldTrajectory3.json`，398 个可见姿态，仅供预检。

## 本轮未执行

未运行 T4、打包版本、正式关卡、第三人称动作或声音重测。测试时关闭了声音。未把这只针对木门的手模接入杯子、货单或电话。手作为视觉组件沿用无碰撞设置，未增加碰撞资产。

## 待人工验收

在原游戏视角下判断手背肌腱、指节弯曲、握柄力度和袖口褶皱。背面部分指腹会被把手遮挡。第一人称画面里与把手接触的手只占画面的小部分，细小皮纹和甲面从 Cycles 近景检查更清楚。手势仍由三个预制形态混合，未实现任意尺寸把手的逐指自适应。
