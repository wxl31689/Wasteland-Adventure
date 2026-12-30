# Cedar Hollow · ART15 场景精修与主线实机验收

截至 2026-12-31，住宅、警局和医院到达关卡均已在主线运行。警局完成来电、查看记录、签字和离开，医院从院门经中庭和西翼进入旧处置室并触发托盘事件。住宅更新水槽后单独复测了厨房。三张地图分别核对了交付文件与 PIE 记录里的 SHA-256。

## 查看实机画面

以下 19 张图来自 UE 5.9 D3D12 PIE 的原始 PNG，实际分辨率 1270 × 730。室内陈设近景使用 PIE 副本中的相机，签字、院门到处置室及手部调查使用游戏视角。截图位置、镜头角度、场景哈希和来源轮次可查[证据索引](ART15/Evidence.json)。

| 地图 | 实机图 |
| --- | --- |
| 住宅 | [厨房全景](ART15/PIE_Home_03_Kitchen.png) · [炉灶](ART15/PIE_Range.png) · [儿童画和端板](ART15/PIE_ColdStore.png) · [冰箱与柜体](ART15/PIE_Appliances.png) · [水槽](ART15/PIE_TapSet.png) · [盆底](ART15/PIE_Basin.png) |
| 警局 | [接待台](ART15/PIE_Station_01_SignOut.png) · [档案室](ART15/PIE_Station_03_Records.png) · [等候区](ART15/PIE_Station_06_Waiting.png) · [调度台](ART15/PIE_ReceiverBank.png) · [打字机](ART15/PIE_Carriage.png) · [饮水机](ART15/PIE_WaterStation.png) · [签字](ART15/PIE_Signed.png) |
| 医院 | [院门](ART15/PIE_Campus_Gate.png) · [主路](ART15/PIE_Campus_Walk.png) · [中庭](ART15/PIE_Courtyard.png) · [处置室门](ART15/PIE_Shutter.png) · [室内](ART15/PIE_Clinic.png) · [调查托盘](ART15/PIE_Tray.png) |

试玩从 [PlayPrologue.cmd](../../PlayPrologue.cmd) 进入住宅。早餐桌按 E 入座、移杯、阅读取货单、起身。经玄关到警局，接听电话、签字后出门。沿医院主路到中庭，向西到旧处置室，门前喊话并等候回复，进屋调查金属盘。

## 制作范围

盘点对象是三张正式地图中可见的 StaticMeshActor，按 UE 资源包去重，另列 9 个运行时绑定。每种网格的处理、实例数和三角形变化见[逐件清单](ART15/WorldAssets.md)。地图实例和独立模型使用不同计数口径。

| 交付项 | 核对结果 |
| --- | --- |
| 397 种静态网格 | ART14 已覆盖 131 种，ART15 对另外 192 种进行几何处理。保留 36 种文字、透光与投影层，17 种遮罩，16 种装配门墙件及 2 种动态宿主。另有冻结的 A03、B01 和引擎天空球 |
| 高模、游戏版和导出 | 两批共 24 个 Blender 文件、341 个 FBX。ART14 的 140 个模型含 9 个运行时绑定。ART15 包含 192 个场景网格及 9 个独立近景件，按材质和结构分组处理。两批分别交付 167、224 个 UE 包 |
| 医院 | 348 处网格应用，254 处换显示网格，94 处由原组件负责碰撞、独立网格负责显示。保留两根门柱的正式绑定，RP_GatePillar_A 对应 B01，RP_GatePillar_B 对应 A03 |
| 住宅及警局 | 住宅 50 处、警局 69 处更新材质，涉及 85 个独立模型。ART15 使用六张 2048 方形细节纹理，以双通道梯度和风化遮罩补充 17 个材质。沿用 ART14 的木、釉面、钢、织物、花岗岩及皮革 PBR 纹理 |
| 九个近景件 | 在上述处理之后，炉灶、冰箱、水槽、饮水机和隔帘接替五处原显示，宿主保留原碰撞。接收机和打字机增加固定结构。处置室门五金和托盘内衬随宿主运动。九件均关闭独立碰撞 |
| 住宅细节 | 柜台与冰箱侧面原先重叠约 18 cm。缩短东端柜并改为窄双门后，侧向包围盒间隙 4.17 cm，正面间隙 49.36 cm。静态模型按 0–90°、每度一次的几何估算，打开后距水槽柜至少 18.77 cm。冰箱门没有接入开关玩法 |
| 水槽 | 台面高 85 cm，内胆采样高 65.77–66.67 cm。原窗台高 90 cm，三处阀座贴合。柜体仅对内胆开槽，端板、抽屉背后横档与两侧柜体连续。正式引用为 `/Game/BenRenZaiChang/CedarHollow/Art15/Kitchen/Sink/SM_CH15_TapSet` |

[几何处理账本](../../ArtSource/Blender/Art15/Models/Ledger.json) · [场景游戏版](../../ArtSource/Blender/Art15/Models/Game.blend) · [场景高模](../../ArtSource/Blender/Art15/Models/High.blend) · [近景游戏版](../../ArtSource/Blender/Art15/Close/Game.blend) · [近景高模](../../ArtSource/Blender/Art15/Close/High.blend) · [装配设计](../../ArtSource/Blender/Art15/CloseDesign.md)

Cycles 离线检查包含[医院陈设](ART15/Cycles_Procedure.png)和[九件近景图](ART15/WorldAssets.md#近景分件)。部分图用中性材质显示原宿主以便检查接缝。美术检查和游戏表现分别以 Cycles 图与上表实机帧为依据。

## 本轮实际执行

日志时间按本机 UTC+8。测试期间日常工程起点为 `f81bae236c517919ffe9419e743b48dd5c5990d5`，主线起点为 `018669c483e5e91f419b2491b77b099df7eb4861`。下表按实际执行日期记录跨回合的 ART15 结果。2026-12-31 的新增实测为柜体和阀门、住宅复拍及交付核验。

| 编号及日期 | 操作与结果 | 日志或原始记录 |
| --- | --- | --- |
| ART15-01 · 12-30 · T0 / T1 | UE 盘点、Blender 生成及回读。192 个游戏网格共 1,569,328 个三角形，高模 5,363,537 个。游戏网格相对原局部边界最大变化 3.4234 mm | Study1.log、Census.json、Cut5.txt、Review5.txt、Grain.txt |
| ART15-02 · 12-30 · T2 | 192 个导入包经 UE 重新导出，与 Blender 双向比较顶点，最大差 0.043159 mm。针对切线告警的 9 个网格核对 351,982 个渲染顶点。23 个纹理与材质包导入完成。三图保存重载核对原对象、姿态、标签及碰撞 | In3.log、Frames9.txt、In4.log、Basis.json、Echo2.txt、Positions.json、Mat1.log、Apply2.log |
| ART15-03 · 12-30 · 编译 | 主线 `Tests/BuildEditor.ps1` 完成 11 项编译和链接步骤，含本次 4 个 C++ 文件，退出码 0。沿用同一份构建进行后续资产验收 | 日常工程 Art14/MainBuild3.txt、主线 EditorBuild-20261230-063712.log |
| ART15-04 · 12-30 · T3 | 补件前主线连贯行走，17 项状态检查，36 张图。移杯、读单、听筒和门把手均有动作轨迹 | MainPlay2.log、PIE_20261230_070628 |
| ART15-05 · 12-30 · T1 / T2 / T3 | 九件导入、重载，主线连贯行走，8 项状态检查，17 张图。门与托盘各采样 2,958 帧，最大位移 204 cm 与 143.85 cm，记录内位置差和角度差均为 0。医院采样阶段 0、1、2、4、5、6，阶段 3 为过渡。交付使用该轮警局和医院 13 张图 | Fit2.txt、FitPlates2.txt、FitPlates3.txt、Close1.log、MainClose1.log、PIE_20261230_210849 |
| ART15-06 · 12-30 · T1 / T2 / T3 | 首轮厨房返修，实测台面间隙，确认儿童画贴图、炉灶、冰箱与盆口。住宅拍摄 6 张，发现端板上方有空隙 | Galley3.txt、GalleyCheck3.json、GalleyReview3.txt、Kitchen1.log、MainKitchen1.log、PIE_20261230_212350 |
| ART15-07 · 12-31 · T1 / T2 / T3 | 高模与游戏版分别通过 252 个盆内采样、45 条柜体射线、3 个底座高度检查。新水槽 29,977 个渲染顶点的法线与切线检查通过。UE 重载住宅，主线实际进入早餐待机，复拍 6 张。原机位可见端板闭合、儿童画和下水口 | MeasureWindow.txt、Galley4.txt、GalleyCheck4.json、GalleyReview4.txt、Basin1.log、MainKitchen2.log、PIE_20261231_052821 |
| ART15-08 · 12-31 · T0 / T1 | 两份工作树分别核对 ART14 的 385 份文件、6 项版本衔接和 ART15 的 239 份源文件与脚本、224 个 UE 包、三张地图。四轮 65 张实机原图逐一对照结果文件哈希，选取 19 张与最终地图对应的图 | [交付清单](ART15/Release.json)、[衔接清单](ART15/Transition.json)、[地图清单](../../Tests/Prologue/Art15Maps.json)、[证据索引](ART15/Evidence.json) |

原始命令日志默认位于日常工程 `Saved/Verification/Art15/`。主线实机目录位于 `Saved/Verification/Art14/PIE_*/`，每轮包含 `Result.json` 和原图。主线编译日志位于主线 `Saved/Verification/`。证据索引记录本机配置摘要和测试版本，原始日志留在本地。

### 问题与复测

- 部分 FBX 回读丢面。分批修正细面和折角，针对切线告警导出显式切线空间，重新比对渲染数据。见 Review2.txt、In1.log、In2.log、Basis1.log 及 ART15-02。
- 首次安装枚举了子 Actor 的组件，保存在检查处中止。限定组件归属后重新安装。首轮 PIE 的异步脚本路径失效，使用工程根目录定位后重新执行。见 Apply1.log、Apply2.log、MainPlay.log、MainPlay2.log。
- 前两轮主线编译在含中文的中间目录遇到 C1083。通过本机指向同一主线工作树的目录联接 `F:\levn\game\Projects\WastelandAdventure-Main59`，备份旧构建缓存后实编通过。日志中另有既有 BlendSpace API 弃用警告。
- 厨房初版柜体和冰箱相交，水槽缺少深度。第一次返修将整体柜体压低导致侧面露空。第二次改为局部开孔，修复端板和阀门落座。旧水槽包在两份本机工作树的 `Art15/Kitchen/SM_CH15_TapSet` 路径保留，交付引用使用 `Kitchen/Sink` 子目录。
- 四次成功的主线 PIE 在执行项目脚本前各有 13 条 `LogAutomationTest: Error: Condition failed`，盘点日志也出现同样记录。原因仍待定位。四次都记录了 `PLAY_OK`，未发现材质编译失败。

### 复核方法

在目标工程根目录执行 `python -B -X utf8 Tests/Prologue/AuditArt14.py` 和 `python -B -X utf8 Tests/Prologue/AuditArt15.py`。两项只读校验使用 Python 3.13。文本可接受整份文件统一的 LF 或 CRLF，二进制按原始字节比对。

Blender 4.5.3 LTS 使用 `--background --factory-startup --python-exit-code 3 -P`。制作入口位于 [Art15](../../ArtSource/Blender/Art15)。本次水槽修订执行 `Fittings.py -- <证据目录> <证据目录>/Galley4 <证据目录>/Galley3 TapSet`，随后用 `KitchenCheck.py` 和 `FittingReview.py` 核验。UE 导入和安装入口为 `CompleteClose.py`，属于写操作。

UE 5.9.0-61469031，Windows x64，GTX 1650。实机命令使用 `UnrealEditor.exe <工程.uproject> /Game/Maps/Prologue/Rooms02/L_PR02_MercerHome -NoLiveCoding -NoSplash -d3d12 -RenderOffscreen -ResX=1600 -ResY=900 -unattended -nop4 -multiprocess -nosound -ModelContextProtocolPort=8241 -ABSLOG=<独立日志> -ExecutePythonScript=<工程>/Tests/Prologue/CheckHome.py`。ART15-04 追加 `-Art14`，ART15-05 追加 `-Art14 -Art15Close`，住宅复拍追加 `-Art15Kitchen`。详细参数、当时的脚本和地图清单哈希见证据索引。

## 历史测试复用

ART14-01 至 06 提供模型导入、碰撞检查、住宅操作和 5,718 帧手部接触回放的历史记录。ART15 修改稿通过版本衔接清单逐个核对。ART15-03 后 C++ 与编译输入未再改动。ART15-05 的警局、医院地图、相关资源及清晰度设置与最终版本一致。之后的脚本变更增加住宅专用入口和拍摄机位。住宅在 ART15-07 只验证厨房及早餐待机。之前的完整路线和手势记录保留各自的地图版本。[ART14 阶段记录](ART14_World.md)

## 本轮未执行

T4、独立打包、音频、不同显卡或 4K 画质测试、最终厨房修改后的整条路线重复测试。覆盖范围为这三张可玩地图的静态网格和指定运行时手部、道具。全身角色、未开放章节和保留项的手工重雕不在本批成果内。

## 待人工验收

检查正常游玩时的材质细节、厨房接缝、警局小件辨识度、医院暗部和手部接触。实际分辨率比例 100%，贴图流送倍率为 1，退出后回到约 0.3，MipBias 为 0，纹理池为 400 MB。住宅和警局阴影等级为 3，医院为 0。当前截图可见部分硬阴影和较简化的窗外远景。旧处置室门牌沿用原中文标识，后续美国背景美术审核需确认标识语言。
