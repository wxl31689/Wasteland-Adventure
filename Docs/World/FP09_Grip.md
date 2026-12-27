# 第一人称手部动作 · FP09

从 [PlayPrologue.cmd](../../PlayPrologue.cmd) 进入住宅。走到早餐桌前，按 E 坐近。松开按键，等下一条提示出现再按 E 移杯，再按 E 收好取货单。起身后走到正门，前往警局接电话。近看时按 Q 退开，已经开始的取放动作会先完成。

## UE5.9 中的动作

下表是 D3D12 PIE 的游戏画面。为抓取动作中间帧，验收脚本临时慢放。下列时间按正常游戏速度计算。

| 动作 | 伸手 | 接触 | 收回 |
| --- | --- | --- | --- |
| 移杯，约 1.69 秒 | [从右侧张开手](Hands09/CupOpen.png) | [拇指和其余手指在杯身两侧合拢](Hands09/Cup.png) | [杯底落稳后松开](Hands09/CupBack.png) |
| 取货单，约 1.44 秒 | [食指和中指压住纸角](Hands09/PaperPress.png) | [纸边抬起，拇指从下方托住](Hands09/Paper.png) | [捏着纸单向身前收回](Hands09/PaperPull.png) |
| 接电话，约 2.81 秒 | [屈指靠近手柄](Hands09/PhoneHook.png) | [先向上提，再转腕靠向耳侧](Hands09/Phone.png) | [放回底座再松指](Hands09/PhoneBack.png) |

![握住杯身向左移](Hands09/Cup.png)

![伸入拇指捏住纸角](Hands09/Paper.png)

![抬起听筒](Hands09/Phone.png)

## 本轮实际执行

- 以 [FP08](FP08_Hands.md) 的右手拓扑、腕部原点和材质为基础，用 Blender 4.5.3 LTS 单独制作 [FP09 源文件](../../ArtSource/Blender/Prologue/Hands09/FP09_Right.blend)。五个新增形态键控制张指、环杯、压纸、拇指探入、扣住听筒。调整了原有三个抓握姿势，保留放松和执笔。Cycles 离线审看图见 [杯](../../ArtSource/Blender/Prologue/Hands09/Cup.png)、[纸](../../ArtSource/Blender/Prologue/Hands09/Paper.png)、[听筒](../../ArtSource/Blender/Prologue/Hands09/Phone.png)。
- [序章动作代码](../../Source/WastelandAdventure/Prologue/WAPrologue.cpp) 使用原始物件朝向、局部接触点和分段动作曲线。杯子仍向左移动 17 cm。松手后才允许下一次操作。保持原有对话、携带状态、碰撞和地图文件。
- [定向 PIE](../../Tests/Prologue/VisualWalk.py) 检查了提前按键、长按、收手、归位、从住宅带单转场、电话线和后续[签字](Hands09/Write.png)。日志与 SHA-256 位置见[测试基线](../Development/TestBaseline.md)的 FP09 记录。
- [重放检查](../../ArtSource/Blender/Prologue/Hands09/Scripts/Check.py) 读取 PIE 记录的手腕变换、手势权重与物件姿态，把 Blender 原网格变换到对应位置，做三角面相交和桌面高度检查。初测在杯口凸线处发现交叠，修正间隙后重新检查。

| 动作 | 有手部显示的采样帧 | 手与被检物件相交的采样帧 | 手的最低点离桌面 |
| --- | ---: | ---: | ---: |
| 杯子 | 260 | 0 | 5.78 mm |
| 取货单 | 226 | 0 | 1.68 mm |
| 电话 | 458 | 0 | 99.34 mm |

范围涵盖手和袖口与杯身、杯柄、纸单、烛盒、单根蜡烛、听筒及电话底座。检查使用游戏采样的变换和 Blender 网格。样本之间的时刻、GPU 顶点、手指之间的自相交和动态电话线均不在几何断言内。

## 历史测试复用

沿用 FP08-01 的物件定位、物件原网格和材质依据，已核对哈希。新动作使用本轮截图和数据。

## 本轮未执行

没有重跑第一章路线、金属盘、完整回归、打包版和音频验收。第一章继续使用 FP08 手部资产。

## 待人工验收

以正常速度观察拇指根部转动、杯底落桌的重量感、纸边入手时机、听筒靠近耳侧的视野和松手节奏。
