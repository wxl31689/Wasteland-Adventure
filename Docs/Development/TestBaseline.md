# 增量开发测试基线

开始前核对 [AGENTS.md](../../AGENTS.md)、HEAD、工作区、测试条件与受影响输入。按测试项追加日期、版本、环境、命令、文件 SHA-256、实测结论与日志路径。仅在输入、依赖、地图、环境、命令和验收标准均匹配时复用对应通过项。运行逻辑有改动时实测受影响行为。失败记录保留用于排查。

## CH01-INV ｜ 第一章调查

本轮实际执行于 2026-12-23（UTC+08:00）。[玩法、完整启动命令及状态说明](../Asylum_Investigation.md)与本节共同构成实测记录。

- 分支 `main`，测试前 HEAD 为 `bfc21847d0d9f6f4386e9f3a005e7b9eec81bb74`。本地两张正式图、DefaultEngine.ini、ArrivalWalk.py、Review.ps1 和美术工作区已有变动。保留这些文件。第一章本机地图 SHA-256 为 `63339564C05D324D692806B7FA3E10FF8D964A333A6EB73E06938C3000E55250`。
- Windows x64，UE 5.9.0 Preview 2 CL 61469031，Win64 Development Editor，MSVC 14.44，Windows SDK 10.0.26100.0。离屏 PIE 使用 D3D12、GTX 1650、引擎 Python 3.13.17，地图 `/Game/Maps/Asylum/L_Asylum_Arrival_01`。GameMode 为 WAArrivalMode，角色为 BP_ThirdPersonCharacter_C。
- 构建命令为 `Tests/BuildEditor.ps1`，使用脚本默认的引擎路径。脚本语法使用本机 Python 3.11 的 `-I -B` 和内置 compile 检查。PIE 采用报告中的参数，首轮用独立目录下的 ArrivalInvestigation.py，后两次增加 `-DirectionChecks`，分别使用 Fix 和 Final 子目录。成功复测后按同一哈希保存最终脚本到 Tests/Asylum。真实日志中的命令行包含当次绝对路径。
- 下表中的证据目录 D 为 `Saved/Verification/CH01_Investigation/`。各份 SHA-256 清单只保存在本机。Run01 为首轮输入清单，含按首轮保留的三份源码与脚本计算的哈希。最终 After 为最终源码与脚本。两次通过范围分开记录。

| 本地清单 | 行数 | 清单 SHA-256 |
| --- | ---: | --- |
| D/Before.sha256 | 542 | `3C552DE660E2C675F2FD04E20C184402602FBCA19DCCDAA683F0DAADDD87336B` |
| D/Run01.sha256 | 544 | `72FB31AD3BF80B16BC8E464B58C9B8ED69B57CD81B387CEEE2816587AAD9507B` |
| D/After.sha256 | 544 | `139F9A33F2AD78B00896DA790E598536D13D9EB35EFD075FC94BAC4E445E92AE` |
| D/Evidence.sha256 | 31 | `994EE984E48EDC668BB0978C608789DDECE5CE9B73E2D9FAA33C625F1FDAE5F5` |

| 编号和级别 | 本轮实际执行与判定 | 本机证据 |
| --- | --- | --- |
| CH01-INV-01 · T0 | git rev-parse HEAD、git status --short --branch、Get-FileHash、Compare-Object。初始 542 项中 540 项未变，变动为 WAArrivalMode.h 和 .cpp。新增调查 .cpp 与测试脚本。地图及鞋印资源核对了索引指针与本地 LFS 对象，第一章本机图与索引不同 | D/Before.sha256、D/After.sha256 |
| CH01-INV-02 · 编译 | 中文路径编译预编译头失败，第二次仍引用首轮缓存。保留失败清单后经临时英文目录联接编译链接成功 | Saved/Verification/EditorBuild-20261223-195603.log、同目录 200042 与 200239 三份日志 |
| CH01-INV-03 · T1/T2/T3 | 首轮脚本可解析，第一人称调查与跳过调查两趟均到阶段 6，28 个状态检查通过。长按错误方向有重复处理，此子项未通过，以 06 的复测为准 | D/Run01、D/PIE01.log、D/20261223-221618/Investigation.json |
| CH01-INV-04 · 编译 | 处理数字键按下与释放，重新编译两个实现文件并链接成功，临时联接已移除 | Saved/Verification/EditorBuild-20261223-222206.log |
| CH01-INV-05 · T2/T3 | 第三人称照射有效。模拟按键单独松开 J 触发引擎刷新其他按键，持键断言失败。排查后调整模拟时序 | D/PIE02.log、D/Test02.py、D/20261223-222453/Investigation.json |
| CH01-INV-06 · T1/T2/T3 | 最终脚本语法通过，方向专项 12 个状态检查通过。光束、持键进入手记、松开、两次重选、结论回看和关闭后行走均通过。核对 ARRIVAL bearing 仅有 One、Two、Three 各一次 | D/PIE03.log、D/20261223-222945/Investigation.json、D/After.sha256 |

**历史测试复用**　与上轮 CH-W01-01 清单重合的 531 项初始输入哈希一致，仅作为环境和资源对照。旧 PIE 未计为本轮结果。

**本轮未执行**　完整回归、打包和未改变的音频分析均未执行。方向修复后未重跑首轮其余路线。

**待人工验收**　实体键鼠、手记可读性、鞋印发现难度与辨路体验。

## PR03 ｜ 序章光照、交互与院门衔接 · 2026-12-25

基于 main `7b8fa2337eb8c354db8af3b5153095748248dee7`，Win64，UE 5.9.0 CL 61469031，D3D12 SM6，GTX 1650，Blender 4.5.3 LTS。[验收报告、操作与命令](../World/PR03_Prologue.md)。本机日志位于 Saved/Verification/PR03/。

**本轮实际执行**　PR03-01 至 06。SHA-256 比较 445 个输入，原有地图仅住宅与警局改变。Tests/BuildEditor.ps1 首次因中文路径报 C1083，改用英文联接后编译链接通过。两张遮蔽贴图、7 个材质和 137 个场景实例在 UE 中加载。首轮调整后复测，16 个机位和 15 项状态检查通过，住宅到警局再到第一章实机转场成功。33 张本轮 PNG 的清单 SHA-256 为 `1D2489D3677A7A910F4943B35F6BAC8FF3FD1E08316AE8333D37ADD4B4A58099`。启动时既有 13 条自动化错误仍在。

| 关键输入或证据 | SHA-256 |
| --- | --- |
| WAPrologue.cpp | `8869BC98ADCAA73181B6299097972EF9B0136198D9AEC5EE2A1EA85E8012CC50` |
| WAPrologue.h | `4C437AC6AF73D1CEF21360CDA2B58BE0CF9A11599E9690D8F137B749B94D0ACF` |
| L_PR02_MercerHome.umap | `88A41C9C2D5BE75B460514305DFB312D9F535C0B8CA2AB620AFB5BCBDBF57367` |
| L_PR02_CedarHollowPD.umap | `A55CE8942D289119C4E39CF57E94C7320D3E0DC86A7E87A62ABB7B84B64A82BB` |
| After.sha256 | `E3BD9BC58365E4CCB1AA4F67491401CC0AF5532066AC93326D6D5722D2ADC0D8` |
| Play_20261225_001528/Play.json | `08F00E9D3DFA69D162FFC6E66C417D24CAAD4337E4F11EAB76FDB2E5938E9D66` |

**历史测试复用**　PR01-05、PR02-05/06 的模型及导入记录，输入 75 + 225 项在改动前逐项核对。原曝光结果仅作比较。

**本轮未执行**　打包、完整回归、其他章节及新配音。启动入口仅做 --check，实际游玩验证在 PIE 中执行。

**待人工验收**　两处场景的真实观感、交互提示和出勤流程。

## SC05 场景同步与正式院门 · 2026-12-26

主线输入 `6aba7ffc90c0f54fb82aff1695e90c91117e6490`，F 盘验证副本 `f81bae236c517919ffe9419e743b48dd5c5990d5`，均含本地改动。Win64、UE 5.9.0 CL 61469031、D3D12 SM6、GTX 1650。以下文件相对于 `Saved/Verification/Scenes05/`。详见[场景交付与实测报告](../World/SC05_SceneDelivery.md)。

**本轮实际执行**

| 编号 | 操作与命令 | 结果与原始记录 |
| --- | --- | --- |
| SC05-01 · T0/T1 | `Tests/BuildEditor.ps1`、`OpenScenesUE59.cmd --check`、`PlayPrologue.cmd --check` | F 盘关卡类实际编译链接成功，启动器依赖检查通过。Build01.txt |
| SC05-02 · T2 | UE Editor 执行 InstallWall.py、Cedar01.py、StreamCheck.py，保存后重新载入 | 原图 595、入口墙阶段 602、最终 608 个 Actor。原门轴、触发及保留的碰撞设置逐项对比。Author01.log、Cedar01.log、CedarReloaded.json、CedarKit.json |
| SC05-03 · T3 | 启动编辑器不指定地图，`-SceneRoute -ExecutePythonScript=<工程>/Tests/Prologue/VisualWalk.py` | 住宅默认启动、携单、警局签出、进入第一章及穿门通过。此轮为入口墙阶段。Play01.log、Play_20261226_080904/Play.json |
| SC05-04 · T3 | 正式第一章，`-SceneGate`，首次用 VisualWalk.py，调整 A03 实例后用 StreamCheck.py 调用定向检查 | 最终 8 个门构件、双柱、10 个墙体实例、66 条射线、角色阻挡、调查和通过均验证。Gate01.log、Gate02.log、Play_20261226_081633/Play.json |
| SC05-05 · T0 | `python VerifyFinal.py local Play_20261226_080904 Play_20261226_081633` | 586 个场景包与证据核对通过。完整路径和摘要见 Manifest_local.sha256 |

| 输入或记录 | SHA-256 |
| --- | --- |
| 最终第一章地图 | `BB093D27BEA3ABDABC09018B68FEC8D6B9DF1C9EEC2A2926551FEC55D74A56C9` |
| 最终 VisualWalk.py | `8AF84B177FF8EC052883740AAED7A072B6B6F3274224DC4E6010A1C8618958C1` |
| 入口墙阶段路线结果 | `E84F9EE047054FED3825DFAFB145D698EE2F3F501217D94C3096763280757176` |
| 最终院门结果 | `FE5C09B35698D080A7F8AD8B864C1EDF174666B39430E43777B4294C0B439BEC` |
| 本机文件清单 | `626356B3720B7C2AFBF65AE05117C3C9BF1A51C11F0AC31E19AD30B48B2D5FA0` |

**历史测试复用**　PR03 和 CH-W01 的原资产记录用于比对，初始清单中有 443 项与历史摘要相符。使用已导入的 Blender 资源和已有顶点采样，没有重做建模及烘焙。

**本轮未执行**　整院美术重制、打包、全章回归、门扇全程运动、音频验收。启动阶段既有 13 条 LogAutomationTest 条件错误仍在。

**待人工验收**　门楣、告示与墙柱接缝的视觉效果以及柱身洞口偏宽约 5 cm 的处理。


## CH06 · 2026-12-26 · Cedar Hollow 医院外立面、两翼及连廊

[交付与验收报告](../World/WORLD06_Hospital.md)　｜　F 盘起点 `f81bae236c517919ffe9419e743b48dd5c5990d5`，主线起点 `1820da518191e785ca823174eaa9678835b2c426`。Windows x64，Blender 4.5.3 LTS，Cycles CUDA / GTX 1650，UE 5.9 Preview 2 CL 61469031，D3D12，WAArrivalMode。下表的日志均相对本机 `Saved/Verification/Hospital06/`。A 指 `ArtSource/Blender/Architecture/Hospital06`，D 指上述日志目录，UE 指项目现有 UnrealEditor.exe。

| 本轮实际执行 | 命令和证据 | 结论 |
| --- | --- | --- |
| T0 输入和保护 | `python -B D/Measure.py <main工作树>`，InputSHA.json、Boxes.json | 原地图两份均为 BB093D27…56C9，实读原开口及 608 个 Actor，原件备份在 Original |
| T1 材质、建模与重开 | `blender --background --factory-startup -t 6 --python-exit-code 17 --python A/Scripts/<脚本> -- A Renders`，按 Materials.py、Architecture.py、Review.py 顺序在无旧输出目录中执行。PBR01.txt、Architecture03.txt、Review03.txt | 3 份源文件、15 张贴图、19 个 FBX、4 张 Cycles 图通过。早期问题见 Review01.err 和 Draft1 |
| T2 外饰与尺寸 | `UE WastelandAdventure.uproject /Game/Maps/Asylum/L_Asylum_Arrival_01 -NoLiveCoding -NoSplash -d3d12 -RenderOffscreen -ResX=1920 -ResY=1200 -unattended -nop4 -multiprocess -nosound -ModelContextProtocolPort=8217 -ABSLOG=<日志> -ExecutePythonScript=<脚本>`。实际先执行 A/Scripts/InstallUE.py 当时版本（留档 Install02.py），再运行 D/Finish.py | Install01.log 中单位错误已修正。Install02.log 和 UE_20261226_084127 下逐件核对边界、材质和三角面。Finish01.log 和 UE_20261226_182107 下的 Cleanup.json、Reloaded.json 核对五金副本及 627 个 Actor |
| T3 真实路线与参考视角 | 同上，Finish.py 随安装修正后自动进入 PIE，D/Reference.py 只补相机视角。Finish01.log、Reference01.log、UE_20261226_182107/Walk.json、UE_20261226_182309/Walk.json | 19 个新实例无碰撞，调查封条后从院门到旧处置室门前，阶段 0、1、2、2，最终版共 15 张 1920×1080 实机图。原有 13 条启动自动化错误仍在 |
| T0 交付复核 | `python -B D/CheckFinal.py UE_20261226_182107 Finish01.log`，Verification.txt、Delivery.json | 324 项受保护输入未变。全部模型、地图、脚本及引擎资产逐文件 SHA-256 见清单。最终合并安装脚本只做语法及函数对照 |

| 证据 | SHA-256 |
| --- | --- |
| 原地图 | BB093D27BEA3ABDABC09018B68FEC8D6B9DF1C9EEC2A2926551FEC55D74A56C9 |
| 最终第一章地图 | 1C15D3D9C8647776726D01D07815927220F69FCC99F00C8CB563F9C8625E6E33 |
| 输入清单 | 86CF5FFADF9760F061E59B1224B74EAEFAFC8E5961530D361D11F74ADA45FC3B |
| 交付清单 | 204D0F62D94625475B04F9323B49BBC16BDEF13648902C8BAD7FE76A3B365831 |
| 最终路线记录 | 4F1BB31026369D888AAB823CA2207FE1F2F05A38B898450A8C75CFA0C2F8EE6F |
| 补拍记录 | 9BD928200017C9A6F19A29DA05CED42C1547A9584C4D95066862F1E22E9BC10B |

**历史测试复用**　SC05 原地图、既有场景依赖与 WORLD-03 源几何经哈希和姿态对照后用于定位。修改后的实机表现另测。

**本轮未执行**　未改动 C++ 和配置，未重建、未打包、未跑 T4 或九章回归。

**待人工验收**　院门实际视线、砖色、钟楼比例及远景雾。

## CH07 · 2026-12-26 · 医院 Blender 电影布光与分层渲染

[审图报告](../World/CH07_Cinema.md)。F 盘 HEAD `f81bae236c517919ffe9419e743b48dd5c5990d5`，主线 HEAD `130b73ee7c224ad4651f45bf2acea2073963ac1a`。Windows x64，Blender 4.5.3 LTS 67807e1800cc，Cycles CUDA，GTX 1650 4096 MiB，驱动 617.42。

**本轮实际执行**　A 为 `ArtSource/Blender/Architecture/Hospital06`，C 为其下 Cinema，D 为本机 `Saved/Verification/CH07`。Blender 共用参数 `--background --factory-startup -t 6 --python-exit-code 17 --python C/Scripts/<脚本> -- <参数>`。

| 项目 | 脚本与参数 | 真实日志与结果 |
| --- | --- | --- |
| T0 环境及历史输入 | Probe.py 只读打开高模，核对 CH06 的 Delivery.json | Probe.log，确认 Metric、Cycles、FBX 和 19 个模块，90 个历史文件未变 |
| T1 场景 | Stage.py A/CH06_High.blend C/CH07_StormCourt.blend | FinalStage.txt，47 个对象，内嵌 15 张材质贴图 |
| T1 画面 | Render.py C/CH07_StormCourt.blend C/Renders/输出目录 模式。Hero 用 master，Matched 用 south，Stone 用 detail | Hero.txt、Matched.txt、DetailFinal.txt，三张 16 位 PNG 及多通道 EXR 正常写入，具体参数见各自 Run.json。退出时记录了一个未释放小内存块 |
| T2 分层与复核 | Passes.py C/Renders/Hero/master.exr C/Renders/Layers，python D/Inspect.py C/Renders/Hero/master.exr，python D/InspectFinal.py | LayerFinal.txt、Results.log、Delivery.json，9 张预览、12 张 PNG 完整性、24 组通道及审图页逻辑通过。CheckLayers.err 记录试片直接访问像素失败，换用 EXR 图层读回完成 |
| T0 输入与输出 SHA-256 | 逐文件记录在 D/Delivery.json | 清单 `232cb3ba7fcfdee50ecf401fe5319192d0197fad5b95b66a64ad48cf0cf44b27` |

- 输入 CH06_High.blend　`4f9a355d8b38b7573f3f4214b5d3a3ad18debbc2655e98280c48679991df3dd4`
- 输出 CH07_StormCourt.blend　`8a2f17468d3980c6ecca3e1b7ed8abcc6efba6f3eee8d57b0c596295c16123dc`
- 原始多层 EXR　`fb0e82a100cd78d3ab58458a4299a237c1a04627ecdaf1d4e1ddd70306a6986f`

**历史测试复用**　CH06 的模型与游戏资产哈希相同，沿用结构和通行证据，不用于证明新渲染效果。

**本轮未执行**　UE5、PIE、重新构建、T4、浏览器端实际操作与实时画面诊断。

**待人工验收**　原像素清晰度、冷暖和暗部层次、局部材质。

## FP08 · 第一人称右手交互

2026-12-26 至 27（本机）　[操作与实机截图](../World/FP08_Hands.md)　|　Win64 · Blender 4.5.3 LTS / Cycles · UE 5.9.0 Preview 2 CL 61469031 / D3D12 · 编辑器关闭 Live Coding。

**本轮实际执行**

- 测试工作树 HEAD `f81bae236c517919ffe9419e743b48dd5c5990d5`，main 同步前 `276503b39835e85c02d638f2822f5862b0005f5a`。两处相关代码修改前哈希一致。下列相对日志路径从 `Saved/Verification/Hands08/` 起算。
- FP08-01 · T0/T1。Git 状态、SHA-256、原网格和 Actor 实测、脚本语法、手部五个形态键、独立源文件重开、导入及材质。逐文件输入与交付 SHA-256 见 `Before.json`、`Delivery.json`（清单哈希 `7be54569af55c60b1e9d4023a259516ddbd17c210b0cb5f2c4ea52e8a7aefd58`）。两张序章地图、第一章地图与原 PR01 资产未变。运行 `blender --background --factory-startup -t 8 --python-exit-code 17 --python Hand03.py -- <Morning01/PR01_Game.blend> <Draft3>`，后台编辑器分别运行 Probe.py、ImportUE.py。见 Inspect.txt、Measure.log、Objects.json、Hand03.txt、Import01.log、Import02.log。初导骨架未持久化，补存并重新加载。FBX 有绑定姿势警告，检查到腕部与各手势实际变形。
- FP08-02 · 构建及 T2。关闭编辑器运行 `Tests/BuildEditor.ps1`，Development Editor 实际编译并链接成功。见 FBuild1.txt、FBuild2.txt、FBuild3.txt 与上一级 EditorBuild-20261227-004201.log、EditorBuild-20261227-004703.log、EditorBuild-20261227-005145.log。main 初次编译因中文路径出现 C1083，改用临时英文联接后仍读取旧路径。保留失败命令生成的 Makefile.bin，使用项目历史联接 WastelandAdventure-Main59 重新生成并编译成功。见 CBuild1.txt、CBuild2.txt、CBuild3.txt 和 main 的 EditorBuild-20261227-005456.log、EditorBuild-20261227-005619.log、EditorBuild-20261227-005725.log。
- FP08-03 · T3。UE5.9 运行 `-d3d12 -RenderOffscreen -ResX=1920 -ResY=1200 -nosound -NoLiveCoding -Hands08 -ExecutePythonScript=<工程>/Tests/Prologue/VisualWalk.py`。PIE01.log 记录首次实测材质回退和按住 V 的失败。修正变形材质用途及按键去重后，PIE02.log（由 RepairPlay.py 先修正本轮新材质再运行相同检查）和 `Play_20261227_004936/Play.json` 通过。住宅至警局正常转场，验证 E、Q、物件取放、签名和携带状态。第一章 V 切换的相机臂长为 0 / 400 / 0 cm，定点进入西翼，检查朝向、触盘、跌落和结尾。日志中的 13 条 LogAutomationTest Condition failed 在修改前 Measure.log 也存在，单独保留。
- FP08-04 · T3。补齐听筒动态连线后直接加载 `L_PR02_CedarHollowPD`，追加 `-PhoneOnly`。PIE03.log 和 `Play_20261227_005359/Play.json` 记录听筒取放、连线随动与收起、解除按键占用和返回簿册。上述截图用慢速播放抓取接触瞬间。

**历史测试复用**　无。PR03 与 SC05 仅供核对操作及场景，未将旧记录作本轮手部验收。

**本轮未执行**　全院步行回归、T4、打包版、声音效果、逐帧逐指碰撞测量。

**待人工验收**　正常速度下的腕部姿态、物品接触和接电话镜头舒适度。

## FP09 · 杯子、取货单和听筒的第一人称握姿

2026-12-27 本机　[动作与实机检查](../World/FP09_Grip.md)　Windows x64，Blender 4.5.3 LTS / Cycles，UE 5.9.0 Preview 2 CL 61469031 / D3D12。

**本轮实际执行**

- FP09-01 · T0/T1。日常工程 HEAD `f81bae236c517919ffe9419e743b48dd5c5990d5`，main 同步前 `1a17753c5abf87ba9049c59267af91a54018650f`。检查 Git 状态、变更范围、文件 SHA-256、FBX/Cycles 环境和形态键。以下日志相对 `Saved/Verification/Hands09/`。输入见 Before.json，输出见 Delivery.json，清单 SHA-256 为 `cc25928115338046e8afe32ee5fc44e1ee9811e91cf9882e7f6760cd6318e4c1`。三张正式地图及原物件哈希未变。
- FP09-02 · T1/T2。用 Blender 后台运行 `--background --factory-startup -t 6 --python-exit-code 17 --python Author.py -- <FP08_Right.blend> <新目录>`。源文件重开、10 个形态键、Cycles 和 UE 导入通过。见 Read.txt、Sweep1/2/3.txt、Second.txt、Import1.log。初次发现杯口凸线干涉，调整后复验。导入有 FBX 绑定姿势警告，已检查游戏中的腕部和弯指。两份工程分别在关闭编辑器后运行 `Tests/BuildEditor.ps1`，实际编译、链接成功，见 Build1.txt、CBuild1.txt 和各自上一级 EditorBuild-20261227-012332.log、EditorBuild-20261227-105900.log。
- FP09-03 · T3。在住宅启动 `UnrealEditor.exe <工程> /Game/Maps/Prologue/Rooms02/L_PR02_MercerHome -d3d12 -RenderOffscreen -ResX=1920 -ResY=1200 -NoLiveCoding -nosound -Hands09 -ExecutePythonScript=<工程目录>/Tests/Prologue/VisualWalk.py`，检查接触前后状态、按住 E、Q、收手、携带纸单、电话归位与签字，16 个状态检查通过。见 Play01.log 和 Play_20261227_012550/Play.json。启动阶段仍出现与 FP08 相同的 13 条 LogAutomationTest Condition failed，另行保留。
- FP09-04 · T2。用 Blender 后台 `--python Check.py -- <PR01_Game.blend> <Play.json> <新报告.json>` 重放 FP09-03 的 944 个采样姿态。见 Replay.txt、Replay.json。未发现手与被检道具三角面相交或手低于桌面，最小桌面余量 1.68 mm。范围见阶段报告。

**历史测试复用**　FP08-01 中原物件的定位及材质依据。相关源文件和道具哈希一致，动作另行实测。

**本轮未执行**　第一章整段路线、打包版、音频验收、T4 及所有帧率下的连续碰撞证明。

**待人工验收**　正常速度下的指腹贴合、动作节奏和听筒转腕。

## I01 · 统一交互检测 · 2026-12-27（UTC+8）

[实测报告与人工试玩步骤](I01_Interaction.md)。日常工程 `feature/phase3-4-1-montage` HEAD `f81bae236c517919ffe9419e743b48dd5c5990d5`。同步前 main HEAD `09c56e4a40c8aeecf3be37a197fbb40e3a75a7ca`。只同步本轮范围，保护工作树原有差异。Windows x64、UE 5.9.0 Preview 2 CL 61469031、Development Editor、D3D12 SM6、GTX 1650。下列日志以各自工程的 `Saved/Verification/I01/` 为基准。

**本轮实际执行**

- I01-01 · T0/T1。执行 `git rev-parse HEAD`、`git status --short --branch -uall`、`PlayInteraction.cmd --check` 与 `python -B -X utf8 Saved/Verification/I01/Collect.py`。比对工作树、四张原地图、前后文件和截图 SHA-256，解析两个测试脚本并校对文档链接。首次校对把目录链接当文件，修正后通过。见 `Audit2.txt`、`Before.json`（SHA-256 `f593c79595f434a1efb29e54a2d9e9a8d3daf6a612f67204bddeb9625f8d106d`）和 `Delivery.json`（SHA-256 `bc544a9d0482c66c9aae64cf99aff99e8d9582dee56ab20158889c1716bac605`）。
- I01-02 · 编译和关卡准备。两份工程退出 UE 后分别运行 `Tests/BuildEditor.ps1`。首轮变量名遮蔽，改名后通过，随后调整重置触发点再编译通过。日志 `Build1.txt`、`Build2.txt`、`Build3.txt`、`CBuild1.txt`。通过 UE 编辑器运行 `Tests/Interaction/CreateLab.py` 一次，用警局模板创建 `/Game/Maps/Tests/L_I01_Interaction`。见 `Map01.log`、`Map.json`。
- I01-03 · T2/T3。两份工程各运行 `UnrealEditor.exe <工程.uproject> /Game/Maps/Tests/L_I01_Interaction -NoLiveCoding -NoSplash -d3d12 -RenderOffscreen -ResX=1600 -ResY=1000 -unattended -nop4 -multiprocess -nosound -ModelContextProtocolPort=8231 -ABSLOG=<本轮日志> -ExecutePythonScript=<工程>/Tests/Interaction/CheckLab.py`。建图命令用住宅作启动图并换为 CreateLab.py。首次模拟松开 W 时输入系统重置了 E，第二次脚本在重载时仍读取旧世界。修正后，日常工程 `Lab03.log` 和 `PIE_20261227_224815/Result.json`、main `Lab01.log` 和 `PIE_20261227_225445/Result.json` 均为 36/36，分别留存 8 张截图。失败见日常工程 `Lab01.log`、`Lab02.log`。判定需同时核实 `complete`、断言、`PLAY_OK` 及退出码。
- I01-04 · T3。原角色的共享输入入口有改动。日常工程沿用上述引擎参数，启动图换成 `/Game/Maps/Prologue/Rooms02/L_PR02_MercerHome`，使用 `-ResX=1920 -ResY=1200 -Hands09 -ExecutePythonScript=<工程>/Tests/Prologue/VisualWalk.py`。住宅取单、转场、接听、签字和退出近看共 16 个状态通过。见 `Prologue01.log`、`../Hands09/Play_20261227_225024/Play.json`。本轮各编辑器启动日志均有 13 条既有的 LogAutomationTest 条件错误，位于 PIE 前，单列保留。

**历史测试复用**　FP09-01 中的手部网格与骨架资产核验。两份 .uasset 与 `../Hands09/Delivery.json` 相符。角色输入使用本轮实测。

**本轮未执行**　T4、打包、音频、第三人称、手柄、第一章接入和 I02。未重新制作资产。

**待人工验收**　前台瞄准、提示、距离、防连按和现有近景动作的手感。

## I02 · 第一人称木门 · 2026-12-28（UTC+8）

[I02 实测报告、复现命令和试玩图](I02_WoodDoor.md)。日常工程 HEAD `f81bae236c517919ffe9419e743b48dd5c5990d5`，main 交付前 HEAD `2745398d0c5bd60b24fa041aa3e56636117785c6`。Windows x64、UE 5.9.0 Preview 2 CL 61469031、D3D12 SM6、GTX 1650、Blender 4.5.3 LTS。以下日志相对各自的 `Saved/Verification/I02/`，汇总与回放放在日常工程。

**本轮实际执行**

- I02-01 · T0/T1。用 `git rev-parse HEAD`、`git status --short --branch -uall`、`PlayWoodDoor.cmd --check` 和 `python -B -X utf8 Saved/Verification/I02/Collect.py` 核验范围、入口、脚本、文档链接及哈希。修正主线清单定位后通过。见 Audit2.txt、Before.json（SHA-256 `b55fd07a4da290b712f184abcc07b342ba0ba767a362a2ac5e74ba363cdf986c`）与 Delivery.json（44 个文件，SHA-256 `cc1008988e5e345c34940c470150205de2d97c007a57dfd28c294f61e54f78fe`）。两树原有的 294/296 个受检文件在追加本条前均匹配。
- I02-02 · T1/T2。Blender 后台 `--factory-startup -t 6 --python-exit-code 17 --python MakeDoor.py -- <新目录>`，重开源文件并用 Cycles 审图，见 Door5.txt。关闭 UE 后两份工程分别运行 `Tests/BuildEditor.ps1` 编译链接通过，见 Build1.txt、Build2.txt、CBuild1.txt。用 `-ExecutePythonScript=<工程>/Tests/Interaction/CreateDoor.py` 导入并回读独立图。修正单位换算和贴图异步读取，补齐走廊碰撞。见 Import01–04.log、Import.json。地图 SHA-256 为 `fee055332e9692af9b0c109a45875fddafd6884b9c7c167085fc9fbb2b0586d0`。
- I02-03 · T3。用 `UnrealEditor.exe <工程> /Game/Maps/Tests/L_I02_WoodDoor -d3d12 -RenderOffscreen -ResX=1600 -ResY=1000 -NoLiveCoding -ExecCmds="au.DisableAppVolume 1" -ExecutePythonScript=<工程目录>/Tests/Interaction/CheckDoor.py` 验证输入、取消、锁舌、通过和重置。两树各 20 项通过。日常工程见 Play02.log、PIE_20261228_091422/Result.json，主线见 MainPlay01.log、PIE_20261228_092015/Result.json。保留既有 13 条 PIE 之前的启动条件错误及测试走廊的切线警告。
- I02-04 · T2。Blender `--python CheckContact.py -- <Result.json> <新报告>`。首次 Replay1.json 检出收手干涉，修正后 Replay2.json、MainReplay01.json 各测 398 个手部姿态、144 个后续门扇姿态和 128 个离线点，无检出相交。`python -B Tests/Interaction/CheckDoorMix.py <Result.json> <对应UE日志> <新报告>` 校验实时混音，见 Audio02.json、MainAudio01.json。六个事件均单次触发，短音局部峰值与事件偏差最大 21.05 ms。首轮离线时钟异常的录音未计入。

**历史测试复用**　用户已确认 I01。复用 I01-03 检测组件和 FP09-01 手模及骨架核验，源文件及资产哈希见 Before.json。新动作与声音以本轮实测为准。

**本轮未执行**　T4、打包版、正式关卡、第三人称开门、手柄和物理播放设备延迟。

**待人工验收**　用 PlayWoodDoor.cmd 试玩，对位、转腕、松手、门声和通行感受待确认。

## 2026-12-28 · I02 第一人称右手 FP10

详见 [专项记录与七张实机截图](I02_Hand.md)。日常 HEAD `f81bae236c517919ffe9419e743b48dd5c5990d5`，main HEAD `daec871777f5808f4ee485caa851c9005eeb6a45`，带本轮增量。Win64、UE5.9.0 Preview 2 CL61469031、D3D12 SM6、Blender 4.5.3 LTS。文件 SHA-256 见两树 `Saved/Verification/I02Hand/Before.json` 和 `Delivery.json`。日志默认位于日常工程该目录。

**本轮实际执行**

- I02-H01 · T0–T1。Blender 后台 `--python Author.py -- FP09_Right.blend <新目录>` 和 `--python Inspect.py -- FP10_Game.blend <新报告>`。贴图边界和旧形态折叠修正后，源文件重开、UV 与拓扑检查、10 个皮肤采样、3 张 Cycles 图通过。见 Make3.txt、Topo3.json。
- I02-H02 · 编译与 T3。UE `-ExecutePythonScript=ImportUE.py` 独立导入。FBX 有绑定姿势警告。首轮 Play01.log 发现空材质槽，Bind01.log 记录修正。`Tests/BuildEditor.ps1` 实际编译通过，见 Build1.txt 和 CBuild1.txt。`UnrealEditor.exe <工程> /Game/Maps/Tests/L_I02_WoodDoor -d3d12 -RenderOffscreen -nosound -I02HandReview -ExecutePythonScript=<绝对路径>/Tests/Interaction/CheckDoor.py`。重启后每树 8 项通过，核实玩家使用 FP10、取消、正常握持、松手与重置。日常 Play02.log、PIE_20261228_183212/Result.json，main 工程 MainPlay01.log、PIE_20261228_183555/Result.json。两树均保留 PIE 开始前已有的 13 条启动条件错误。
- I02-H03 · T2。Blender 后台 `--python CheckContact.py -- <Result.json> <新报告> FP10_Game.blend`。Replay02.json 和 MainReplay01.json 分别回放 415、408 个可见手部姿态，未测到手与门体相交。完整握持各 94 次采样，五指最近顶点间隙合计范围 0.8548–2.5376 mm。

**历史测试复用**　沿用 I02-02 门体结构、I02-03 未变的距离与遮挡规则、I02-04 音效记录。相关输入按各自 Before.json 核对。

**本轮未执行**　正式场景、其他手势、混音复测、打包、T4。

**待人工验收**　运行 PlayWoodDoor.cmd，查看握把、转腕和松手时的手型及皮肤、袖口质感。

## 2026-12-28 至 29 日 · I03 取货单与 I02 掌心动作

[报告与操作](I03_Receipt.md)。日常 HEAD `f81bae236c517919ffe9419e743b48dd5c5990d5`，main HEAD `1f37304b334b3e587266c52c4abc1662e47b12db`，均含工作区输入。Win64，UE 5.9.0 Preview 2 CL 61469031，D3D12 SM6，GTX 1650，Blender 4.5.3 LTS。目录为各树的 `Saved/Verification/I03/`。前置输入见 Before.json，SHA-256 `a6b8cd0639a90089c7fb0dc61251eb11884ee517d602d3465fcc0422ca367e4a`。44 个交付文件各自的 SHA-256 见 Delivery.json，清单 SHA-256 `e6fb5b281805f8e02cfa2db341380876f74b839d0e600bae59e0c305d341324a`，不包含基线自身。

**本轮实际执行**

- I03-01 · T0–T1。核对变更范围和哈希。按报告使用 Blender 后台执行 Receipt.py 与 PaperHand.py。纸张尺寸、UV、面朝向、源件重开和 Cycles 出图通过。初版托握有皮肤自交，修正后 18 个采样通过。见 Slip1.txt、PalmSet1/Topology.json、Palm2.txt、RenderPalm.txt、PalmTravel.json。UE 执行 CreateReceipt.py，见 Import01.log、Import02.log 和 Import.json，有 FBX 绑定姿势警告。
- I03-02 · 编译与 T3。执行 `Tests/BuildEditor.ps1`。Build2.txt 中 C4459 已修正，Build3.txt 与 CBuild2.txt 通过。使用 `UnrealEditor.exe <工程> /Game/Maps/Tests/L_I03_Receipt -d3d12 -RenderOffscreen -nosound -ExecutePythonScript=<绝对路径>/Tests/Interaction/CheckReceipt.py`，木门使用 L_I02_WoodDoor、-I02HandReview 和 CheckDoor.py。两树各通过 15 项纸单与 8 项木门检查，另测掌面朝向及手型权重。日常 Play02.log、Door01.log，main 的 MainPlay01.log、MainDoor01.log。各有 13 条早于交互脚本的既有引擎启动条件错误。
- I03-03 · T2。Blender 后台 `--python Contact.py -- PR01_Game.blend Result.json <新报告>` 和 `--python CheckContact.py -- Result.json <新报告> FP10_Game.blend`。日常 Replay02.json、DoorReplay01.json，main 对应轨迹回放为 MainReplay01.json、MainDoorReplay01.json，均保存于日常验证目录。纸单 908、860 帧，木门各 433 帧，受检姿态未检出相交。四条轨迹路径和接触间隙见报告。

**历史测试复用**　复用 I02-H01 未修改的 FP10 基形与材质、I02-02 门体结构、I02-04 原声音时序及 FP09 桌面源网格。未复用旧动作结论。

**本轮未执行**　正式关卡、其他交互、音频复测、打包及 T4。

**待人工验收**　分别运行 PlayReceipt.cmd 和 PlayWoodDoor.cmd，检查掌面可见性、手指托握和收手节奏。

## FP11 · Mercer 住宅四项手部交互

2026-12-29　[操作、实拍、完整命令与边界](FP11_Home.md)　Windows x64，Blender 4.5.3 LTS，UE 5.9.0-61469031，D3D12。日常 HEAD `f81bae236c517919ffe9419e743b48dd5c5990d5`，main HEAD `8c5b7ea8dcb76f37c3f336fd138f2db3405eb024`。验证目录为各工程 `Saved/Verification/FP11/`。原件、变更文件、五个新包与实测轨迹的 SHA-256 见 Before.json、Delivery.json、Import.json 及回放报告，Delivery.json 不含本文件。

**本轮实际执行**

- FP11-01 · T0、T1。读取住宅原件并使用 Blender 后台运行 Home.py、Review.py，UE 执行 ImportUE.py。圆钮手形修正后 63 个皮肤采样通过，Cycles 预览、重开、导入和 14 个形态核对通过。见 Room.json、Make1–3.txt、Set3/Topology.json、Review1.txt、Import01.log、Import.json。六个脚本的语法与旧巡检收手等待局部模拟见 Scripts.json、Scripts2.json。
- FP11-02 · 编译与 T3。`Tests/BuildEditor.ps1` 首轮 C4458 已修正，Build2、Build3、CBuild1 通过。以 `UnrealEditor.exe <工程> /Game/Maps/Prologue/Rooms02/L_PR02_MercerHome -d3d12 -RenderOffscreen -nosound -ExecutePythonScript=<绝对路径>/Tests/Prologue/CheckHome.py` 定向验证。日常 Play02.log、PIE_20261229_055328/Result.json 和 main MainPlay02.log、PIE_20261229_060224/Result.json 各通过 16 个状态检查，保存各 23 张截图。MainPlay01 停在警局电话范围外，修正巡检输入再测。两版输入见 Synced.json、Synced2.json。启动期的 13 条 LogAutomationTest 错误单列，未计为通过。
- FP11-03 · T2。Blender 后台执行 `--python Contact.py -- PR01_Game.blend PR02_Game.blend Result.json <新报告>`。Replay01.json 记录手擦门框和听筒支架重叠。修正后日常 Replay02.json 和主线 MainReplay02.json 分别回放 1,973、2,008 帧，检查范围内未检出相交，握点与指距通过。回放文件在日常工程。

**历史测试复用**　I03-01 纸单和托握造型、I02-H01 手模与材质及 FP09-01 基形。日常及 main 的 I03 交付清单各 44 项匹配，未借用旧动作结果。

**本轮未执行**　整条 VisualWalk、音频复测、医院流程、打包与 T4。

**待人工验收**　运行 PlayPrologue.cmd，正常速度检查杯子、取货单、餐边柜电话和入户门的掌心翻转、接触、腕部和收手。

## FP12 · Mercer 住宅抓握与收手

2026-12-29　[试玩、实机关键帧、测试命令与限制](FP12_Home.md)　测试机为 Windows x64，Blender 4.5.3 LTS，UE 5.9.0-61469031，D3D12。日常工作树测试前 HEAD `f81bae236c517919ffe9419e743b48dd5c5990d5`，主线测试前 HEAD `78e7fa6a2e26f5140e455537366179c252aac95a`。各工程日志目录为 `Saved/Verification/FP12/`。编译副本、导入、建模及两组几何回放日志统一保存在日常工作树。 原件与成品 SHA-256 见 Before.json、Delivery.json，后者清单自身 SHA-256 为 `d5f89b03538d011a31750ed8390a2333de39048ed4dba653b31fcc06178a8e70`。基线按原件附加，不在该清单内。

**本轮实际执行**

- FP12-01 · T0/T1。python Measure.py、Blender 后台 Fingers.py 与 Review.py、UE 的 ImportUE.py。见 Measure.txt、Make1.txt、Review1.txt、Import01.log 和 Import.json。20 次移杯数据汇总，48 组形态检查、3 张 Cycles 检查图，2 个独立 UE 包、20 个形态目标按清单核对。
- FP12-02 · 编译与 T3。Tests/BuildEditor.ps1 实编，Build1.txt、Build2.txt、CBuild1.txt 成功。UE D3D12 -RenderOffscreen -nosound 执行 Tests/Prologue/CheckHome.py。日常 Play3.log、PIE_20261229_100053/Result.json 和主线 MainPlay1.log、PIE_20261229_100513/Result.json 各 16 项状态检查通过、23 张截图。Play1 的握杯截图采样跳帧已修正。两份最终日志在脚本前各有 13 条既有同类启动错误，单列未解决。
- FP12-03 · T2。Blender 后台 Contact.py 回放 UE 实测轨迹。Replay2.json 记录接听前 6 帧穿入，调整横移结束时刻并重测。Replay3.json 与 MainReplay1.json 分别为 5577、5548 帧，所查源网格未检出相交，握点和指距达标。

**历史测试复用**　FP11-01 的手模、夹单和分件门资产依据。两树修改前按 FP11 交付清单各匹配 39 项。原有动作记录仅作对照。

**本轮未执行**　全量回归、医院动线、打包和音频验收。

**待人工验收**　在正常速度下评价四种手势、手指贴合和放手时机。

## FP13 · 住宅拇指修形与真人采样重定向

[证据、来源、操作和复核命令](FP13_Home.md)　2026-12-29，Windows x64，UE 5.9.0-61469031、D3D12、Blender 4.5.3 LTS。测试前日常工程 HEAD `f81bae236c517919ffe9419e743b48dd5c5990d5`，主线 HEAD `b6863dc79190f8b7c46ce2751c580f2485e44a8e`。日志相对各工程 `Saved/Verification/FP13/`，两次编译的副本、几何回放和制作证据都在日常工程。 逐项 SHA-256 见 Before.json 和 Delivery.json，后者清单自身 SHA-256 为 `25611c2d18a7add346be59bc6353c643cce7ab6c86395e0ebef8f66385525642`。基线单独附加。

**本轮实际执行**

- FP13-01 · T0/T1。Python Capture.py 处理有授权的采集数据，Blender 后台执行 Sculpt.py、Review.py，UE 执行 ImportUE.py。见 Capture1.txt、Bake2.txt、Review1.txt、Import1.log 和 Import.json。修正初版局部折叠后，175 个样本通过，42 个手型，四张 Cycles 图，两个 UE 包。
- FP13-02 · 编译与 T3。Tests/BuildEditor.ps1 实编 Build1.txt 和 CBuild1.txt 通过。D3D12 -RenderOffscreen -nosound 执行 Tests/Prologue/CheckHome.py。Play1.log、PIE_20261229_125855/Result.json 与 main MainPlay1.log、PIE_20261229_185723/Result.json 各 16 项检查通过、23 张截图。脚本前各有 13 条既有同类启动错误，单列未解决。
- FP13-03 · T2。Blender 后台 Contact.py 执行 Replay1.json 和 MainReplay1.json，分别 5590 和 5590 帧。拇指甲长宽变化小于 4%，握点与指距通过，所测源网格未检出相交。

**历史测试复用**　FP12-01 旧手模和道具，两份工作树各 32 项输入匹配。旧轨迹仅作对照。

**本轮未执行**　完整四套演员录制、T4、打包和音频测试。本次采用真实移杯与相似动作等数据做分段适配。

**待人工验收**　正常速度检查拇指形状、掌心、接触和收手。

## ART14 · Cedar Hollow 陈设与近景清晰度

2026-12-30，日常工程 HEAD `f81bae236c517919ffe9419e743b48dd5c5990d5`。Windows x64、Blender 4.5.3 LTS、Cycles、UE 5.9.0-61469031、D3D12。见[实测命令、截图、失败记录及范围](ART14_World.md)。日志目录 `Saved/Verification/Art14/`。[模型与交付文件](ART14/Inventory.json) SHA-256 为 `230715ca9e9e8c9845fbcbd2bbb74875cdf4a375c16875a6db8e5be28a8c4446`。[证据索引](ART14/Evidence.json) SHA-256 为 `daa276abd1061f1225acbd12e466a0c901fa02dd30eaabfb22e9817e1d267616`。

**本轮实际执行**　ART14-01 至 06。布料与道具调整后回读变更 FBX，导入补齐至 140 个模型，重载三图复核 157 处替换与 10 组陈设。Build1 和 Build2 实编成功。Play1 完成 17 项状态检查、36 张截图。ContactLive 回放 5718 帧。清晰度修正后的 Detail1 仅覆盖住宅取货单，3 项状态检查、7 张截图。成功的 UE 进程各有 13 条既有启动错误，仍未解决。

**历史测试复用**　暂停前的 ART14 导入记录中 131 个网格包哈希匹配。另将 FBXExtra.json 与 FBXDelivery.json 逐项比对 SHA-256，140 个 FBX 中有 133 个未变化，沿用原回读记录。

**本轮未执行**　清晰度修正后警局、医院和最终脚本的 PIE，main 地图和代码同步、主线构建与验收、T4、打包及音频。main 仅新增了独立资产目录，未提交或推送。

**待人工验收**　日常工程 PlayPrologue.cmd。检查纸面字迹、掌指与道具接触、三景陈设的比例、遮挡及近距离穿插。

## ART15 · Cedar Hollow 三图精修与主线验收

2026-12-30 至 31 日，UTC+8。日常工程 HEAD `f81bae236c517919ffe9419e743b48dd5c5990d5`，主线 HEAD `018669c483e5e91f419b2491b77b099df7eb4861`。Windows x64，UE 5.9.0-61469031，D3D12，GTX 1650，Blender 4.5.3 LTS，Cycles。命令、各项日期、失败与复测、日志和截图见[验收报告](ART15_World.md)。逐项 SHA-256 见[交付清单](ART15/Release.json) `787282fd9743700809cebfc210272c4457651fb55e65c6a569b7647d5200f147` 和[证据索引](ART15/Evidence.json) `f1b45bef40f3fafad2bbb9cdc58a8efbfa43211203b33778543225604247c34a`。日志保存在日常工程 Saved/Verification/Art15 和 Art14，PIE 原始结果保存在主线 Saved/Verification/Art14。

**本轮实际执行**

- ART15-01、02 · T0–T2。397 种静态包分类，新增 192 个几何处理版本，UE 双向顶点比对最大差 0.043159 mm。回读与渲染切线检查通过。医院 348 处应用，住宅及警局 119 处材质更新。
- ART15-03、04 · 编译及 T3。主线 Tests/BuildEditor.ps1 实编通过。补件前主线 PIE_20261230_070628 有 17 项状态检查、36 张截图。
- ART15-05、06 · T1–T3。安装 9 件近景模型。PIE_20261230_210849 连贯试玩 8 项状态检查、17 张截图，门和托盘分别跟随 2,958 帧。首次厨房返修在 PIE_20261230_212350 留存 6 张图和 1 项早餐状态检查。
- ART15-07 · T1–T3。12 月 31 日修复水槽柜端板与底座。每版 252 点、45 条射线及 3 个底座检查通过。Basin1.log 记录导入和重载，MainKitchen2.log 与 PIE_20261231_052821 记录住宅早餐待机状态和 6 张图，PLAY_OK。
- ART15-08 · T0 / T1。执行 `python -B -X utf8 Tests/Prologue/AuditArt14.py` 和 `python -B -X utf8 Tests/Prologue/AuditArt15.py`，两份工程均通过。原图中 19 张匹配最终交付地图并归档。主线四次 PIE 启动各有 13 条既有自动化错误，留待定位。

**历史测试复用**　ART14 模型和手部回放按原版本引用。12 月 31 日沿用 ART15-03 主线构建与 ART15-05 警局、医院结果，依据为相关代码、地图、包文件与流送设置匹配。脚本增加住宅专用机位，历史实测仍对应当时的脚本版本。

**本轮未执行**　打包、音频、T4、其他画质档和硬件。水槽修订后只定向复拍住宅。

**待人工验收**　正常速度观察冰箱侧端板、柜台遮挡、医院暗部与门和托盘的运动。实机记录为 1270 × 730，渲染比例 100%。

## ART16 三图造型与第一人称持物 · 2027-01-01

主线起点 `e302c26dd86e23011f6468dd7f01460d6ae0f146`。日常工程 HEAD `f81bae236c517919ffe9419e743b48dd5c5990d5`。Windows x64、Blender 4.5.3 LTS、Cycles、5.9.0-61469031+++UE5+Release-5.9、D3D12。[交付说明](ART16_World.md)与[逐件 SHA-256](ART16/Release.json)记录文件、引擎、测试脚本、地图、实际参数和输出。日常日志根为 `Saved/Verification/Art16`，下文使用 `$out` 表示该目录。

**本轮实际执行**

- ART16-01 · T0–T2 · 2026-12-31。UE 运行 `-ExecutePythonScript=ArtSource/Blender/Art16/Scripts/Survey16.py`。Blender 后台 `-P Studio.py -- $out <独立批次> <组名>`，分批执行 PoseQA.py、Proof.py 和 Reframe.py。407 个 FBX 与 14 个源文件，180 个手型与插值样本，6 张 Cycles 检查图。详见 Survey1.log、Pose3.txt、Cycles1.txt、Cycles2.txt、Facades9.txt、FrameExport2.txt。
- ART16-02 · 真实构建 · 2026-12-31。两份工程分别执行 `powershell.exe -NoProfile -ExecutionPolicy Bypass -File Tests/BuildEditor.ps1`。主线 MainBuild1.txt 至 MainBuild3.txt 和日常 DailyBuild1.txt、DailyBuild2.txt 均完成实际编译与链接。警局听筒与序章阴影修订后，以两份工程各自的最后一条为准。
- ART16-03 · T2 · 2026-12-31。日常编辑器 D3D12 执行 Intake.py、Basis16.py、SetDress.py。保留 Import1.log、Set1.log 至 Set4.log 的报错和暂停记录，最终 Set5.log 重载通过。445 个新包，47 个警告网格中 3,657,363 个渲染分区顶点未超限。594 处外观替换，未改剧情标签与原阻挡。两边安装包和地图哈希一致。
- ART16-03b · T1–T2 · 2026-12-31 至 2027-01-01。首轮主线 Play1.log 在警局旧座机可见性断言中止。针对拇指和虎口，Blender 后台执行 CupFit.py、Proof.py、Contact16.py 候选预检，编辑器执行 Refit.py。见 Refit1.log、Fit-Web5.txt、Proof-Web5.txt、Check-Web5.txt 和 Refit2.log。以第五版 47 个形变通道为准，旧握杯轨迹的 995 帧预检不计入最终实测。
- ART16-04 · T3 · 2027-01-01。主线 `UnrealEditor.exe WastelandAdventure.uproject /Game/Maps/Prologue/Rooms02/L_PR02_MercerHome -d3d12 -RenderOffscreen -NoLiveCoding -NoSplash -ResX=1600 -ResY=900 -unattended -nop4 -multiprocess -nosound -Art16 -ExecutePythonScript=Tests/Prologue/CheckHome.py`。三图 100% 屏幕比例，记录 38 张实机图，17 项序章状态，末阶段 6。日常 `Play2.log`，主线 `Saved/Verification/Art16/PIE_20270101_000843/Result.json` 为 `8da7e24727bcd3fccc4b4070afb2254066e51e06db9571e5fe0da4eef4959c3f`。启动阶段有 13 条 LogAutomationTest 条件失败，出现在项目脚本前。ART15 的 MainPlay2.log 同样记录了 13 条。未定位根因。
- ART16-05 · T2 · 2027-01-01。运行 `blender --background --factory-startup -t 5 --python-exit-code 3 -P Contact16.py -- $out <主线本轮Result.json> Contact1.json`。无限平面检查报出取单时前臂低于桌面，见 LowSlip1.txt。按实际桌面增加三角面复核，末尾参数改用 `Contact2.json table_only Contact1.json`，见 Contact2.txt。复用本轮同一轨迹与模型下两次接听和开门的检查。五次持物共 6,228 个采样帧，结果见[接触记录](ART16/Contact.json)。仅对指定的 Blender 源面与采样帧有效。
- ART16-06 · T0 / T1 · 2027-01-01。两份工程运行 `python -B -X utf8 Tests/Prologue/AuditArt16.py` 检查模型、导入包、地图、接触结果与归档原图。离线审片页核对 46 张 PNG、JavaScript 语法和模拟按钮、滑杆、方向键切换。

**历史测试复用**　比对 ART15 旧地图哈希与冻结门柱。历史四动作轨迹只作姿势预检，实际验收单独采集。

**本轮未执行**　无完整 T4、打包、音频同步与其他设备画质验收。未针对未修改玩法重复构建。

**待人工验收**　用住宅正常速度试玩，观察指甲、接触和收手，核对警局电话与签字、院区轮廓和室内暗部。参见[审片页](ART16/Review.html)。
