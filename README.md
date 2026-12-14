# Wasteland Adventure

主线使用 **UE 5.9.0 Preview 2**（Win64）。工程保留第三人称角色测试地图，并包含《本人在場》的三张关卡。检出后先执行 `git lfs pull`，再从仓库根目录构建。请用 UE 5.9 打开和保存资源。

| 地图 | 用途 |
| --- | --- |
| `/Game/Maps/Asylum/L_Asylum_Blockout_01` | [连续院区](Docs/Asylum_Blockout_Acceptance.md)，第一人称探索，V 切换视角 |
| `/Game/BenRenZaiChang/GateStudy/Lvl_RainNight` | [雨夜](Docs/RainNight.md)，第一人称剧情试玩 |
| `/Game/BenRenZaiChang/GateStudy/Lvl_RongpuRain` | [疗养院室内](Docs/RongpuInterior.md)，场景走查 |

引擎、构建与回归记录见[主线迁移验收](Docs/UE59Migration.md)。早期角色和动画测试见[第三阶段验收](Docs/Phase3_6Acceptance.md)。

## 技术栈与环境

| 项目 | 本机实际版本 / 路径 |
| --- | --- |
| UE | 5.9.0 Preview 2，`F:\levn\game\Epic\UE_5.9` |
| VS | Community 2022 17.14.44，`F:\levn\game\VS2022Community`；使用 C++ 的游戏开发 |
| MSVC | 14.44.35229；family 目录 `VC\Tools\MSVC\14.44.35207` |
| Windows SDK | 10.0.26100.0，`C:\Program Files (x86)\Windows Kits\10` |
| Git / LFS | 2.33.0.windows.2 / 2.13.3，`F:\levn\app\Git\cmd` |
| 工程 | `.\WastelandAdventure.uproject` |

显示名称包含空格；工程、模块、目标和资源路径使用 `WastelandAdventure`。

## 工程来源与配置

由 UE 5.8 官方 Games → Third Person → C++ 创建器生成，目标 Desktop，项目配置设为 Scalable，关闭硬件光线追踪和 Ray Tracing Proxies。默认地图 `/Game/ThirdPerson/Lvl_ThirdPerson`，默认 GameMode 为官方 BP_ThirdPersonGameMode。

用户已批准 UE 5.8 的版本差异：旧版 Starter Content 不适用，使用官方 Characters、LevelPrototyping、Input 资源；C++ 模板附带全部变体文件，保留但不将其认定为已开发的 RPG 功能。

## 目录

```text
WastelandAdventure/
  WastelandAdventure.uproject
  Config/
  Content/                  # 官方模板真实二进制资源
  Source/WastelandAdventure/ # 基础第三人称类及官方变体
  Docs/
  Tests/
  AGENTS.md
  .gitignore
  .gitattributes
```

解决方案和 Binaries、Intermediate、Saved 等为本机生成物，不纳入 Git；可通过 `.uproject` 重新生成解决方案。

## 构建与启动

建议将工作树放在全英文路径下，避免 Windows 编译器写入预编译头时遇到路径编码错误。在仓库根目录打开 PowerShell。

```powershell
git lfs pull
& .\Tests\BuildEditor.ps1
& .\Tests\VerifyFoundation.ps1
& 'F:\levn\game\Epic\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe' (Resolve-Path .\WastelandAdventure.uproject).Path
```

也可双击 `.uproject`，或通过 Epic Launcher 打开。修改 C++ 前退出编辑器，使用 Development / Win64 / WastelandAdventureEditor 构建。显式构建命令：

```powershell
& 'F:\levn\game\Epic\UE_5.9\Engine\Build\BatchFiles\Build.bat' WastelandAdventureEditor Win64 Development "-Project=$(Resolve-Path .\WastelandAdventure.uproject)" -WaitMutex -NoEngineChanges -NoHotReloadFromIDE
```

打开第三人称地图后点击 Play 并聚焦视口；WASD 移动，Left Shift 按住奔跑、松开恢复，Left Ctrl 触发闪避，鼠标控制视角，空格跳跃，左键普通攻击，Esc 或 Stop 停止。第一次加载可能需要编译着色器。

正常速度保留模板实测值 500 cm/s，奔跑初值为 750 cm/s。可在 `BP_ThirdPersonCharacter` 的 Class Defaults → Movement → Sprint 调整 Walk Speed / Sprint Speed。更改 C++ 默认值后应关闭编辑器、正常构建并重启；不依靠 Live Coding 验收反射字段。

原有 Input Action、IMC 和动画蓝图状态图保持原样；人物蓝图配置闪避动画引用，C++ 创建仅供当前 Pawn 使用的临时 Enhanced Input 奔跑、闪避与攻击映射。停止、取消输入、输入清空、失去控制权或结束游戏时清除相应移动状态和闪避动画。体力和攻击规则分别见下方 3.2 与 3.3 说明。

闪避配置在 Class Defaults → Movement → Dodge：Dodge Distance 初值 450 cm、Dodge Duration 0.25 s、Dodge Speed 1800 cm/s、Dodge Cooldown 1 s。实际速度取 `min(DodgeSpeed, DodgeDistance / DodgeDuration)`，距离和速度都是上限；碰撞会缩短实际距离。冷却从成功触发时计算，至少覆盖持续时间。Dodge Key 可在 Input 分类调整，默认 Left Ctrl（EKeys::LeftControl）。

有 WASD 输入时沿相机朝向转换后的输入方向闪避；无输入时沿人物前方。空中禁止闪避，闪避期间不接受新的移动方向或跳跃，视角仍可控制。原 Shift 持有意图在结束后继续生效；松开 Shift 恢复正常速度。输入清空/取消只中断位移，保留冷却；失去控制权和结束游戏清理定时器。

闪避动作复用官方 MM_Dash，经 UE 复制生成 `Content/ThirdPerson/Animations/AS_Dodge_InPlace.uasset`，关闭资源根运动并强制锁根，原 MM_Dash 保留原样。动作通过现有 DefaultSlot 播放，完整片段按 Dodge Duration 配速，起止与中断淡出；位移继续由原有碰撞安全 RootMotionSource 负责。闪避开始时人物朝向所接受的移动方向。动画引用和淡入淡出时间在人物蓝图 Class Defaults → Animation → Dodge 配置。第二阶段未加入无敌帧、伤害或体力消耗；3.2 接入的闪避体力费用见下文。

关闭编辑器后运行 `Tests/RunSprintPIE.ps1`，可在真实编辑器 PIE 世界中执行 `WastelandAdventure.Character.SprintPIE` 输入与物理回归测试。原始结果保存在 `Saved/Verification/Phase2_1/`；图形检查和自动测试的实际结论见 `Docs/Phase2_1Sprint.md`。

任务 2.2 的真实 PIE 测试入口为 `Tests/RunDodgePIE.ps1`，结果保存在 `Saved/Verification/Phase2_2/`；范围、真实构建/运行结果和未验证项见 `Docs/Phase2_2Dodge.md`。测试场地和参数修改仅存在于 PIE，不保存资产。

摄像机复用原 CameraBoom / FollowCamera：保留 400 cm 臂长、Camera 通道球形碰撞和即时鼠标旋转，启用位置平滑（Camera Lag Speed 12、Camera Lag Max Distance 75 cm、子步长 1/60 s）。在 `BP_ThirdPersonCharacter` 的 CameraBoom 组件 → Camera Lag 中调整现有参数。俯仰范围在 `BP_ThirdPersonPlayerController` 的 Class Defaults → Camera → Pitch 配置，初值 -65° 至 +65°；BeginPlay 应用到现有 PlayerCameraManager，反向端点自动排序并限制到 ±89°。

任务 2.3 的真实 PIE 测试入口为 `Tests/RunCameraPIE.ps1`，结果保存在 `Saved/Verification/Phase2_3/`；实际构建、摄像机/原功能回归及图形检查见 `Docs/Phase2_3Camera.md`。`Tests/InspectCamera.py` 可从 UE Python 控制台只读导出当前默认地图的蓝图摄像机默认值。运行时俯仰范围以 PIE 测试的实际 CameraManager 实例为准。

动画继续使用 `ABP_Unarmed` 的 Idle、Walk / Run、Jump、Fall Loop、Land 状态和原有 IK。GroundSpeed 取实际二维速度，IsFalling 来自 CharacterMovement。原 BlendSpace 的走/跑采样行从 300/600 调整为已验收的 500/750 cm/s，并按速度比例调整样本播放率；角色移动速度不变。

任务 2.4 的真实测试入口为 `Tests/RunAnimationPIE.ps1`，同时执行 AnimationPIE、CameraPIE、DodgePIE、SprintPIE。AnimationPIE 读取真实状态机、运行中的 BlendSpace 节点、实际骨骼变换和蒙太奇权重，结果位于 `Saved/Verification/Phase2_4/`，详见 `Docs/Phase2_4Animation.md`。`Tests/ConfigureAnimation.py` 是本次带基线哈希保护的一次性 UE 资源配置脚本，正常运行测试不加 `-ConfigureAssets`；禁止覆盖已有闪避资源。

关闭编辑器后运行 `Tests/RunPhase2Acceptance.ps1` 执行第二阶段完整回归：AnimationPIE、CameraPIE、DodgePIE、SprintPIE，以及 Integration30FPS / Integration60FPS。测试使用有图形渲染的真实 PIE、实际蓝图人物、Enhanced Input、运动物理、动画与摄像机；综合场景包括奔跑跳跃、闪避后立即移动、快速 Shift / Left Ctrl、输入清空、墙体碰撞、原地图真实斜坡和平台边缘。临时碰撞夹具与帧率上限只用于测试，不保存地图或资产。

2026-11-02 的完整复测六项均 Success，编辑器与验证脚本退出码均为 0；综合测试实测约 30.0 / 59.8 FPS。这是两个帧率条件下的功能验收，未据此承诺发布版本性能。首轮 CameraPIE 曾有两条断言失败，同代码、同断言的前台复测通过，最初输入提前停止的原因尚未确证。原始失败与成功记录均保存在 `Saved/Verification/Phase2_5/`，详情见 [2.5 综合验收报告](Docs/Phase2_5Acceptance.md)。

## 生命值组件（3.1）

正式玩家通过原生默认子组件自动获得 `UWAHealthComponent`，默认 HP 100/100。InitializeHealth 幂等，ApplyDamage / RestoreHealth 对有效正数按实际 HP 范围处理，GetCurrentHealth / GetMaxHealth / GetHealthPercent / IsDead 只读查询。死亡后拒绝普通治疗与重复死亡通知；只有显式 ResetHealth 开始新生命并回满 HP。

组件通过 BlueprintAssignable 的 OnHealthChanged / OnDeath 通知，不使用 Tick、复制或 GAS，不改变移动、相机和动画。组件的 ApplyDamage 是唯一实际扣血入口；引擎 Actor 的 AnyDamage 只转交一次。对同一命中使用一次引擎 Actor ApplyDamage 或一次组件调用，不能两条路径同时手动调用。通知期间同步重入的状态修改被拒绝。

在 BP_ThirdPersonCharacter 中选择继承的 HealthComponent 配置 Max Health，不要重复添加；运行 PIE 后选择实际玩家组件查看只读 Current Health / Is Dead。完整 API、事件契约、Blueprint 步骤、失败记录与验收结果见 [3.1 生命值报告](Docs/Phase3_1Health.md)。关闭编辑器后运行 `Tests/RunHealthAcceptance.ps1`，执行两项生命值测试及原有六项图形 PIE 回归；可加 `-ManualStart`，在保持前台并停止 PIE 后从 UE 命令栏启动相同八项测试。

## 体力系统（3.2）

任务 3.2 的 `UWAStaminaComponent` 已接入原 Shift 奔跑和 Left Ctrl 闪避：默认 100 体力，奔跑 20/秒，成功闪避 25；停止消耗动作后等待 1 秒，再以 15/秒恢复。奔跑按原 Shift 持有状态计费，闪避期间暂停持续扣费与恢复。耗尽立即回到 500 速度上限，必须松开 Shift 后重新按下；失败闪避不扣费、不新增冷却。组件只在扣费/恢复时开启 Tick，等待使用定时器，满值关闭 Tick。

在 BP_ThirdPersonCharacter 选择继承的 StaminaComponent 配置六项默认参数，不要重复添加。正式 HUD 尚未开发，可通过 BlueprintAssignable 事件接入后续 UI。关闭编辑器后运行 `Tests/RunStaminaAcceptance.ps1`（可加 `-ManualStart`），执行体力三项、生命值两项和角色控制六项测试。2026-11-03 完整 11 项全部 Success，实际编译链接退出码 0；API、边界、Blueprint 步骤与实测见 [3.2 体力报告](Docs/Phase3_2Stamina.md)。

## 普通近战攻击（3.3）

正式玩家新增原生 `UWACombatComponent`，在现有临时 Enhanced Input Context 中加入左键 `IA_Attack`，每次按下请求一次攻击，按住不自动连发。默认成功受理消耗 10 体力、冷却 0.6 秒、伤害 20、总前向距离 220 cm、扫掠半径 50 cm。瞬时单目标 Sphere Sweep 使用 Pawn 阻挡响应，并追加目标碰撞包围盒中心遮挡线；墙体或无效首阻挡会停止命中。伤害只经一次引擎 ApplyDamage 转交现有生命值组件。空挥照常扣费并进入冷却；体力不足、冷却中、死亡或闪避中拒绝请求。

伤害现由3.4.2的真实Montage命中帧结算；0.6秒冷却不锁定行走。已受理后中断保留扣费和冷却。参数在继承CombatComponent默认值配置，不重复添加组件或手动补扣费用。3.3曾按用户要求只实施不测试，记录保留在[初始实施报告](Docs/Phase3_3Melee.md)；后续已完成真实完整15项及补强4项测试、前台左键和图形PIE，见[3.3最终验收报告](Docs/Phase3_3Acceptance.md)。跳跃/下落禁止攻击，成功攻击结束奔跑，失败保持原奔跑。

## 攻击 Montage（3.4.1）

复用现有ABP_Unarmed的DefaultSlot全身输出，用MM_Attack_01原地副本创建AM_Player_BasicAttack，关闭根运动、锁根，1秒序列以2倍速播放约0.5秒。Attack Montage和Attack Animation Play Rate在玩家蓝图继承的CombatComponent → Animation配置。播放失败/资源缺失拒绝扣费；正常结束恢复原动画。输入清空、死亡、合法受击和离地会取消待命中攻击，攻击活动期间拒绝闪避，结束后恢复。没有改变角色移动源码、原ABP或3.3伤害链。

原3.4.1的完整17项及30/60FPS姿势验证见[历史验收报告](Docs/Phase3_4CombatAnimation.md)，资源创建的ImportData警告及历史问题保留原样。成果在独立功能分支未提交/推送，只有已获批准的3.3本地基线提交。

## 动画命中帧（3.4.2）

现有Montage在源时间0.30秒配置唯一原生`AttackHitCheck`通知，2倍速下约0.15游戏秒。左键受理只扣一次10体力并进入0.6秒冷却，前摇不扣目标生命；只有当前真实Montage实例的合法通知才执行原20伤害链。同次重复/过早/旧实例通知无效，中断后不再伤害；未执行通知时安全结束，不补发计时伤害。没有新增Tick、计时器或修改原移动/摄像机/ABP核心。

真实源码编译/链接退出码0，19项完整测试全部Success；30/60FPS实测从受理到伤害0.1616/0.1618秒，目标100→80HP，通知不重复收费。38个新增时序检查及原35个近战用例、16项图形输入、28个Montage检查均通过，生命值/体力/角色控制全量回归通过。报告及限制见[3.4.2验收报告](Docs/Phase3_4_2HitFrame.md)。关闭编辑器后运行`Tests/RunAttackHitFrameAcceptance.ps1 -ManualStart`，在Editor命令栏执行`Automation RunTests WastelandAdventure.`；`-HitTimingOnly`只运行新增2项。受击反馈、状态协调、死亡与复活现已完成，见下文3.4/3.5/3.6新报告；本段3.4.2结果为当时阶段记录。

## 历史验收与仓库

第一阶段已有真实完整 Editor 构建（400.34 秒）和显式增量构建（245.42 秒，退出码 0），历史分项限制保留在 `Docs/Phase1Acceptance.md`。第二阶段与 3.1 历史报告原样保留。3.1 曾实际编译链接（150.72 秒，退出码 0）并通过八项测试；3.2 再次通过生命值两项和角色控制六项回归。历史相机失败、启动条件错误、3.1 首轮动画失败均继续保留；后续通过不能表述为已修复它们。3.1 当时按要求未提交，3.2 验收后已按既有授权整合通过验证的源码、测试及报告到仓库。

项目仓库为 [wxl31689/Wasteland-Adventure](https://github.com/wxl31689/Wasteland-Adventure)。首次上传包括已完成的第一、二阶段及当前已保存的地图编辑；地图在 2.5 验收后有新增资源与 Actor 修改，上轮测试不覆盖这些后续地形编辑。快照范围、Git LFS 获取方式及本机凭据排除说明见 [仓库快照说明](Docs/RepositorySnapshot.md)。各阶段报告中的“未提交/未推送”描述保留为当时的历史状态。


## 第三阶段完整交付

新增受击反馈、死亡动画、死亡期间控制锁定、3秒自动复活、HP/体力回满与动作清理、训练目标5击死亡及R复位。原20伤害、10费用、0.6冷却、原角色控制和统一伤害入口保留。见[3.4综合验收](Docs/Phase3_4Acceptance.md)、[3.5死亡复活](Docs/Phase3_5DeathRespawn.md)、[3.6最终交付](Docs/Phase3_6Acceptance.md)。

打开`/Game/ThirdPerson/Lvl_ThirdPerson`，点击Play并聚焦视口，按F5进入本轮真实原生训练区。WASD移动、Shift奔跑、Space跳跃、Left Ctrl闪避、鼠标旋转、左键攻击，R复位训练目标；K仅在训练区测试玩家死亡，3秒后自动复活。HUD显示玩家HP/体力、目标HP、攻击冷却及死亡倒计时。F5/R/K是非Shipping训练控制，不添加攻击技能或怪物AI。

关闭Editor，执行`Tests/RunPhase3Acceptance.ps1 -ManualStart`，在真实Editor命令栏输入`Automation RunTests WastelandAdventure.`；`-NewSystemsOnly`只运行新增6项。每次生成独立Run目录，不覆盖失败记录。运行测试前不要同时操作玩家键鼠。

历史报告保留各阶段当时的 Git 状态。主线跟踪的配置不含本机 AndroidFileServer 令牌。
