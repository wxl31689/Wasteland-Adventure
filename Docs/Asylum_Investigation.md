# 《本人在場》第一章 ｜ 鞋印调查与现场手记

主线 UE 5.9 · 2026-12-23 · [测试基线](Development/TestBaseline.md) · [原有路线](Asylum_Opening.md)

## 试玩

打开主线工程，在内容浏览器搜索 `L_Asylum_Arrival_01`，打开这张地图后按 Play。项目默认启动图仍是 Third Person 模板。要直接用独立游戏窗口试玩，可在主线工程根目录用现有脚本启动。

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Tests\Asylum\Review.ps1 -Play
```

| 位置 | 操作 | 反馈 |
| --- | --- | --- |
| 院门 | 走近后按 E 看封条 | 找到的线索会写入手记。没看可以直接进院，进西翼前仍可折返 |
| 前庭 | 进院后按 F，低头照住两三步外的湿鞋印约 0.35 秒，出现提示时按 E | 记录泥印的状态。走近、路过或只照亮都不会自动记录 |
| 中庭 | 对准树池旁转弯的脚印按 E，再按 J | 对照鞋尖方向，按 1、2、3 选择去向。以从院外往里看为准，选错可重试。合上手记后仍可正常探索 |
| 西翼 | 在候诊区或走廊照看变淡的鞋印，再到旧处置室门前按 E | 门前优先喊话。听到回应后，手记才会记下这句话 |
| 旧处置室 | 等门开，走入房间，面朝金属盘按 E | 原有倒地、三次撞击、黑屏与出勤簿保留。章末可按 J 回看，合上后按 E 从院门重开 |

V 切换第一、第三人称。J 打开或合上手记。手记按发现顺序显示，本章内每条只记一次。阅读期间锁住走动与视角，E 不会触发调查、金属盘或重开，F 不切换手电。场景时间继续流逝。问答和倒地演出中暂时不能打开手记。重开清空记录，无跨局存档。

判断只改变手记和引导。即使跳过封条和全部鞋印，不回答方向问题，也能从原路进入旧处置室。当前角色、地名、配音及字幕沿用现有第一章版本。

## 实现边界

- [WAArrivalMode](../Source/WastelandAdventure/RainNight/WAArrivalMode.cpp) 保留原有阶段与交互，接入调查和手记。[声明](../Source/WastelandAdventure/RainNight/WAArrivalMode.h)中的线索只存在于当前关卡。
- [WAArrivalInvestigation](../Source/WastelandAdventure/RainNight/WAArrivalInvestigation.cpp) 使用已铺设鞋印的步距与交替偏移。参考 [ChapterOne.py](../Tests/Asylum/ChapterOne.py) 的 tracks 和 [Approach.py](../Tests/Asylum/Approach.py) 的 trail，只读取原始参数。鞋印属于合批装饰，无需给每枚鞋印新增碰撞或 Actor。
- 玩家到候选脚印的平面距离上限为 325 cm。取实际手电中心 10° 范围内最贴近光轴的脚印，检查向下角度和可见性遮挡。换区、熄灯、失焦时重新计时，按 E 的当帧再次判定。门和金属盘沿用原有优先级。若以后移动鞋印网格或调整路线，需同步复核源路径及空间判定。
- 未写入地图、原有模型、蓝图、输入配置或关卡碰撞。两张本机正式图在本轮开始前已有改动，本轮均保持原样。当前本机图的指纹与仓库中第一章地图指纹不同，测试结论对应本机版本。

## 本轮实际执行

检查编号与哈希见[基线](Development/TestBaseline.md)。真实日志和图像保存在本机 `Saved/Verification/CH01_Investigation/`，不随 Git 上传。

1. **首次构建和路径恢复**。在中文路径构建时 MSVC 生成预编译头报 C1083。临时英文联接仍读到本轮失败产生的旧 Makefile.bin。将该缓存移到验证目录后，在临时的 WastelandAdventure-Main59 目录联接执行 [BuildEditor.ps1](../Tests/BuildEditor.ps1)，完成 C++ 编译和链接。两次失败及随后成功的日志见基线。临时联接已移除。
2. **第一人称实走**。[首轮结果](../Saved/Verification/CH01_Investigation/20261223-221618/Investigation.json)记录 28 个状态检查和 25 个移动点。验证熄灯、偏照、距离过远、熄灯后立即按键、重复调查、手记开合、答错重试、讯问与结尾。第一趟取得五条记录，第二趟跳过全部可选调查。两趟均按原有阶段 0 至 6 完成，门扇首趟实测移开 204 cm，两次均记录三次金属撞击事件。重开后为空手记。
3. **按键修复与复测**。首轮虽然能走通，两次错误选择各写入了五次判断日志。增加按键释放保护。再次实际编译并链接。第一次专项复测在[组合按键检查](../Saved/Verification/CH01_Investigation/20261223-222453/Investigation.json)失败。UE 5.9 的 RemoveForcedInput 会清空所有按键，脚本单独松开 J 后又注入了仍在模拟的数字键。调整为先在两个键仍按住时检查，再在同一帧结束两项模拟输入，随后再次检查。未修改引擎。
4. **最终方向专项**。[复测结果](../Saved/Verification/CH01_Investigation/20261223-222945/Investigation.json)的 12 个检查通过。第三人称可只发现中庭这一条线索。长按数字再开手记不会自动提交选择，松开也不会触发。分别按住 1、2、3 时各产生一次判断。重新打开仍能看到已选去向，合上后继续行走。修复后仅重走受影响的中庭交互。
5. **环境提示**。测试地图 MapCheck 为 0 错误、0 警告。构建仍有既有 Fab 依赖和动画测试 API 弃用警告。UE 启动仍有 13 条既有 LogAutomationTest 条件报错，并出现 EOS 服务连接警告。测试采用离线单机逻辑，没有添加联网依赖。

### 本机实机图

[第一人称光束与 E 提示](../Saved/Verification/CH01_Investigation/20261223-221618/01_Inspect.png) · [第三人称鞋印](../Saved/Verification/CH01_Investigation/20261223-222945/ThirdPerson.png) · [方向选择](../Saved/Verification/CH01_Investigation/20261223-222945/03_Direction.png) · [确认方向](../Saved/Verification/CH01_Investigation/20261223-222945/04_West.png) · [西翼调查](../Saved/Verification/CH01_Investigation/20261223-221618/05_Clinic.png) · [五条记录](../Saved/Verification/CH01_Investigation/20261223-221618/06_Journal.png) · [章末回看](../Saved/Verification/CH01_Investigation/20261223-221618/07_Review.png)

### 复现方式

[专项测试脚本](../Tests/Asylum/ArrivalInvestigation.py) 在第一章打开后进入 PIE，模拟游戏按键，沿路线实际移动并回读 GameMode。请从主线工程根目录执行，预先关闭该工程的编辑器。脚本只在测试进程内运行，结束后退出。日志中的 `INVESTIGATION RESULT PASS` 和输出 JSON 的 error 为空是通过依据，另查截图和方向选择次数。

```powershell
$editor = 'F:\levn\game\Epic\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'
$project = (Resolve-Path .\WastelandAdventure.uproject).Path
$test = (Resolve-Path .\Tests\Asylum\ArrivalInvestigation.py).Path
$log = Join-Path $PWD ("Saved\Verification\Investigation-" + (Get-Date -Format yyyyMMdd-HHmmss) + ".log")
& $editor $project /Game/Maps/Asylum/L_Asylum_Arrival_01 -NoLiveCoding -nosplash -d3d12 -RenderOffscreen -ResX=1600 -ResY=900 -unattended -nop4 -multiprocess -ModelContextProtocolPort=8217 "-ABSLOG=$log" "-ExecutePythonScript=$test"
```

只检查方向选择时加 `-DirectionChecks`。每次生成单独时间目录。对照日志的 `ARRIVAL bearing=`，按键序列应为 One、Two、Three 各一次。测试脚本不会打开或运行建图工具。

## 历史测试复用

CH-W01-01 与本轮初始清单重合的 531 项输入哈希匹配，仅用于核对现有环境与受保护输入。CH-W01-05 的院墙副本和旧版第一章走图未覆盖新逻辑。调查、重开及方向输入均为本轮实测。

## 本轮未执行

未重做完整回归、其他章节、独立打包、长时间性能测试或声波分析。未单独搭建遮挡物测试隔墙读取。修复方向键后未重复其余不受影响的首轮走图。没有改动院墙安装或美术资产。

## 待人工验收

请体验第一次找到脚印的难度、光束稳定时间、方向线索是否自然，以及小屏幕下手记能否看清。实体键鼠的组合按键手感仍需人工确认。
