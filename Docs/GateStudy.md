# 榕埔疗养院 | 入院段实机对照

2026-12-14 · UE 5.9.0 Preview 2 · Windows D3D12

## 当前版本

同一关卡现已向室内扩建，包含门诊处置室、工务区和主楼两层。请查看 [室内扩建与走查](RongpuInterior.md)。下文记录扩建前的外景阶段。

## 外景阶段的范围与打开方法

在内容浏览器进入 `/Game/BenRenZaiChang/GateStudy`，双击 **Lvl_RongpuRain**，由默认出生点开始播放。按停止返回编辑器，在大纲中找到 Cameras 下的 CameraActor，右键选择 Pilot。GS_Front 对应参考图，GS_Footing 检查排水沟和水面，GS_Back 从院内回望，GS_Bench 和 GS_Porch 检查树根、长椅和左廊。

当前疗养院使用这个独立样段。测试范围是院外、铁门、中庭、门诊外廊和主楼入口平台。病房纵深、主楼各层室内、远处街道不在可探索验收范围内。已从内容库移除旧疗养院。周家、派出所、默认地图、角色和画质配置均未改动。

## 为什么旧版走近会穿帮

旧版用单张透视图给网格分配图像坐标，局部反射、阴影和落叶也跟着成为地面的固定颜色。再把裁出的地面区域铺到更大面积，重复和拉伸都会暴露。旧版表面还有颜色乘 0.89 接入自发光，削弱了空间明暗。固定相机看起来接近原图，不能证明反向和俯视角也成立。

新版按厘米生成网格和局部 UV。地板用分块起伏表面，独立平面从凹处露出，表面反射取决于当下的镜头和渲染设置。水面是静态的，没有流体或脚步涟漪。排水格栅、门扇框、铰链、台阶、窗格、长椅、树干分枝和落叶都有网格。物件表面使用基础色、切线法线和遮蔽度/粗糙度/金属度通道，叠加按世界坐标取样的污染和雨痕。只有天空使用自发光。窗玻璃是有反射的深色不透明表面。

## 复测

1. 用独立 UE 编辑器实例加载 `/Game/BenRenZaiChang/GateStudy/Lvl_RongpuRain`，执行下方命令。新开实例可避免脚本结束现有编辑会话。测试脚本会自动开始和结束 PIE。
2. 核对 `Saved/Verification/GateStudy/RongpuRain.json` 的 error、visited 和 shots。角色从出生点向前过门，穿过院子，登上左廊再返回主入口。路线通过向实际 Pawn 输入移动方向执行，没有传送。
3. 先对照 PlayerDefault 和 PlayerDetail，两个机位都保留角色。PlayerDefault 用启动时的画质，随后只在测试实例内切换阴影、后期、反射为 2，SSR 为 3，抗锯齿模式为 2，屏幕百分比为 100。五个环境镜头暂时隐藏角色，结束后恢复角色和玩家相机。截图为 HighResShot，不能作为帧率或默认窗口清晰度的测量。
4. 检查反向是否仍能看见门扇背面、积水中是否有画死的窗格、混凝土和台阶表面是否发生拉伸、走近柱脚是否会卡住。旧版画面可在本地 Compare.html 中对照。参考构图相似和自由视角写实度分开验收。

```powershell
$editor = 'F:\levn\game\Epic\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'
$project = (Resolve-Path .\WastelandAdventure.uproject).Path
$walk = (Resolve-Path .\Tests\GateStudy\Walk.py).Path
& $editor $project '/Game/BenRenZaiChang/GateStudy/Lvl_RongpuRain' "-ExecutePythonScript=$walk" -RenderOffscreen -d3d12 -multiprocess -unattended -nop4 -NoLiveCoding -nosound -ResX=1440 -ResY=810 -ModelContextProtocolPort=18372
```

## 构建和复现来源

`Tests/GateStudy/Author.py` 是离线建模脚本，使用 UE Geometry Script 和官方资产导入。已生成的关卡直接引用工程内贴图，不需要联网或重新执行建模脚本。脚本检测到目标地图或同名网格就会停止，避免覆盖已编辑资源。需要复建时在单独工程副本保留 GateStudy/Textures 和引擎基础资源，使用没有同名目标关卡、网格和材质的空输出目录，运行 UnrealEditor-Cmd 的 `-run=pythonscript -script=<Author.py绝对路径> -nullrhi`。此步骤只负责制作资源，画面验证使用上面的 D3D12 命令。

实拍表面材质和 HDR 天空来自 [Poly Haven](https://polyhaven.com/license)。使用 [破损混凝土](https://polyhaven.com/a/damaged_concrete_floor)、[骨料地面](https://polyhaven.com/a/concrete_floor_01)、[小方砖](https://polyhaven.com/a/interior_tiles)、[锈蚀金属](https://polyhaven.com/a/rusty_metal_sheet)、[苔藓混凝土](https://polyhaven.com/a/concrete_moss)、[柳树皮](https://polyhaven.com/a/bark_willow_02)、[木板](https://polyhaven.com/a/wood_planks) 和 [黄昏天空](https://polyhaven.com/a/qwantani_dusk_1_puresky)。树形与建筑是程序化模型，树皮材质不代表准确树种。

## 运行记录与限制

| 检查项 | 证据和判定 |
| --- | --- |
| 资源导入 | `Import1.log` 记录 22 个通道，UE 导入命令正常退出 |
| 离线建模 | `Author1.log` 保留最初同名网格冲突。碰撞与装饰分开命名后由 Author2、Author3 和 Author4 分别生成三次可运行样段。最终 `Author4.log` 记录 108 个静态网格、476406 个输入三角面，命令返回零错误和零警告 |
| 渲染走查 | `PIE1.log` 和 `PIE2.log` 分别对应前两轮。`PIE3.log` 与 `RongpuRain.json` 的最终记录为 11/11 路线点、8 张新截图，脚本 error 为 null。默认第三人称画面没有旧图的窗格平铺。复看 Porch 和 RongpuRain_Walk，侧廊与台阶的斜条拉伸消失，入口中轴已打通。9 组对照的图像可解码，页面脚本语法检查通过 |
| LFS | `LfsValidation.log` 记录 147 个新关卡文件在独立临时索引中的指针及本机 LFS 对象 SHA-256 全部通过，原暂存区未变 |
| 画面范围 | `Compare.html` 使用本地图片，可拖动对比概念图、用户截图、默认画质和改进前后的实机。Pass2 目录保存第一轮，Pass3 目录保存第二轮，当前目录保存第三轮 |
| 测试基线 | 新实例在 PIE 开始前记录 13 条 `LogAutomationTest: Error: Condition failed`，旧 `../Rongpu/DuskPIE.log` 也有同样数量和内容。原因未确认，不能将整个工程的自动化测试记为通过 |

本页日志和截图路径以 `Saved/Verification/GateStudy` 为基准。引擎为 UE 5.9.0 Preview 2。本次没有 C++ 或工程配置改动。构建脚本为 `Tests/BuildEditor.ps1`，构建日志在 `Saved/Verification/EditorBuild-*.log`。资源包不含整个工程或引擎，直接使用现有工作区即可，不要再向现有目录解压覆盖。

编辑器构建记录为 `Saved/Verification/EditorBuild-20261214-004948.log`，退出码 0，目标已是最新，未触发 C++ 重编译。Fab 报告 ToolsetRegistry 依赖声明警告。GTX 1650 上仅记录本次路线，不据此推断可持续帧率。

## 视觉验收

第一轮发现了过亮的天空、成排水洼和不自然的远景树。第二轮减少规则水洼，增加世界坐标污渍、铁锈和树冠细枝，但朝上的台阶面继承了立面雨痕，主楼中轴有一根错误的隔柱。第三轮按表面朝向区分覆盖层，清出入口中轴，修改黄昏天光和远景树冠。

无法从一张图唯一确定背面、遮挡结构、物体真实轮廓或各角度光照。当前色温偏暖、树干分叉偏直、门柱残纸和远景树群有明显的块状轮廓。镜头俯视时水面反射和接触阴影仍偏弱。当前不能作为概念图等效的最终美术交付。下一轮应先匹配院门机位和第三人称距离，提供树干与根系的近景扫描或多视角雕刻，细化门柱缺损、瓷砖收边和窗内纵深，按目标硬件校准阴影、动态反射和曝光。用相同路线、同机位截图复测，再决定是否将同一工艺扩展到周家和派出所。未验证打包版本、持续帧率、全部室内动线及完整剧情流程。

## 2026-12-14 删除旧疗养院后的复测

在编辑器内确认旧图有未保存修改。先备份磁盘原件，再保存当前旧关卡并切换到新版。UE 资源注册表核对了硬引用和软引用。新版和旧版的工程资源没有交集，旧图的依赖集合没有外部引用。旧关卡、34 个静态网格、5 个材质和 5 个纹理已从内容库移除，移除前后其余 254 个文件的 SHA-256 一致。

本地记录位于 `Saved/Verification/GateStudy/RetireSanatorium-20261214/`。其中 `BeforeSave.umap` 是保存前的磁盘副本，`Retired` 按原路径保留含未保存修改的旧资源。可在 `UE-references.json`、`UE-after.json`、`removed.csv` 和 `check.log` 核对范围。旧图和旧处置室不再列于内容浏览器。当前样段覆盖院门至主楼入口，未包含处置室。

按上文复测命令运行，脚本只将输出目录改到本次记录目录。D3D12 PIE 走完 11 个路点，保存 8 张截图，`RongpuRain.json` 中 error 为 null。见该目录的 `PIE1.log`。原有的 13 条 LogAutomationTest 报错仍存在。
