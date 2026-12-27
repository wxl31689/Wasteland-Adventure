# Cedar Hollow GDD V2.0｜D00 现有工程与设计差异审计

2026-12-27（UTC+8） · WastelandAdventure · Windows x64 · **只读审计完成，待人工确认**

**住宅、警局、第一章医院和角色基础可以沿用。** 当前正式路线到旧处置室结束。V2 需要接通的第一处断点在警局接报，第二处在院门调查，第三处在处置室袭击之后。旧版另有九章浓缩原型，能提供线索、空间和节奏参考。仅凭原型无法认定正式九章、敌人或结局已经交付。

| 审核优先级 | 影响 | D00 判断 |
| --- | --- | --- |
| 先定世界观 | 直接影响电话、出勤簿、院门、配音与章节因果 | 美国已确认。V2 的院名、1970 年代实验和男孩来电与现有门楣、1969 年封院告示、工务员转报冲突。需先确定统一年表与来电人 |
| 先保全工程 | 两个工作树的源件和灰盒不同 | 正式三图一致。基准灰盒有两个版本，多组 Blender 源件只在本地。避免用干净检出覆盖现有工作树 |
| 门柱安装完成 | 避免误装或破坏碰撞 | **B01 已装右侧，A03 已装左侧**。柱身中部净距 605.016 cm，较目标宽 5.016 cm。现有门扇静态，不能推定可开合 |
| 先连通玩法 | 取货单与线索必须跨章保留，死亡后能恢复 | 保留现有手势、近战与鞋印调查。新工作集中在交互提交、跨关状态、资源、AI、谜题和演出。建议按原路线先验证压缩切片 |

**阅读顺序**　背景与角色见第 2 节，系统现状见第 3 节，场景与门柱见第 4 节，章节及排期见第 5–6 节。人工决策和证据见第 7 节。

**证据分级**　“现有”表示读到代码、资源、包引用或与当前地图匹配的历史快照。“原型”表示存在其他地图或演示实现。“待建”表示本次搜索范围内未找到可接入的完整实现。“待验”表示运行、画面或数据证据不足。本轮没有新增任何实机通过项。

## 1　依据、范围与工程版本

### 1.1　V2 设计包

两份工作树都没有 `Docs/Design/CedarHollow_GDD_V2/`。直接在内存读取用户提供的 `Downloads/CedarHollow_GDD_V2.zip` 内同名目录，7 项、解压后 25,129 字节，CRC 全部通过。未解压到项目，未安装规则，未执行包内交接提示。报告采用包内建议路径，作为本轮唯一新增文件。

| 已逐份读取 | 核对内容 |
| --- | --- |
| `README.md` | 草案边界、美国背景、B01/A03 交接状态。门柱结论按工程的新证据更新 |
| `01_GDD.md` | 世界观、8 组人物映射、序幕与九章、敌人、八个正式 Boss、三结局、医院尺寸 |
| `02_Systems.md` | 交互、战斗、资源、AI、解谜、演出、音频、资产与七类验收 |
| `03_Roadmap.md` | 13 项任务和依赖、切片范围、地图保护 |
| `design.json` | 严格解析，未见重复键。`version=2.0`、`status=draft`，国家 USA，州为空，1984 和 Cedar Hollow 为提案 |
| `AGENTS.md` | 附件内开发建议。保留工程原规则，未合并或覆盖 |
| `START_CODEX.md` | 核对审计覆盖面。附件中的未来执行要求不构成本轮开发授权 |

**设计数据一致性。** JSON 的 10 个章节对象、9 个敌人对象逐项可在正文查到，敌人引用均可解析，正式 Boss 分布为 B02–B09。路线表 13 个任务的前置项均能按表序解析。**JSON 未包含任务列表**，尽管 README 描述有任务索引。它也没有独立角色、结局条件、谜题解法及 Boss 阶段表。`enemies`、`boss`、`minutes`、`cinematics` 等为显示字符串，含“无”、组合编号等内容。后续如获批，先约定稳定 ID、字段类型、缺省值与版本迁移，再生成项目数据。D00 未导入 UE。

### 1.2　对照的两份工程

| 标记 | 位置与 HEAD | 实际状态 |
| --- | --- | --- |
| F 日常试玩副本 | `F:/levn/game/Projects/WastelandAdventure-UE59` · `feature/phase3-4-1-montage` · `f81bae236c517919ffe9419e743b48dd5c5990d5` | 已有修改和未跟踪目录，含正式地图、序章、医院、原型及美术文件。审计按磁盘实物，不能只查 HEAD |
| M 本机主线 | `%USERPROFILE%/.codex/worktrees/ue59/WastelandAdventure` · `main` · `09c56e4a40c8aeecf3be37a197fbb40e3a75a7ca` | 本地跟踪引用显示 `main...origin/main`。配置、灰盒、测试基线、两份院区测试脚本已有修改，还有未跟踪源件、试装图及报告。未拉取远端 |

- 已读 [项目规则](../../AGENTS.md)、[测试基线](../Development/TestBaseline.md) 及 M 的规则和相关基线。当前规则限制本阶段新增战斗、AI、背包等。后续立项时需明确批准各阶段的范围。D00 不改规则、不提交、不推送。
- `WastelandAdventure.uproject` 关联 5.9，`F:/levn/game/Epic/UE_5.9/Engine/Build/Build.version` 实读 5.9.0 CL 61469031。历史工程记录为 Preview 2。M 下 `Saved/Verification/Art/ART02_1/blender-4.5.3-windows-x64/blender.exe --version` 实读 4.5.3 LTS，构建 67807e1800cc。Cycles、FBX 插件仅引用既有环境记录，未重新渲染。
- 两树共有 73 份 `.cpp`、56 份 `.h`，解码并统一换行后文本一致。F 额外有 `Gameplay/WAZhouInspection.{h,cpp}` 与 `Tests/ZhouReadablesPIETest.cpp`。两份 `*.Target.cs` 的 IncludeOrderVersion 分别为 Unreal5_8 和 Unreal5_9。`DefaultEngine.ini`、`DefaultEditorPerProjectUserSettings.ini` 也存在换行以外的差异。保留本机设置，不在报告中抄录凭据。
- 两树 `Content/BenRenZaiChang` 共有 1,067 个文件，逐文件 SHA-256 一致，F 独有 107 个，M 独有 41 个。F 侧多为旧周家、派出所和房间原型，M 侧多为旧门套件及 ART02 资源。正式场景以地图引用和运行入口判定。

### 1.3　正式入口和灰盒分歧

`Config/DefaultEngine.ini` 第 2–4 行的游戏及编辑器默认图都是住宅。全局 GameMode 仍指向模板蓝图。三张地图有自己的模式引用。下表路径相对 `Content/Maps/`，均为 `.umap`。

| 地图 | 磁盘 SHA-256 | 运行职责与版本判断 |
| --- | --- | --- |
| [住宅](../../Content/Maps/Prologue/Rooms02/L_PR02_MercerHome.umap) | `88a41c9c2d5be75b460514305dfb312d9f535c0b8ca2ab620afb5bcbdbf57367` | `Prologue/Rooms02/L_PR02_MercerHome` · WAPrologueMode，早餐、取单、出门 |
| [警局](../../Content/Maps/Prologue/Rooms02/L_PR02_CedarHollowPD.umap) | `a55ce8942d289119c4e39cf57e94c7320d3e0dc86a7e87a62abb7b84b64a82bb` | `Prologue/Rooms02/L_PR02_CedarHollowPD` · WAPrologueMode，接听、签出、赴院 |
| [第一章](../../Content/Maps/Asylum/L_Asylum_Arrival_01.umap) | `1c15d3d9c8647776726d01d07815927220f69fcc99f00c8cb563f9c8625e6e33` | `Asylum/L_Asylum_Arrival_01` · WAArrivalMode，CH06 正式医院，627 个 Actor 的历史重载快照 |
| `Asylum/L_Asylum_Blockout_01` · F 及 M 的 Git 版本 | `97fb028e818b7a242d4550d8efd0e541123b4ff9c0d6e5c242e8a70cbc90a9f4` | 旧版。F 文件等于 M 的 HEAD/LFS 内容 |
| 同名灰盒 · M 本地工作文件 | `3ec7093cc9e13848368f885c50636c6c5c049714087f0e60353ac77c9da76033` | 与 M 的 `Saved/Verification/WORLD03/ReferenceAudit/Inputs.sha256` 一致。387 个 Actor 快照属于此版。**保留两版供审核，不自动覆盖** |

三张正式地图在 F、M、M 的 HEAD/LFS 实体一致。静态提取三图内 `/Game/` ASCII 路径，去重后住宅 64、警局 57、第一章 384 条，两份工作树中均有对应包。此检查包括可能的自身和编辑器引用，未递归解析全部软引用或运行 Cook。

M 的 `L_CH_GatePreview`、`L_CH_Wall01_Seam_Test` 及 `L_GatePillar_{A02,A03,B01}_Test` 均为分开的试验图。旧九章原型位于 `Content/BenRenZaiChang/GateStudy/Lvl_RainNight.umap`，另有 `Lvl_RongpuRain`。F 额外有 `Lvl_ZhouMorning`、`Lvl_DutyDesk`、`Lvl_ZhouHome_Prologue`、`Lvl_ZhouHome_Plan`。这些地图没有串入上述默认三图流程。

## 2　美国背景与剧情差异

V2 为今后的设计依据。已确认美国背景，英文名、州、机构全名、年代及新增机制保留草案状态。中文可继续用于本地化界面，世界内证物、讲述事实和语音要使用同一套设定。

| 优先项 | 工程证据 | V2 差异与需要联动的内容 |
| --- | --- | --- |
| 实验时间线 | [第一章逻辑](../../Source/WastelandAdventure/RainNight/WAArrivalMode.cpp) 307–321 写“民國七十三年”“榕埔療養院”“封存十五年”。M 的 `ArtSource/Blender/CedarHollow/GateKit.py` 383 制作带 1969 的县级封院告示 | 若采用 1984，倒推封院为 1969，早于 V2 的 1970 年代实验。先定实验启动、事故、停院、报案四个时间点，联改告示、台词、档案、签名、录音与人物年龄。仅改公元纪年仍会矛盾 |
| 医院及辖区 | 同一脚本 331 行为 `CEDAR HOLLOW STATE HOSPITAL`。正式入口 `CH_Entry_Type/Evidence` 可见，旧 `RP_Nameboard` 与两块 `RP_Notice_*` 已隐藏 | 设计稿用 Cedar Hollow Sanitarium。先确定一套院名，或审批新旧名的年代关系。核对州、县、警局管辖、封条签发者、制服和 1980 年代设备。旧 WORLD-01 的 West Virginia 仍为提案 |
| 电话与出勤 | [序章](../../Source/WastelandAdventure/Prologue/WAPrologue.cpp) 618–659 有妻女、16:40 出勤簿、工务员报告后门封条被撕。M 的 `Docs/World/PR03_Prologue.md` 11–16 记录 Tomorrow、Old Hospital、D. Mercer | V2 为男孩在雨夜直接求救。需定是男孩首报还是两次电话，解释后门报告与南门断封的关系。同步值班记录、签出时刻、出发至入夜过渡及证物。保留生日承诺、八根蜡烛和回报空栏 |
| 第一章语言和音轨 | `WAArrivalMode.cpp` 307–389 仍有“傍晚到院”“明川”“派出所”“榕埔派出所”“周明川”。[调查手记](../../Source/WastelandAdventure/RainNight/WAArrivalInvestigation.cpp) 239 仍为旧章名。M 的 `Tests/Asylum/OpeningVoices.ps1` 9–11 为普通话临时语音 | 章名对齐《雨夜来客》。`GateStudy/Arrival/Opening/VO_{Report,Call,Answer}` 三包在正式地图可查，对应 `OpeningReport/OpeningCall/OpeningAnswer`。同步重审报案、警员自称与门后回应，保留未揭晓者身份。未听审或替换音频 |
| 院内标识和植被 | 历史快照中 `Campus_{Clinic,Treatment,Duty,Works,Basement}_Letters_Detail`、`Opening_Waiting_Letters_Detail` 等仍显示。入口旧字牌已有一部分隐藏。代码使用“榕樹”和 `bAtBanyan` | 逐块读门牌、护理表、工务标识、日期、量制与档案，区分可见字面和隐藏残件。旧 WORLD-01 建议橡树，V2 未锁树种。树心、鞋印与分岔保留。未凭 Actor 名推断每张贴图实际文字 |
| 研究、袭击、结局 | [旧原型](../../Source/WastelandAdventure/RainNight/WARainNight.cpp) 40–83、372–377、506–510 有 012 转送单、沈署名、谢文生和借身、死亡、入狱三条尾声。现行触盘后跌倒切黑 | V2 需要 Project Presence、十二名参与者、Ward 接入装置、意识侵蚀与新三结局。保留三响、凌晨三点、空椅、广播与中止证据。明确怪物来自虚构实验异常，避免以精神疾病解释暴力。重审旧稿中已指定责任人的段落 |

### 人物差异须逐人确认

对照 M 的 `Docs/World/CedarHollow_CharacterMapping.md` 11–27、`CedarHollow_WorldDesign.md` 与 V2 `01_GDD.md`。左两栏代表既有资料，不能据姓名推断模型已经完成。

| 旧称 | WORLD-01 | V2 提案 | 迁移风险 |
| --- | --- | --- | --- |
| 周明川 | Daniel Mercer | Daniel Mercer，31 岁 | 可沿用 D. Mercer 签名，仍需统一证件、出勤簿、对白、制服和自称 |
| 素娟 | Margaret Mercer | Sarah Mercer | 保留取单和家庭关系。旧 `Rooms02/Scripts/Render.py` 还有 Margaret 机位名，先查对玩家可见内容 |
| 宜真 | Emily Mercer | Emily Mercer，8 岁 | 保留生日蜡烛、取货单和孩子笔迹。生日当天的年龄口径要与证物一致 |
| 沈敬和 | Arthur Bennett | Dr. Elias Ward | 旧版受养子控制，V2 院长主动维持实验。核定研究责任、袭击者与 C08 对峙动机 |
| 阿生 | Ben | Noah | V2 在 C07 揭晓身份。旧稿关联谢文生 Benjamin Hayes、养父和前院长 Richard Whitmore。V2 未给出完整对应，不能把多个角色一键合并或提前泄露 |
| 吴春枝 | Evelyn Miller | Helen Brooks | 对照护理交班记录、命令、签名、封锁与放行条件 |
| 林进福 | Frank Dawson | Frank Miller | 与旧护理员的姓氏交叉，按人物 ID 迁移工务台词、广播和日志 |
| 陈阿嬷 | Martha Collins | Mrs. Evelyn Hayes | 从住院者改成访客。核对等待对象与探视证，不据 Hayes 姓氏推断亲属关系 |

**保留层级。** `BenRenZaiChang`、`Rongpu`、`Zhou`、`RP_*` 等内部包名、Actor 标签及类名可保留。后续先列玩家可见文本、文字网格、贴图、语音、字幕和剧情条件的绑定，再逐项获批处理。V2 的 P00 地点、路线图和 JSON 仍写“周家”，暂按主角住宅映射，待 D01 决定显示用名。

## 3　角色、战斗、交互与底层系统

下列源码路径以 [Source/WastelandAdventure](../../Source/WastelandAdventure) 为根。读取了 F 33 份、M 31 份非模板、非测试的 `.h/.cpp`。另核对模板目录、测试、项目模块、蓝图包名称及引用。未在 UE 中逐图打开蓝图，以下“未找到”限于这一范围。

| 系统 | 可复用实现 | V2 缺口与接入边界 |
| --- | --- | --- |
| 住宅和警局 | `AWAPrologueMode` 生成独立 `AWAProloguePlayer : ACharacter`。`WAPrologue.cpp` 75–127、548–583 使用眼位相机、WASD 轮询与 E/Q 绑定 | 与医院角色分开。V2 为第三人称生存恐怖，需确认探索默认视角、第一人称近看和可切换范围。保留近景手势，不直接给序章复制一套战斗状态 |
| 医院玩家 | `AWAArrivalMode → AWACampusMode → AWARainMode`。`WARainNight.cpp` 143–211 指向 `/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter` 及控制器。默认第一人称，V 切换。第一章关闭训练靶 | [角色](../../Source/WastelandAdventure/WastelandAdventureCharacter.cpp) 35–41、116–151、239–331 与 `WastelandAdventurePlayerController.cpp` 78–88 支持 Enhanced Input、移动、转向、跳跃、左 Shift 冲刺、左 Ctrl 闪避和鼠标左键近战。需统一镜头、瞄准、战斗与调查输入优先级 |
| 生命与体力 | `Components/WAHealthComponent.cpp` 47–101 扣血、治疗、死亡、重置、AnyDamage 转接。`WAStaminaComponent.cpp` 49–177 支付、消耗、延迟恢复、冲刺和闪避互斥 | 复用唯一扣血与体力入口。新增医疗物品、使用中断、枪械消耗。既有训练参数不能直接给出 V2 难度 |
| 基础近战 | [WACombatComponent.cpp](../../Source/WastelandAdventure/Components/WACombatComponent.cpp) 101–182、314–342 受理时扣体力与冷却，`AttackHitCheck` 通知控制单次扫掠，遮挡复核后 ApplyDamage。角色蓝图包引用 `AM_Player_BasicAttack/HitReact/Death` | 复用出招、取消与防重复结算。补警棍握持、武器切换、左轮、霰弹枪、信号枪、瞄准、装填、弹药下限、射线命中与伤害反馈。潜行和绕敌路径需设计 |
| 受击、死亡、重试 | `UWAHitFeedbackComponent` 受击中断。`UWAPlayerLifeComponent` 19–71 保存出生变换，支持 `SetRespawnPoint`、定时传送、重置生命体力及释放输入 | 现有原地关卡内复活没有恢复关卡谜题、AI、Boss、库存和演出。需统一检查点快照、存档版本与读取失败回退 |
| 物品与近看 | `WAPrologue.cpp` 183–272、326–548 的 At、Use、BeginAction、FinishAction 处理水平距离、垂向、朝向、去重、近看和恢复。`UWAInteractionHand` 提供骨骼网格与形态键。第一章触盘用 FP08，序章显式绑定 FP09 | 住宅门离开范围 158 cm，物件 190 cm，当前 At 无统一视线检测。按物品写死的曲线无法自动适配新门把。保留现有变形和镜头，补通用检测、对位、接触提交、异常退出及左右手目标 |
| 线索与解谜 | `WAArrivalInvestigation.cpp` 18–35、70–193 有轨迹点、0.35 秒聚焦、手电方向、可视性射线、E 调查、J 回看和 1/2/3 选方向。封纸、湿鞋印、转向、西翼、门后回应五类。F 独有 `AWAZhouInspection` 78–197 可参考翻页和遮挡 | 鞋印合批，调查点另存坐标。当前推理可跳过。保留错误反馈与回看，补 PuzzleID、前置条件、可用/进行/解出、线索、一次性奖励、重置策略和读档。F 专有旧类不能直接当成 M 依赖 |
| 剧情与资源 | `WAPrologue.cpp` 165、538–563 通过 `CarrySlip` 选项把取货单带入警局。赴院时选项为空。第一章 Stage 和 Observations 归该局模式管理 | **纸单状态在警局到医院处中断**，影响 C07 和结局。未找到正式背包、弹药、任务物品保护、通用 SaveGame 或持久剧情服务。需跨图保留证据与已提交交互，关键道具独立于容量 |
| AI 和导航 | `WastelandAdventure.Build.cs` 11–24 已有 AIModule、StateTreeModule、GameplayStateTreeModule。`Variant_Combat/AI` 是模板，`AWATrainingArena/Target` 是训练对象 | 第一章重载清单仅见 AbstractNavData，未见 NavMeshBoundsVolume、RecastNavMesh 或敌方角色。未找到医院敌人、感知追击、正式 Boss。建议先评估已有 StateTree 与 AI Perception，单选框架，实测门洞、楼梯和绕行 |
| 演出与音频 | `WAArrivalMode.cpp` 73–83、126–168、236–248、347–428 已有程序声、标签播音、托盘三响、切镜、倒地和淡出。F 有旧 `LS_ZhouHome_ReturnCutaway`、`LS_ZhouHome_PlanReturn` | 正式三图未找到 V2 Sequencer 绑定。补正常播放与跳过共用一次性剧情提交、恢复视角和输入、字幕、脚步、铃、广播、门轴与静默。须分别验证可听声音和 AI 噪声事件 |

**需要保护的行为。** `WAArrivalMode.cpp` 170–207、250–280 允许玩家越过 Y = −6100 后直接进阶段 1，进入西翼即进阶段 2，未强制查看封条、答对方向或复电。按 E 喊话后，响应声和 `TreatmentDoor` 横移由时序驱动。第 5 阶段触盘倒地，阶段 6 可按 E 重载第一章。改成 V2 的门卫钥匙、封条、三分区配电和追逐时，应先决定哪些是必经条件，给已越界或从检查点恢复的玩家留回路。不可只换任务文字。

## 4　医院、Blender 源件与 UE 资产

### 4.1　保护平面和故事锚点

沿用 [WORLD03 原始审计](../World/WORLD03_ReferenceAudit.md) 44–51、86–105 行。以 M 的 `WORLD03/ReferenceAudit/Blockout.json` 与 F 的 `Hospital06/UE_20261226_182107/Reloaded.json` 作一对一比对。按标签匹配，并对重名树木取剩余项中位置、旋转、缩放最大分量差最小者。原 `Campus/` 135 项、`Trees` 162 项全部能对应，最大分量差小于 0.000001。新增 Campus 外饰 19 项。该结果只说明变换保持，仍须区分可见性、网格替换和碰撞变化。没有把基准灰盒的结论套到 F 旧版灰盒。

| 尺寸约束，单位 m | 既有定位 | 保护重点 |
| --- | --- | --- |
| 院区 180 × 140 | X ±90、Y ±70。东 +X，北 +Y，树池 XY 为原点 | 南门 Y = −62，正式 PlayerStart (0, −68.4, 1.03)，M 审计灰盒出生点 Y = −66.3。保留 2.1 m 差 |
| 中庭 48 × 38 | X ±24、Y ±19 | 树池、两翼分流、鞋印和树心半径 13.9 m 的事件 |
| 西翼 42 × 18 | X −66…−24、Y ±9。西连廊向北接主楼 | 门诊、候诊、处置室。进翼条件 X < −23.90 且绝对 Y < 9.20 |
| 东翼 46 × 24 | X 24…70、Y ±12。地下入口 X 32.9…41.2、Y 4.01…7.99 | 工务、下行梯与转运路线。地下标高 −3.60。冷藏室和升降机仅为待定需求 |
| 北主楼 72 × 34 | X ±36、Y 19…53。中央梯口 X 9.4…17.4、Y 29…33 | 层距 3.60，六层轮廓保留，一二层开放。三至六层外壳不扩建。第七层须为独立异常空间 |

已核对第一章关键 Actor，以下单位 cm。`TreatmentDoor` 在 (−4360, −253, 110)，BlockAll，沿 +X 平移 204。`ArrivalTray` 在 (−4459, −631, 98.875)，NoCollision。`HallStarter` 在 (−4040, 0, 280)。三组 Opening 语音标签均在 (−4360, −260, 152)。保护这六个标签、问门区、托盘近看与地面通路。批次网格的原点不能直接当作房间中心或新触发位置。

### 4.2　院门实物与验收边界

**面朝 +Y 入院，画面从左到右为 +X → −X。** 依据静态包名、`CedarReloaded.json` 与 CH06 最终重载快照逐项匹配。四个 Actor 的完整记录前后一致。全部世界旋转 (0,0,0)，缩放 (1,1,1)，主网格可见。网格以 `/Game/BenRenZaiChang/CedarHollow/Gate/` 为根。

| 玩家视野 | Actor 标签 / 快照对象号 | 世界位置 cm | 网格 | 组件碰撞 |
| --- | --- | --- | --- | --- |
| 左柱 | `RP_GatePillar_B` / StaticMeshActor_461 | (+348, −6200, 0) | `GameReady_A03/SM_CH_GatePillar_A03` | NoCollision，保留的场地阻挡须单独核对 |
| 左扇 | `RP_IronGate_R` / StaticMeshActor_462 | (+302, −6232, 0) | `Meshes/SM_CH_LeafA` | NoCollision |
| 右扇 | `RP_IronGate_L` / StaticMeshActor_460 | (−302, −6232, 0) | `Meshes/SM_CH_LeafB` | NoCollision |
| 右柱 | `RP_GatePillar_A` / StaticMeshActor_459 | (−348, −6200, 0) | `GameReady_B01/SM_CH_GatePillar_B01` | BlockAll，QueryAndPhysics，阻挡 Pawn，overlaps 关闭 |

- **B01 已完成正式安装，保留原位。** M 的 `Docs/World/WORLD03_3_B01_Arrival_Install.md` 记录 B01 外包 104.210 × 121.699 × 382 cm、44,426 三角面、LOD0 和六盒简碰。该阶段左柱仍为旧件。后续 [SC05](../World/SC05_SceneDelivery.md) 才装入 A03 与新版门扇，[CH06](../World/WORLD06_Hospital.md) 保持这四项。当前材质为右 `MI_CH_B01`、左 `MI_CH_A03E`。`B01_Fasteners` 组件仍存在，已隐藏且无碰撞。
- **阻挡不能只看柱网格。** `Campus_Ground_Lime → SM_CH_W01_Return` 和 `Campus_Ground_Stone → SM_CH_Arrival_Stone_B01` 保持 BlockAll。两侧 10 个 W01 墙段已有历史检测。A03 的显示网格不产生碰撞，需另测玩家到柱脚、转角、接缝的胶囊阻挡与门中线净宽。不能以柱距直接签认玩家通行宽度。
- **门扇运动待建。** 两片为半开外观，现有交互调查封条。检索到实际移动的是西翼处置室门。旧 `SM_Rongpu_IronGate_*` 铰套 Y = −6240 与 Actor Y = −6232 相差 8 cm。历史转角采样针对旧网格。当前已经使用 LeafA/B 与单独 Mounts、Chain、Padlock，旧偏差、旧极限角不能作为新版运动结论。未来需重测活动件、铰链中心、全程碰撞与可逆开合。

**结构洞口。** 目标只计永久柱身内立面 600 cm。以下从 [SC05 截面数据](../../Saved/Verification/Scenes05/CedarKit.json) 读取，在 Y = −6201 cm 按 X 左减右。四件变换、网格和当时历史记录一致。没有重新跑几何导出。

| Z cm | 部位 | 间距 cm | 相对 600 cm |
| ---: | --- | ---: | ---: |
| 20.25 | 基脚 | 602.080 | 装饰，不参与 |
| 70.25 | 基脚上方 | 605.519 | +5.519 |
| 160.25 | 柱身中部 | 605.016 | +5.016 |
| 257.25 | 柱身上部 | 605.204 | +5.204 |
| 278.25 | 局部破损 | 605.367 | +5.367 |
| 303.25 | 帽下柱身 | 605.325 | +5.325 |
| 320.25 | 帽座 | 596.923 | 装饰，不参与 |
| 370.25 | 帽石 | 600.015 | 装饰，不参与 |

中部 X 左 +305.016、右 −300.000，主要差值在左侧结构面。另两条 Y = −6212、−6190 的中部间距为 605.288、605.096 cm，门轴线 Y = −6232 在右侧退位处为 615.414 cm。不同纵深不能混算。旧版 610/596/585 cm 及单装 B01 阶段的 605 cm 各有自己的网格版本。**当前柱身没有达到精确 600 cm。** 建议先决定测量基准、容差及是否允许独立补面样件，冻结两柱、地面和轴心。本轮不校正、不重新安装。

### 4.3　资产复用和缺口

Blender 路径相对 `ArtSource/Blender/`。UE 目录相对 `Content/BenRenZaiChang/CedarHollow/`。F 有 10 份、M 有 29 份 `.blend`，共同的 10 份字节一致。文件存在不代表已完成拓扑、授权或性能验收。

| 组别 | 源件与 UE 实物 | 保留与待做 |
| --- | --- | --- |
| 两柱与铁门 | M 的 `CedarHollow/Review_A03/SM_CH_GatePillar_A.blend`、`CedarHollow/GameReady_A03/SM_CH_GatePillar_A03.blend`、`CedarHollow/CH_GateKit.blend`。两树都有 `Gate/B01/B01_{High,Game,Collision}.blend`。M 的 `ArtSource/Exports/CedarHollow/` 有独立导出物 | 保留 A03 高模/游戏版、B01 高模/游戏/碰撞分件、门牌及五金。两柱各有 UE 主网格、主材质、实例和 3 贴图。门牌文字与活动件需另审批 |
| 墙面与医院 | M 的 `Architecture/Wall01/W01_{High,Game,Collision}.blend`。两树 `Architecture/Hospital06/CH06_{High,Game,CollisionReference}.blend` 与 `Cinema/CH07_StormCourt.blend` | `Architecture/Wall01` 7 个 SM 包。`Architecture/Hospital06` 20 个 SM 包，含保留五金副本，另有 15 张贴图、5 个 MI、1 个 M。19 个外饰实例无新增碰撞。CH07 是离线审图，不能证明 UE 清晰度或帧率 |
| 住宅、警局与手 | M 的 `Prologue/Morning01/PR01_*.blend`、`Prologue/Rooms02/PR02_*.blend`。两树 `Prologue/Hands08`、`Hands09/FP09_Right.blend`。UE `Prologue/{Morning01,Rooms02,Finish03,Hands08,Hands09}` | 沿用房间、电话、簿册、杯、纸和手部。两代手均有在用路径。没有在正式三图及关联扫描中确认妻女完整人物、男孩、院长或敌人的表演资产。旧测试下载物不能作已交付角色 |
| 院内旧资产 | `Content/BenRenZaiChang/GateStudy/{Campus,Interior,Arrival}` 及 `Arrival`、`GateStudy/Lvl_RainNight` | 可复用房间轮廓、通路、桌椅、门、托盘、旧报告和触发参考。需逐项审查合批文字、可动机关、1980 年代道具、UV/法线、材质、遮挡、LOD、显存和第三方许可 |

**保全风险。** M 的 `git ls-files` 在 `CedarHollow`、`Gate/B01`、`Architecture/Wall01`、`Prologue/Morning01`、`Prologue/Rooms02` 这些 Blender 源目录返回 0 项。当前主线能找到正式 UE 包，但仅从 Git 重新检出无法保证重建上述源件。建议后续先核对备份、归属、授权与 LFS 清单。本轮未暂存、搬移或重新导出。

## 5　序幕与九章的实现条件

下表区分**章节 C01**与下一节的**开发任务 C01**。旧版九章可参考 [RainNight 记录](../RainNight.md) 和 `AWARainWitness` 的阶段表、回环、问答、分支。旧原型包含异地布景和跳转，坐标不可直接迁入正式医院。C02 起均未查到从正式第一章连续进入的 V2 可玩章节。

| 章节与目标时间 | 可复用场所或状态 | V2 所需的玩法、敌人、Boss 和出口 |
| --- | --- | --- |
| P00 明天是我生日 · 15–20 分 | 正式住宅和警局、取单、接电话、签出、出门已有实现 | 无敌人。补男孩来电、电话记录可查、开门与手电教学、警用装备发放和取货单持久化。CG01/02 |
| C01 雨夜来客 · 40–50 分 | 院门→前院→树池→西翼→旧处置室，封纸、鞋印、门后回应、三响与跌倒 | 增门卫钥匙、值班线索、三分区供电及敌人改道。E01/E02、重型畸变看守精英追逃，无正式 Boss。补 Ward 袭击接入、左轮/警棍发放时点及转场。CG03/04 |
| C02 凌晨三点的末班车 · 50–60 分 | 东翼下行、地下南侧膳食与储藏候选区、送餐口及旧原型餐车 | 先查明处置室至异常膳食室的转场，实测冷藏、转运、升降机和掩体净空。送餐记录、编号、餐具推出第十二份，接冷藏密码。E01/E02/E03，B02 膳食管理员用蒸汽阀制造硬直。霰弹枪、工务钥匙、扩容。CG05 |
| C03 地图上没有的第七层 · 50–60 分 | 北楼门厅和中央梯衔接独立异常病区。原型已有一次循环与椅子 | 建教室、粉笔、楼牌、时钟、十二椅和缺号牌的固定推理路径。E01/E04/E05，B03 点名者以真标记破循环。发病区通行证与名单 |
| C04 有人在替你关门 · 45–60 分 | 西侧护理台、北病区、两侧回廊与旧 012 卷宗对照逻辑 | 补隔离病区、三份交班记录、时间、锁位与空白中止申请。E04/E06，Helen 的命令与 B04 闭门人追踪关联，前期仅击退，总控后结束。开锁工具、声音诱饵、总控钥匙 |
| C05 白昼里的巨影 · 50–60 分 | 树池、东翼窗与中庭回路，复用实景视线 | 建正午倒影与夜景差异，四灯辨真、撬棍救 Noah。E02/E07，B05 巨影躲避、破坏四锚、反击。短撬棍与地下权限。CG06 |
| C06 夜班交接 · 60–75 分 | 工务层、地下转运和广播室候选区，旧广播借声事件 | 实测负载、频率、交班顺序和铃响通行窗口。补 Frank、主角回声及实验区。E01/E06/E07/E08，B06 工务监守者经配电暴露弱点。信号枪、核心档案、主楼权限。CG07 |
| C07 等候室 · 40–50 分 | 北楼一层东北探视区、原型斜椅、生日单回收点 | 补异常等候室、十二椅、探视记录、必需与可选遗物分流。E04/E05，B07 守门人虚假出口，归还遗物削弱后短战。Noah 揭晓、字条、最终实验权限。CG08 |
| C08 手术台上的人 · 50–65 分 | 回用同一处置室、门和盘，二楼值班档案区可承接证据 | 补实验室落位、名单、录音、签名、日志和停机授权。E08/E09，B08 Ward 经设备干扰、装置融合、现实意识交替，交付最终控制权限。CG09 |
| C09 本人在場 · 50–70 分 | 北楼内病区候选核心、双通道、三张正式图及原型分支结构 | 重叠家庭、警局、南门与核心，家人声音辨认，主线证据解连。E01/E04/E07/E09 分阶段，B09 在场者重组空间、封锁、追踪与锚点。CG10/11 与三种结局 |

**跨章约束。** C05 撬棍须先取得再用于营救。C02 冷藏室密码、C01 配电答案与线索布置均未定。C07 少可选遗物仍须能过关。C09 的 A 日出、B 缺席、C 本人在場需要显式的证据、遗物和主动选择规则，阈值、互斥优先级与兜底结局待审。不要把旧原型的数字键选择直接当成新版条件。现实、意识、崩溃、日出四态可先比较独立地图、关卡实例与 Data Layers 的加载、状态迁移和显存开销，再选型。

### 敌人、骨骼与 Boss 先决条件

现有模板 AI、训练靶和玩家近战可提供开发参考。没有证据支持将任何 E01–E09、畸变看守或 B02–B09 标为正式完成。先验证三套骨骼的尺寸、重定向、根运动、受击与死亡。资源、冷却、伤害数值须通过试玩确定。

| 骨骼方向 | 首批 | 后续依赖与专测 |
| --- | --- | --- |
| 基础人形 | E01 游荡者，慢追与近战扑击 | E04 回声者要有独立听声调查。E05 拟态者要有可识别伪装破绽。E06 缚行者要能挣脱、死亡解锁。E09 实验残体位移前警示并验证落点 |
| 爬行 | E02 伏地者，低位伏击和快速接近 | E07 裂体者跨人形/爬行，受伤转姿须同步攻击距离、胶囊与导航，不在楼梯、桌下穿墙 |
| 重型 | E03 饥食者，明显前摇的重击 | 畸变看守与 B02 可先评估共骨。E08 重装实验体需局部护甲与弱点判定。B03–B09 的体型、阶段和专用动作逐章另审 |

共享行为需覆盖巡逻、视听调查、追击、攻击、搜索、脱战、返回、受击和死亡。每场 Boss 具备预兆、反制、资源不足时的可行路径、死亡重试及一次性结算。**首个 B02 样板**先在独立空间验证追击 → 重击前摇 → 恢复窗口 → 蒸汽阀硬直 → 反击 → 结束。至少验证阀门可恢复、不能重复奖励、低弹药仍可突破，掩体不会造成永久卡死。

## 6　后续完整任务与依赖（均未启动）

按 `03_Roadmap.md` 保留依赖。建议排期只供审核。任务 `B01` 指膳食管理员样板，角色编号 `B02`，与已安装的右柱 `B01` 无关。任务 `CG01` 覆盖一组演出，不能与单个镜头号混用。

| 任务 | 前置 | 最小交付和验收门槛 |
| --- | --- | --- |
| D00 只读审计 | 无 | 本报告，待人工审核 |
| D01 美国背景与范围冻结 | D00 | 确认姓名、地点、时期、院名、实验因果、章节和切片边界，形成迁移词表和保护清单 |
| I01 统一交互检测 | D01 | 距离、朝向、遮挡、提示、状态优先级与按键去重。验证远距、隔墙和重复输入拒绝 |
| I02 木门动画样板 | I01 | 在独立地图验证对位、握把、门扇、音效、取消、恢复输入与 PIE 接触画面 |
| C01 生存战斗 | D01 | 复用 HP、体力、近战。校验左轮、警棍、霰弹枪、装填与弹药下限，命中/未命中、受击、死亡恢复及绕敌可行性 |
| A01 首批 AI | 任务 C01 | E01/E02 后做 E03。校验视听感知、导航、冷却、脱战、死亡和无穿墙 |
| R01 背包、资源、存档 | I01、任务 C01 | 医疗、弹药、容量、任务物品保护、检查点与跨图读档，重复进入不重复发放 |
| P01 通用解谜 | I01、R01 | 钥匙、文件检查、配电与餐盘样板。验证正误路径、回看、重载、奖励一次及无软锁 |
| W01 第一章场景升级 | D01 | 保护双柱、W01 墙体和原路线。先在副本测柱面、轴线、开合、碰撞与 AI 导航。新增操作点需与 I01/P01 协调 |
| CG01 剧情演出任务 | I02、D01 | 开场、抵达、袭击、遇见男孩，正常/跳过均恢复相机和输入，同一事件仅提交一次 |
| B01 膳食管理员样板 | A01、P01 | 完成 B02 阶段、机关、掩体、低资源通关、失败重试与奖励一次 |
| VS01 垂直切片 | 上述全部 | 住宅→警局→院门→中庭→门诊→袭击→膳食室→B02。压缩至 30–60 分钟，实机验证三敌、一 Boss、三类解谜、三武器和四组演出 |
| FULL 逐章交付 | VS01 | 先补足压缩过的 P00–C02，再按 C03–C09 逐章制作，跨章回读、三结局、全图性能、字幕音频、打包与最终回归 |

**建议次序。** D01 后，交互 I01→I02、战斗 C01→A01 和场景 W01 可并行规划。I01 与任务 C01 汇合到 R01，再到 P01，之后与 A01 汇合到 B01。CG01 随 I02 推进。W01 范围只写第一章，但 VS01 还需要**可用的膳食室、蒸汽阀与 Boss 场地**，应在排期中明确由场景线与 B01 共同交付。正式地图只安排一个写入负责人，独立验证后再申请集成。

**首个交互样板建议。** 选独立木门，避免直接改医院铁门或旧处置室门。门框、门扇、把手和铰链分开，站位、手目标、注视点、镜头及枢轴各自独立。由现有角色发起 E 请求，检测后按 Idle → Align → Animate → Commit → Recover → Idle 执行。接触前取消不改变门状态，接触后取消保持一次提交。死亡、离开范围、丢失目标、镜头切换与重复按键都须释放占用。Motion Warping、IK 和 Montage/Notify 是候选，先核实插件、骨骼与可用动作。缺动画须记录，禁止拿静帧当接触验收。

**演出范围。** `02_Systems.md` 列 CG01 早餐、02 求救、03 抵达、04 袭击、05 遇见男孩、06 巨影、07 地下真相、08 身份揭晓、09 对峙、10 崩溃、11 结局。切片前五段与“四组”的映射待定，可将早餐与求救合为一组。完整流程各章分钟数求和为 450–570 分钟（7 小时 30 分至 9 小时 30 分），与 8–12 小时总目标仅部分重合。需明确探索、支线和失败重试是否计入。以上均为设计目标。

## 7　核对记录与证据边界

### 本轮实际执行

2026-12-27，Windows x64，PowerShell、Git、Python 3.13.0。仅 T0/T1，日志摘要内联，未另建脚本或测试基线文件。两树 HEAD 见第 1.2 节。表中列只读命令或内存脚本的核对方法。

| 编号 | 命令或步骤 | 结果 |
| --- | --- | --- |
| D00-01 · T0 | `git rev-parse HEAD`、`git status --short --branch`，双树启用 `GIT_OPTIONAL_LOCKS=0`。读取 `Engine/Build/Build.version` 与 Blender 版本 | 两树非干净状态。最初受限环境的 LFS 子进程报 0xC0000022，Blender 版本查询返回 −1073741790，改在获准的只读环境中重查，得到第 1 节结果 |
| D00-02 · T1 | `python -B -X utf8 -`，ZipFile.testzip、全部成员 UTF-8 解码、JSON 重复键检查、正文章节字段和敌人表逐项匹配，按任务顺序检查依赖 | 7 个成员、10 条章节、9 名敌人、8 个正式 Boss 编号、13 项任务。读取与结构检查成功。任务索引、时长和切片差异见前文 |
| D00-03 · T0 | `git ls-files`、`git show :<路径>`、`git show HEAD:<路径>`，核对 M 的 LFS SHA-256、公共对象库实体和磁盘文件 | 3 张正式图、2 根柱、2 扇门共 7 项一致。第 8 项灰盒的对象与指针一致，工作文件不同。另查出本地未入库源件 |
| D00-04 · T0/T1 | `hashlib.file_digest`、`json.loads`，比对磁盘、两次 Actor 快照、正式包字符串、SC05/CH06 清单以及 FP08/FP09 交付文件 | SC05 门套件 45/45、CH06 输出 90/90、FP09 输出 23/23 匹配。FP08 仅 33/36 仍匹配，序章头文件、实现、VisualWalk.py 已更新。CH06 输入表 331 项在 F 直接匹配 326 项，2 项在 M 找到匹配，另 3 项为后续地图、基线和脚本变化 |
| D00-05 · T1 | 对照源文件行、配置键、正式地图、独立场景、归档的运行记录及代码测试入口 | 结论见第 2–6 节。只读搜索未发现正式枪械、库存、存档、通用谜题、完整 AI/Boss 或 V2 演出交付证据。不能排除未绑定、改名或未提供的资源 |
| D00-06 · T0/T1 | 报告写入前后按附录算法对照两树，核验报告的输入指纹、章节、敌人、Boss、任务、相对链接和表格格式 | 20 组共 3,459 个文件条目，前后摘要全部一致。两树 HEAD 不变。报告内 25 处相对链接均可在本机解析，部分指向不随 Git 下发的 Saved 记录。本轮仅 F 新增 `Docs/Design/V2_D00_Audit.md` |

补充查表时曾用正斜杠查找 Windows 反斜杠键，产生 KeyError。按清单原键重新核对后，`ArtReference/CedarHollow/Reference_01_Hospital_Gate.png` 和 `Saved/Verification/PR04/Tools.log` 在 M 均匹配。读取与比对采用内存脚本，不调用关卡构建、导入或保存脚本。

### 历史测试复用

仅复用可核对的静态信息与历史证据。没有把以下结果登记为本次 UE 通过。

| 历史记录 | 适用范围与限制 |
| --- | --- |
| [阶段 3.6](../Phase3_6Acceptance.md)、[UE 迁移](../UE59Migration.md) | 前者是 UE 5.8.4，后者记录 5.9 CL 60738873 的 25 项。现为 CL 61469031。可定位覆盖项，不沿用战斗通过结论。入口 `Tests/RunPhase3Acceptance.ps1` 和 `Source/WastelandAdventure/Tests` 下的移动、体力、近战、命中帧与集成用例 |
| M · CH01-INV-03/06 · 2026-12-23 | `Docs/Asylum_Investigation.md`、`Tests/Asylum/ArrivalInvestigation.py`。初轮 28 个状态，修正按键后方向专项 12 个。未单独搭墙验证遮挡，后续正式地图已更新 |
| M · CH-B01-IN · 2026-12-23，F · SC05-04 · 2026-12-26 | 安装与换装按时序区分。[SC05 历史实测](../../Saved/Verification/Scenes05/Play_20261226_081633/Play.json) 保存 66 条墙体射线、玩家停位和通过院门。其地图为 BB093D27…，已由 CH06 替代。仅沿用四个 Actor 一致的结构记录 |
| F · CH06 · 2026-12-26 | [627 项重载快照](../../Saved/Verification/Hospital06/UE_20261226_182107/Reloaded.json)、[路线](../../Saved/Verification/Hospital06/UE_20261226_182107/Walk.json)。地图摘要等于当前第一章，模式 WAArrivalMode、角色 BP_ThirdPersonCharacter_C，阶段 0→1→2→2，抵达旧处置室门前。未覆盖 V2 事件 |
| F · FP08-03、FP09-03/04 · 2026-12-26 至 27 | [FP08](../World/FP08_Hands.md) 记录切视角、触盘和结尾。[FP09](../World/FP09_Grip.md) 与 [运行记录](../../Saved/Verification/Hands09/Play_20261227_012550/Play.json) 记录住宅和警局 16 个状态，离线重放 944 个姿态。该范围不含任意门把、全身接触与连续碰撞 |
| F · CH06/FP09 启动日志 | `Saved/Verification/Hospital06/Finish01.log` 和 `Hands09/Play01.log` 各含 13 条 `LogAutomationTest: Error: Condition failed`。两份日志分开计数，未归因、未修复。不据此宣布全项目通过 |

### 本轮未执行

未启动 UE5 或 PIE，未干预现有试玩窗口，未构建、开图、改蓝图、运行建图脚本、重新安装门柱、改动代码配置与剧情、打开或保存模型、烘焙、导入、录音、打包、压测或 Git 发布。未做新的实机截图、资源许可法律判断、门轴扫掠、第三人称接触、AI 可达性及性能验收。历史几何与地图引用只能回答当前可见证据覆盖的问题。

### 待人工验收

1. 是否以 M 当前灰盒 `3ec7093c…` 作为 WORLD-03 测量基准，继续以正式第一章 `1c15d3d9…` 作为交付图。未入库的 Blender 源件如何保全。
2. 决定州、年份、机构名、封院日期、男孩来电和人物身份。尤其要解决 1969 年封院早于 1970 年代实验的问题。
3. 确认第三人称探索与近景手部方案、C01 强制和可选线索、左轮及警棍发放时点、取货单跨章和三结局条件。
4. 确认 600 cm 柱身差值的处置原则与是否确需动态铁门，保留已装双柱。确认膳食室候选区、冷藏与升降机落位的后续测量范围。
5. 统一整作时长与切片演出分组，确认后续任务授权边界。本报告不代表 D01、I01 或其他制作阶段已获批准。

## 附录　输入指纹与复核方式

设计包 `C:/Users/巫晓龙/Downloads/CedarHollow_GDD_V2.zip` 的 SHA-256 为 `b2c82153352c9b4d2a09011049697ebb767a5c30b8bda3cda3276fea7d70f2ff`。以下为原始字节的 SHA-256，历史证据相对 F 的 `Saved/Verification/`，M 另标。

| 文件 | SHA-256 |
| --- | --- |
| `01_GDD.md` | `1b1f60dcb5f60e1a3a8fc622d367df71da60502ba9ebf4f7e28b02697fd5a9a2` |
| `02_Systems.md` | `0bf39e5de0f9bdf65ccab599e9017824b88338fc3c61685549df4006b28aed1e` |
| `03_Roadmap.md` | `6a68bcaddf614d3802118f4f882f437a8c6f6f24cb29332de9e90908ede2ebb1` |
| 包内 `AGENTS.md` | `5bf8273e3be5363f6412e2f689065aa99474cd69c1a45d5fb0d20cb0e05126e1` |
| `README.md` | `4909682f50d293f0fd475972a3e6666aa34ee93eabefb21bd92bab6f698867e5` |
| `START_CODEX.md` | `f2d2d3d7b50193b6be256051c316661d25f5d63953dbf5cae34de5638159e2b9` |
| `design.json` | `d38fb999f29b4dbb325f2ba046d94e2ce7439b990faeac95a3a26ceebaf214e0` |
| M · `WORLD03/ReferenceAudit/Blockout.json` | `8be5391da6a5860dd5caf304d880682aa835b5e48d39ccfd49e2122ea3533875` |
| `Scenes05/CedarKit.json` | `999ded746363654018cf8963b30e78f7ecd918693145caaee44a266a4adec6c7` |
| `Hospital06/InputSHA.json` | `86cf5ffadf9760f061e59b1224b74eaefafc8e5961530d361d11f74ada45fc3b` |
| `Hospital06/Delivery.json` | `204d0f62d94625475b04f9323b49bbc16bdef13648902c8bad7fe76a3b365831` |
| `Hospital06/UE_20261226_182107/Reloaded.json` | `ba44d503f2e63a5fdd0be2f238e87278248abe2cca816c0d30dae0762f89f989` |
| `Hands09/Delivery.json` | `cc25928115338046e8afe32ee5fc44e1ee9811e91cf9882e7f6760cd6318e4c1` |
| `SM_CH_GatePillar_A03.uasset` | `8263b679d77a8f44cb868b2cab7ddd62e16884615011f74b29288941ff1741cc` |
| `SM_CH_GatePillar_B01.uasset` | `2c875ff7ed3a85b53bcf4f969fb741e22cccaa36652a04552ce7e7632ff1211d` |

**受保护目录快照。** 各组按 Windows Python `sorted(Path)` 排序，由工程根相对路径（斜杠分隔）、制表符、原文件 SHA-256 小写十六进制、LF 组成 UTF-8 行，依序送入同一 SHA-256。只排除本报告 `Docs/Design/V2_D00_Audit.md`。不含运行中的 Saved、Intermediate、Binaries、缓存及 Git 元数据。

| 工作树 | 路径 | 文件数 | 组 SHA-256 |
| --- | --- | ---: | --- |
| F | `Source` | 135 | `3cbb8517e130896d1cac9a2b04f08eeb6b4b8844fc5d44954a1a57e17aa7b789` |
| F | `Content/Maps` | 4 | `ceb4957a1d4cb60c84f548ec44cc1a47eb92b60a0e6376fde19dfbf1625ba87b` |
| F | `Content/BenRenZaiChang` | 1174 | `b83ef6756c784aa5b9c01957d0a14bfa19e853dd136de7d3941a54ff3bf01eff` |
| F | `Content/ThirdPerson` | 37 | `90d9278cef011e0bfca3f24779a0f7952c081ea14e3449a792dfd6977dcb7b29` |
| F | `ArtSource` | 131 | `a9f7b06f5a2083b2f7da23d837ca0f0e90e68d3e284f5d14eb39f12424c273bb` |
| F | `Config` | 5 | `c8e51cc5a81933f5700049b5ef2317641c820134a2be0ea4201be7adc8d15111` |
| F | `Tests` | 36 | `10d6a8433823558aee4768e86a30ad7fa33b52bf48a5408ec06e7b4824c709d3` |
| F | `Docs` | 58 | `f58a76bddc9013141ddb4b5a0112c148f1bc4d43f60fbe4a5a86dc6da8a3a5f8` |
| F | `AGENTS.md` | 1 | `996baf1d05ee0b489e1023535ddcaedf3ca9cb4961228adf696df72b06d30c05` |
| F | `WastelandAdventure.uproject` | 1 | `ee8a0412f0b446ec87e39bff1ae5c10e5d30ee55b8f18883765d3fb669f12292` |
| M | `Source` | 132 | `5c1b07dd54a67bff7f9bc0d9930c01278ce19d793dea457067762d8588fb95ef` |
| M | `Content/Maps` | 9 | `31985b6b7dbb710d8b6b3eb70ea8d991c4d1c1ca65d8bc87fe58d9a7febb32d2` |
| M | `Content/BenRenZaiChang` | 1108 | `97fa0d070d3962457c7ea95e8589a8c2c47c7276f33574c41ca693d30574e710` |
| M | `Content/ThirdPerson` | 37 | `90d9278cef011e0bfca3f24779a0f7952c081ea14e3449a792dfd6977dcb7b29` |
| M | `ArtSource` | 439 | `72bb7d5a8da6ffabaac3d76b9a1b05823c526e0cfcfbdd530ba41d237cd07180` |
| M | `Config` | 5 | `bc0d9298b382f910a74d35fcccdf3a4c7ff2dc466672dcf5a0000213c6de78b4` |
| M | `Tests` | 61 | `f75a51b0abd58ba0f861b1eba43790672f11d61b59dbe9bf9cc526d1f316ddf4` |
| M | `Docs` | 84 | `9bbf525ba931b160ea9d1b5b18057ac166d186bcaff0e39965a3163be81e469e` |
| M | `AGENTS.md` | 1 | `92438f8c709a1992f992914db80a922cfda51e83c6af3fbb3cc98534af51295b` |
| M | `WastelandAdventure.uproject` | 1 | `ee8a0412f0b446ec87e39bff1ae5c10e5d30ee55b8f18883765d3fb669f12292` |
