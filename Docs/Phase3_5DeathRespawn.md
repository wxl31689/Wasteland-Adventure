# Wasteland Adventure — 3.5 死亡与复活

日期：2026-11-03。3.5.1玩家死亡、3.5.2自动复活、3.5.3训练目标死亡/复位、3.5.4综合验收均已实际执行。

## 生命周期

新增`UWAPlayerLifeComponent`，每次死亡只处理一次，清空攻击、闪避、奔跑、跳跃及相应临时计时器，停止速度并DisableMovement；只对自己添加的Controller移动/视角忽略计数做配对解除。体力恢复暂停，播放兼容死亡Montage并保持末帧。没有Ragdoll、替换Pawn、GameMode重生竞态、Tick或网络复制。

使用一个3秒WorldTimer自动复活；出生点默认为当前Pawn BeginPlay变换，训练区显式设置安全出生点。先执行真实带碰撞Teleport，失败保持死亡并0.25秒后重试；成功才显式ResetHealth、回满体力、清除攻击/闪避冷却、停止死亡动画、恢复原行走模式并清空按键，防止复活后沿用死亡前长按输入。普通治疗不复活，3.1显式ResetHealth契约仍保留，可取消尚未触发的自动复活。

EndPlay解除委托、清理复活定时器与自己持有的输入锁。原Health核心没有修改，Stamina仅增加死亡期间恢复暂停接口，正常参数与计算不变。

## 训练目标

新增真实`AWATrainingTarget`，EngineCube、BasicShapeMaterial、TextRender、原Health和Feedback组件。初始100HP，5次20伤害后死亡；死亡禁用碰撞、变暗/倾倒且不再反馈有效伤害。R或ResetTarget显式回100HP，恢复变换、颜色和碰撞，再次可攻击。目标没有AI、自动攻击或额外伤害入口。

真实`AWATrainingArena`在原地图PIE内提供可见地板、墙、斜坡、平台与一个原生目标。HUD和训练快捷键只服务当前训练会话，不重建或保存用户地图；退出PIE由World清理。

## 验收边界

死亡前摇取消且目标不受伤、死亡期间动作无效且不扣费、死亡动画播放、3秒自动复活、出生点/100HP/100体力、控制与冷却恢复、复活后真实攻击、目标5击死亡/R复位、闪避中死亡、显式重置取消旧计时器均验证。稳定性每个帧率5次完整死亡/复活，最后在复活计时器待触发时退出PIE。堵塞出生点的重试路径经代码检查，未单独制造堵塞场景，标记**未执行**；不影响安全出生点下的本阶段要求。

新增`Components/WAPlayerLifeComponent.h/.cpp`、`Gameplay/WATrainingTarget.h/.cpp`、`Gameplay/WATrainingArena.h/.cpp`；修改Character、PlayerController、Combat和Stamina的最小接入点。完整文件哈希见最终清单。

## 实际验收结果

状态：**通过**。一轮完整25项成功、失败0、未执行0，Editor/Runner退出码0，测试累计347.706秒。新增受击/状态、死亡/复活和稳定性共6项，原19项全部回归；新增`PHASE3_CASE`真实检查共100个，全部通过。

原始证据：`Saved/Verification/Phase3Complete/Run-20261103-192353-172/Report/index.json`、同目录`Phase3Acceptance.log`与`RunnerResult.json`。全部PIE使用真实Editor图形渲染、正式玩家蓝图和真实Actor；输入通过PlayerController::InputKey进入现有输入链。没有用NullRHI、返回值或伪造资源代替伤害/动画/物理链路。

编译首轮实际退出码6：新训练区构造函数lambda错误捕获静态Cube，C3495；单行去除静态捕获后实际重编译和链接成功，退出码0。首轮日志`EditorBuild-20261103-190857.log`保留；成功日志`EditorBuild-20261103-191220.log`，UBT12.67秒，源码编译及DLL/lib链接均实际执行，成功轮编译错误0、警告0。之后测试夹具修复也实际编译/链接，日志`EditorBuild-20261103-192225.log`。文档收尾后还运行BuildEditor，收据为`Saved/Verification/Phase3Complete/FinalBuild.json`。

首轮完整测试`Run-20261103-191350-355`实际23通过、2失败，Editor退出码0、Runner退出码1；失败均为FeedbackState的MissingFeedbackAnimationPreservesHP。原因是测试Reset只给死亡玩家ResetHealth，上一场景留下80HP却要求100起算，实际扣5后75正确。修复仅让每次测试场景Reset无条件显式回100HP，保留95预期和全部生产伤害逻辑；随后重新执行完整25项。首轮失败原始报告/日志完整保留，未屏蔽用例或放宽伤害断言。

历史启动Condition错误实测13条，独立保留；额外启动/测试/退出关键错误均0。资源复制出现2类ImportData依赖警告（正文及汇总共4行），真实资源创建退出码0，未据此声称已修复历史同类警告。此前相机首轮2条、3.1动画首轮5条断言失败且同代码复测通过的历史报告不改写，本轮两项均成功，原始根因仍未确证。

## 操作与复现

打开`/Game/ThirdPerson/Lvl_ThirdPerson`，点击Play并聚焦视口，按F5进入本轮真实原生训练区。WASD移动、Shift奔跑、Space跳跃、Left Ctrl闪避、鼠标旋转、左键攻击，R复位训练目标；K仅在训练区测试玩家死亡，3秒后自动复活。HUD显示玩家HP/体力、目标HP、攻击冷却及死亡倒计时。F5/R/K是非Shipping训练控制，不添加攻击技能或怪物AI。

关闭Editor，执行`Tests/RunPhase3Acceptance.ps1 -ManualStart`，在真实Editor命令栏输入`Automation RunTests WastelandAdventure.`；`-NewSystemsOnly`只运行新增6项。每次生成独立Run目录，不覆盖失败记录。运行测试前不要同时操作玩家键鼠。
