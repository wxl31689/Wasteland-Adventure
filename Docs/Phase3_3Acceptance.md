# Wasteland Adventure — 3.3 普通攻击系统验收

日期：2026-11-03，Asia/Shanghai。范围仅为 3.3 测试、运行验收与必要缺陷修复；不进入 3.4，不提交、不推送、不合并 main。

## 一、版本与检查基线

UE 5.8.4，Windows 64 位，C++ + Blueprint，纯单机。工程为 `F:\levn\game\Projects\WastelandAdventure\WastelandAdventure.uproject`。验收前 `main` / HEAD `1840ee9d23dad95c370c21d920e801209e3fd291`，工作区已有 9 项未提交修改/新文件，包含上一轮 3.3 实现及本机配置。读取 AGENTS、Architecture、第二阶段综合、生命值、体力、3.3 实施报告与相关源码/现有测试。

验收基线保存 947 个 Source / Config / Content / Docs / Tests / AGENTS / README 文件的 SHA-256，以及 Git 状态、HEAD 与索引哈希，位于 `Saved/Verification/Phase3_3Acceptance/Baseline/`。保留本机 DefaultEngine.ini，不打印或暂存其中凭据。历史报告不改写；上一轮 `Phase3_3Melee.md` 作为当时实施记录原样保留，本轮结论以本报告为准。

正式玩家有且仅有一个原生 Combat、Health、Stamina 组件。图形 PIE 开始时扫描真实地图，其他 WAHealth 训练目标数量为 0，因此通过编辑器内测试命令在当前 PIE 世界创建真实 Transient Actor，加载引擎 Cube 作为可见碰撞目标，注册一个生命值组件；不伪造或保存 UAsset、Blueprint、地图。结束 PIE 自动清除临时对象。独立目标伤害实际走 Actor AnyDamage，而不是测试直接扣目标 HP 来代替攻击。

## 二、已实现功能与规则

| 功能 | 当前行为 |
| --- | --- |
| 输入 | 既有每 Pawn 临时 Enhanced Input Context 增加 IA_Attack；左键 Started 触发，持有不自动连发 |
| 费用 / 冷却 | 成功受理一次消耗 10 体力，冷却 0.6 游戏秒；空挥收费；拒绝不收费、不延后恢复或增加冷却 |
| 伤害 | 默认 20，经一次 UGameplayStatics::ApplyDamage → TakeDamage → AnyDamage → WAHealthComponent |
| 命中 | 人物水平前向球扫，半径 50 cm，总前向长度 220 cm，首个 Pawn 通道 Block；单次、单目标 |
| 遮挡 | 首阻挡不跳过；到目标碰撞包围盒中心的同通道遮挡线补充初始球体穿墙边界 |
| 状态 | 死亡、跳跃请求/离地/下落、闪避、失控等拒绝；成功攻击结束奔跑，失败保留原奔跑 |
| 重入 / 取消 | 单窗口先消费再查询；同步回调不能重复攻击或结算伤害；受理后取消保留费用与冷却 |
| 表现范围 | 即时结算原型，无攻击动画、蒙太奇、连击、AnimNotify、受击/死亡表现或正式 HUD |

## 三、源码文件与必要修复

原有生产接口在 `Components/WACombatComponent.h/.cpp`，玩家集成在 Character.h/.cpp 与 PlayerController.cpp；Health / Stamina 核心组件继续复用。

本轮生产改动仅两文件，先向用户报告具体原因，再修改并重编译：

1. `Source/WastelandAdventure/Components/WACombatComponent.cpp`：HasValidOwnerState 要求 CharacterMovement 已着地且无 bPressedJump；TryAttack 成功付费后、Started / 命中前调用正式玩家 StopSprint。
2. `Source/WastelandAdventure/WastelandAdventureCharacter.cpp`：StartSprint 在未取消的同步攻击状态下拒绝，防止攻击通知重新开启奔跑。

不调整伤害、费用、冷却、命中范围、移动速度、相机或动画参数，不改 Health / Stamina 核心及原有 11 项回归测试。

新增测试及报告：

- `Source/WastelandAdventure/Tests/MeleePIETest.cpp`：基础、状态、命中与边界三项真实 PIE 测试。
- `Source/WastelandAdventure/Tests/WAMeleeTestObserver.h/.cpp`：动态事件记录、重入/销毁/状态变更夹具。
- `Source/WastelandAdventure/Tests/MeleeInputPIETest.cpp`：可见训练目标及墙体，真实 Enhanced Input 左键跨帧图形场景。
- `Source/WastelandAdventure/Tests/MeleeManualCommands.cpp`：编辑器/开发测试专用训练场景、实时状态文字、日志与截图命令；从不代替玩家发起攻击。
- `Tests/RunMeleeAcceptance.ps1`：攻击与旧回归统一入口，分别校验 JSON、编辑器退出码和日志区间，完整保留失败轮。
- `Docs/Phase3_3Acceptance.md`：本报告。

## 四、首轮失败与原因

未修业务的首轮为 `Saved/Verification/Phase3_3Acceptance/Run-20261103-015400-128/`：三项测试中两项成功、MeleeStatePIE 失败；35 条独立用例中 31 通过、4 失败，编辑器正常退出 0，验收 runner 正确返回 1。

| 用例 | 首轮 | 真实证据 / 原因 |
| --- | --- | --- |
| B4_pending | 失败 | 跳跃请求已提交但未移动时，目标 100→80、体力 100→90、冷却 0.6 |
| B4 | 失败 | 实际跳跃离地仍可攻击；同样扣费并造成 20 伤害 |
| B4_falling | 失败 | 下落状态同样未被拒绝，HP80 / SP90 / CD0.6 |
| B6 | 失败 | 成功攻击仍保留 Stamina.Sprinting 和 750 速度上限 |

前三项共同原因是统一组件只拒绝 MOVE_None，未检查地面/跳跃请求。B6 原先没有终止奔跑规则。这与本轮明确验收要求不符，属于状态规则缺失；并非资源、测试焦点或临时夹具问题。修复限制在上述两个生产文件，未降低测试断言，原始失败 JSON 和日志全部保留。

## 五、自动化结果

完整运行：`Saved/Verification/Phase3_3Acceptance/Run-20261103-020113-936/`。**通过：15/15 Success，每项 errors=0、warnings=0，failed=0、notRun=0，实际测试总时长199.80秒；Editor与runner退出码均0。** 项目测试区间关键错误0；启动13条历史条件错误另列保存。

| Automation Test | 结果 |
| --- | --- |
| Character.AnimationPIE | 通过 |
| Character.CameraPIE | 通过 |
| Character.DodgePIE | 通过 |
| Character.Integration30FPS | 通过 |
| Character.Integration60FPS | 通过 |
| Character.SprintPIE | 通过 |
| Combat.MeleeBoundaryPIE | 通过 |
| Combat.MeleeInputPIE | 通过 |
| Combat.MeleeRulesPIE | 通过 |
| Combat.MeleeStatePIE | 通过 |
| Health.ActorPIE | 通过 |
| Health.ComponentRules | 通过 |
| Stamina.ComponentRules | 通过 |
| Stamina.Integration30FPS | 通过 |
| Stamina.Integration60FPS | 通过 |

三个规则/状态/边界测试记录35个独立用例，图形输入测试记录16个场景，共51条实际PASS。下表来自原始 MELEE_CASE，HP指目标、SP指玩家，CD为用例断言时剩余游戏秒；各场景独立准备，不能把表格相邻行当连续消耗。HP为-1表示目标已销毁而无法读取，不表示生命值变负。

| 用例 | 结果 | 目标HP | 玩家SP | CD(s) |
| --- | --- | ---: | ---: | ---: |
| D1 | 通过 | 80.000 | 90.000 | 0.600000 |
| D2 | 通过 | 60.000 | 80.000 | 0.600000 |
| D3 | 通过 | 80.000 | 0.000 | 0.600000 |
| D4 | 通过 | 0.000 | 90.000 | 0.600000 |
| D5 | 通过 | 0.000 | 90.000 | 0.600000 |
| D6_before | 通过 | -1.000 | 90.000 | 0.600000 |
| D6 | 通过 | -1.000 | 90.000 | 0.600000 |
| D7 | 通过 | 100.000 | 90.000 | 0.600000 |
| D7_payment | 通过 | 100.000 | 90.000 | 0.600000 |
| A1 | 通过 | 80.000 | 90.000 | 0.600000 |
| A2 | 通过 | 80.000 | 90.000 | 0.600000 |
| A3 | 通过 | 80.000 | 90.000 | 0.600000 |
| A4 | 通过 | 80.000 | 90.000 | 0.600000 |
| A6 | 通过 | 80.000 | 90.000 | 0.600000 |
| A7 | 通过 | 80.000 | 90.000 | 0.600000 |
| A5 | 通过 | -1.000 | 90.000 | 0.600000 |
| C1 | 通过 | 80.000 | 90.000 | 0.600000 |
| C2 | 通过 | 100.000 | 90.000 | 0.600000 |
| C3 | 通过 | 100.000 | 90.000 | 0.600000 |
| C4 | 通过 | 100.000 | 90.000 | 0.600000 |
| C4_thin | 通过 | 100.000 | 90.000 | 0.600000 |
| C5 | 通过 | 100.000 | 90.000 | 0.600000 |
| C6 | 通过 | -1.000 | 90.000 | 0.600000 |
| C7 | 通过 | 80.000 | 90.000 | 0.600000 |
| C8 | 通过 | 80.000 | 90.000 | 0.600000 |
| C9 | 通过 | 80.000 | 90.000 | 0.600000 |
| B1 | 通过 | 100.000 | 9.000 | 0.000000 |
| B2 | 通过 | 100.000 | 9.000 | 0.000000 |
| B3 | 通过 | 100.000 | 75.000 | 0.000000 |
| B4_pending | 通过 | 100.000 | 100.000 | 0.000000 |
| B4 | 通过 | 100.000 | 100.000 | 0.000000 |
| B4_falling | 通过 | 100.000 | 100.000 | 0.000000 |
| B5 | 通过 | 100.000 | 100.000 | 0.000000 |
| B6 | 通过 | 80.000 | 90.000 | 0.600000 |
| B7 | 通过 | 80.000 | 90.000 | 0.349998 |

A1–A7依次覆盖合法启动、精确10费用、20实际伤害、100→80、合法空挥、0.6冷却和冷却拒绝。B1–B7覆盖不足、拒绝零费、闪避、跳跃、死亡、奔跑终止、移动恢复。C1–C9覆盖前/后/超距/墙/无健康/自身/重复/多碰撞/多目标。D1–D7覆盖快点、冷却边界、恰好10、致死、死后再攻、目标销毁、攻击中状态变更。额外B4_pending/B4_falling、C4_thin、D6_before、D7_payment均通过。完整文字断言、事件次数、玩家HP保留在JSON与日志中。


## 六、真实图形 PIE

使用 UnrealEditor.exe 默认 D3D12，真实 `/Game/ThirdPerson/Lvl_ThirdPerson` 地图与 BP_ThirdPersonCharacter；不使用 NullRHI、空地图或替代 Pawn。图形输入测试中的每次攻击均由 PlayerController::InputKey 的 LeftMouseButton 按下/释放进入原 Enhanced Input；规则测试则使用正式公开攻击入口及真实碰撞/伤害链，两类证据分开记录。

另以 computer-use 技能实际操作前台 Editor：正常地图 Play 后执行 `WA.Melee.Setup`，观察真实玩家与训练目标；实际左键看到 HP100→80、SP100→90；快速双击只多受理一次；鼠标拖动改变视角并看到训练 Cube。`behindwall` 场景实际左键后 HP100、SP90、CD0.6；`far` 场景目标中心距离300、最近表面275cm，左键后 HP100、SP90、CD0.6。原始 MELEE_MANUAL 标记和 PNG 均位于本轮完整运行日志及 `Saved/Verification/Phase3_3Acceptance/Manual/`。

这里的前台操作不能单独证明 0.25 秒闪避和短跳跃窗口内的拒绝；这些由逐帧真实图形输入场景验证，不能用准备场景的快照当作通过证据。手动 PIE 完成后已 Escape 停止，编辑器恢复 90 Actor、显示全部已保存，再从前台命令栏启动完整套件；运行套件期间未再注入 UI 输入。


| 图形输入场景 | 结果及实测 |
| --- | --- |
| G1 | 通过；真实W移动进入目标范围 |
| G2 | 通过；左键目标100→80、SP100→90 |
| G3/G4 | 通过；冷却中快速点击无额外变化，冷却后目标80→60、SP90→80 |
| G5/G6 | 通过；墙在目标后仍命中，墙在玩家与目标之间则HP100/SP90 |
| G7 | 通过；碰撞体最近表面超出220cm，HP100/SP90 |
| G8 | 通过；真实Shift奔跑中左键命中，结束奔跑且速度上限500；期间正常按秒扣费单独计入 |
| G8_rejected | 通过；低体力攻击拒绝，保留原奔跑750及普通持续扣费，无攻击额外费/冷却 |
| G9 | 通过；真实LeftCtrl闪避活动中左键，HP100/SP75，未启动攻击 |
| G10 | 通过；真实Space跳跃离地左键，HP100/SP100，未启动攻击 |
| G11/G12 | 通过；SP9及玩家死亡时左键均拒绝，目标HP100 |
| G13 | 通过；显式重置后可攻击，持续按住左键超过冷却不自动再打 |
| G14/G15 | 通过；攻击后实际A移动，唯一组件与原动画保持 |

原始16张PNG：`Saved/Verification/Phase3_3Acceptance/GraphicalInput-20261103-020803/`。已实际查看G2、G6、G9、G10，能看到真实人物、目标、墙、闪避/跳跃姿态。PNG不包含状态叠加文字，数值以同期MELEE_GRAPHICAL结构化日志、自动断言及前台可见实时文字为依据；不对图片补画血量。

## 七、命中、遮挡、体力与冷却

**通过。** 单次真实链路实际20HP、10SP；合法空挥收费，冷却/体力/状态拒绝均无额外费或伤害。前方合法目标命中，背后、最近表面>220cm、无Health首阻挡和自身不命中；墙/初始重叠薄墙均挡住目标。多碰撞组件和Started/HealthChanged/Hit同步重入只有一次20HP/10SP，多目标仅最近首阻挡受伤。

余血20恰好归零、死亡事件一次；死后继续挥击不重复伤害或死亡。目标在Started或实际扣血通知中被销毁均安全；攻击者通知中死亡、扣费期间取消均停止未结算伤害，并保留已提交的10费用/冷却。体力恰好10时可打一次并到0。

完整套件中的边界计划采样在0.63333820秒成功，不能称为精确到期首帧；因此另将D2补强为逐世界帧等待，在首次达到配置0.6f时立即攻击，记录上一/当前采样与真实帧差。该测试只收紧采样精度，不修改生产冷却，也不改变其他34个规则用例断言。

补充轮 `Saved/Verification/Phase3_3Acceptance/Run-20261103-021321-835/`：4项攻击测试全部通过，51条用例/图形场景全部PASS，Editor与runner退出码0，测试总时长36.06秒，每项errors=0、warnings=0。D2真实上一采样0.586608000秒、当前0.603274699秒，门槛为配置浮点0.600000024，sample_delta与world_delta均0.016666699，`first_eligible_frame=1`；0.5秒请求被拒绝，首个到期世界帧成功且恰好再扣10/伤20。项目测试区间关键错误0，启动13条历史条件错误仍独立保留。原11项回归使用已通过完整套件结果，补充轮前后生产代码未再改变。

## 八、第二阶段、生命值与体力回归

| 范围 | 本轮结果 |
| --- | --- |
| WASD、Shift、Space、LeftCtrl | 通过；SprintPIE、DodgePIE、综合及图形输入验证实际移动、500/750、跳跃、闪避、释放恢复 |
| 摄像机、原动画 | 通过；CameraPIE、AnimationPIE读取真实相机、ABP状态机、BlendSpace、骨骼与蒙太奇 |
| 物理碰撞、斜坡、平台边缘 | 通过；原地图与临时墙碰撞、越边取消、实际输入恢复 |
| 30/60FPS综合 | 通过；仿真30.000 / 59.978 FPS，实际510 / 961采样；墙钟30.000 / 59.981 FPS |
| 3.1生命值 | 通过；初始100、扣血、治疗上限、死亡锁/只通知一次、普通治疗不能复活、显式Reset与Actor唯一伤害链 |
| 3.2体力 | 通过；初始100、20/秒奔跑、25闪避、1秒恢复等待、15/秒恢复、耗尽回500且需松Shift、失败闪避零费 |
| 攻击体力与旧状态共存 | 通过；精确10单次扣费，成功攻击停奔跑，失败保留奔跑，闪避/跳跃/死亡拒绝，动作后正常移动 |

体力30/60测试实测平均仿真29.798 / 59.321 FPS；约1秒恢复15.0022 / 15.0004，约1秒奔跑消耗20.0004 / 20.0003。完整旧11项本轮全部重跑通过，未修改其任何断言或夹具；这与早期历史通过记录分别保存。

## 九、实际编译

执行 `Tests/BuildEditor.ps1`，实际命令为：

```powershell
& 'F:\levn\game\Epic\UE_5.8\Engine\Build\BatchFiles\Build.bat' WastelandAdventureEditor Win64 Development '-Project=F:\levn\game\Projects\WastelandAdventure\WastelandAdventure.uproject' -WaitMutex -NoEngineChanges -NoHotReloadFromIDE -MaxParallelActions=1
```

| 构建 | 结果 | UBT 耗时 | 原始日志 |
| --- | --- | --- | --- |
| 新增初始三项测试冷编译 | 通过；Succeeded / 退出码0 | 48.53 s | `Saved/Verification/EditorBuild-20261103-015106.log` |
| 最小生产修复与新增图形输入/手动夹具冷编译 | 通过；Succeeded / 退出码0 | 46.25 s | `Saved/Verification/EditorBuild-20261103-020006.log` |
| D2到期首帧采样补强，重编译及DLL/lib链接 | 通过；Succeeded / 退出码0 | 33.33 s | `Saved/Verification/EditorBuild-20261103-021218.log` |

第二轮实际编译 MeleeInputPIETest、MeleeManualCommands、WACombatComponent、Character，并链接 DLL/lib，共7项动作；第三轮仅重编译边界测试并链接，共4项动作。未使用 Live Coding。上述三次日志未记录编译错误或编译警告。最终文档修改后的要求构建单独保存在同证据目录，不以 Up to date 代替以上真实源码构建。

## 十、遗留问题与范围限制

- 第二阶段 CameraPIE 首轮两条断言失败、同代码前台复测通过但根因未确认的历史记录保留。
- 启动阶段 13 条历史 `LogAutomationTest: Error: Condition failed` 仍保留并单独计数，不据项目测试通过宣称整份启动日志无错误。
- 3.1 首轮 AnimationPIE 五条断言失败、焦点相关干扰、同代码复测成功且根因未确证的记录保留；历史手动 Python 属性误用错误也不删除。
- 尚未进行打包、Shipping 或发布性能验收。30/60 FPS 为本机功能回归，不能推广为性能保证。
- 3.3 为瞬时单目标原型，部分暴露目标的中心遮挡线采用保守拒绝规则，要求目标和墙正确 Block 所选通道；不宣称已覆盖任意武器形状或所有复杂碰撞配置。
- 没有攻击动画、正式 HUD、AI、敌人业务或死亡表现；测试状态文字和训练 Actor 只在 Editor / Dev Automation 中提供，不扩展 3.4。

## 十一、复现与 Git

先关闭 Editor，实际构建后运行：

```powershell
& .\Tests\BuildEditor.ps1
& .\Tests\RunMeleeAcceptance.ps1 -ManualStart
# 完成图形检查并停止PIE后，在UE命令栏执行：
# Automation RunTests WastelandAdventure.
```

仅攻击用 `-MeleeOnly`，当前4项；完整15项为默认。每轮独立 Run 目录保留配置、完整日志、Report/index.json、RunnerResult.json、LogClassification.json。手动夹具：Play后 `WA.Melee.Setup`，`WA.Melee.Scenario normal|wall|behindwall|far|sprint|low|dead|jump|dodge` 只准备状态，左键仍需玩家实际点击；low会自然恢复，跳跃/闪避按原时长结束，判断以点击时真实状态为准。`WA.Melee.Snapshot 标签` 保存数值和渲染帧；`WA.Melee.Cleanup` 清理夹具。停止PIE不保存临时资产。

本轮不 stage / commit / push / merge，未执行 reset、clean、强制推送或大范围删除。最终 Git 状态、索引/HEAD 与原文件保护结论见 `Saved/Verification/Phase3_3Acceptance/FinalVerification.json` 和 `FinalGitStatus.txt`。

## 十二、最终结论

**3.3 按本报告范围验收通过。** 首轮发现的跳跃/下落攻击和攻击不结束奔跑问题已最小修复；完整15项及补强后4项攻击复测均通过，实际图形训练目标和左键链路通过。保留上述全部历史问题与首轮失败，不把结论扩展到任意碰撞配置、打包或发布性能。

| 停止条件 | 最终状态 |
| --- | --- |
| 自动化测试 | 通过；完整15项及补强4项 |
| 实际图形PIE | 通过；前台真实左键检查及16场景真实Enhanced Input |
| 近战20伤害 / 10体力 / 0.6冷却 | 通过；含精确费用、到期首帧和失败零费 |
| 隔墙检测 / 重复命中防护 | 通过；含薄墙、多碰撞、回调重入 |
| 生命值、体力回归 | 通过；原5项全部重跑 |
| 第二阶段角色控制回归 | 通过；原6项全部重跑，含30/60FPS |
| C++实际编译链接 | 通过；三次新源码构建退出码0 |
| 新增阻断性问题 | 通过；本轮发现问题已修复，成功测试区间关键错误0 |
| 3.4战斗动画 | 未执行；本轮到3.3停止 |
| 打包 / Shipping | 未执行；不在本轮范围 |
| Git提交 / 推送 / 合并 | 未执行；按本轮要求保留工作区 |

无需以缺少图形操作能力为由留待人工验收：本轮已实际操作和查看Editor及运行帧。未来复杂场景仍按各自范围另验，不据此自动开始3.4。

最终 `git status --porcelain=v1 --untracked-files=all` 原文（含验收前已有文件，不代表全部由本轮新增）：

```text
 M Config/DefaultEngine.ini
 M Docs/DevelopmentPlan.md
 M README.md
 M Source/WastelandAdventure/WastelandAdventureCharacter.cpp
 M Source/WastelandAdventure/WastelandAdventureCharacter.h
 M Source/WastelandAdventure/WastelandAdventurePlayerController.cpp
?? Docs/Phase3_3Acceptance.md
?? Docs/Phase3_3Melee.md
?? Source/WastelandAdventure/Components/WACombatComponent.cpp
?? Source/WastelandAdventure/Components/WACombatComponent.h
?? Source/WastelandAdventure/Tests/MeleeInputPIETest.cpp
?? Source/WastelandAdventure/Tests/MeleeManualCommands.cpp
?? Source/WastelandAdventure/Tests/MeleePIETest.cpp
?? Source/WastelandAdventure/Tests/WAMeleeTestObserver.cpp
?? Source/WastelandAdventure/Tests/WAMeleeTestObserver.h
?? Tests/RunMeleeAcceptance.ps1
```
