# CH06 · Cedar Hollow 医院建筑改版

2026-12-26　[UE 实机院门](Hospital06/Reference.png) · [主楼全貌](Hospital06/Ward.png) · [西翼门诊](Hospital06/West.png) · [测试基线](../Development/TestBaseline.md)

运行项目根目录的 [OpenScenesUE59.cmd](../../OpenScenesUE59.cmd) 选择 **3**，在 UE 5.9 打开 `/Game/Maps/Asylum/L_Asylum_Arrival_01`。编辑器如已打开旧场景，请先保存其他工作的改动再重开此关卡。出生点可直接看到院门，调查封条后沿脚印向前即可看到完整钟楼。灰盒和独立门柱试装图保持原状。

![第一章院门实机低机位](Hospital06/Reference.png)

上图来自正式地图的 D3D12 PIE。验收相机位于 (0, −6780, 93) cm，水平视场 84°，仰角 10.5°。玩家在原出生位置平视时门楣会挡住钟楼上部。[原出生位置附近的正常高度](../../Saved/Verification/Hospital06/UE_20261226_182107/FromGate.png) · [走入前院](../../Saved/Verification/Hospital06/UE_20261226_182107/South.png) · [钟面](../../Saved/Verification/Hospital06/UE_20261226_182107/Clock.png) · [主入口](../../Saved/Verification/Hospital06/UE_20261226_182107/Entry.png) · [东翼](../../Saved/Verification/Hospital06/UE_20261226_182107/East.png) · [连廊](../../Saved/Verification/Hospital06/UE_20261226_182107/Link.png)。其中主楼全貌为高机位，所有机位仅在 PIE 中使用。中庭保留旧树与指示牌。

## 参照与边界

采用已有的 Reference_01_Hospital_Gate.png，参考图 SHA-256 为 `E59CE9FB443C61A8BAD7A06905280BF2D910AA5668A032F28546FCCB0CF474DF`。对照 [WORLD-03 尺寸审计](WORLD03_ReferenceAudit.md)，使用原图中中央方钟楼、成对凸出楼段和檐口、竖向多格窗、红砖石基、门廊与低矮连廊的比例关系。钟楼顶部标高 29.805 m，含装饰压顶，内部未增加楼层。场景沿用原照明时段，Hill mist 密度从 0.124 降到 0.046，让院门处能辨认立面。未改全局配置。

| 部位 | 原几何约束 | 本轮处理 |
| --- | --- | --- |
| 北楼 | X ±36 m，Y 19 至 53 m，主门净口 5.32 m | 六层每层 3.6 m。新外饰贴合原墙，楼板与楼梯保持。三层以上仅外观 |
| 西翼、东翼 | X −66 至 −24 m 和 24 至 70 m，分别深 18 m、24 m。两翼院内入口宽 3.22 m | 增加砖窗套、铁条、旧石座与受潮破损，保留原门及其标识 |
| 连廊 | 西侧 X −31.7 至 −25.9 m，东侧 X 25.9 至 31.7 m | 沿原矮墙与柱心包饰，保留开敞部分 |
| 中庭、院门 | 树心为 XY 原点，面向 +Y 时左侧为 +X | 保留树池、铺路、门柱 A03 / B01、铁门及门轴。未改结构洞口及门扇碰撞 |

[建筑源目录](../../ArtSource/Blender/Architecture/Hospital06) 内包括 [高模](../../ArtSource/Blender/Architecture/Hospital06/CH06_High.blend)、[游戏版](../../ArtSource/Blender/Architecture/Hospital06/CH06_Game.blend)、[原结构碰撞参考](../../ArtSource/Blender/Architecture/Hospital06/CH06_CollisionReference.blend) 以及 [逐件清单](../../ArtSource/Blender/Architecture/Hospital06/Exports/Hospital06.json)。碰撞参考只用于门洞、楼板、雨棚和支柱比对，未导入游戏。Blender 采用米，场景轴映射为 UE (−X, Y, Z)，FBX 导出前绕 Z 旋转 180°，UE 导入按米到厘米换算 100 倍，各实例缩放均为 1。采用可平铺 UV0、顶点色和动态光照，未生成独立烘焙光照 UV 或多级 LOD。五套程序化 PBR 表面各有 BaseColor、Normal_DX 和 ORM。砖纹及灰缝以贴图表现，过梁砖块、压顶齿饰、局部剥落、钟面刻度、指针、窗框等为真实几何。

[Cycles 正面](../../ArtSource/Blender/Architecture/Hospital06/Renders/South.png) · [斜侧](../../ArtSource/Blender/Architecture/Hospital06/Renders/Court.png) · [钟楼](../../ArtSource/Blender/Architecture/Hospital06/Renders/Clock.png) · [西翼](../../ArtSource/Blender/Architecture/Hospital06/Renders/West.png)。离线审图仅含外饰与审核地面，可通视窗洞及门内空间保留空缺。

## 本轮实际执行

1. 对照原图 608 个 Actor、两个工作树的地图哈希及 WORLD-03 实测源顶点。复核开间、门头与五个通行区域。Blender 首轮发现导出边界坐标符号、钟楼侧壁柱和二层窗列问题，修正后重开三份源文件，通过闭合边、法线、体积、非退化 UV、材质绑定和开口三角面检查。Cycles 以 CUDA 完成 4 图。
2. 首次 UE 导入的墙段缩小到 1/100，尺寸检查在地图写入前停止。隔离错误包并修正导入换算，逐件复核 19 个 FBX 的三轴边界、238,020 个三角面、材质槽和无新增碰撞。资源位于 `/Game/BenRenZaiChang/CedarHollow/Architecture/Hospital06`。保存并重开后共 627 个 Actor，20 个原无碰撞外饰已关闭显示。
3. 首轮 PIE 发现原共用五金中仍有旧钟圈、指针及屋顶铁条。独立副本中精确剔除 1,674 个三角面，保留的 13,344 个三角面顶点位置摘要与旧件相同。原网格未改。重载核对原对象变换、标签、碰撞状态和新网格引用。最终版本实际操控角色从院门调查封条，经树池和西翼进入候诊区，抵达旧处置室门前，阶段为 0 → 1 → 2。定向走查保留 11 图，另补 4 张参考视角。
4. [本地输入](../../Saved/Verification/Hospital06/InputSHA.json) · [输出摘要](../../Saved/Verification/Hospital06/Delivery.json) · [地图与几何复核](../../Saved/Verification/Hospital06/Verification.txt) · [钟楼清理](../../Saved/Verification/Hospital06/UE_20261226_182107/Cleanup.json) · [路线](../../Saved/Verification/Hospital06/UE_20261226_182107/Walk.json) · [补拍](../../Saved/Verification/Hospital06/UE_20261226_182309/Walk.json)。原始日志位于本机 Saved，未纳入 Git。

## 历史测试复用

SC05 的正式地图和 Actor 清单与实测装入前快照一致，WORLD-03 的源网格需匹配对应包哈希与实例变换后才取用。324 项原有输入复验未变。未重复构建 C++ 或复测住宅与警局。

## 本轮未执行

未重制室内、树木、路面、路灯及远山，未调整章节、背包或角色。未做门扇全程运动、旧处置室后续剧情、整院逐窗视线、打包及完整回归。启动仍有既有 13 条 LogAutomationTest 条件错误，定向 PIE 脚本无报错。合并后的 InstallUE.py 做了本地脚本检查，实际入图和修正分两次在 UE 执行。

## 待人工验收

请对比院门低机位、正常高度及走入院内后的钟楼比例、窗格深度和环境亮度。当前树冠轮廓、原有中文路牌和远山仍与参考图不同。未将本轮记录为人工通过。
