# 《本人在場》雨夜 · UE 5.9 第一人称原型

使用现有 UE 5.9 Preview 2 迁移副本。关卡为 `/Game/BenRenZaiChang/GateStudy/Lvl_RainNight`，仅此地图通过 World Settings 使用 `AWARainMode`。保留原来的 `Lvl_RongpuRain` 与工程默认地图。本分支依赖上一次的疗养院场景，远程基础工程仍关联 5.8，请在 5.9 迁移副本中使用。5.8 不应加载或重存这些二进制资源。

## 试玩

1. 在工程根目录运行 `Tests/BuildEditor.ps1 -EngineRoot F:\levn\game\Epic\UE_5.9`。使用 UE 5.9 打开上述地图，选默认玩家出生点和当前视口播放。点击画面取得鼠标焦点。
2. WASD 行走，鼠标观察，左 Shift 加速，F 切换手电，H 切换距离与方向。手电仅在院内事件和意识空间点亮。靠近目标并朝向它，看到 E 后查看。
3. 从周家圆桌到派出所签出，穿过院门，循鞋印进入左翼处置室。听到三次盘响后从送餐车左边过去。第七层沿右侧长椅直走，第一次会回到入口，第二次走到最后一张椅子。比对护理站的手抄单和原件，回中庭树旁。广播室从左侧通过，等候室走到斜椅。再看手术台，上楼去值班室。
4. 第九章病床前按 1、2 或 3。回到家看蛋糕，经过处置室日出，到生日餐桌、墓前或探监室。R 在尾声重新开始。未实现存档。

## 生成与验证

地图使用 UE Python Geometry Script 写入真实静态网格，复用院区、材质和室内道具构造函数。C++ 管理移动、视角、交互距离、剧情阶段、手电、音频合成与 Slate 字幕。剧情动作是靠近阅读和选择。场景切换使用黑场和固定出生位置。楼梯和走廊使用角色碰撞行走。独立布景放在地形下方，避免院外山体穿进室内。可在大纲的 Night 文件夹中定位。房间和物件按区域、材质、碰撞分组。

- 已有关卡可直接使用。仅在没有夜间地图的迁移副本中重新生成。执行 `UnrealEditor-Cmd.exe <uproject绝对路径> -run=pythonscript -script=<Tests/RainNight/Build.py绝对路径> -unattended -nullrhi -nop4`。该脚本会复用同名网格。已存在的夜间地图有防覆盖检查。
- 在独立进程执行 `UnrealEditor.exe <uproject绝对路径> /Game/BenRenZaiChang/GateStudy/Lvl_RainNight -ExecutePythonScript=<Tests/RainNight/Walk.py绝对路径> -d3d12 -RenderOffscreen -unattended -nosound -multiprocess -NoLiveCoding`。结果写入 `Saved/Verification/RainNight/`。本地日志和截图不入库。
- 走查使用 PIE 实际生成的玩家，按路径施加移动输入，调整控制器视角，调用玩家的同一交互函数。脚本不传送角色、不写剧情阶段。第一遍正常时间，后两遍加速。高分辨率截图是玩家相机画面，不含 Slate 叠层。自动验证未覆盖物理键鼠操作、中文字形、音频听感、打包或完整游戏性能。

## 2026-12-14 验证记录

- `EditorBuild-20261214-183324.log` 和 `EditorBuild-20261214-184858.log` 显示 WARainNight.cpp 编译、DLL 链接成功。初版的 `PIE1.log` 和 `PIE1.json` 记录三条路线。派出所机位发现山体穿模，已调整布景位置。
- `Author2.log` 记录 UE 写入 106 个分组网格、84,136 个三角面。重存草稿时有一条 CleanupWorld 警告。原始院区地图没有覆盖。
- `PIE2.log` 与 `RainNight.json` 对应修正后的版本。D3D12 关卡重载通过，按 3、1、2 的顺序完成三次 16 阶段流程，实走 117 个路点。检查了第七层折返与人影隐藏、蛋糕显隐、二楼高度、三个尾声机位、两次重开和 24 张 1600 × 900 截图。重新查看派出所相机确认柜台无遮挡。编辑器启动仍有 13 条 `LogAutomationTest: Error: Condition failed`，前一版室内关卡的 PIE 日志也有相同记录，原因未定。这次走查没有触发脚本断言失败。
- 当前内容是浓缩的第一人称心理恐怖原型，使用环境演出和字幕。未制作人物表演、配音、完整城镇、追逐、战斗或原稿全部支线。场景和故事为《本人在場》，未移植参考游戏的地图或素材。

## 护理站与值班室的卷宗调查

第四章走近护理站桌面的两份记录，朝向纸张按 E。用 2 翻到院方副本，1 回看手抄单。副本上按 E 对照两张纸，再选择被改动的字段。选错可以重新核对。在阅读中按 Q 随时放回，再次按 E 重新翻阅。阅读时暂停角色移动，环境音继续播放。选出“本人的意愿”后按 E 收起笔记。第八章上楼打开司机签认栏时，会显示先前记下的两句原文。三个结局由终章的选择决定。

本轮冷构建记录在 `Saved/Verification/EditorBuild-20261214-215104.log`。首次构建发现面板容器的静态类型错误，修正后完成编译与链接。D3D12 走查日志为 `Saved/Verification/RainNight/RecordsPIE.log`，结果与截图位于 `Saved/Verification/RainNight/Records/`。三轮共走过 117 个路点与 48 个剧情阶段，结局依次为 3、1、2。验证覆盖提前提交、来回翻页、错误选择后重读、放回与重开、二楼调阅及新一轮笔记清空。保留两张带 Slate 正文的实机截图。走查使用键位绑定的同一函数，物理键盘输入待人工复核。编辑器启动仍记录与前次相同的 13 条通用自动化错误，本轮走查脚本通过。

## 第一人称鼠标转向

默认灵敏度为 100%。同样的鼠标轴位移下，水平和垂直转角均为前版的 10 倍。主键盘按 = 调高、按 - 调低，小键盘加减键同样有效。每次改变 10 个百分点，可调范围为 10% 到 300%。结果即时显示并写入本机 GameUserSettings.ini 的 RainNight.Input 节。

UE 5.9 冷构建日志为 `Saved/Verification/EditorBuild-20261214-220852.log`。以 D3D12 加载 Lvl_RainNight，使用 `Tests/RainNight/Look.py` 模拟 MouseX、MouseY 和调速键。实测 100% 时每单位处理后的鼠标位移转动 1.60 度，90% 时转动 1.44 度，恢复 100% 后再次测得 1.60 度。结果见 `Saved/Verification/RainNight/Look.json`。物理鼠标的主观手感由试玩者判断。
