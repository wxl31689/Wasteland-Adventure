# 序幕《明天是我生日》 · 住宅、警局与第一章衔接

2026-12-25　｜　PR03　｜　UE 5.9.0 Preview 2，CL 61469031，Win64，D3D12 SM6，GTX 1650

## 试玩

已生成 Development Editor 模块的电脑可以双击工程根目录的 [PlayPrologue.cmd](../../PlayPrologue.cmd)。引擎不在默认位置时，用环境变量 `UE59_ROOT` 指定 UE_5.9 目录。也可在 UE5.9 打开 `/Game/Maps/Prologue/Rooms02/L_PR02_MercerHome` 并从默认出生点播放。原工程默认地图保持不变。

| 地点 | 玩家操作 | 可观察结果 |
| --- | --- | --- |
| 住宅 | WASD 移动，鼠标转向。走到餐桌前面向桌子，按 E 查看，再按 E 移开杯子 | 妻子递来的取货单写着 Tomorrow，盒中有七根蜡烛，杯后出现第八根 |
| 住宅正门 | E 收好取货单、答应女儿，E 起身，回到正门按 E | 桌面纸单消失，转入警局，口袋中仍有取货单 |
| 警局 | 到柜台接近黑色电话，E 接听，再面向簿册按 E 查看 | 工务员报告后门封条被撕，有人求救。16:40 的 Old Hospital 一行还未签字 |
| 签出与出发 | 再按 E 签名，E 退开，回到警局正门按 E | D. Mercer 出现在签名栏，回报时间仍空白。进入原第一章院门，原角色和调查系统接管 |

近看时按 Q 可以先退开。操作需要松开 E 再按，单次长按不会连跳步骤。物件变化仅保留在本次运行中。住宅到警局通过关卡选项携带取货单状态，不写入持久存档。直接打开 `L_PR02_CedarHollowPD` 也可从接报开始。

## 画面

[打开本机离线图册](../../Saved/Verification/PR03/index.html) · [下载原图压缩包](../../Saved/Verification/PR03/PR03_Review.zip) · [交互与机位记录](../../Saved/Verification/PR03/Play_20261225_001528/Play.json)

| 主角的家 | Cedar Hollow 警局 |
| --- | --- |
| ![住宅](../../Saved/Verification/PR03/Play_20261225_001528/Home_01_Morning_HQ.png) | ![警局](../../Saved/Verification/PR03/Play_20261225_001528/Station_01_SignOut_HQ.png) |
| [取货单](../../Saved/Verification/PR03/Play_20261225_001528/Home_Slip.png) · [第八根蜡烛](../../Saved/Verification/PR03/Play_20261225_001528/Home_Eighth.png) | [空白签名](../../Saved/Verification/PR03/Play_20261225_001528/Station_Unsigned.png) · [签出](../../Saved/Verification/PR03/Play_20261225_001528/Station_Signed.png) |

住宅保留晨间木色与厨房的冷暖差异。警局使用较冷的窗光、顶灯和暖色台灯。曝光保存在本关的后期体积中，住宅补偿 −2.52，警局 −2.70。两处实测的额外曝光偏移 `r.ExposureOffset` 均为 0。未对 PNG 调色。

沿用 Blender 模型与两套底色、法线及 ORM 贴图。新材质分开控制木作、墙面、地面、桌面道具、窗景与灯具。地面贴图从原 Blender 场景的真实家具位置进行半球射线采样。移动家具或改变地面原点后需要重算。杯子、取货单均未烘入地面。

| 同机位 1920 × 1200 画面 | 上轮默认近白采样 | 本轮近白采样 |
| --- | ---: | ---: |
| 住宅早餐 | 52.49% | 0.06% |
| 三个座位 | 67.53% | 0.00% |
| 警局前台 | 53.80% | 0.00% |
| 出勤簿 | 84.54% | 0.00% |

每张图取 128 × 80 点，统计 PNG 中 `0.2126R + 0.7152G + 0.0722B ≥ 247` 的比例。数值仅供比较。最终画面能分辨厨房下柜、桌面、椅脚与招牌，近看可读出取货日、出勤时间与去向。窗外为原有山景片，签名为运行时文字，家人和工务员以字幕表现。

## 本轮实际执行

构建前 main 为 `7b8fa2337eb8c354db8af3b5153095748248dee7`。证据位于本机 `Saved/Verification/PR03/`。开发日志及真实运行图不上传 Git。

| 编号 | 实测与结果 | 证据 |
| --- | --- | --- |
| PR03-01 · T0 | Git、备份、445 项前后哈希比对。追加报告前，仅新编译的 DLL 和两张序章地图变化 | Before.sha256、After.sha256、Original/ |
| PR03-02 · 构建 | 中文路径生成 PCH 报 C1083，保存失败缓存后，通过英文目录联接实际编译 WAPrologue.cpp 并链接成功 | 上级目录 EditorBuild-20261225-000510.log、EditorBuild-20261225-000646.log |
| PR03-03 · T1 | Blender 4.5.3 LTS 后台读入两处 Cycles 原场景，生成两张 1024 × 512 遮蔽贴图。UE 导入新纹理及材质并保存两图 | Bake01.log、Author01.log |
| PR03-04 · T2 / T3 | 第一轮完成按键流程。发现厨房阴影过黑、取货单下缘裁切、警局两条虚拟阴影页溢出警告。调整补光、取景和投影灯数 | Play01.log、Author02.log |
| PR03-05 · T2 / T3 | 复开后两图 137 个原场景实例使用新材质。16 个原机位匹配，15 项交互状态检查通过。实际 W 行走、脚本转向、E/Q 按键，完成两次转场。进入 WAArrivalMode 第 0 阶段，阴影质量从 3 恢复为 0，环境遮蔽层级从 1 恢复为 0。未再出现阴影页溢出 | Play02.log、Play_20261225_001528/Play.json |
| PR03-06 · T0 / T1 | 33 张新 PNG 可解码，尺寸和 SHA-256 与运行记录一致。图册另含 4 张上轮原图，压缩包逐张核验。启动入口通过 --check 路径检查 | [图片清单](../../Saved/Verification/PR03/Play_20261225_001528/Review.json)、Verify.ps1、PR03_Review.zip |

编辑器四次启动各有既有的 13 条 `LogAutomationTest: Error: Condition failed`。本轮脚本均单独记录输出，未定位该启动错误。天空光使用工程已有环境贴图。第一章沿用本机原有院门和中文地名，未改写医院地图及后续章节。

### 复核与命令

构建使用 `Tests/BuildEditor.ps1`。Blender 使用 `blender.exe --background --factory-startup --disable-autoexec --python-exit-code 1 --python ArtSource/Blender/Prologue/Finish03/Contact.py -- <项目根目录>`。已有输出会跳过。原始 Blender 场景依赖本机 Rooms02 美术源目录。

UE 四次调用共用以下参数，分别执行证据目录中留存的 Author01.py、Play01.py、Author02.py、Play02.py，日志同名。复跑只读检查使用下列脚本，已把旧验收记录所需的 16 个镜头参数和两图哈希提取到 [Reference.json](../../Tests/Prologue/Reference.json)，免去对旧 Saved 目录的依赖。镜头或地图预期变化须复核后再更新参考值。

```powershell
$root = (Get-Location).Path
$editor = 'F:\levn\game\Epic\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
& $editor "$root\WastelandAdventure.uproject" /Game/Maps/Prologue/Rooms02/L_PR02_MercerHome -NoLiveCoding -nosplash -d3d12 -RenderOffscreen -ResX=1920 -ResY=1200 -unattended -nop4 -multiprocess -nosound -ModelContextProtocolPort=8217 "-ABSLOG=$root\Saved\Verification\PR03-$stamp.log" "-ExecutePythonScript=$root\Tests\Prologue\VisualWalk.py"
```

详细命令见各次真实日志。保留的测试脚本仅替换本机数据读取位置，已经语法和参考值核对。本轮实际运行使用 Play02.py。

## 历史测试复用

复用 PR01-05、PR02-05/06 中未改的模型与导入检查。改动前 75 + 225 个输入匹配。旧视觉记录只作比较，未计入本轮通过项。

## 本轮未执行

未执行全项目回归、打包版、独立窗口人工试玩或全章验收。未制作新人物、动画或配音，未更改原有医院剧情。

## 待人工验收

请试玩两处近看交互、两次出门和第一章交接，确认色温、物件可读性与叙事节奏。当前截图来自 D3D12 PIE，不代表其他显卡和画质预设。
