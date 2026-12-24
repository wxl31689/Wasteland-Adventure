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
