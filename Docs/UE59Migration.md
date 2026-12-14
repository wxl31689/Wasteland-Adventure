# UE 5.9 Preview 2 迁移验收

UE 5.9.0 Preview 2（CL 60738873）与 UE 5.8.4 并排安装。以下为最初迁移副本的历史记录，主线合并结果另列。项目关联、构建和验收脚本的默认引擎路径已切换至 5.9。

## 2026-12-15 主线合并

### 范围

合并前的 `main` 为 `60def8d`。候选版本沿用其修复的碰撞资源，合入 `ed8c19d` 的榕埔院区与雨夜、`f81bae2` 的角色基线，以及在迁移副本中已验证的角色组件、训练目标、蓝图、六个动画资源与回归脚本。保留第三人称默认地图。原始 UE 5.8 提交仍可追溯，旧编辑器不再用于主线资源。

工程关联为 `5.9`，游戏和编辑器目标使用 `BuildSettingsVersion.V8` 和 `EngineIncludeOrderVersion.Unreal5_9`。保留本机 5.9 工程已有的引擎内置 ModelContextProtocol 插件声明，未复制本机自动启动服务的设置或 AndroidFileServer 令牌。与原主线相比 `Config` 无差异。

### 验收方法

在独立工作树拉取 LFS 资源后，从纯英文路径运行。首次在中文用户目录构建时，MSVC 在生成预编译头时报告 C1083。原始日志为 `Saved/Verification/EditorBuild-20261215-050336.log`。通过目录联接让编译器从英文路径访问同一工作树后，完成以下验证。

```powershell
git lfs pull
& .\Tests\BuildEditor.ps1
& .\Tests\VerifyFoundation.ps1
& .\Tests\VerifyRepository.ps1
& .\Tests\RunPhase3Acceptance.ps1
```

在编辑器关闭的情况下启动回归脚本。另用独立的 UnrealEditor 进程加载下表地图，依次传入对应的 `-ExecutePythonScript=<脚本绝对路径> -RenderOffscreen -d3d12 -ResX=1440 -ResY=810 -multiprocess -unattended -nop4 -nosplash -nosound -NoLiveCoding`，日志写入 `Saved/Verification`。运行雨夜脚本前先建好 `Saved/Verification/RainNight`。

| 地图 | 脚本 |
| --- | --- |
| `/Game/Maps/Asylum/L_Asylum_Blockout_01` | `Tests/Asylum/Walk.py` |
| `/Game/BenRenZaiChang/GateStudy/Lvl_RainNight` | `Tests/RainNight/Look.py` |

### 实测结果

以下均来自合并工作树下的 `Saved/Verification`。本地原始日志、截图和构建产物不纳入 Git。

- `EditorBuild-20261215-050548.log` 中，UE 5.9.0 Preview 2（CL 60738873）完成 Win64 Development Editor 的 29 个构建步骤，编译、链接及基础配置检查通过。引擎自带 Fab 插件报告 ToolsetRegistry 依赖声明警告。
- `Phase3Complete/Run-20261215-051048-364/RunnerResult.json` 记录 D3D12 / SM6 回归共 25 项全部通过，失败、跳过和测试警告均为 0，编辑器退出码 0。启动阶段仍有 13 条既有 `LogAutomationTest: Error: Condition failed`。其余启动、测试期间和退出阶段的关键错误均为 0。
- 已核对全部 1,424 个 Unreal 二进制文件的原始索引指针、工作树文件 SHA-256 和本地 LFS 对象 SHA-256。
- `Asylum/UE59-20261215-051804.log` 与 `Asylum/Walk.json` 记录角色从南门出发，经过西翼、二楼、病区、东翼和地下层，再回到门外。68 个路点全部通过，截图 17 张。二楼和地下层胶囊中心 Z 分别为 452.1 和 −267.8 cm。跳跃、视角往返切换、训练目标命中与重置均通过，目标生命值为 100 → 80 → 100。进程退出码 0。
- `RainNight/UE59-20261215-052158.log` 与 `RainNight/Look.json` 记录第一人称输入测试。六次采样均通过，灵敏度从 100% 降至 90% 再恢复到 100%。进程退出码 0。

本轮覆盖编辑器构建、图形自动化和上述两张地图的指定路线或操作。未重跑旧版 `Lvl_RongpuRain` 的完整室内路线及雨夜三结局，未验收独立发行包或人工操作手感。UE 首次启动可能在本地 `Config/DefaultEngine.ini` 生成令牌，提交前须排除该值。


## 早期迁移副本验证结果

- 使用现有 VS 2022/MSVC 14.44 和 Windows SDK 10.0.26100.0 完成 Win64 Development Editor 首次 C++ 编译及链接，退出码 0。两个构建目标采用 V8，编辑器目标显式包含 Tests 目录。保留原有 C++ 头文件包含顺序。V8 增量构建只更新目标元数据，沿用完成回归的 DLL。
- 在 D3D12/SM6 的真实编辑器试玩中，角色控制、近战命中、受击、死亡复活、稳定性及体力共 25 项通过。编辑器与验收脚本均正常退出。
- 从磁盘重载 Lvl_ThirdPerson 后，25 个修复过的静态网格全部命中简单碰撞检测。8 次位移测量覆盖行走、斜向移动、冲刺和闪避，角色胶囊未进入被测方块。
- 第一轮游戏用例均执行成功，编辑器首页的联网超时使其中 1 项计为带警告通过。复测仅在验收进程内关闭首页，25 项全部无警告通过。日志保留 13 条既有启动 Condition 记录，测试区间关键错误为 0。

- 已用 V8 构建直接打开 Lvl_ThirdPerson 并成功启动、停止一次试玩。启动日志位于 Saved/Verification/UE59EditorLaunch-V8.log。

## 原始记录

- 首次 C++ 构建位于 Saved/Verification/EditorBuild-20261209-233753.log。V8 最终构建位于 Saved/Verification/EditorBuild-20261210-002714.log。
- 第一轮位于 Saved/Verification/Phase3Complete/Run-20261209-234812-258。
- 最终回归位于 Saved/Verification/Phase3Complete/Run-20261210-001504-786。
- 专项碰撞记录位于 Saved/Verification/UE59Collision.json 和 UE59Collision-001151.log。
