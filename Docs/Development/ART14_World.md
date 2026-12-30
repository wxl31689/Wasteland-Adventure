# Cedar Hollow · ART14 场景陈设与近景清晰度

> 本页记录 ART14 当时的工作树与验收状态。后续主线构建、场景精修、警局和医院复测及最终厨房图见 [ART15 主线实机验收](ART15_World.md)。

2026-12-30，Windows x64，日常工作树 `feature/phase3-4-1-montage`，起点 `f81bae236c517919ffe9419e743b48dd5c5990d5`。主线核对点 `018669c483e5e91f419b2491b77b099df7eb4861`。

**试玩请使用日常工程根目录的 [PlayPrologue.cmd](../../PlayPrologue.cmd)**。从住宅早餐桌开始，按 E 入座，再依次移杯、读单、起身。可在餐边柜接电话，然后从玄关前往警局。在警局接听来电、查看记录、签字后出门。医院沿院门、中庭、西翼走到旧处置室，在门前喊话，等回复后进屋调查金属盘。

日常工程已保存三张正式地图。主线仅有新资产目录，原地图及运行时源码仍为旧版。尚未提交、合并或推送。

## 查看效果

以下链接打开 UE 5.9 D3D12 PIE 的原始截图。前两行来自同一张地图、同一阅读动作，未做后期锐化。

| 位置 | 实机帧 | 证据范围 |
| --- | --- | --- |
| 取货单调整前 | [阅读](ART14/PIE_Slip.png) | 文字模糊，记录于第一次连贯路线检查 |
| 取货单调整后 | [桌面](ART14/PIE_TableDetail.png) · [正面](ART14/PIE_SlipDetail.png) · [背面](ART14/PIE_SlipBackDetail.png) | 局部复测。姓名、订单及取货日期可辨 |
| 住宅 | [餐厅](ART14/PIE_Home_01_Morning.png) · [厨房](ART14/PIE_Home_03_Kitchen.png) · [起居室](ART14/PIE_Home_06_Living.png) | 连贯路线，清晰度调整前 |
| 警局 | [接待台](ART14/PIE_Station_01_SignOut.png) · [档案室](ART14/PIE_Station_03_Records.png) · [等候区](ART14/PIE_Station_06_Waiting.png) | 连贯路线，清晰度调整前 |
| 医院 | [院门](ART14/PIE_Campus_Gate.png) · [主路](ART14/PIE_Campus_Walk.png) · [中庭](ART14/PIE_Courtyard.png) · [旧处置室](ART14/PIE_Clinic.png) | 连贯路线，清晰度调整前 |
| 手部 | [杯子](ART14/PIE_CupWrap.png) · [听筒](ART14/PIE_PhoneCatch.png) · [门钮](ART14/PIE_DoorSeat.png) · [金属盘](ART14/PIE_Tray.png) | 从实际操作中选取的关键帧 |

**Blender 4.5.3 LTS / Cycles 离线审图**　[病床与输液架](ART14/Cycles_Infirmary.png) · [餐桌近景](ART14/Cycles_Table.png) · [住宅](ART14/Cycles_Home.png) · [警局](ART14/Cycles_Station.png) · [门楣](ART14/Cycles_Header.png) · [主楼](ART14/Cycles_South.png) · [窗](ART14/Cycles_Window.png) · [钟楼](ART14/Cycles_Clock.png)。其中病床图是独立陈设预览。新病床在游戏中的近距离视角仍待核验。

## 制作范围

| 地图 | 原位更新 | 新增陈设组 | 主要内容 |
| --- | ---: | ---: | --- |
| L_PR02_MercerHome | 60 | 2 | 木制圆桌、温莎椅、餐具、果碗、调料罐、厨房用品、阅读角、灯具及日用品 |
| L_PR02_CedarHollowPD | 77 | 2 | 接待台、档案桌椅、文件夹、印章、笔筒、台灯、收纳与等候区 |
| L_Asylum_Arrival_01 | 20 | 6 | 门楣、主楼与两翼构件、路灯、排水、树池、墙裙、病床、输液架、推车、病历夹及药瓶 |

- [制作目录](../../ArtSource/Blender/Art14)内有 10 对高模和游戏版 Blender 文件。140 个 FBX 包含 137 件静态网格和 3 套第一人称手部，合计 2,102,670 个源三角形。该数按唯一网格加总，不表示任一画面的实际绘制量。
- [资产逐件清单](ART14/Inventory.json)按名称关联原始网格、FBX、UE 包、三角形、UV、包围盒或形态键、材质和碰撞。静态件以厘米记录 UE 局部边界。住宅及警局陈设对齐原楼板变换，医院新增组使用世界坐标。新增组不参与碰撞，旧组件保留原碰撞配置和简单碰撞几何。复杂射线使用的三角面随模型变化。
- [表面纹理](../../ArtSource/Blender/Art14/Textures)含胡桃木、釉面、钢材、织物、花岗岩和皮革，每种含 2048 × 2048 的颜色、DirectX 法线及 ORM，按 60 cm 平铺。UE 颜色纹理使用 sRGB，法线和 ORM 按线性数据读取。新陈设使用这些材质，既有建筑与道具保留原来的材质绑定。尚未逐件重制全部漫游资产和人物。
- 原有门柱 A03、B01、门轴、灰盒、剧情 Actor 和配置均保留。更换 9 个运行时加载路径，涉及 3 套手、取货单、两件电话部件、门框、门扇及门钮。住宅、警局、医院手部分别保留 42、10、5 个形态键。
- 低纹理预设下，在三张目标地图内将过低的流送倍率恢复为 1，保留更高选择和纹理池预算。取货单可见时请求完整纹理层级，收起后撤销。未保存用户画质设置。

## 本轮实际执行

原始证据相对日常工程 `Saved/Verification/Art14/`。时间按当地 UTC+8。已选截图的文件哈希、脚本结果、轨迹统计及日志哈希见 [Evidence.json](ART14/Evidence.json)。

| 编号 | 范围 | 结果与证据 |
| --- | --- | --- |
| ART14-01 | T0 / T1，Blender | 7 个陈设组更新并回读。首次床单曲面近景发现床垫和床架露出，调整垂边并只替换两组病床 FBX。见 ForgeI.txt、ForgeJ.txt、RoundFinal.txt、RoundDelivery.txt、Plates3.txt、Plates4.txt。FBXDelivery.json 合并核验记录，共 140 项 |
| ART14-02 | T1 / T2，UE 导入与安装 | 从已核实的 131 个包继续导入 9 个模型、18 张纹理和 6 个材质，累计 167 个 UE 包，含 3 个骨架。Import3.log、Import.json、Surfaces.json。首次安装因重叠事件接口错误退出，见 Install1.log。改用组件属性后 Install2.log 通过。保存并重载，833 个原始 Actor 的名称、类别、姿态、标签、可见性、材质及组件碰撞配置核对一致。三张图前后哈希见 [Art14Maps.json](../../Tests/Prologue/Art14Maps.json) |
| ART14-03 | 编译 / T3，修正清晰度前 | Build1.txt 实编成功。Play1.log 和 PIE_20261230_010105/Result.json 记录 17 项状态检查和 36 张截图。实际走过住宅、警局、医院，阶段采样 0、1、2、4、5、6。门前喊话后等候答复，未单独采样短暂的阶段 3 |
| ART14-04 | T2，接触复核 | 从上述 PIE 的实际变换和形态权重回放。杯、纸、听筒、门钮分别 1000、2160、1553、1005 帧。ContactLive.txt、ContactLive.json 所测源网格未检出相交，拇指甲长宽最大相对变化 2.484%。未覆盖 GPU 最终变形和所有玩家姿势 |
| ART14-05 | 编译 / T3，修正清晰度后 | Build2.txt 实编成功。Detail1.log 与 PIE_20261230_010851/Result.json 记录 3 项状态检查、7 张截图。住宅倍率 0.3 → 1 → 0.3，纹理池 400 MB，取货单收起后组件强制加载已解除。该次仅检查住宅 |
| ART14-06 | T0，交付核查 | AuditArt14.py 从本地证据生成并读回 140 个模型、385 个交付文件的清单。已将 373 个独立新文件同步到主线并校验一致。主线地图及源码同步命令未执行 |

以上成功的 UE 进程在业务脚本执行前各有 13 条既有 `LogAutomationTest: Error: Condition failed`。本轮未定位启动错误，不能据此宣称引擎日志无错误。编译原始日志位于上级 Verification 目录的 EditorBuild-20261230-005645.log、EditorBuild-20261230-010700.log。

### 复核入口

- 查询当前文件一致性用 `python -B -X utf8 Tests/Prologue/AuditArt14.py`，Python 3.13。初始化清单时使用了 `--collect`，该参数要求原始证据并拒绝覆盖清单。
- Blender 后台使用 `--background --factory-startup --python-exit-code 3 -P`。制作脚本位于 [Scripts](../../ArtSource/Blender/Art14/Scripts)。Forge.py 参数为证据目录、新输出目录、Dressing。Roundtrip.py 接收新回读清单路径。Plates.py 接收新目录与 Dressing 或 Rooms。接触回放使用 Hands11/Scripts/Contact.py，依次传入 Props_Game.blend、Rooms_Game.blend、PIE 结果和新输出路径。
- UE 5.9.0-61469031 冷构建执行 `Tests/BuildEditor.ps1`。编辑器使用住宅地图及 `-NoLiveCoding -NoSplash -d3d12 -RenderOffscreen -ResX=1600 -ResY=900 -unattended -nop4 -multiprocess -nosound`，为每轮另传独立的 `-ABSLOG`。导入、地图安装分别使用 ImportUE.py、Install.py，均为写操作，日常复核无需重跑。
- 实机检查入口为 `-ExecutePythonScript=<工程>/Tests/Prologue/CheckHome.py -Art14`。只查取货单时用 `-Art14Detail`。实际 PIE 截图为 1270 × 730。两轮实测后又为脚本补充了交付地图哈希断言，另更新了 VisualWalk 的地图基准与门楣路径。最后加入的断言仅做静态和文件一致性检查，尚未由主线 PIE 运行。

## 历史测试复用

以 FP13 的接触约束和 ART14 之前的场景快照为依据。暂停前 536 项受保护输入、131 个 UE 网格包、140 个初版 FBX 哈希匹配。继续制作后仅回读有变更的陈设。最终清单中 133 个 FBX 沿用未变的记录。旧动作回放未充当本轮实机结果。

## 本轮未执行

主线同步地图和源码、主线构建和 PIE、清晰度修正后警局与医院复测、打包、音频检查、T4、Git 提交和推送均未完成。自动审批服务因额度不足未能审核主线写入和编译命令。两份工作树保留各自未提交的旧改动。

## 待人工验收

请以日常工程正常速度试玩，重点观察取货单小字、掌指与道具的接触、柜台物品有无遮挡、病床床单和墙面接缝。新增陈设按装饰件处理，近距离需确认是否需要单独的实体碰撞。完整人物与漫游世界逐件精雕仍有缺口。
