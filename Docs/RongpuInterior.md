# 榕埔疗养院室内扩建与走查

2026-12-14 · UE 5.9.0 Preview 2 · Windows x64 · D3D12

## 使用范围

地图为 `/Game/BenRenZaiChang/GateStudy/Lvl_RongpuRain`。本次在 5.9 迁移副本制作、运行。5.8 工程不能作为这些资源的验收环境，不要在 5.8 中保存这些包。版本控制中的交付分支只包含场景、制作和验证脚本及报告，不改变工程引擎关联。

按原来的出生点进院，沿左前方鞋印上门诊外廊，从第一扇开门进入。进门右转，走过长凳就能看见左侧的处置室。绕过手术台，穿后门，右转走到走廊尽头，沿三级台阶进护理站。主楼直梯到二楼，左转进值班室。档案室的另一扇门可回到楼梯。下楼后，通过候诊区走到右侧后勤廊，穿膳食室从工务侧门回中庭。主入口也可以直达楼梯。

在编辑器大纲的 Interior/Cameras 下选中相机并选择 Pilot，可检查 IN_Clinic、IN_Theatre、IN_Tray、IN_Stair、IN_Ward、IN_Files 等机位。编辑器游戏视图可用 G 切换。播放时从院外出发。

## 平面与内容

| 区域 | 本次制作内容 |
| --- | --- |
| 左侧门诊 | 从前墙量至后墙约 18 米。候诊挂号、旧处置室、消毒区、转送走廊和后部连接段 |
| 主楼一层 | 从原前墙量至后墙约 28 米。护理台、候诊椅、两间病房、八张编号病床、输液架、探视室、病历区 |
| 主楼二层 | 18 级楼梯连接两层，层高 2.88 米。楼梯井、回廊、值班室、档案室、休息室和储藏间 |
| 右侧工务 | 从前墙量至后墙约 18 米。工务台、货架、膳食区、后勤廊，连接中庭和主楼 |

保留原中庭和主楼外立面，移除关卡中 11 个旧遮挡和门窗组合实例。原有资源文件保留。加入 213 个静态网格、9 个材质和一张由脚本排版的繁体标牌图集。室内采用独立家具和建筑几何、旧墙表层、磨石地面、湿鞋印、纸张、管线和窗边辅助光。角色可从多个入口进入，楼梯逐级碰撞。门扇、三点挂钟、电话和器械盘是静态布景，尚无交互、音效、剧情触发或战斗逻辑。三至六层只保留建筑外观。膳食区暂设于一楼后勤翼，未建第二章半地下空间或第六章地下层。

## 实机复测

工程根目录为当前路径。运行 `Tests/BuildEditor.ps1`，之后在独立编辑器中运行下列命令。不可在正在工作的编辑器里执行自动走查，它会启动并结束 PIE。

```powershell
$editor = 'F:\levn\game\Epic\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'
$project = (Resolve-Path .\WastelandAdventure.uproject).Path
$script = (Resolve-Path .\Tests\GateStudy\Interior\Walk.py).Path
$out = Join-Path (Get-Location).Path 'Saved\Verification\GateStudy\Interior'
New-Item -ItemType Directory -Force -Path $out | Out-Null
& $editor $project '/Game/BenRenZaiChang/GateStudy/Lvl_RongpuRain' "-ExecutePythonScript=$script" -RenderOffscreen -d3d12 -multiprocess -unattended -nop4 -NoLiveCoding -nosound -ResX=1440 -ResY=810 -ModelContextProtocolPort=18381 "-ABSLOG=$out\Replay.log"
```

本机证据保存在 `Saved/Verification/GateStudy/Interior`，不纳入版本控制。Tour.html 将本次路点连接成楼层导览线，属于路线示意，转弯处的直线并非逐帧轨迹。

| 阶段 | 结果 |
| --- | --- |
| 资源生成 | Build1.log 记录命令行下无法使用 StaticMeshEditorSubsystem，去掉可选的生成设置。Build2.log 为第一轮。Build3.log 记录最终 213 组网格与 134684 个输入三角面 |
| 第一轮 | PIE1.log。档案柜挡住二楼出门路径，拆开柜列，降低补光并加强表面细节 |
| 第二轮 | PIE2.log。护理站旁的目标点过于靠近柱子。保留碰撞，改走候诊席外侧 |
| 复测与应用 | PIE3.log 中测试副本完成 71 点走查。Apply1.log 将同一批模型和布置应用到校验过的原关卡，临时地图移至本地验证目录 |
| 正式地图 | PIE4.log、RongpuRain.json、FinalCheck.log。通过 71/71 个路点，按路点连线水平累计约 370 米，包含折返。二楼角色中心高度约 449 厘米，回院门约 92 厘米。生成 12 张环境机位、6 张第三人称过程图和 1 张终点图。未传送角色。默认画质未作全局修改 |
| 文件核对 | 原 147 个关卡文件只有 Lvl_RongpuRain.umap 改变，新增 223 个资源。LfsValidation.log 核对 370 个二进制文件的独立临时索引指针和本机 LFS 对象 |
| 遗留 | 启动时有与扩建前同样的 13 条 LogAutomationTest 条件错误。其他 Error 行为零。未验收打包、稳定帧率、每个角落或所有楼层。未测试在 UE 5.8 中加载 |

## 制作脚本

打开成品无需运行生成脚本。仅在保留外景版关卡和原有贴图的独立副本复建。外景副本的本地备份为 ExteriorBackup.umap。先运行 `Tests/GateStudy/Interior/Signage.ps1`，接着用 UnrealEditor-Cmd 的 `-run=pythonscript -script=<脚本绝对路径> -nullrhi` 运行 Build.py 生成 Lvl_WardReview。加载测试地图，用 Walk.py 执行 D3D12 走查。Apply.py 在检测到原图与副本哈希相同且测试证据齐全后才允许更新原关卡。现有正式地图已应用，勿重复执行。外景制作过程和来源见 [入院段报告](GateStudy.md)。