# Wasteland Adventure 单机架构

主线使用 UE 5.9.0 Preview 2、Windows x64 和单机架构，沿用官方 Third Person C++ 基础。Health/Stamina/Combat/Feedback/Life均为同一正式Character的原生默认子组件，Blueprint只绑定资源和参数；禁止重复增加Health/Stamina/Combat。

| 模块 | 当前职责 |
| --- | --- |
| Character / PlayerController | 原Enhanced Input、行走/奔跑/跳跃/闪避、相机；死亡和受击只增加动作门槛，正常运动参数不变。 |
| WAHealthComponent | HP边界、唯一实际伤害入口、死亡一次通知、死亡后普通治疗拒绝、显式ResetHealth；不Tick。Actor AnyDamage转交一次。 |
| WAStaminaComponent | 20/秒奔跑、25闪避、10攻击、1秒后15/秒恢复；活跃时才Tick，死亡暂停恢复。 |
| WACombatComponent | 受理/资源/0.6冷却，当前Montage实例的AttackHitCheck触发原球扫/遮挡20伤害；一次性与重入保护，无Tick。 |
| WAHitFeedbackComponent | 观察真实负HP变化，静态目标闪色或玩家受击Montage，0.2秒状态窗口与一次定时清理；不修改HP、不Tick。 |
| WAPlayerLifeComponent | 死亡锁定/动画/暂停体力，单一3秒计时器、碰撞安全传送、显式属性重置、恢复控制与输入锁配对；不Tick。 |
| WATrainingTarget / Arena / HUD | 当前地图内的原生训练目标、可见训练区与状态展示，R复位、K死亡测试；无AI，退出World即清理。 |

依赖方向：正式Character组合领域组件；Combat只提交一次Actor伤害，Health提交状态后通知表现与生命周期。动画只提供命中事件，不能额外扣体力或自行扣血。死亡优先于受击、攻击和闪避；原DefaultSlot共用，不引入冲突Slot或新状态机框架。

控制契约：地面行走可攻击，受理停止奔跑，攻击/闪避互斥，空中禁攻；攻击中跳跃取消待命中事件。合法受击中断攻击/闪避/奔跑，短反应期阻止新动作；死亡禁止移动、视角、跳跃、闪避和攻击。已受理攻击中断保留费用/冷却，仅新生命显式清理冷却。

后续AI、背包、技能、存档/完整UI、探索和打包属于规划，未实现。继续使用离线单玩家，不引入RPC、复制、Dedicated Server、EOS、数据库或GAS。官方变体保留，不能当成本项目已验收功能。完整结果及限制见[第三阶段最终验收](Phase3_6Acceptance.md)。
