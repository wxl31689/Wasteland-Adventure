# Wasteland Adventure — 3.4.1 攻击 Montage 接入

日期：2026-11-03，Asia/Shanghai。仅执行用户明确指定的 **3.4.1**；3.4.2 命中帧、3.4.3 受击反馈、3.4.4 综合状态规则及3.4.5总验收均未开发，不能把3.4整体标为完成。

## 前置验收与 Git 基线

已读取 AGENTS、README、Architecture、DevelopmentPlan、第二阶段综合、3.1、3.2、3.3报告，以及正式Character、输入、Combat、Health、Stamina和既有测试。3.3实际完成完整15项及补强后4项测试、真实前台左键和图形PIE、实际编译；当前源码与验收哈希核对无差异。历史报告保留，不使用分享对话里“3.3尚未测试”的旧摘要覆盖实际结果。

用户明确批准建立3.3本地基线，提交 `f81bae236c517919ffe9419e743b48dd5c5990d5` 位于 `baseline/phase3-3-accepted`。3.4.1 在 `feature/phase3-4-1-montage` 增量开发；main仍为 `1840ee9d23dad95c370c21d920e801209e3fd291`。没有推送或合并，本机DefaultEngine.ini继续保留且不入库。3.3基线收据：`Saved/Verification/Phase3_3Acceptance/LocalBaseline.json`。

## 真实动画资源检查

通过Unreal自身读取UObject，记录在 `Saved/Verification/Phase3_4_1/AnimationInspection.json`；这一步是资源检查，不能替代后续图形运行。

| 项目 | 实际结果 |
| --- | --- |
| 正式玩家 | BP_ThirdPersonCharacter，SKM_Quinn_Simple |
| Skeleton | SK_Mannequin，攻击序列和ABP相同，无需重定向 |
| 原动画蓝图 | ABP_Unarmed，保留原Idle/Walk/Run/Jump/Fall/IK |
| 已有Slot | DefaultGroup.DefaultSlot，已有闪避用该节点且实际输出姿势 |
| 可用攻击序列 | MM_Attack_01=1秒、MM_Attack_02=1秒、MM_Attack_03约1.667秒 |
| 原攻击根运动 | 原MM_Attack_01开启Root Motion；保留原文件，创建关闭根运动并锁根的副本 |
| 已有闪避 | AS_Dodge_InPlace，原生动态Montage，经DefaultSlot输出；全部保留 |
| 模板Combat Montage | AM_ComboAttack仅检查，没有复用其连击/伤害Notify或模板业务 |

选择现有DefaultSlot全身播放，不新增UpperBody Slot或改动ABP骨骼分层、状态机。第一版全身攻击会暂时覆盖行走腿部表现，允许实际行走，精细上半身分层不在本子任务范围。

## 文件与资源

修改：

- `Source/WastelandAdventure/Components/WACombatComponent.h/.cpp`：动画默认值、可播放预检、成功启动后才扣费、实例委托和清理。
- `Content/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.uasset`：配置继承CombatComponent的Montage及2倍播放率。
- `README.md`、`Docs/DevelopmentPlan.md`：当前阶段状态和入口。

新增：

- `Content/ThirdPerson/Animations/Combat/AS_Player_BasicAttack_InPlace.uasset`
- `Content/ThirdPerson/Animations/Combat/AM_Player_BasicAttack.uasset`
- `Tests/ConfigureCombatMontage.py`：一次性、哈希保护的真实Unreal AssetTools/AnimMontageFactory配置脚本，拒绝覆盖已有目的资源。
- `Source/WastelandAdventure/Tests/CombatMontagePIETest.cpp`：30/60FPS真实姿势、播放、结束、中断和失败拒绝测试。
- `Tests/RunCombatMontageAcceptance.ps1`：新2项及原15项统一验证入口。
- `Docs/Phase3_4CombatAnimation.md`：本报告。

Character、PlayerController、Health、Stamina、原15项测试、ABP、Skeleton、原攻击/闪避序列及历史报告不修改。基线954文件的哈希与最终保护范围见 `Saved/Verification/Phase3_4_1/FinalVerification.json`。

## Montage、Slot与时机

| 配置 | 值 |
| --- | --- |
| Montage | /Game/ThirdPerson/Animations/Combat/AM_Player_BasicAttack |
| 序列 | MM_Attack_01的真实UE副本AS_Player_BasicAttack_InPlace |
| 根运动 | 禁用，ForceRootLock=true，RefPose锁根；不驱动额外位移 |
| Slot | DefaultSlot，全身，继续经现有ABP输出 |
| 片段 | 完整1秒源序列；播放率2.0，约0.5秒播放 |
| Blend In / Out | 0.05 / 0.08秒 |
| 费用 / 冷却 | 保留10体力 / 0.6游戏秒 |
| Notify | 本轮无攻击命中Notify；副本移除源Notify轨道，Montage不添加新Notify |
| 命中时机 | **保留3.3受理请求内即时判定**；迁移到挥击帧属于3.4.2，本轮未实施 |
| 受击反馈 | 未执行；属于3.4.3，不创建HitReact组件、AI或特效 |

播放前检查真实AnimInstance、兼容Mesh、有效Montage、DefaultSlot、无根运动和有效速率。先确认Montage_Play与实际实例成功，再调用既有TryConsumeStamina；若资源无效/启动失败或随后扣费拒绝，不收费、不增加冷却、停止未提交播放。费用只扣一次，动画和委托不额外扣费或施加伤害。

命中检测函数及统一Actor→AnyDamage→Health链保持原样；无新的伤害入口。播放可能持续到原同步攻击状态结束以后，因此动画查询与真实Montage实例对应，不把动画时长当成冷却或修改原角色位移状态。

## 结束、中断与状态协调

每个实际Montage实例分别绑定BlendOut/Ended委托，并带实例ID过滤旧回调；使用弱AnimInstance引用，无Tick、无新定时器。正常结束回到原ABP。主动取消只停止自己拥有的实例，不停止其他Slot/动画；清理委托避免旧结束回调清除下一次播放。

| 场景 | 3.4.1规则 |
| --- | --- |
| Idle / Walk | 地面允许，保持原移动；不锁定人物方向 |
| Sprint | 按3.3规则受理后停止奔跑，移动仍可继续 |
| 空中 / Jump请求 / Dodge / Dead | 沿用3.3拒绝攻击，不收费或播放 |
| 正在播放攻击 | 不重启同一动画；冷却也独立限制下一次请求 |
| 攻击后跳跃 / 离地 | 保留原跳跃，停止攻击视觉播放 |
| 攻击后LeftCtrl | 保留原闪避，DefaultSlot新闪避可中断攻击视觉；已结算伤害不回滚 |
| 输入清空、解除控制、EndPlay、死亡 | 即使3.3同步窗口已结束，也停止残留攻击视觉并清理引用/委托 |
| 外部Montage中断 | 淡出/结束安全清理，可在冷却结束后再攻击 |

已受理后中断仍保留体力与冷却，且不会新增伤害。以上仅为播放共存规则，不实现3.4.2的异步命中窗口或3.4.4的完整动作优先级系统。

## 实际编译

```powershell
& 'F:\levn\game\Epic\UE_5.8\Engine\Build\BatchFiles\Build.bat' WastelandAdventureEditor Win64 Development '-Project=F:\levn\game\Projects\WastelandAdventure\WastelandAdventure.uproject' -WaitMutex -NoEngineChanges -NoHotReloadFromIDE -MaxParallelActions=1
```

新源码构建：**通过**，2026-11-03 13:48:25开始，退出码0，UBT耗时124.28秒，8项实际编译/链接动作，编译错误0、编译警告0。原始日志 `Saved/Verification/EditorBuild-20261103-134825.log`，结构化收据在 `Saved/Verification/Phase3_4_1/SourceBuild.json`。未用Live Coding或Up to date替代源码编译。最终文档修改后的构建另存FinalBuild收据。

真实资源配置退出码0，保存成功并回读玩家引用。配置时有一条 `LogAnimationCompression: Warning: EnsureDependenciesAreLoaded ... AS_Player_BasicAttack_InPlace:AssetImportData`；原始日志 `AssetConfiguration.log` 保留。不能宣称资源制作整份日志无警告。

## 自动化与图形PIE结果

**通过。** 完整运行 `Saved/Verification/Phase3_4_1/Run-20261103-135354-248/`：17/17 Success，各项errors=0、warnings=0，failed=0、notRun=0；Editor与runner退出码均0，实际测试219.26秒。项目测试区间关键错误0，启动13条历史条件错误单独保留。新增2项各记录14条断言，共28条通过。

| 自动化测试 | 结果 |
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
| Combat.Montage30FPS | 通过 |
| Combat.Montage60FPS | 通过 |
| Health.ActorPIE | 通过 |
| Health.ComponentRules | 通过 |
| Stamina.ComponentRules | 通过 |
| Stamina.Integration30FPS | 通过 |
| Stamina.Integration60FPS | 通过 |

30/60FPS上限下，真实hand_r组件空间旋转相对待机分别变化1.955156 / 1.999786弧度，DefaultSlot权重均1.0；正常结束后权重0、无活动Montage。实际SP100→90且没有额外根运动位移。重复左键没有重启实例；行走可继续；奔跑攻击回500；外部中断、重启、输入清空、死亡、跳跃和原闪避中断均通过；缺Montage与SP9均拒绝且无费用/冷却。

实际查看30/60的AttackPose.png及60的IdleAfter.png，姿势确实改变并恢复。截图在当前真实地图临时碰撞夹具区域，背景为天空；前台鼠标检查则在原游戏场地完成。原始帧分别保存在 `Frames-20261103-140054-30/`、`Frames-20261103-140104-60/`（同证据目录）。

前台computer-use实际操作：正常地图Play，左键后观察到手臂和身体进入攻击姿势，随后恢复站立；日志记录Montage开始、正常淡出和结束。停止PIE后回到90个编辑器Actor、全部已保存，再从前台启动统一测试，测试期间不再注入UI输入。

## 回归结果

**通过。** 原15项不改源码及断言，本轮全部重跑成功。WASD、Shift、Space、LeftCtrl、相机、原ABP、墙体/斜坡/平台物理、Health两项、Stamina三项与3.3四项全部保持。综合30/60FPS实测仿真29.979 / 59.999、墙钟29.979 / 59.998 FPS。3.3的35条业务用例和16个真实左键图形场景全部通过，保留20伤害、10体力、0.6冷却及遮挡/重复命中。没有把即时伤害迁移到Notify。

## 已知问题

- 继续保留第二阶段相机首轮两条断言失败、同代码复测通过但根因未确认的历史问题。
- 继续保留启动阶段13条历史Automation Condition错误，独立于项目测试区间统计。
- 继续保留3.1动画首轮五条失败、同代码前台复测成功且根因未确认的记录；不据本轮结果宣称修复。
- 新增资源配置ImportData依赖警告如上；本轮实际PIE及17项测试通过，暂未观察到运行影响，警告根因未确证，未宣称已修复。
- 当前为全身普通攻击基础表现，未精调上半身混合或制作新动作；没有武器、连击、命中帧事件、受击反馈或死亡系统。本轮未执行打包/Shipping，30/60FPS只验证功能，不作为性能承诺。

## 复现与Git

冷构建后运行 `Tests/RunCombatMontageAcceptance.ps1 -ManualStart`，正常Editor前台检查并停止PIE，在UE命令栏输入 `Automation RunTests WastelandAdventure.`。默认17项；`-MontageOnly`只运行新增2项。每轮独立保存Run目录与成功/失败报告，不覆盖既有证据。

资产已生成，无需再次执行一次性Configure脚本。Blueprint中选择继承CombatComponent，Animation分类下Attack Montage指向上述资源，Attack Animation Play Rate=2。若在新检出基线上需要创建，先准备当前基线哈希再运行脚本，不覆盖已有资源。

3.4.1成果保留在独立功能分支工作区，未提交、未推送、未合并；唯一新增的本地提交是用户明确批准的3.3基线。main不变，本机配置不改。最终git status与文件保护记录见FinalVerification.json。

## 结论与停止

**3.4.1 验收通过。** 真实Montage资源、C++调用、左键播放、姿势改变、正常结束和必要中断均完成实际编译及图形验证；原15项回归通过。资源配置的单条ImportData警告仍保留，成功PIE未产生新增关键错误。

| 后续项目 | 状态 |
| --- | --- |
| 3.4.2 命中帧 / Notify | 未执行 |
| 3.4.3 受击反馈 | 未执行 |
| 3.4.4 完整状态协调 | 未执行；仅接入必要播放清理 |
| 3.4.5 动画综合总验收 | 未执行 |
| 3.5 / AI / 打包 | 未执行 |
| 3.4.1 Git提交、推送、合并 | 未执行 |

下一次单独授权后再进行3.4.2，本轮停止，不把3.4整体标为完成。

最终Git状态（含保留的本机配置）：

```text
 M Config/DefaultEngine.ini
 M Content/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.uasset
 M Docs/DevelopmentPlan.md
 M README.md
 M Source/WastelandAdventure/Components/WACombatComponent.cpp
 M Source/WastelandAdventure/Components/WACombatComponent.h
?? Content/ThirdPerson/Animations/Combat/AM_Player_BasicAttack.uasset
?? Content/ThirdPerson/Animations/Combat/AS_Player_BasicAttack_InPlace.uasset
?? Docs/Phase3_4CombatAnimation.md
?? Source/WastelandAdventure/Tests/CombatMontagePIETest.cpp
?? Tests/ConfigureCombatMontage.py
?? Tests/RunCombatMontageAcceptance.ps1
```
