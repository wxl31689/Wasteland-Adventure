# 主角的右手 · 第一人称物品交互

在 Windows 上从 [PlayPrologue.cmd](../../PlayPrologue.cmd) 进入住宅。走近并面向目标，看到提示后按一次 E。下一次操作前先松开按键。近看桌面时可以按 Q 退开，正在拿取的动作会先做完。

| 地点 | 怎么试玩 | 检查画面 |
| --- | --- | --- |
| 住宅早餐桌 | E 坐近。妻子递来纸单后再按 E，观察手指合拢、杯子抬起并向左挪开 17 cm，露出第八根蜡烛 | [移杯](Hands08/Cup.png) |
| 取货单 | 再按 E。右手按住纸单一角，向自己收回。起身后从正门去警局 | [收单](Hands08/Paper.png) |
| 警局电话 | 面向黑色电话按 E，手拿起听筒，底座留在桌面。听筒放回后可以继续移动 | [抬起](Hands08/Phone.png) · [归位](Hands08/Returned.png) |
| 出勤簿 | E 靠近，再按 E 签出。笔尖沿第五行移动，签名逐段出现，钢笔回到簿册旁 | [落笔](Hands08/Write.png) · [签完](Hands08/Ink.png) |
| 第一章旧处置室 | 门打开后，第一人称面向金属盘按 E。短暂俯身触盘后接原有跌倒情节。V 可以切换视角 | [触盘](Hands08/Tray.png) |

以上是 UE 5.9 本机 D3D12 PIE 截图，1920 × 1200。抓取中间帧时使用慢速播放，正式游戏没有改变全局时间倍率。

## 实现与边界

- [手部组件](../../Source/WastelandAdventure/Interaction/WAInteractionHand.cpp) 用腕部作原点。手势由五个形态键混合，动作曲线控制抬腕、接触和收回。手、活动听筒、线段和手中笔都不参与碰撞。
- [序章](../../Source/WastelandAdventure/Prologue/WAPrologue.cpp) 沿用原有距离、朝向、对话和通关条件。移杯和收单从按键约 0.33 秒开始带动物件。电话的底座与听筒来自 PR01 游戏网格的分件副本，沿用原材质。只在通话时显示分件和跟随听筒的弯曲连线。签字使用桌上的钢笔网格。
- [旧处置室](../../Source/WastelandAdventure/RainNight/WAArrivalMode.cpp) 的第一人称动作约 0.73 秒，第三人称直接接原跌倒段。V 键按住只切换一次。没有改动正式地图、门和线索触发器。
- 这五处使用指定接触点和预设动作，未增加任意场景物品的自由抓放、双手或逐指碰撞解算。电话线按两端位置弯曲，无绳索物理。签名是分段显示的原字形。

## 美术与复现

[游戏源文件](../../ArtSource/Blender/Prologue/Hands08/FP08_Right.blend) · [雕刻底模](../../ArtSource/Blender/Prologue/Hands08/FP08_Sculpt.blend) · [Cycles 放松手势](../../ArtSource/Blender/Prologue/Hands08/Relax.png) · [分件和手势生成脚本](../../ArtSource/Blender/Prologue/Hands08/Scripts/Hand.py) · [UE 导入脚本](../../ArtSource/Blender/Prologue/Hands08/Scripts/ImportUE.py)

Blender 4.5.3 LTS，Metric，1 BU 为 1 m。游戏局部 +X 沿手指、+Y 朝小指、+Z 朝手背。手腕至中指尖约 18.5 cm。指甲、袖口、纽扣、皮肤顶点颜色和微表面法线随模型交付。Cycles 仅供离线审看。

用 Blender 后台运行 Hand.py 时在 `--` 后传入原始 PR01_Game.blend 路径和不存在的新目录。UE 脚本从 Hands08 目录导入，资源在 `/Game/BenRenZaiChang/CedarHollow/Prologue/Hands08`，不保存关卡。

## 验证

见 [测试基线 FP08](../Development/TestBaseline.md) 和 [定向检查脚本](../../Tests/Prologue/VisualWalk.py)。

**本轮实际执行**　脚本检查了接触前的剧情状态、长按 E、近看时按 Q、手势权重、道具归位和收手。T3 在住宅、警局和旧处置室均有截图。手部着色器第一次运行回退到默认材质，已修正并重新加载。最后一次单独从警局检查了电话线和归位。

**历史测试复用**　没有用旧截图判断手部动作。

**本轮未执行**　第一章用定点方式进入西翼检查交互，未完整重走院区。未测声音、独立打包版和 T4。原运行日志保存在本机 Saved/Verification/Hands08。

**待人工验收**　按正常速度试玩，留意腕部是否自然、视角变化是否舒适，以及从接触到收手的节奏。
