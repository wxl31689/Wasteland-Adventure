# Wasteland Adventure — 3.4.2 动画命中帧

日期：2026-11-03，Asia/Shanghai。仅推进3.4.2；3.4.3受击反馈、3.5死亡复活和3.6最终验收均未开始。

## 基线与范围

3.4.1已实际通过17项测试、图形PIE和编译，报告保留原样。当前分支为`feature/phase3-4-1-montage`，HEAD仍为获批的3.3本地基线`f81bae236c517919ffe9419e743b48dd5c5990d5`。3.4.1未提交成果及本机配置先保存960个文件哈希和相关源码/真实Montage副本，再增量修改。没有新提交、推送、合并或重写历史。

本轮将伤害从按键请求内迁移到已有Montage的真实动画事件；20伤害、10体力、0.6秒冷却、220cm范围、首阻挡遮挡和唯一Actor→AnyDamage→Health伤害链均保留。不改变角色移动/摄像机/原ABP、Health或Stamina核心，不开发新攻击类型。

## 实现与资源

- `WACombatComponent.h/.cpp`：成功受理后保持攻击状态至Montage结束；在当前真实Montage实例的`AttackHitCheck`通知内短暂开启唯一命中窗口，再调用原`ResolveAttackHit()`。
- `WastelandAdventure.Build.cs`：内建`UAnimNotify_PlayMontageNotify`来自AnimGraphRuntime，因此将原编辑器依赖移为实际运行时私有依赖，不引入第三方插件。
- `AM_Player_BasicAttack.uasset`：通过Unreal AnimationLibrary添加唯一原生Montage Notify，源动画0.30秒、2倍速下约0.15游戏秒；原序列、Slot、根运动和玩家蓝图引用不改。
- `Tests/ConfigureAttackHitNotify.py`：一次性哈希保护，拒绝覆盖未经检查的Montage通知。
- `AttackHitTimingPIETest.cpp`：新增30/60FPS真实时间、目标HP、费用、取消、重复/旧事件及缺失Notify验证。
- 原MeleePIE、MeleeInputPIE、CombatMontagePIE和测试Observer：改为按实际异步命中帧/结束时机检查，保留业务场景，不用立刻扣血的旧预期阻止新时序，也不削弱20伤害/10费用/0.6冷却等断言。
- `Tests/RunAttackHitFrameAcceptance.ps1`：新2项加原17项，共19项，一轮真实图形Editor执行。

完整修改、新增和保护哈希见`Saved/Verification/Phase3_4_2/FinalVerification.json`。历史验收报告不改写；当前状态更新在README和DevelopmentPlan。

## 受理、命中与结束契约

1. 左键只请求攻击。先检查地面/存活/非闪避、冷却、体力、可播放Montage和有效Hit Notify，再确认播放成功，原子扣一次10体力，提交0.6秒冷却。
2. 此时目标仍100HP。公开ResolveAttackHit、过早通知、旧Montage实例通知都不能提前命中。
3. 事件必须匹配当前AnimInstance、Mesh、Montage、原生实例ID及实际Notify条目，且动画位置达到条目的触发时间。验证通过才开启一次窗口，使用原球扫/遮挡/统一伤害入口；窗口在同一回调内关闭，先标记已结算再执行伤害/委托。
4. 同一事件重复到达、同一目标多个碰撞体、事件内重入都不会重复伤害或扣体力。费用只在请求受理扣除，Notify不扣费。
5. 正常结束只通知一次OnAttackFinished；淡出关闭命中窗口，外部中断、输入清空、死亡、离地、解除控制和EndPlay会取消后续命中并清理通知/结束委托。使用弱引用与引擎实例ID，旧回调不能清除新攻击。
6. 已受理后中断仍保留费用及冷却，已结算伤害不回滚。Notify未执行而Montage自然结束时安全结束，**不补发计时伤害**，没有新增Tick或计时器。

攻击状态现在覆盖整个Montage，因此原Character的闪避门槛会拒绝攻击中的闪避；结束后恢复。行走仍可继续，奔跑在受理后停止；跳跃仍保留原控制，但会取消待结算攻击。这是命中生命周期所需的最小协调，不表示3.4.4已完成。

## 真实编译与资源配置

```powershell
& 'F:\levn\game\Epic\UE_5.8\Engine\Build\BatchFiles\Build.bat' WastelandAdventureEditor Win64 Development '-Project=F:\levn\game\Projects\WastelandAdventure\WastelandAdventure.uproject' -WaitMutex -NoEngineChanges -NoHotReloadFromIDE -MaxParallelActions=1
```

源码构建**通过**：2026-11-03 18:01:32开始，退出码0，UBT140.13秒，10项实际编译/链接任务，编译错误0、编译警告0。日志`Saved/Verification/EditorBuild-20261103-180132.log`，没有以Live Coding或Up to date代替实际构建。

真实Unreal资源配置**通过**：退出码0、0错误、0警告；`NotifyConfiguration.json`回读确认唯一`AttackHitCheck`位于0.30秒，原生Branching Point。最终文档构建另列FinalBuild收据。

## 自动化、图形PIE及回归

**通过**：2026-11-03一轮完整19项全部Success，失败0、未运行0、各测试错误/警告0，测试时长249.005秒，Editor和Runner退出码均为0。原始结果：`Saved/Verification/Phase3_4_2/Run-20261103-180806-181/Report/index.json`，完整日志为同目录`HitFrameAcceptance.log`。没有失败后删减用例或把旧测试改为跳过。

| 验收范围 | 真实结果 | 状态 |
| --- | --- | --- |
| HitTiming30FPS / HitTiming60FPS | 38个命中时序/边界检查全部通过 | 通过 |
| MeleeRules / State / Boundary PIE | 原35个业务用例全部通过，真实伤害链与遮挡仍有效 | 通过 |
| MeleeInputPIE | 16项实际输入图形场景全部通过，包括左键、快速点击、隔墙、超距与状态拒绝 | 通过 |
| Montage30FPS / Montage60FPS | 28个真实动画/骨骼/结束检查全部通过 | 通过 |
| 第二阶段六项 | WASD、Shift、Space、Left Ctrl、摄像机、原动画、碰撞与30/60FPS回归 | 通过 |
| 生命值两项 | 初始值、伤害、治疗、死亡锁定和显式重置 | 通过 |
| 体力三项 | 组件边界、30/60FPS消耗及恢复、耗尽/失败闪避保护 | 通过 |
| 3.4.3及后续 | 本轮没有开发/验收 | 未执行 |

实际源动画事件位置均为`0.300000`；2倍速下，从攻击受理到真实伤害回调的游戏时间分别为30FPS **0.161603600秒**、60FPS **0.161814697秒**，处于理论0.15秒后的实际帧内。启动及前摇中目标仍100HP，事件后为80HP；体力受理时100→90，事件中额外扣费0。重复事件、过早公开Resolve、已结束/旧实例事件均不再伤害；取消、死亡、跳跃、外部中断及目标销毁安全完成；跳过Notify自然结束没有补伤或锁死；缺失Notify请求不扣费、不新增冷却。

30/60FPS综合回归实际仿真帧率29.982/59.888，体力回归29.805/59.482。测试使用真实加载地图、原玩家蓝图、图形渲染和PIE临时可攻击目标/碰撞夹具，不保存夹具到地图。截图在`Frames-20261103-181419-30`与`Frames-20261103-181430-60`，各有BeforeNotify、AfterNotify、CancelledBeforeHit；已人工查看60FPS前后帧，角色由前摇进入攻击姿势，目标可见。截图没有正式HUD，HP/体力结论来自真实运行断言与伤害事件日志，不从画面猜测数值。

日志分类保留启动历史Condition错误13条；额外启动关键错误0、测试期间关键错误0、退出关键错误0。新测试与旧回归均没有新增阻断问题。最终保护检查确认949个受保护文件未变，Content仍807个，其中806个原文件不变，唯一更新资源为真实Montage。

## 测试适配说明

3.3与3.4.1的初始测试验证即时伤害，这是旧时序契约。本轮保留同名测试和35个业务用例，把合法攻击的HP断言安排在真实Notify之后；新增启动前HP100、Notify后HP80的独立检查。冷却到期首帧仍先检查能启动，再等待该次Notify确认第二次20伤害；不手动推进World Tick，不直接扣目标HP代替攻击。

原C7的Start回调主动Resolve现在必须返回0，HealthChanged/Hit回调重入仍拒绝。原Montage“攻击后能立刻闪避”断言改为“活动攻击中闪避被拒绝、体力不多扣”，与当前完整攻击生命周期一致；原LeftCtrl非攻击场景仍由完整回归检验。所有旧快照与历史测试日志保留在基线和原证据目录。

## 历史问题与限制

- 第二阶段相机首轮2条失败、同代码复测通过但根因未确证，保留。
- 启动阶段13条历史Condition错误继续独立计数，不能据项目测试成功宣称整份启动日志零错。
- 3.1动画首轮5条失败、前台同代码复测通过的历史记录保留。
- 3.4.1资源复制曾有单条ImportData依赖警告，原日志/报告保留；本轮Notify配置没有该警告，不能据此宣称已定位原警告根因。
- 当前只有一个命中事件及单目标攻击，不含持续窗口、连击、受击反馈或死亡/复活。未执行打包/Shipping或最终3.6验收。

## 复现与停止

关闭Editor、运行BuildEditor后，执行`Tests/RunAttackHitFrameAcceptance.ps1 -ManualStart`，在Editor前台命令栏输入`Automation RunTests WastelandAdventure.`。默认19项，`-HitTimingOnly`只运行新增2项；每轮新目录保留成功与失败记录。已配置的Montage不要重复运行一次性配置脚本。

**最终结论：3.4.2通过。** 实际源代码编译、真实图形PIE、命中时序及全19项回归通过；历史问题继续保留。文档收尾后的必要构建结果和最终文件哈希收据见`Saved/Verification/Phase3_4_2/FinalBuild.json`及`FinalVerification.json`。本轮停止在3.4.2，不将3.4整体或3.6标记完成；下一项为3.4.3受击反馈，尚未执行。没有暂存、自动提交、推送或合并。

最终Git状态（本机配置及3.4.1未提交文件均保留）：

```text
 M Config/DefaultEngine.ini
 M Content/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.uasset
 M Docs/DevelopmentPlan.md
 M README.md
 M Source/WastelandAdventure/Components/WACombatComponent.cpp
 M Source/WastelandAdventure/Components/WACombatComponent.h
 M Source/WastelandAdventure/Tests/MeleeInputPIETest.cpp
 M Source/WastelandAdventure/Tests/MeleePIETest.cpp
 M Source/WastelandAdventure/Tests/WAMeleeTestObserver.cpp
 M Source/WastelandAdventure/Tests/WAMeleeTestObserver.h
 M Source/WastelandAdventure/WastelandAdventure.Build.cs
?? Content/ThirdPerson/Animations/Combat/AM_Player_BasicAttack.uasset
?? Content/ThirdPerson/Animations/Combat/AS_Player_BasicAttack_InPlace.uasset
?? Docs/Phase3_4CombatAnimation.md
?? Docs/Phase3_4_2HitFrame.md
?? Source/WastelandAdventure/Tests/AttackHitTimingPIETest.cpp
?? Source/WastelandAdventure/Tests/CombatMontagePIETest.cpp
?? Tests/ConfigureAttackHitNotify.py
?? Tests/ConfigureCombatMontage.py
?? Tests/RunAttackHitFrameAcceptance.ps1
?? Tests/RunCombatMontageAcceptance.ps1
```
