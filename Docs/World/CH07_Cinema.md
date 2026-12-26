# Cedar Hollow · 雨后前院

2026-12-26　[打开本地审图页](../../ArtSource/Blender/Architecture/Hospital06/Cinema/Review.html)　·　[Blender 场景](../../ArtSource/Blender/Architecture/Hospital06/Cinema/CH07_StormCourt.blend)　·　[16 位主图](../../ArtSource/Blender/Architecture/Hospital06/Cinema/Renders/Hero/master.png)　·　[多层 EXR](../../ArtSource/Blender/Architecture/Hospital06/Cinema/Renders/Hero/master.exr)

![南侧前院 Cycles 渲染](../../ArtSource/Blender/Architecture/Hospital06/Cinema/Renders/Hero/master.png)

## 查看和调整

用浏览器打开本地 Review.html。「同机位对比」可拖动分割线，左边为上次 CH06 正面审图，右边为这次同机位渲染。「砖石局部」可点击 1:1 查看窗框、灰缝和石材边缘。两版同时改变了布景、材质、光照和采样，不能把差异全部归因于分辨率。

在 Blender 4.5.3 LTS 打开场景。默认相机 01 面向钟楼。数字键盘 0 切换相机视角，F12 渲染。主图色彩管理采用 sRGB 显示、AgX、Medium High Contrast 和 +0.18 EV。合成器从 Mist 取远近权重，加入少量蓝灰空气色，再通过 Color Balance 分离暖光和冷影，最后限制高亮灯罩的光晕。全局没有叠加模糊或锐化滤镜。15 张原建筑贴图已内嵌，高模副本增加世界空间雨蚀、污渍、微表面和潮湿涂层。庭院树、路灯、积水与室内挡光板只在这份 Blender 场景中使用。

要检查局部，在相机视角按 Ctrl+B 框选，勾选 Crop to Render Region 后按 F12。Ctrl+Alt+B 取消范围。若只要局部成片，先关闭无需检查的多余通道。交付的窗台近景由 detail 脚本将 04 号镜头沿原视线移至树冠之后并修正焦距，使用 7,680 × 4,320 画幅的 37% 至 63% 横向范围和 30% 至 65% 纵向范围。初试镜头受树叶遮挡，已单独留在本机 Obscured 目录。

## 本轮实际执行

| 图像 | 像素 | 采样上限 | 自适应阈值 | 渲染含写盘 |
| --- | --- | --- | --- | --- |
| 预览试片 | 1280 × 672 | 8 | 0.072 | 9.19 秒 |
| 多层试片 | 1600 × 840 | 12 | 0.054 | 23.52 秒 |
| 正式前院 | 3840 × 2016 | 48 | 0.024 | 170.27 秒 |
| [CH06 同机位](../../ArtSource/Blender/Architecture/Hospital06/Cinema/Renders/Matched/south.png) | 2560 × 1520 | 40 | 0.024 | 65.78 秒 |
| [窗台局部](../../ArtSource/Blender/Architecture/Hospital06/Cinema/Renders/Stone/detail.png) | 1997 × 1512 | 48 | 0.018 | 54.25 秒 |

试片来自调光过程中的两个版本，预算和布景不同。计时自渲染调用至输出写完，不计启动 Blender 和加载场景。正式图切为 8 块，CUDA 显存日志峰值约 1,301 MiB，合成时 Blender 内存峰值约 6,386 MiB。使用 1.07 像素宽的 Blackman-Harris 采样滤波、最多五次反弹、法线与反照率辅助的 OpenImageDenoise。主图采样阶段约 104 秒，合并后降噪段约 51 秒。调整色调时直接使用已有 EXR，预览时先用低采样，几何或纹理问题先框选局部，避免重复计算整幅。

[EXR 实际通道表](../../ArtSource/Blender/Architecture/Hospital06/Cinema/Renders/Hero/master.layers.json) 共 24 组、69 个通道，126 个压缩数据块全部解压成功。主色通道为线性半精度，深度和 Cryptomatte 标识保留全精度。Composite.Combined 含合成处理，Court.Combined 可重新调色，Court.Noisy Image 可检查降噪前的细节。另存有漫反射、光泽、直接光、间接光、自发光、环境光、AO、法线、景深距离、雾、采样数及物体和材质遮罩。使用 EXR 时在 Blender 保持相同色彩管理，PNG 已输出为可直接观看的显示色。

[生成脚本](../../ArtSource/Blender/Architecture/Hospital06/Cinema/Scripts) 从给定高模建立新场景，拒绝覆盖已有目标。Render.py 接收场景、新目录与 preview、proof、master、south、clock、detail 或 test 之一。Passes.py 接收已有 EXR 和新目录，使用 Blender 合成器生成九张 1440 × 756 的显示预览。预览中的法线和深度已重映射，技术合成应读取 EXR 原始通道。浏览页交互用 Node 逻辑检查，未做各浏览器全屏适配实测。

## 历史测试复用

CH06 的 90 个原文件摘要逐项匹配。复用建筑尺寸、UV 和地图验收依据。生成前核对 Blender 4.5.3、Cycles CUDA、FBX 和此前的 UE 5.9 环境。输出依据和真实命令见[测试基线](../Development/TestBaseline.md)。

## 本轮未执行

未重建或启动 UE，未改正式地图、碰撞、剧情和运行时材质，未跑 PIE 或回归。此版用于离线审图。游戏内的模糊原因还没有在运行状态下定位。若退出日志出现 Blender 未释放单个内存块的提示，本次各最终渲染进程退出码均为 0，PNG 与 EXR 已实际读回。

## 待人工验收

请在原像素下看砖面、窗台阴影和天色。树叶、植被及室内明暗仍是布景级别。影片色调与路灯亮度未作为游戏实机效果签收。
