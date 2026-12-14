# 测试计划与现有入口

第三阶段验收使用`Tests/RunPhase3Acceptance.ps1 -ManualStart`，真实Editor前台命令`Automation RunTests WastelandAdventure.`，共25项；`-NewSystemsOnly`运行新增6项。保持编辑器前台，测试期间不同时操作键鼠。不得以NullRHI、代码阅读或进程存在替代图形PIE。

每轮独立Run目录保存index.json、完整日志、RunnerResult及错误分类。历史启动13条Condition错误仅在首个项目测试前独立计数，同文本若在测试区间出现仍失败。任何新增关键错误、缺失/失败/未运行测试或非0Editor退出码都会令Runner失败。失败记录不覆盖、不删除。

| 范围 | 项目测试 |
| --- | --- |
| 第二阶段 | AnimationPIE、CameraPIE、DodgePIE、SprintPIE、Integration30FPS/60FPS |
| 生命值 | ComponentRules、ActorPIE，独立边界与真实Actor伤害转交 |
| 体力 | ComponentRules、Integration30FPS/60FPS |
| 普攻 | MeleeRules/State/Boundary/InputPIE，35业务用例+16图形输入场景 |
| Montage/命中帧 | Montage30/60FPS、HitTiming30/60FPS，真实动画及HP时序 |
| 3.4受击/协调 | Phase3.FeedbackState30/60FPS，合法/隔墙/超距反馈、动画缺失、互斥和恢复 |
| 3.5死亡复活 | Phase3.DeathRespawn30/60FPS，死亡前摇取消、锁定、3秒自动复活、属性/位置/控制、5击目标及R复位 |
| 3.6稳定性 | Phase3.Stability30/60FPS，各5次战斗/目标复位/死亡复活、待复活时退出PIE |

首次源码修改后关闭Editor执行`Tests/BuildEditor.ps1`并保留实际编译/链接结果。文档最后修改后再次执行该脚本，允许Up to date但不能替代前次实际构建。

图形复现：Play后聚焦，F5进入训练区，左键攻击；R复位、K测试死亡。按[3.6报告](Phase3_6Acceptance.md)逐项核验。历史3.1的“死亡不限制移动”只描述当时独立属性阶段，本轮集成测试已验证用户新增的玩家死亡锁定；Health独立规则不变。未执行堵塞出生点专项、发布包及长时压力，不把短时30/60功能结果写成发布性能保证。
