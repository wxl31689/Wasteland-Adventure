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
