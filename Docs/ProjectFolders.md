# 《本人在場》工程目录导览

适用于 UE 5.9 的 main 工作树 WastelandAdventure-Main59。旧目录 WastelandAdventure-UE59 是另一个 Git 工作树，两者的未提交文件互相独立。

## 先找第一章

|想做的事|从工程根目录进入|作用|
|---|---|---|
|打开《傍晚到院》|Content/Maps/Asylum/L_Asylum_Arrival_01.umap|在编辑器中从 /Game/Maps/Asylum 进入，播放后从院门开始|
|对照灰盒|Content/Maps/Asylum/L_Asylum_Blockout_01.umap|连续走图、碰撞和空间关系基线，保留|
|改院门与湿石板|Content/BenRenZaiChang/Arrival/Gate|入口印刷图、局部材质与 Meshes 下的组合网格|
|改庭院与西翼|Content/BenRenZaiChang/Arrival/{Materials,Meshes}|院区基础美术层，含庭院、门诊、诊室道具等|
|找开场对白和灯具|Content/BenRenZaiChang/GateStudy/Arrival/Opening|报案、问话、回答、灯管材质及 Meshes 下的门扇、装置与道具|
|改事件和音效|Source/WastelandAdventure/RainNight|WAArrivalMode 管报案、调查、脚步、天气、手电、问话和倒地，WARainNight 包含雨夜及院区基础行为|
|找生成与复测脚本|Tests/Asylum|Build 和 Walk 对应灰盒，ChapterOne、Opening、Approach 分阶段制作。EntryPrint 和 OpeningVoices 产生导入源，ArrivalWalk 和 ArrivalAudio 验证流程与音频。日常游玩直接开地图，无需重跑制作脚本|
|看本机测试证据|Saved/Verification/Arrival|分次日志、时间戳子目录内的画面和 Walk.json。导出录音另在 Saved/BouncedWavFiles|

## 九个顶层目录

|目录|保存内容及使用方式|
|---|---|
|Content|UE 地图、材质、网格、纹理、声音、动画、蓝图和输入。编辑器的 /Game 对应此目录。移动或重命名资源要在内容浏览器操作，检查引用并处理重定向|
|Source|C++、编译目标和模块依赖。WastelandAdventure 下有角色、控制器、游戏模式和组件|
|Config|DefaultEngine 管地图与渲染等，DefaultInput 管输入，DefaultGame 管游戏信息，DefaultEditor 和 DefaultEditorPerProjectUserSettings 管编辑器默认行为。含本地敏感设置，分享前检查|
|Tests|独立制作、构建和验证脚本。BuildEditor.ps1 构建编辑器，Run 系列执行专项验收，Configure 系列可能写入资源，Inspect 系列用于检查|
|Docs|开发规范、架构、阶段验收与关卡报告。先看 Asylum_Opening、Asylum_Gate 和 Asylum_Blockout_Acceptance|
|Binaries|Win64 的模块、调试符号和加载信息。关掉 UE 后可通过工具链重建|
|Intermediate|Build 下的编译中间文件、Generated 反射代码、CachedAssetRegistry、ShaderAutogen、PipInstall、ReimportCache 和 Sandboxes。重建成本高，勿手改生成文件|
|DerivedDataCache|引擎处理网格、纹理、着色器等产生的派生数据。可重新生成，首次加载会变慢。独立的 Zen 缓存可能不在此处|
|Saved|日志、用户设置、自动备份、崩溃记录、音频与截图。Autosaves 可用于恢复，Verification 是验收证据，Config 是本机偏好，不能当作整体缓存清空|

根目录的 WastelandAdventure.uproject 是工程入口。README.md 与 AGENTS.md 记录说明和开发约定。.git 是指向共享仓库的工作树文件，.gitattributes 管理 LFS 等规则，.gitignore 规定忽略范围，.vsconfig 描述 VS 工具需求。

## 容易混淆的子目录

- Content/BenRenZaiChang/GateStudy 保存 Lvl_RainNight、Lvl_RongpuRain。Campus 是院区结构，Interior 是病房室内套件和导视，Night 是周家与雨夜，Materials、Textures、Meshes 是共享资源。正式关卡仍复用其中的资源，不能因目录带 Study 而删除。
- Content/Characters/Mannequins 的 Meshes、Rigs、Anims、Materials、Textures 分别保存人偶模型、控制骨架、动画、材质和纹理。Manny 与 Quinn 各有专用资源，Shared 存放共用资源。动画按姿态与运动拆分。
- Content/Input 放 IMC_Default、IMC_MouseLook、Actions 和 Touch。Content/ThirdPerson 放示例图、角色蓝图、动作、蒙太奇和编辑器生成的资源。
- Content/LevelPrototyping 放基础形体、材质和交互模板。Content/Variant_* 与 Source/WastelandAdventure/Variant_* 是官方战斗、平台和横版模板的资产与配套代码，不计入当前游戏已完成功能。
- Content/__ExternalActors__ 和 __ExternalObjects__ 是关卡外置包。哈希子目录由引擎管理。Collections 和 Developers 分别用于资源收藏、个人工作区。
- Source/WastelandAdventure/Components 放生命、体力、受击、近战等组件。Gameplay 放训练场与训练目标，Tests 放编译进模块的自动化测试及观察器。根目录 Tests/GateStudy/Interior 负责室内生成与标识，Tests/RainNight 负责雨夜地图生成和走图。
- Saved/Logs、Crashes、Automation、ShaderDebugInfo 分别记录运行、崩溃、自动化和材质诊断。Saved/Verification/Runtime311 是本机临时便携运行库，后续引擎使用自带 Python 3.13，当前脚本不再需要它，不纳入版本控制。

## 逐级查找所有目录

在工程根执行 `python Tests/ProjectFolders.py`，用浏览器打开 `Saved/Verification/ProjectFolders.html`。页面完全离线。输入关键字可直接查深层目录，取消“只看常用目录”可逐页查看所有哈希包、生成目录和空目录。每行显示相对路径、用途、本层与递归文件数、大小、本层示例和常见后缀。用途由路径归类，不能替代编辑器引用查看器。数量是扫描时快照，运行日志会继续增长。索引不读取文件正文，含本机路径片段和文件名，仅供本机查阅。
