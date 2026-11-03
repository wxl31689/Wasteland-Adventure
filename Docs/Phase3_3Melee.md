# 3.3 普通近战攻击：实施与待验收报告

日期：2026-11-03。工程：`F:\levn\game\Projects\WastelandAdventure\WastelandAdventure.uproject`，UE 5.8.4，纯单机。

**状态：代码已实施且实际编译成功，功能与运行验收未执行。3.3 不标记为完成。** 用户最后明确要求“先不用测试”，本轮仅实施、代码审查和实际 C++ 构建；未运行自动化、未启动 Unreal Editor 或图形 PIE，也未提交、推送或合并待验收代码。3.4 战斗动画未开始。

## 开发前检查与范围

- 读取 `AGENTS.md`、第二阶段综合验收及 3.1 / 3.2 报告，检查模块、正式 Character、PlayerController、已有 Health / Stamina 组件与 Enhanced Input 路径。
- 基线为 `main`，HEAD `1840ee9d23dad95c370c21d920e801209e3fd291`。已有本机 `Config/DefaultEngine.ini` 未提交修改保留，其凭据不写入报告或暂存。
- 未发现正式玩家普通攻击组件或正式 `IA_Attack` 资源。模板 Variant_Combat 的组合/蓄力攻击与生命值实现保留，不接入或扩展。
- 依据既有 3.3 提示词及本轮明确参数实现瞬时普通攻击；复用现有体力扣费及引擎伤害到生命值的统一入口，不新增 GAS、网络、Tick、插件、资源或模块依赖。
- Character 的必要接入仅为新增组件、同一临时输入上下文中的左键绑定及闪避请求的同步攻击状态检查；PlayerController 在原输入清空路径追加取消攻击。不改变移动速度、位移、摄像机或动画算法。

## 文件清单

新增：

1. `Source/WastelandAdventure/Components/WACombatComponent.h`
2. `Source/WastelandAdventure/Components/WACombatComponent.cpp`
3. `Docs/Phase3_3Melee.md`

修改：

1. `Source/WastelandAdventure/WastelandAdventureCharacter.h`
2. `Source/WastelandAdventure/WastelandAdventureCharacter.cpp`
3. `Source/WastelandAdventure/WastelandAdventurePlayerController.cpp`
4. `README.md`
5. `Docs/DevelopmentPlan.md`

原有 Health / Stamina 组件、测试、805 个 Content 文件及历史验收报告不修改。不创建伪造 UAsset、测试 Actor 或空测试。

## 规则、参数与接口

| 参数 | 默认值 | 规则 |
| --- | --- | --- |
| BaseAttackDamage | 20 | 有效目标实际失血上限；剩余 HP 不足时可小于 20 |
| AttackStaminaCost | 10 | 每次成功受理只调用一次 TryConsumeStamina；空挥也扣费 |
| AttackCooldown | 0.6 s | 按游戏世界时间，从扣费受理开始；拒绝请求不增加冷却 |
| AttackRange | 220 cm | 总前向长度已包含球半径，不额外延长 |
| AttackRadius | 50 cm | 正数且不大于 AttackRange 的一半 |
| AttackTraceChannel | Pawn | 目标与障碍需在该通道 Block，允许在默认值调整 |

参数必须有限，伤害、距离和半径为正数，冷却与费用非负；无效配置直接拒绝。方向为人物的水平前向。每次左键 Started 仅提交一次；长按不自动重复，也不排队等待冷却。

`TryAttack()` 返回是否受理并付费，空挥或受理后中断仍返回 true；`CanAttack()` 查询当前是否允许；`ResolveAttackHit()` 仅在当前受理窗口结算一次；`CancelAttack()` 关闭窗口并保留已付费用和冷却。只读接口包括 `IsAttacking()`、`GetAttackCooldownRemaining()`、`GetLastHitActor()`、`GetLastAppliedDamage()`。

BlueprintAssignable 事件：`OnAttackStarted(Component)`、`OnAttackHit(Component, Target, AppliedDamage)`、`OnAttackFinished(Component, bCancelled)`。Hit 事件只在观测到目标实际 HP 减少时触发；目标在伤害回调中被销毁时不广播指向已销毁对象的命中事件。未受理请求不广播攻击开始或结束。扣费通知中已取消、死亡或失控的受理攻击不会广播 Started，组件仍有效时可直接 Finished(true)。取消不回滚已发生的伤害，因此 Hit 后也可能 Finished(true)。

攻击者必须有已初始化并注册的生命值和体力组件、有控制器、允许移动输入，且存活、运动组件启用、不在闪避中；攻击组件须已 BeginPlay、注册并激活。未取消的同步攻击状态阻止闪避，整个攻击同步调用栈阻止攻击重入；取消后及 Finished 回调内可请求闪避。冷却本身不锁移动、跳跃或闪避；本原型未禁止空中攻击，也不将体力组件的 Dodging 状态借作攻击状态。

## 核心实现

受理顺序：状态与余额预检 → 设置重入保护与同步攻击状态 → 现有体力组件原子扣费 → 提交冷却 → 开启唯一命中窗口 → 开始事件 → 即时判定 → 结束事件。扣费通知期间尚未开启命中窗口；所有同步回调均处于重入保护内。受理后死亡、失控或事件取消时保留扣费/冷却并停止未发生的伤害。

```cpp
if (!CanAttack()) { return false; }
TGuardValue<bool> ExecutionGuard(bExecutingAttack, true);
// Open the hit window only after TryConsumeStamina succeeds.
if (!Stamina->TryConsumeStamina(AttackStaminaCost))
{
    bIsAttacking = false;
    return false;
}
NextAttackTime = GetWorld()->GetTimeSeconds() + AttackCooldown;
// ResolveAttackHit consumes bHitResolved before any query/damage/event callback.
```

球形单目标 Sweep 从 `Origin + Forward * Radius` 到 `Origin + Forward * (Range - Radius)`，忽略自身，只处理首个 Block。无生命值、已死亡、禁止受伤或障碍物不会被跳过以继续打后方目标；单次攻击不会对同一目标重复伤害，也不进行多目标穿透。

初始球体可能同时穿透薄墙和墙后目标，物理查询不保证墙优先，因此在伤害前额外沿同通道从攻击者位置向目标命中组件的碰撞包围盒中心发射遮挡线；若首个阻挡属于其他 Actor，则拒绝命中。这一规则较保守：中心线被挡的部分暴露目标也不结算，后续应在实际场景测试。不得将未测试的遮挡行为写为验收通过。

```cpp
// Target has one registered, live UWAHealthComponent.
UGameplayStatics::ApplyDamage(Target, BaseAttackDamage,
    OwnerPawn ? OwnerPawn->GetController() : nullptr,
    Owner, UDamageType::StaticClass());
```

仅调用以上一次引擎入口，由 3.1 已有 AnyDamage 适配器转交 HealthComponent。攻击代码不额外直接扣 HP；实际伤害记录用调用前后 HP 差，并限制在 0 至配置伤害范围。Actor 的 TakeDamage 返回值不当作实际失血。

死亡事件、移除本地输入映射、解除控制、EndPlay 与 PlayerController 输入清空路径取消攻击。普通取消保留冷却；EndPlay 为生命周期结束，会清理冷却时间。没有持续攻击定时器或 Tick；`IsAttacking` 只覆盖本次同步窗口，后续动画时序属于 3.4，本轮不提前开发。

## 实际编译

关闭编辑器，执行 `Tests/BuildEditor.ps1`，实际调用：

```powershell
& 'F:\levn\game\Epic\UE_5.8\Engine\Build\BatchFiles\Build.bat' WastelandAdventureEditor Win64 Development '-Project=F:\levn\game\Projects\WastelandAdventure\WastelandAdventure.uproject' -WaitMutex -NoEngineChanges -NoHotReloadFromIDE -MaxParallelActions=1 '-Log=F:\levn\game\Projects\WastelandAdventure\Saved\Verification\EditorBuild-20261103-011822.log'
```

2026-11-03 01:18:22 开始，**Result: Succeeded，退出码 0，UBT 总时间 134.91 秒**（脚本墙钟 136.21 秒）。UHT 写入 5 个生成文件；12 项实际构建动作包含 `WACombatComponent.cpp`、Character、PlayerController 的 C++ 编译以及 `UnrealEditor-WastelandAdventure.dll` / `.lib` 链接。这是本次新源码的实际编译，未依赖 Live Coding 或仅用 Up to date 代替。

原始日志：`Saved/Verification/EditorBuild-20261103-011822.log`；脚本输出及退出码：`Saved/Verification/Phase3_3/SourceBuildConsole.log`、`SourceBuild.json`。最终文档与保护核对的补充构建记录见同目录 `FinalBuildConsole.log` / `ImplementationVerification.json`。

## 测试与运行状态

| 项目 | 本轮结果 |
| --- | --- |
| 攻击自动化 / 功能测试 | **未执行：用户要求先不用测试** |
| 图形 Unreal Editor / PIE | **未启动、未执行** |
| 3.1 生命值与 3.2 体力运行回归 | **未执行** |
| 第二阶段角色控制六项回归及键鼠检查 | **未执行** |
| Blueprint / UAsset 配置或运行证据 | **未创建或采集** |
| 3.3 验收 | **待验收，不能以编译或代码审查替代** |

3.2 历史 11 项通过只说明当时的代码，不能据此认定新增攻击没有回退。本轮不新增自动化测试代码，后续验收需补充有实际断言的攻击场景，并运行原有生命值、体力与角色控制回归。

## 后续实际验收配置与清单（本轮未执行）

1. 完全关闭编辑器后正常构建，再打开默认 ThirdPerson 地图。正式 BP_ThirdPersonCharacter 继承原生 CombatComponent，不要另加第二个。选择组件可配置上述默认值；已有 Health / Stamina 也不重复添加。
2. 通过编辑器真实创建临时 Blueprint Actor 目标：添加可查询的 Sphere / Capsule / Box 碰撞及一个 WAHealthComponent，MaxHealth=100，Actor 开启 Can Be Damaged。碰撞响应 Pawn=Block，碰撞中心与玩家躯干高度相近，置于玩家前方约 160 cm；移动到测试位置后确认无其他首阻挡。未提供现成测试资产，不能声称默认场景已有敌人或攻击表现。
3. PIE 聚焦游戏视口后，每次松开再按左键。通过组件只读值及生命值/体力/攻击事件记录：100 HP 目标一次变 80，玩家即时体力 100→90；0.6 秒内再按不扣费不伤害；冷却后允许下一次。观察现有 1 秒延迟、15/秒体力恢复，隔离扣费断言时需在临时测试实例上延长恢复延迟。
4. 覆盖空挥照常扣费、超出 220 cm、侧后方、墙后、贴近薄墙、无效 Actor、自身、死亡目标、体力不足、玩家死亡、闪避中、连续快速点击、同窗口重复 ResolveAttackHit 和同步事件重入；拒绝请求不扣费、不新增冷却、不造成伤害。受理后主动 CancelAttack 应保留成本/冷却，未结算窗口不能继续伤害。
5. 验证 OnAttackHit 的实际伤害、目标余血不足 20、死亡只触发一次、死亡后治疗无效及显式 ResetHealth；检查输入清空、失控与 EndPlay 清理。不要在 Blueprint 攻击事件中再手动扣体力或重复 ApplyDamage。
6. 补充攻击自动化后运行现有 `Tests/RunStaminaAcceptance.ps1`，检查生命值两项、体力三项和角色控制六项；同时实际图形 PIE 检查 WASD、Shift、Space、**Left Ctrl** 闪避、鼠标视角和原动画。Alt 并非当前已验收的闪避键。只有实际测试及图形运行通过后，才能更改本报告验收状态并按既有授权提交合并。

## 保留的已知问题与限制

- 第二阶段 CameraPIE 首轮两条断言失败，同代码复测通过，根因仍未确认。原始报告和失败记录保留。
- 启动阶段 13 条历史 `LogAutomationTest: Error: Condition failed` 保留，未据本次构建宣称修复。
- 3.1 首轮 AnimationPIE 五条失败、涉及输入/焦点干扰，同代码前台复测通过；根因未确证，历史报告原样保留。
- 本轮尚无攻击运行证据，也尚未证明 3.1、3.2 或第二阶段无回退。瞬时结算没有攻击动作、蒙太奇、AnimNotify、连击、受击/死亡动画、AI 或 HUD。
- 目标与障碍必须使用配置通道的 Block 响应；碰撞配置不正确可能不命中或无法遮挡，需真实场景验收。单目标原型不承诺复杂武器形状或所有狭窄角落的表现。
- 修改留在工作区；本轮没有 Git 暂存、提交、推送、合并或历史重写。原有本机配置不纳入本轮文件集。

下一步应先完成 3.3 攻击测试、图形 PIE 与完整回归。通过后再进入 3.4 战斗动画，不跳过当前验收。
