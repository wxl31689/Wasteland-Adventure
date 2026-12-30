# ART15 · 按网格核对三张地图

按 UE 包去重。实例数是改动前地图内的可见放置数，不重复计算新增外观代理。分区中的住宅、警局、医院分别对应 Home、Station、Campus。前后面数是交付网格的三角形数。前批数据来自 ART14 的导出记录。横线表示没有可比的旧面数。

每个资源的原始尺寸、包路径、导出记录和哈希见 [ART14](../ART14/Inventory.json)、[ART15](../../../ArtSource/Blender/Art15/Models/Ledger.json) 和 [本批导入与回读](Release.json)。本表中的保留项没有进行几何重做。

| 静态网格 | 地图 | 实例 | 处理 | 前 → 后 |
| --- | --- | ---: | --- | ---: |
| `Sphere` | 医院 | 1 | 引擎天空 | 960 → 保留 |
| `SM_GateArt_Bracken_Ink_Detail` | 医院 | 1 | 本轮几何 · Ink | 80640 → 80640 |
| `SM_GateArt_Bracken_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina | 12600 → 38730 |
| `SM_GateArt_Erosion_Ink_Detail` | 医院 | 1 | 保留遮罩 | 8715 → 保留 |
| `SM_GateArt_Fittings_Lime_Detail` | 医院 | 1 | 本轮几何 · Lime | 15726 → 46740 |
| `SM_GateArt_Garden_Ink_Detail` | 医院 | 1 | 保留遮罩 | 3456 → 保留 |
| `SM_GateArt_Garden_Lime_Detail` | 医院 | 1 | 本轮几何 · Lime | 416 → 3488 |
| `SM_GateArt_Leaves_Ink_Detail` | 医院 | 1 | 本轮几何 · Ink | 3456 → 2592 |
| `SM_GateArt_Soles_Ink_Detail` | 医院 | 1 | 保留遮罩 | 31500 → 保留 |
| `SM_Arrival_Beam_Lime_Detail` | 医院 | 1 | 本轮几何 · Lime | 108 → 972 |
| `SM_Arrival_Blackout_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina | 36 → 324 |
| `SM_Arrival_Blackout_Wood_Detail` | 医院 | 1 | 本轮几何 · Wood | 252 → 2268 |
| `SM_Arrival_Blind_Iron_Detail` | 医院 | 1 | 本轮几何 · Iron | 98 → 588 |
| `SM_Arrival_Blind_Wood_Detail` | 医院 | 1 | 本轮几何 · Wood | 204 → 1836 |
| `SM_Arrival_Chips_Stone_Detail` | 医院 | 1 | 本轮几何 · Stone | 1728 → 15552 |
| `SM_Arrival_Clip_Iron_Detail` | 医院 | 1 | 本轮几何 · Iron | 952 → 5712 |
| `SM_Arrival_Conduit_Iron_Detail` | 医院 | 1 | 本轮几何 · Iron | 56 → 336 |
| `SM_Arrival_CourtSeams_Ink_Detail` | 医院 | 1 | 保留遮罩 | 996 → 保留 |
| `SM_Arrival_Drained_Rain_Detail` | 医院 | 1 | 保留文字、透光或投影 | 325 → 保留 |
| `SM_Arrival_Drip_Ink_Detail` | 医院 | 1 | 保留遮罩 | 36 → 保留 |
| `SM_Arrival_Edging_Stone_Detail` | 医院 | 1 | 本轮几何 · Stone | 1104 → 9936 |
| `SM_Arrival_Fall_Ink_Detail` | 医院 | 1 | 保留遮罩 | 6600 → 保留 |
| `SM_Arrival_Falling_Nickel_Detail` | 医院 | 1 | 保留动态交互 | 60 → 保留 |
| `SM_Arrival_Fans_Iron_Detail` | 医院 | 1 | 本轮几何 · Iron | 84 → 474 |
| `SM_Arrival_Fans_Wood_Detail` | 医院 | 1 | 本轮几何 · Wood | 108 → 972 |
| `SM_Arrival_Flake_Ink_Detail` | 医院 | 1 | 保留遮罩 | 432 → 保留 |
| `SM_Arrival_Gauze_Cloth_Detail` | 医院 | 1 | 本轮几何 · Cloth | 156 → 1800 |
| `SM_Arrival_Guide_Iron` | 医院 | 1 | 本轮几何 · Iron | 28 → 168 |
| `SM_Arrival_Handrail_Iron_Detail` | 医院 | 1 | 本轮几何 · Iron | 546 → 3276 |
| `SM_Arrival_Handrail_Wood_Detail` | 医院 | 1 | 本轮几何 · Wood | 84 → 504 |
| `SM_Arrival_Inlay_Ink_Detail` | 医院 | 1 | 保留遮罩 | 576 → 保留 |
| `SM_Arrival_Intake_Letters_Detail` | 医院 | 1 | 保留文字、透光或投影 | 4 → 保留 |
| `SM_Arrival_Joint_Ink_Detail` | 医院 | 1 | 保留遮罩 | 756 → 保留 |
| `SM_Arrival_Lantern_Iron_Detail` | 医院 | 1 | 本轮几何 · Iron | 280 → 1680 |
| `SM_Arrival_Lantern_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina | 720 → 6480 |
| `SM_Arrival_Mud_Ink_Detail` | 医院 | 1 | 保留遮罩 | 4680 → 保留 |
| `SM_Arrival_Notes_Cloth_Detail` | 医院 | 1 | 本轮几何 · Cloth | 528 → 8272 |
| `SM_Arrival_Notes_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina | 16 → 96 |
| `SM_Arrival_Order_Letters_Detail` | 医院 | 1 | 保留文字、透光或投影 | 2 → 保留 |
| `SM_Arrival_Order_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel | 12 → 108 |
| `SM_Arrival_Pier_Lime` | 医院 | 1 | 本轮几何 · Lime | 24 → 216 |
| `SM_Arrival_Portico_Lime` | 医院 | 1 | 本轮几何 · Lime | 24 → 216 |
| `SM_Arrival_Print_Ink_Detail` | 医院 | 1 | 保留遮罩 | 4992 → 保留 |
| `SM_Arrival_Procedure_Ceramic_Detail` | 医院 | 1 | 本轮几何 · Ceramic | 2640 → 15840 |
| `SM_Arrival_Procedure_Cloth_Detail` | 医院 | 1 | 本轮几何 · Cloth | 1188 → 18612 |
| `SM_Arrival_Procedure_Contact_Detail` | 医院 | 1 | 保留文字、透光或投影 | 4 → 保留 |
| `SM_Arrival_Procedure_Patina` | 医院 | 1 | 本轮几何 · Patina | 144 → 1296 |
| `SM_Arrival_Procedure_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina | 844 → 7548 |
| `SM_Arrival_Procedure_Steel` | 医院 | 1 | 本轮几何 · Steel | 36 → 324 |
| `SM_Arrival_Procedure_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel | 72 → 648 |
| `SM_Arrival_Reeds_Ink_Detail` | 医院 | 1 | 本轮几何 · Ink | 22800 → 22800 |
| `SM_Arrival_Ridges_Ink_Detail` | 医院 | 1 | 保留遮罩 | 960 → 保留 |
| `SM_Arrival_Root_Bark_Detail` | 医院 | 1 | 本轮几何 · Bark | 4676 → 4676 |
| `SM_Arrival_Rubble_Stone_Detail` | 医院 | 1 | 本轮几何 · Stone | 5088 → 44064 |
| `SM_Arrival_Screen_Cloth_Detail` | 医院 | 1 | 本轮几何 · Cloth，模型由 `SM_CH15_PrivacyScreen` 显示 | 480 → 7520 |
| `SM_Arrival_Screen_Iron_Detail` | 医院 | 1 | 本轮几何 · Iron | 210 → 1260 |
| `SM_Arrival_Seals_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel | 132 → 1188 |
| `SM_Arrival_Sedge_Ink_Detail` | 医院 | 1 | 本轮几何 · Ink | 21861 → 21861 |
| `SM_Arrival_Slips_Cloth_Detail` | 医院 | 1 | 本轮几何 · Cloth | 456 → 7144 |
| `SM_Arrival_Spurs_Bark_Detail` | 医院 | 1 | 本轮几何 · Bark | 2000 → 2000 |
| `SM_Arrival_Stains_Ink_Detail` | 医院 | 1 | 保留遮罩 | 4908 → 保留 |
| `SM_Arrival_Thicket_Ink_Detail` | 医院 | 1 | 本轮几何 · Ink | 19200 → 19200 |
| `SM_Arrival_Threshold_Contact_Detail` | 医院 | 1 | 保留文字、透光或投影 | 2 → 保留 |
| `SM_Arrival_Threshold_Letters_Detail` | 医院 | 1 | 保留文字、透光或投影 | 8 → 保留 |
| `SM_Arrival_Threshold_Lime` | 医院 | 1 | 本轮几何 · Lime | 48 → 432 |
| `SM_Arrival_Threshold_Lime_Detail` | 医院 | 1 | 本轮几何 · Lime | 24 → 216 |
| `SM_Arrival_Threshold_Patina` | 医院 | 1 | 本轮几何 · Patina | 72 → 648 |
| `SM_Arrival_Threshold_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina | 48 → 432 |
| `SM_Arrival_Threshold_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel | 216 → 1944 |
| `SM_Arrival_Threshold_Wood` | 医院 | 1 | 本轮几何 · Wood | 96 → 864 |
| `SM_Arrival_Threshold_Wood_Detail` | 医院 | 1 | 本轮几何 · Wood | 24 → 216 |
| `SM_Arrival_Tread_Ink_Detail` | 医院 | 1 | 保留遮罩 | 11232 → 保留 |
| `SM_Arrival_Vents_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel | 432 → 3888 |
| `SM_Arrival_Windbreak_Ink_Detail` | 医院 | 1 | 本轮几何 · Ink | 9880 → 9880 |
| `SM_CH06_FittingsRetained` | 医院 | 1 | 保留门墙装配 | 13344 → 保留 |
| `SM_CH_W01_A` | 医院 | 2 | 保留门墙装配 | 51572 → 保留 |
| `SM_CH_W01_B` | 医院 | 2 | 保留门墙装配 | 50988 → 保留 |
| `SM_CH_W01_C` | 医院 | 2 | 保留门墙装配 | 45600 → 保留 |
| `SM_CH_W01_PierL` | 医院 | 1 | 保留门墙装配 | 22964 → 保留 |
| `SM_CH_W01_PierR` | 医院 | 1 | 保留门墙装配 | 23760 → 保留 |
| `SM_CH_W01_Return` | 医院 | 1 | 保留门墙装配 | 84 → 保留 |
| `SM_CH_W01_Short` | 医院 | 2 | 保留门墙装配 | 18376 → 保留 |
| `SM_CH06_Central` | 医院 | 1 | ART14 · 复用 | 9216 → 28708 |
| `SM_CH06_ClockTower` | 医院 | 1 | ART14 · 复用 | 7480 → 22368 |
| `SM_CH06_Coping` | 医院 | 1 | ART14 · 复用 | 108 → 396 |
| `SM_CH06_EastGallery` | 医院 | 1 | ART14 · 复用 | 876 → 3740 |
| `SM_CH06_EastPortal` | 医院 | 1 | ART14 · 复用 | 6548 → 15308 |
| `SM_CH06_EastReturn` | 医院 | 1 | ART14 · 复用 | 27852 → 65420 |
| `SM_CH06_EastWing` | 医院 | 1 | ART14 · 复用 | 16068 → 45588 |
| `SM_CH06_Entry` | 医院 | 1 | ART14 · 复用 | 1752 → 5536 |
| `SM_CH06_NorthReturn` | 医院 | 1 | ART14 · 复用 | 58140 → 140956 |
| `SM_CH06_Pavilion1` | 医院 | 1 | ART14 · 复用 | 10896 → 33552 |
| `SM_CH06_Pavilion5` | 医院 | 1 | ART14 · 复用 | 10548 → 33108 |
| `SM_CH06_Ward0` | 医院 | 1 | ART14 · 复用 | 10056 → 31536 |
| `SM_CH06_Ward2` | 医院 | 1 | ART14 · 复用 | 9888 → 30784 |
| `SM_CH06_Ward4` | 医院 | 1 | ART14 · 复用 | 10056 → 30904 |
| `SM_CH06_Ward6` | 医院 | 1 | ART14 · 复用 | 10344 → 31740 |
| `SM_CH06_WestGallery` | 医院 | 1 | ART14 · 复用 | 996 → 4372 |
| `SM_CH06_WestPortal` | 医院 | 1 | ART14 · 复用 | 5216 → 12216 |
| `SM_CH06_WestReturn` | 医院 | 1 | ART14 · 复用 | 27528 → 65096 |
| `SM_CH06_WestWing` | 医院 | 1 | ART14 · 复用 | 14452 → 41204 |
| `SM_CH14_Breakfast` | 住宅 | 1 | ART14 · 复用 | — → 14720 |
| `SM_CH14_Clinic` | 医院 | 1 | ART14 · 复用 | — → 60804 |
| `SM_CH14_Desk` | 警局 | 1 | ART14 · 复用 | — → 22376 |
| `SM_CH14_Grounds` | 医院 | 1 | ART14 · 复用 | — → 29184 |
| `SM_CH14_House` | 住宅 | 1 | ART14 · 复用 | — → 27272 |
| `SM_CH14_Infirmary` | 医院 | 1 | ART14 · 复用 | — → 99294 |
| `SM_CH14_Lobby` | 医院 | 1 | ART14 · 复用 | — → 33268 |
| `SM_CH14_Records` | 警局 | 1 | ART14 · 复用 | — → 9460 |
| `SM_CH14_South` | 医院 | 1 | ART14 · 复用 | — → 69192 |
| `SM_CH14_Ward` | 医院 | 1 | ART14 · 复用 | — → 11360 |
| `SM_CH_PR01_BankLamp` | 警局 | 1 | ART14 + 本轮材质 | 6692 → 15348 |
| `SM_CH_PR01_CandleBox` | 住宅 | 1 | ART14 + 本轮材质 | 7648 → 23300 |
| `SM_CH_PR01_CaseFolders` | 警局 | 4 | ART14 + 本轮材质 | 1452 → 3984 |
| `SM_CH_PR01_CoffeeCup` | 住宅 | 1 | ART14 · 复用 | 11140 → 14380 |
| `SM_CH_PR01_DeskPhone` | 住宅、警局 | 2 | ART14 + 本轮材质 | 10220 → 11396 |
| `SM_CH_PR01_DutyDesk` | 警局 | 3 | ART14 + 本轮材质 | 5104 → 14796 |
| `SM_CH_PR01_DutyLedger` | 警局 | 1 | ART14 · 复用 | 4096 → 13384 |
| `SM_CH_PR01_EighthCandle` | 住宅 | 1 | ART14 + 本轮材质 | 1000 → 3220 |
| `SM_CH_PR01_FountainPen` | 警局 | 1 | ART14 + 本轮材质 | 1044 → 2484 |
| `SM_CH_PR01_PickupSlip` | 住宅 | 1 | ART14 · 复用 | 416 → 1032 |
| `SM_CH_PR01_PlaceSetting` | 住宅 | 3 | ART14 + 本轮材质 | 5276 → 14500 |
| `SM_CH_PR01_RoundTable` | 住宅 | 1 | ART14 · 复用 | 12524 → 39220 |
| `SM_CH_PR01_SpindleChair` | 住宅 | 4 | ART14 + 本轮材质 | 4960 → 15928 |
| `SM_CH_PR01_ThreadAndCloth` | 住宅 | 1 | ART14 + 本轮材质 | 7424 → 31660 |
| `SM_CH_PR01_Toast` | 住宅 | 1 | ART14 + 本轮材质 | 1164 → 5906 |
| `SM_CH_PR01_WritingPad` | 警局 | 1 | ART14 + 本轮材质 | 1196 → 4740 |
| `SM_CH_PR02_H_Ceiling` | 住宅 | 1 | ART14 + 本轮材质 | 540 → 2300 |
| `SM_CH_PR02_H_ChildCorner` | 住宅 | 1 | ART14 + 本轮材质 | 4316 → 14284 |
| `SM_CH_PR02_H_CoatTree` | 住宅 | 1 | ART14 + 本轮材质 | 3768 → 9116 |
| `SM_CH_PR02_H_CoffeeTable` | 住宅 | 1 | ART14 + 本轮材质 | 2204 → 6796 |
| `SM_CH_PR02_H_Cookware` | 住宅 | 1 | ART14 + 本轮材质 | 3440 → 8864 |
| `SM_CH_PR02_H_DiningBulb` | 住宅 | 1 | ART14 · 复用 | 120 → 528 |
| `SM_CH_PR02_H_DiningLamp` | 住宅 | 1 | ART14 + 本轮材质 | 1696 → 7144 |
| `SM_CH_PR02_H_DiningWindow` | 住宅 | 1 | ART14 + 本轮材质 | 7116 → 20850 |
| `SM_CH_PR02_H_DiningWindowView` | 住宅 | 1 | ART14 · 复用 | 12 → 5092 |
| `SM_CH_PR02_H_East` | 住宅 | 1 | ART14 + 本轮材质 | 2408 → 10168 |
| `SM_CH_PR02_H_Entry` | 住宅 | 1 | ART14 + 本轮材质 | 2144 → 9008 |
| `SM_CH_PR02_H_EntryRug` | 住宅 | 1 | ART14 + 本轮材质 | 44 → 188 |
| `SM_CH_PR02_H_EntryShelf` | 住宅 | 1 | ART14 + 本轮材质 | 4304 → 14368 |
| `SM_CH_PR02_H_FamilyWall` | 住宅 | 1 | ART14 + 本轮材质 | 2684 → 7668 |
| `SM_CH_PR02_H_Floor` | 住宅 | 1 | ART14 + 本轮材质 | 13236 → 53940 |
| `SM_CH_PR02_H_FloorLamp` | 住宅 | 1 | ART14 + 本轮材质 | 1324 → 3268 |
| `SM_CH_PR02_H_FloorLight` | 住宅 | 1 | ART14 · 复用 | 120 → 528 |
| `SM_CH_PR02_H_Fridge` | 住宅 | 1 | ART14 + 本轮材质，模型由 `SM_CH15_ColdStore` 显示 | 304 → 912 |
| `SM_CH_PR02_H_FrontDoor` | 住宅 | 1 | ART14 · 复用 | 924 → 3924 |
| `SM_CH_PR02_H_Gallery` | 住宅 | 1 | ART14 + 本轮材质 | 2388 → 9212 |
| `SM_CH_PR02_H_Hamper` | 住宅 | 1 | ART14 + 本轮材质 | 6412 → 15574 |
| `SM_CH_PR02_H_Hutch` | 住宅 | 1 | ART14 + 本轮材质 | 9132 → 23548 |
| `SM_CH_PR02_H_Joinery` | 住宅 | 1 | ART14 + 本轮材质 | 472 → 2032 |
| `SM_CH_PR02_H_KitchenGlobe` | 住宅 | 1 | ART14 · 复用 | 528 → 2208 |
| `SM_CH_PR02_H_KitchenLamp` | 住宅 | 1 | ART14 + 本轮材质 | 220 → 444 |
| `SM_CH_PR02_H_KitchenMat` | 住宅 | 1 | ART14 + 本轮材质 | 44 → 188 |
| `SM_CH_PR02_H_KitchenOpening` | 住宅 | 1 | ART14 + 本轮材质 | 3676 → 15516 |
| `SM_CH_PR02_H_KitchenWindow` | 住宅 | 1 | ART14 + 本轮材质 | 7116 → 20902 |
| `SM_CH_PR02_H_KitchenWindowView` | 住宅 | 1 | ART14 · 复用 | 12 → 5092 |
| `SM_CH_PR02_H_Landscape` | 住宅 | 1 | ART14 + 本轮材质 | 244 → 964 |
| `SM_CH_PR02_H_Left` | 住宅 | 1 | ART14 + 本轮材质 | 3732 → 15732 |
| `SM_CH_PR02_H_LivingWindow` | 住宅 | 1 | ART14 + 本轮材质 | 7116 → 20878 |
| `SM_CH_PR02_H_LivingWindowView` | 住宅 | 1 | ART14 · 复用 | 12 → 5092 |
| `SM_CH_PR02_H_QuiltRack` | 住宅 | 1 | ART14 + 本轮材质 | 4988 → 15068 |
| `SM_CH_PR02_H_Radio` | 住宅 | 1 | ART14 + 本轮材质 | 644 → 1468 |
| `SM_CH_PR02_H_Range` | 住宅 | 1 | ART14 + 本轮材质，模型由 `SM_CH15_Range` 显示 | 8600 → 26656 |
| `SM_CH_PR02_H_Right` | 住宅 | 1 | ART14 + 本轮材质 | 3776 → 15920 |
| `SM_CH_PR02_H_Runner` | 住宅 | 1 | ART14 + 本轮材质 | 2860 → 12220 |
| `SM_CH_PR02_H_Sewing` | 住宅 | 1 | ART14 + 本轮材质 | 3068 → 7312 |
| `SM_CH_PR02_H_Sideboard` | 住宅 | 1 | ART14 + 本轮材质 | 4244 → 15976 |
| `SM_CH_PR02_H_Sink` | 住宅 | 1 | ART14 + 本轮材质，模型由 `SM_CH15_TapSet` 显示 | 5208 → 19780 |
| `SM_CH_PR02_H_Sofa` | 住宅 | 1 | ART14 + 本轮材质 | 1272 → 5880 |
| `SM_CH_PR02_H_Stool` | 住宅 | 1 | ART14 + 本轮材质 | 440 → 912 |
| `SM_CH_PR02_H_Towel` | 住宅 | 1 | ART14 + 本轮材质 | 1280 → 1568 |
| `SM_CH_PR02_IronRadiator` | 住宅、警局 | 2 | ART14 + 本轮材质 | 2180 → 8644 |
| `SM_CH_PR02_P_ArchiveBox` | 警局 | 6 | ART14 + 本轮材质 | 144 → 872 |
| `SM_CH_PR02_P_Bell` | 警局 | 1 | ART14 + 本轮材质 | 836 → 3976 |
| `SM_CH_PR02_P_Bench` | 警局 | 1 | ART14 + 本轮材质 | 1356 → 4860 |
| `SM_CH_PR02_P_BenchWindow` | 警局 | 1 | ART14 + 本轮材质 | 1464 → 6048 |
| `SM_CH_PR02_P_BenchWindowView` | 警局 | 1 | ART14 · 复用 | 12 → 5092 |
| `SM_CH_PR02_P_Ceiling` | 警局 | 1 | ART14 + 本轮材质 | 492 → 1804 |
| `SM_CH_PR02_P_Clock` | 警局 | 1 | ART14 + 本轮材质 | 1352 → 4992 |
| `SM_CH_PR02_P_Cooler` | 警局 | 1 | ART14 + 本轮材质，模型由 `SM_CH15_WaterStation` 显示 | 1616 → 4456 |
| `SM_CH_PR02_P_CounterFiles` | 警局 | 1 | ART14 + 本轮材质 | 748 → 3064 |
| `SM_CH_PR02_P_Dispatch` | 警局 | 1 | ART14 + 本轮材质 | 3476 → 14644 |
| `SM_CH_PR02_P_East` | 警局 | 1 | ART14 + 本轮材质 | 1264 → 5280 |
| `SM_CH_PR02_P_Entry` | 警局 | 1 | ART14 + 本轮材质 | 1088 → 4496 |
| `SM_CH_PR02_P_Equipment` | 警局 | 1 | ART14 + 本轮材质 | 5172 → 15316 |
| `SM_CH_PR02_P_Extinguisher` | 警局 | 1 | ART14 + 本轮材质 | 440 → 1224 |
| `SM_CH_PR02_P_Filing` | 警局 | 11 | ART14 + 本轮材质 | 1028 → 4420 |
| `SM_CH_PR02_P_Floor` | 警局 | 1 | ART14 + 本轮材质 | 7080 → 16536 |
| `SM_CH_PR02_P_Fluorescent` | 警局 | 2 | ART14 + 本轮材质 | 384 → 1296 |
| `SM_CH_PR02_P_FrontDoor` | 警局 | 1 | ART14 · 复用 | 1672 → 7096 |
| `SM_CH_PR02_P_Keycase` | 警局 | 1 | ART14 + 本轮材质 | 3504 → 8708 |
| `SM_CH_PR02_P_Left` | 警局 | 1 | ART14 + 本轮材质 | 1384 → 5736 |
| `SM_CH_PR02_P_Locker` | 警局 | 3 | ART14 + 本轮材质 | 452 → 1652 |
| `SM_CH_PR02_P_Maps` | 警局 | 1 | ART14 + 本轮材质 | 244 → 964 |
| `SM_CH_PR02_P_Notice` | 警局 | 1 | ART14 + 本轮材质 | 716 → 2932 |
| `SM_CH_PR02_P_NoticeEast` | 警局 | 1 | ART14 + 本轮材质 | 244 → 964 |
| `SM_CH_PR02_P_Palm` | 警局 | 3 | ART14 + 本轮材质 | 2908 → 9084 |
| `SM_CH_PR02_P_PublicDesk` | 警局 | 1 | ART14 + 本轮材质 | 2400 → 8272 |
| `SM_CH_PR02_P_Queue` | 警局 | 1 | ART14 + 本轮材质 | 2120 → 5016 |
| `SM_CH_PR02_P_ReceptionMat` | 警局 | 1 | ART14 + 本轮材质 | 356 → 500 |
| `SM_CH_PR02_P_RecordsWindow` | 警局 | 1 | ART14 + 本轮材质 | 1464 → 6048 |
| `SM_CH_PR02_P_RecordsWindowView` | 警局 | 1 | ART14 · 复用 | 12 → 5092 |
| `SM_CH_PR02_P_Right` | 警局 | 1 | ART14 + 本轮材质 | 2164 → 8996 |
| `SM_CH_PR02_P_Roster` | 警局 | 1 | ART14 + 本轮材质 | 488 → 1928 |
| `SM_CH_PR02_P_SquadWindow` | 警局 | 1 | ART14 + 本轮材质 | 1464 → 6048 |
| `SM_CH_PR02_P_SquadWindowView` | 警局 | 1 | ART14 · 复用 | 12 → 5092 |
| `SM_CH_PR02_P_StationSupplies` | 警局 | 2 | ART14 + 本轮材质 | 896 → 2696 |
| `SM_CH_PR02_P_Swivel` | 警局 | 3 | ART14 + 本轮材质 | 684 → 2076 |
| `SM_CH_PR02_P_Transom` | 警局 | 1 | ART14 + 本轮材质 | 1556 → 10044 |
| `SM_CH_PR02_P_Tubes` | 警局 | 2 | ART14 · 复用 | 132 → 276 |
| `SM_CH_PR02_P_Typewriter` | 警局 | 1 | ART14 + 本轮材质 | 3276 → 7236 |
| `SM_CH_PR02_P_WorkDesk` | 警局 | 1 | ART14 + 本轮材质 | 3964 → 13516 |
| `SM_CH_Type` | 医院 | 1 | ART14 · 复用 | 69360 → 13920 |
| `SM_CH_Arrival_Stone_B01` | 医院 | 1 | 保留门墙装配 | 60 → 保留 |
| `SM_CH_GatePillar_A03` | 医院 | 1 | 冻结门柱 | 89792 → 保留 |
| `SM_CH_GatePillar_B01` | 医院 | 1 | 冻结门柱 | 44426 → 保留 |
| `SM_CH_Beam` | 医院 | 1 | 保留门墙装配 | 6480 → 保留 |
| `SM_CH_Chain` | 医院 | 1 | 保留门墙装配 | 13200 → 保留 |
| `SM_CH_Evidence` | 医院 | 1 | 保留门墙装配 | 63748 → 保留 |
| `SM_CH_LeafA` | 医院 | 1 | 保留门墙装配 | 105076 → 保留 |
| `SM_CH_LeafB` | 医院 | 1 | 保留门墙装配 | 105076 → 保留 |
| `SM_CH_Mounts` | 医院 | 1 | 保留门墙装配 | 3920 → 保留 |
| `SM_CH_Padlock` | 医院 | 1 | 保留门墙装配 | 3568 → 保留 |
| `SM_Opening_Banks_Ink_Detail` | 医院 | 1 | 保留遮罩 | 9720 → 保留 |
| `SM_Opening_Couch_Steel` | 医院 | 1 | 本轮几何 · Steel | 24 → 216 |
| `SM_Opening_Cracks_Ink_Detail` | 医院 | 1 | 保留遮罩 | 116 → 保留 |
| `SM_Opening_Fittings_Glow_Detail` | 医院 | 1 | 保留文字、透光或投影 | 1056 → 保留 |
| `SM_Opening_Fittings_Ink_Detail` | 医院 | 1 | 保留遮罩 | 480 → 保留 |
| `SM_Opening_Fittings_Nickel_Detail` | 医院 | 1 | 本轮几何 · Nickel | 480 → 1920 |
| `SM_Opening_Fittings_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina · 显式切线 | 11310 → 44760 |
| `SM_Opening_Fittings_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel · 显式切线 | 1710 → 5040 |
| `SM_Opening_Flashes_Film_Detail` | 医院 | 1 | 保留文字、透光或投影 | 1235 → 保留 |
| `SM_Opening_Glaze_Ceramic_Detail` | 医院 | 1 | 本轮几何 · Ceramic | 59904 → 139776 |
| `SM_Opening_Glaze_Glow_Detail` | 医院 | 1 | 保留文字、透光或投影 | 24 → 保留 |
| `SM_Opening_Glaze_Lime_Detail` | 医院 | 1 | 本轮几何 · Lime | 22512 → 52528 |
| `SM_Opening_Glaze_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina | 4944 → 44496 |
| `SM_Opening_Glaze_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel | 96 → 864 |
| `SM_Opening_Linens_Cloth_Detail` | 医院 | 1 | 本轮几何 · Cloth | 288 → 4512 |
| `SM_Opening_Linens_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina | 24 → 216 |
| `SM_Opening_Operating_Contact_Detail` | 医院 | 1 | 保留文字、透光或投影 | 2 → 保留 |
| `SM_Opening_Operating_Patina` | 医院 | 1 | 本轮几何 · Patina | 24 → 216 |
| `SM_Opening_Operating_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina | 252 → 2268 |
| `SM_Opening_Operating_Steel` | 医院 | 1 | 本轮几何 · Steel | 24 → 216 |
| `SM_Opening_Runner_Ceramic_Detail` | 医院 | 1 | 本轮几何 · Ceramic | 24 → 216 |
| `SM_Opening_Runner_Letters_Detail` | 医院 | 1 | 保留文字、透光或投影 | 2 → 保留 |
| `SM_Opening_Runner_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina | 96 → 864 |
| `SM_Opening_Runner_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel | 48 → 432 |
| `SM_Opening_Shutter_Patina` | 医院 | 1 | 保留动态交互 | 300 → 保留 |
| `SM_Opening_SideDoors_Glass_Detail` | 医院 | 1 | 保留文字、透光或投影 | 144 → 保留 |
| `SM_Opening_SideDoors_Patina` | 医院 | 1 | 本轮几何 · Patina | 72 → 648 |
| `SM_Opening_SideDoors_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina | 864 → 7776 |
| `SM_Opening_SideDoors_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel | 288 → 2592 |
| `SM_Opening_Struts_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel | 64 → 384 |
| `SM_Opening_Waiting_Cloth` | 医院 | 1 | 本轮几何 · Cloth | 72 → 1128 |
| `SM_Opening_Waiting_Cloth_Detail` | 医院 | 1 | 本轮几何 · Cloth | 2196 → 34404 |
| `SM_Opening_Waiting_Contact_Detail` | 医院 | 1 | 保留文字、透光或投影 | 14 → 保留 |
| `SM_Opening_Waiting_Letters_Detail` | 医院 | 1 | 保留文字、透光或投影 | 6 → 保留 |
| `SM_Opening_Waiting_Lime` | 医院 | 1 | 本轮几何 · Lime | 12 → 108 |
| `SM_Opening_Waiting_Patina` | 医院 | 1 | 本轮几何 · Patina | 120 → 1080 |
| `SM_Opening_Waiting_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina | 470 → 3600 |
| `SM_Opening_Waiting_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel | 384 → 3456 |
| `SM_Opening_Waiting_Wood` | 医院 | 1 | 本轮几何 · Wood | 204 → 1836 |
| `SM_Campus_Basement_Ceramic_Detail` | 医院 | 1 | 本轮几何 · Ceramic | 256 → 1536 |
| `SM_Campus_Basement_Cloth_Detail` | 医院 | 1 | 本轮几何 · Cloth · 显式切线 | 600 → 8520 |
| `SM_Campus_Basement_Contact_Detail` | 医院 | 1 | 保留文字、透光或投影 | 14 → 保留 |
| `SM_Campus_Basement_Letters_Detail` | 医院 | 1 | 保留文字、透光或投影 | 26 → 保留 |
| `SM_Campus_Basement_Lime` | 医院 | 1 | 本轮几何 · Lime | 288 → 2592 |
| `SM_Campus_Basement_Lime_Detail` | 医院 | 1 | 本轮几何 · Lime | 120 → 1080 |
| `SM_Campus_Basement_Patina` | 医院 | 1 | 本轮几何 · Patina | 504 → 4536 |
| `SM_Campus_Basement_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina | 5078 → 33760 |
| `SM_Campus_Basement_Rubber_Detail` | 医院 | 1 | 本轮几何 · Rubber | 192 → 1536 |
| `SM_Campus_Basement_Steel` | 医院 | 1 | 本轮几何 · Steel | 940 → 7404 |
| `SM_Campus_Basement_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel | 3140 → 24708 |
| `SM_Campus_Basement_Terrazzo` | 医院 | 1 | 本轮几何 · Terrazzo | 264 → 1056 |
| `SM_Campus_Basement_Wood` | 医院 | 1 | 本轮几何 · Wood | 440 → 3720 |
| `SM_Campus_Basement_Wood_Detail` | 医院 | 1 | 本轮几何 · Wood | 156 → 1404 |
| `SM_Campus_Clinic_Ceramic_Detail` | 医院 | 1 | 本轮几何 · Ceramic | 160 → 960 |
| `SM_Campus_Clinic_Letters_Detail` | 医院 | 1 | 保留文字、透光或投影 | 8 → 保留 |
| `SM_Campus_Clinic_Lime` | 医院 | 1 | 本轮几何 · Lime | 624 → 2496 |
| `SM_Campus_Clinic_Lime_Detail` | 医院 | 1 | 本轮几何 · Lime | 60 → 540 |
| `SM_Campus_Clinic_Pane` | 医院 | 1 | 保留文字、透光或投影 | 120 → 保留 |
| `SM_Campus_Clinic_Patina` | 医院 | 1 | 本轮几何 · Patina | 132 → 1188 |
| `SM_Campus_Clinic_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina | 900 → 3600 |
| `SM_Campus_Clinic_Steel` | 医院 | 1 | 本轮几何 · Steel | 48 → 432 |
| `SM_Campus_Clinic_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel | 1536 → 13824 |
| `SM_Campus_Clinic_Terrazzo` | 医院 | 1 | 本轮几何 · Terrazzo | 144 → 576 |
| `SM_Campus_Clinic_Wood_Detail` | 医院 | 1 | 本轮几何 · Wood | 60 → 540 |
| `SM_Campus_Court_Letters_Detail` | 医院 | 1 | 保留文字、透光或投影 | 4 → 保留 |
| `SM_Campus_Court_Steel` | 医院 | 1 | 本轮几何 · Steel | 64 → 384 |
| `SM_Campus_Court_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel | 24 → 216 |
| `SM_Campus_Court_Stone` | 医院 | 1 | 本轮几何 · Stone | 384 → 3456 |
| `SM_Campus_Duty_Cloth_Detail` | 医院 | 1 | 本轮几何 · Cloth · 显式切线 | 1620 → 25380 |
| `SM_Campus_Duty_Contact_Detail` | 医院 | 1 | 保留文字、透光或投影 | 28 → 保留 |
| `SM_Campus_Duty_Letters_Detail` | 医院 | 1 | 保留文字、透光或投影 | 52 → 保留 |
| `SM_Campus_Duty_Lime` | 医院 | 1 | 本轮几何 · Lime | 252 → 2268 |
| `SM_Campus_Duty_Lime_Detail` | 医院 | 1 | 本轮几何 · Lime | 96 → 864 |
| `SM_Campus_Duty_Patina` | 医院 | 1 | 本轮几何 · Patina | 1080 → 9720 |
| `SM_Campus_Duty_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina | 1672 → 14920 |
| `SM_Campus_Duty_Steel` | 医院 | 1 | 本轮几何 · Steel | 336 → 3024 |
| `SM_Campus_Duty_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel | 3864 → 34776 |
| `SM_Campus_Duty_Wood` | 医院 | 1 | 本轮几何 · Wood | 1224 → 11016 |
| `SM_Campus_Duty_Wood_Detail` | 医院 | 1 | 本轮几何 · Wood | 132 → 1188 |
| `SM_Campus_Ground_Contact_Detail` | 医院 | 1 | 保留文字、透光或投影 | 4 → 保留 |
| `SM_Campus_Ground_Moss` | 医院 | 1 | 本轮几何 · Moss | 108 → 432 |
| `SM_Campus_Ground_Patina` | 医院 | 1 | 本轮几何 · Patina | 812 → 5484 |
| `SM_Campus_Ground_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina | 216 → 1944 |
| `SM_Campus_Ground_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel | 468 → 4212 |
| `SM_Campus_Ground_Terrazzo` | 医院 | 1 | 本轮几何 · Terrazzo | 24 → 216 |
| `SM_Campus_Ground_Wood` | 医院 | 1 | 本轮几何 · Wood | 192 → 1728 |
| `SM_Campus_Inner_Ceramic_Detail` | 医院 | 1 | 本轮几何 · Ceramic | 72 → 648 |
| `SM_Campus_Inner_Cloth` | 医院 | 1 | 本轮几何 · Cloth | 72 → 1128 |
| `SM_Campus_Inner_Cloth_Detail` | 医院 | 1 | 本轮几何 · Cloth · 显式切线 | 480 → 6180 |
| `SM_Campus_Inner_Contact_Detail` | 医院 | 1 | 保留文字、透光或投影 | 34 → 保留 |
| `SM_Campus_Inner_Letters_Detail` | 医院 | 1 | 保留文字、透光或投影 | 44 → 保留 |
| `SM_Campus_Inner_Lime` | 医院 | 1 | 本轮几何 · Lime | 300 → 2700 |
| `SM_Campus_Inner_Lime_Detail` | 医院 | 1 | 本轮几何 · Lime | 96 → 864 |
| `SM_Campus_Inner_Patina` | 医院 | 1 | 本轮几何 · Patina | 1644 → 11820 |
| `SM_Campus_Inner_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina | 2864 → 17241 |
| `SM_Campus_Inner_Rubber_Detail` | 医院 | 1 | 本轮几何 · Rubber | 384 → 2736 |
| `SM_Campus_Inner_Steel` | 医院 | 1 | 本轮几何 · Steel | 120 → 1080 |
| `SM_Campus_Inner_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel | 4596 → 35838 |
| `SM_Campus_Inner_Wood` | 医院 | 1 | 本轮几何 · Wood | 1056 → 9504 |
| `SM_Campus_Inner_Wood_Detail` | 医院 | 1 | 本轮几何 · Wood | 96 → 864 |
| `SM_Campus_Lobby_Ceramic_Detail` | 医院 | 1 | 本轮几何 · Ceramic | 1344 → 8064 |
| `SM_Campus_Lobby_Cloth_Detail` | 医院 | 1 | 本轮几何 · Cloth · 显式切线 | 540 → 8460 |
| `SM_Campus_Lobby_Contact_Detail` | 医院 | 1 | 保留文字、透光或投影 | 2 → 保留 |
| `SM_Campus_Lobby_Letters_Detail` | 医院 | 1 | 保留文字、透光或投影 | 4 → 保留 |
| `SM_Campus_Lobby_Lime` | 医院 | 1 | 本轮几何 · Lime | 12 → 108 |
| `SM_Campus_Lobby_Patina` | 医院 | 1 | 本轮几何 · Patina | 12 → 108 |
| `SM_Campus_Lobby_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina | 4330 → 30708 |
| `SM_Campus_Lobby_Steel` | 医院 | 1 | 本轮几何 · Steel · 显式切线 | 160 → 864 |
| `SM_Campus_Lobby_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel | 312 → 2808 |
| `SM_Campus_Lobby_Terrazzo` | 医院 | 1 | 本轮几何 · Terrazzo | 288 → 1152 |
| `SM_Campus_Lobby_Wood` | 医院 | 1 | 本轮几何 · Wood · 显式切线 | 152 → 1080 |
| `SM_Campus_Lobby_Wood_Detail` | 医院 | 1 | 本轮几何 · Wood | 36 → 324 |
| `SM_Campus_Main_Letters_Detail` | 医院 | 1 | 保留文字、透光或投影 | 12 → 保留 |
| `SM_Campus_Main_Lime` | 医院 | 1 | 本轮几何 · Lime | 7584 → 30336 |
| `SM_Campus_Main_Lime_Detail` | 医院 | 1 | 本轮几何 · Lime | 192 → 1728 |
| `SM_Campus_Main_Pane` | 医院 | 1 | 保留文字、透光或投影 | 2376 → 保留 |
| `SM_Campus_Main_Patina` | 医院 | 1 | 本轮几何 · Patina | 300 → 2700 |
| `SM_Campus_Main_Steel` | 医院 | 1 | 本轮几何 · Steel | 72 → 648 |
| `SM_Campus_Main_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel | 26460 → 61740 |
| `SM_Campus_Main_Stone` | 医院 | 1 | 本轮几何 · Stone | 60 → 540 |
| `SM_Campus_Main_Terrazzo` | 医院 | 1 | 本轮几何 · Terrazzo | 2388 → 9552 |
| `SM_Campus_Main_Wood_Detail` | 医院 | 1 | 本轮几何 · Wood | 192 → 1728 |
| `SM_Campus_Porter_Contact_Detail` | 医院 | 1 | 保留文字、透光或投影 | 2 → 保留 |
| `SM_Campus_Porter_Lime` | 医院 | 1 | 本轮几何 · Lime | 192 → 768 |
| `SM_Campus_Porter_Lime_Detail` | 医院 | 1 | 本轮几何 · Lime | 48 → 432 |
| `SM_Campus_Porter_Pane` | 医院 | 1 | 保留文字、透光或投影 | 24 → 保留 |
| `SM_Campus_Porter_Patina` | 医院 | 1 | 本轮几何 · Patina | 96 → 864 |
| `SM_Campus_Porter_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina | 466 → 1864 |
| `SM_Campus_Porter_Steel` | 医院 | 1 | 本轮几何 · Steel | 24 → 216 |
| `SM_Campus_Porter_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel | 396 → 3564 |
| `SM_Campus_Porter_Terrazzo` | 医院 | 1 | 本轮几何 · Terrazzo | 36 → 144 |
| `SM_Campus_Porter_Wood` | 医院 | 1 | 本轮几何 · Wood | 72 → 648 |
| `SM_Campus_Porter_Wood_Detail` | 医院 | 1 | 本轮几何 · Wood | 84 → 756 |
| `SM_Campus_Treatment_Ceramic_Detail` | 医院 | 1 | 本轮几何 · Ceramic | 4172 → 25068 |
| `SM_Campus_Treatment_Cloth_Detail` | 医院 | 1 | 本轮几何 · Cloth · 显式切线 | 1198 → 17812 |
| `SM_Campus_Treatment_Contact_Detail` | 医院 | 1 | 保留文字、透光或投影 | 10 → 保留 |
| `SM_Campus_Treatment_Letters_Detail` | 医院 | 1 | 保留文字、透光或投影 | 42 → 保留 |
| `SM_Campus_Treatment_Lime` | 医院 | 1 | 本轮几何 · Lime | 216 → 1944 |
| `SM_Campus_Treatment_Lime_Detail` | 医院 | 1 | 本轮几何 · Lime | 84 → 756 |
| `SM_Campus_Treatment_Patina` | 医院 | 1 | 本轮几何 · Patina | 504 → 4536 |
| `SM_Campus_Treatment_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina | 2204 → 16140 |
| `SM_Campus_Treatment_Rubber_Detail` | 医院 | 1 | 本轮几何 · Rubber | 64 → 456 |
| `SM_Campus_Treatment_Steel` | 医院 | 1 | 本轮几何 · Steel | 304 → 2544 |
| `SM_Campus_Treatment_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel | 2612 → 20220 |
| `SM_Campus_Treatment_Wood` | 医院 | 1 | 本轮几何 · Wood | 168 → 1512 |
| `SM_Campus_Treatment_Wood_Detail` | 医院 | 1 | 本轮几何 · Wood | 120 → 1080 |
| `SM_Campus_Works_Cloth_Detail` | 医院 | 1 | 本轮几何 · Cloth | 1248 → 19552 |
| `SM_Campus_Works_Contact_Detail` | 医院 | 1 | 保留文字、透光或投影 | 6 → 保留 |
| `SM_Campus_Works_Letters_Detail` | 医院 | 1 | 保留文字、透光或投影 | 12 → 保留 |
| `SM_Campus_Works_Lime` | 医院 | 1 | 本轮几何 · Lime | 216 → 1944 |
| `SM_Campus_Works_Lime_Detail` | 医院 | 1 | 本轮几何 · Lime | 84 → 756 |
| `SM_Campus_Works_Patina` | 医院 | 1 | 本轮几何 · Patina | 492 → 4428 |
| `SM_Campus_Works_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina | 1728 → 15552 |
| `SM_Campus_Works_Steel` | 医院 | 1 | 本轮几何 · Steel | 240 → 2160 |
| `SM_Campus_Works_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel | 732 → 6588 |
| `SM_Campus_Works_Wood` | 医院 | 1 | 本轮几何 · Wood | 72 → 648 |
| `SM_Campus_Works_Wood_Detail` | 医院 | 1 | 本轮几何 · Wood | 120 → 1080 |
| `SM_Campus_Workshop_Ceramic_Detail` | 医院 | 1 | 本轮几何 · Ceramic | 160 → 960 |
| `SM_Campus_Workshop_Letters_Detail` | 医院 | 1 | 保留文字、透光或投影 | 8 → 保留 |
| `SM_Campus_Workshop_Lime` | 医院 | 1 | 本轮几何 · Lime | 624 → 2496 |
| `SM_Campus_Workshop_Lime_Detail` | 医院 | 1 | 本轮几何 · Lime | 60 → 540 |
| `SM_Campus_Workshop_Pane` | 医院 | 1 | 保留文字、透光或投影 | 120 → 保留 |
| `SM_Campus_Workshop_Patina` | 医院 | 1 | 本轮几何 · Patina | 132 → 1188 |
| `SM_Campus_Workshop_Patina_Detail` | 医院 | 1 | 本轮几何 · Patina | 900 → 3600 |
| `SM_Campus_Workshop_Steel` | 医院 | 1 | 本轮几何 · Steel | 48 → 432 |
| `SM_Campus_Workshop_Steel_Detail` | 医院 | 1 | 本轮几何 · Steel | 1536 → 13824 |
| `SM_Campus_Workshop_Terrazzo` | 医院 | 1 | 本轮几何 · Terrazzo | 180 → 720 |
| `SM_Campus_Workshop_Wood_Detail` | 医院 | 1 | 本轮几何 · Wood | 60 → 540 |
| `SM_GS_Fig_Boughs_Bark_Detail` | 医院 | 27 | 本轮几何 · Bark | 3416 → 3416 |
| `SM_GS_Fig_Crown00_Leaves_Detail` | 医院 | 27 | 本轮几何 · Leaves | 38304 → 28728 |
| `SM_GS_Fig_Crown01_Leaves_Detail` | 医院 | 27 | 本轮几何 · Leaves | 38304 → 28728 |
| `SM_GS_Fig_Crown02_Leaves_Detail` | 医院 | 27 | 本轮几何 · Leaves | 34656 → 25992 |
| `SM_GS_Fig_Crown03_Leaves_Detail` | 医院 | 27 | 本轮几何 · Leaves | 32832 → 24624 |
| `SM_GS_Fig_Trunk_Bark` | 医院 | 27 | 本轮几何 · Bark | 1248 → 4992 |

## 运行时绑定

以下资源不计入上述 397 个可见静态网格。沿用 ART14 的绑定与交互约束。形态键只适用于动态手部。

| 名称 | 分组 | 三角形 | 形态键 |
| --- | --- | ---: | ---: |
| `SK_FP08_Mercer` | TrayHand | 53574 | 5 |
| `SK_FP09_Mercer` | PoliceHand | 53574 | 10 |
| `SK_FP13_Home` | HomeHand | 67430 | 42 |
| `SM_FP08_Cradle` | Props | 8180 | 0 |
| `SM_FP08_Receiver` | Props | 3216 | 0 |
| `SM_FP11_Frame` | Door | 248 | 0 |
| `SM_FP11_Knob` | Door | 480 | 0 |
| `SM_FP11_Leaf` | Door | 812 | 0 |
| `SM_I03_Receipt` | Paper | 416 | 0 |

## 近景分件

上表记录改动前 397 种可见静态网格与 9 个运行时绑定。以下 9 个新件单独计数。5 个宿主继续保留原组件并切换渲染可见性，两个动态件沿用原交互 Actor，两个固定件在原模型上补充结构。三件厨房外观整合了原模型的部分网格岛，面数包含这些部分。装配数据见 [Art15Maps.json](../../../Tests/Prologue/Art15Maps.json)。

| 地图 | 新网格 | 方式 | 游戏版三角形 | 高模三角形 | 内容 | 查看 |
| --- | --- | --- | ---: | ---: | --- | --- |
| 住宅 | `SM_CH15_Range` | 接替显示 | 36352 | 42676 | 缩短东端柜，保留调味瓶，增加炉门把手、刻度及风罩 | [FBX](../../../ArtSource/Blender/Art15/Close/SM_CH15_Range.fbx) · [Cycles](Cycles_Range.png) |
| 住宅 | `SM_CH15_ColdStore` | 接替显示 | 6252 | 9780 | 双门、铰链、格栅及儿童画，门扇静态 | [FBX](../../../ArtSource/Blender/Art15/Close/SM_CH15_ColdStore.fbx) · [Cycles](Cycles_ColdStore.png) |
| 住宅 | `SM_CH15_TapSet` | 接替显示 | 26626 | 34410 | 水槽内胆、排水口、龙头、两侧柜与前后横档 | [FBX](../../../ArtSource/Blender/Art15/Close/SM_CH15_TapSet.fbx) · [Cycles](Cycles_TapSet.png) |
| 警局 | `SM_CH15_ReceiverBank` | 补充 | 11936 | 16768 | 接收机刻度、旋钮、散热和卷线 | [FBX](../../../ArtSource/Blender/Art15/Close/SM_CH15_ReceiverBank.fbx) · [Cycles](Cycles_ReceiverBank.png) |
| 警局 | `SM_CH15_Carriage` | 补充 | 9924 | 26968 | 回车杆、滚筒压纸、键帽与托架 | [FBX](../../../ArtSource/Blender/Art15/Close/SM_CH15_Carriage.fbx) · [Cycles](Cycles_Carriage.png) |
| 警局 | `SM_CH15_WaterStation` | 接替显示 | 11284 | 25304 | 双阀、内凹接水格、栅板及水桶 | [FBX](../../../ArtSource/Blender/Art15/Close/SM_CH15_WaterStation.fbx) · [Cycles](Cycles_WaterStation.png) |
| 医院 | `SM_CH15_ShutterBrass` | 随动 | 3896 | 5640 | 门锁五金随处置室门移动 | [FBX](../../../ArtSource/Blender/Art15/Close/SM_CH15_ShutterBrass.fbx) · [Cycles](Cycles_ShutterBrass.png) |
| 医院 | `SM_CH15_PressedNickel` | 随动 | 3636 | 6620 | 盘内压筋随托盘移动 | [FBX](../../../ArtSource/Blender/Art15/Close/SM_CH15_PressedNickel.fbx) · [Cycles](Cycles_PressedNickel.png) |
| 医院 | `SM_CH15_PrivacyScreen` | 接替显示 | 40504 | 147704 | 连续垂褶、缝线与帘边 | [FBX](../../../ArtSource/Blender/Art15/Close/SM_CH15_PrivacyScreen.fbx) · [Cycles](Cycles_PrivacyScreen.png) |
