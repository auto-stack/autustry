---
plan_id: PLAN-030
status: archived
feature_name: onset-fog-minimap-pathfinder
author: [antigravity]
created_at: 2026-12-30
updated_at: 2026-12-30
plan_revision: 1
current_step: 7
total_steps: 7
depends_on: [PLAN-029]
affects: [autustry]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-030 · Stage H：战争迷雾、实时小地图、网格寻路避障与拉框 RTS 指挥

## 0. 变更摘要

按 [Stage F–I 演进设计](../../designs/autustry-game.md#stage-be-垂直切片偏离登记与-stage-fi-演进设计)，在已合入归档的 **Stage G · PLAN-029** 之上启动 **Stage H（PLAN-030）**：**零改动 `auto-ui` / `auto-lang`**，直接复用 PLAN-028 独立构建的 `--release` `age-2d-window.exe`（`512 MiB` 栈储备），补齐第一关战场感知与 RTS 指挥四项核心机制：
- **战争迷雾（`FogRenderer` 对齐）**：新增 `4×4` 格分辨率 `fog` `TileLayerV2` 图层（`pass: "canopy"`, `order: 95`）与 `"__fog_unseen"` 遮罩瓦片（`fog_shroud.png`, `RGBA(8, 10, 16, 226)`），初始预揭开玩家核心盆地（`(277, 404)` 半径 `24`），随 `evoke`、`stell` 移动与新建建筑经 `set_tile`（`__empty`）动态揭雾，提供 `Fog` 开关与 `4096 ↔ 2048` 切包揭雾重放。
- **实时小地图（`MinimapRenderer` 对齐）**：启用 AGE 既有 `Minimap2dConfig`（`anchor_px: [196, 112, 148, 148]`, `enabled: true`, `show_nodes: true`）并叠加半透明 `onset.msav` 烘焙地形层 `mm_overlay`（`minimap_onset.png` `128×128`，墙体透明露出实时视野框与单位标记），提供 `Map` 开关同步控制 `set_minimap` 与 `mm_overlay`。
- **网格寻路避障（`Pathfinder` 对齐 + 修复 PLAN-029 `N-02`）**：从 `onset.msav` 导出全峡谷通行图 `is_nav_passable`（`x=238..340, y=170..432`，按南/中/北三段拆分）叠加动态 `is_occupied` / `is_core_tile`，实现视线快路径与受界 `32×32` 世代标记 Grid BFS（`bfs_find_path`），简化拐点并绘制青色路径点 `path_dot_0..7`；不可达目标返回 `pathBlocked` 拒移负例；同时修复 PLAN-029 review `N-02`（敌方 `stell` 先算 `norm_x`/`norm_y` 再更新 `ex`/`ey`）。
- **RTS 两角拉框多选**：新增 `Box Sel [B]` 工具（`tool = 15`），点击角点 1→角点 2（期间实时绘制绿色选框 `box_e0..3`），仅选中框内友军 `stell`（框外取消选中）并切换至指挥模式，随后移动指令仅作用于框选子集。

## 1. 目标

在零改动底层引擎、不修改任何 Stage B–G 既有 HUD 按钮坐标且 100% 兼容既有 36 项回归的前提下，交付战争迷雾、实时小地图、网格寻路避障与 RTS 拉框多选闭环，通过 42/42 日常回归（单项 `<= 10.000s`）、6 张高清截图目视核验与独立终审。

## 2. 架构方案

- **复用底层（零改动 `auto-ui` / `auto-lang`）**：复用 `D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/bin/age-2d-window.exe`（SHA-256 `920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`，`512 MiB` 栈）。
- **`examples/onset_play/build.py`**：
  - 生成 `fog_shroud.png` 与主备一致的 `"__fog_unseen"` 瓦片、`fog` 图层（`pass: "canopy"`, `order: 95`）及 `layer_fog()` helper。
  - 烘焙 `128×128` `minimap_onset.png`，注册至主备 tileset，配置 `project.json` `minimap` 与根级 `mm_overlay` `TextureRect`（内缩 2px 对齐 `[202, 118, 136, 136]`）。
  - 在 `build_bar` 下方原静态图例位（`y = 552..604`）布置 `Map` / `Fog` / `Box Sel [B]` 三个紧凑按钮，零改动既有按钮坐标；`BUILD · STAGE G` → `BUILD · STAGE H`。
  - 导出全峡谷通行函数 `is_nav_south` / `is_nav_mid` / `is_nav_north` / `is_nav_passable`。
- **`examples/onset_play/onset_play.at`**：
  - 迷雾揭示表 `1500000 + gx*128 + gy`、有序重放表 `1600000 + i`（上限 `1024`），在 `update` / `step_combat` / `cmd_assault_malis` / `wrap_place_fx` 与 `zone_entered` 联动揭雾与重放。
  - BFS 寻路池：`1700000 + ly*32 + lx`（世代访问/父指针）、`1710000 + q`（队列）、`1715000 + k`（回溯暂存）、`1720000 + u*64 + k`（每坦克最多 `24` 拐点）。
  - 拉框与路径可视化：`box_e0..3` 四边选框、`path_dot_0..7` 青色拐点。
  - 修复 PLAN-029 `N-02`（`step_combat` 敌方动态 `stell` 向量归一化顺序）。

## 3. 技术栈

Windows x64，Python 3.14 + Pillow，Auto（`typed_ffi` / `Script3`），PLAN-028 预建 `--release` AGE 2D 二进制。

## 4. 需求分析与背景调查

- **来源与设计**：[上层设计 · Stage F–I 演进](../../designs/autustry-game.md#stage-be-垂直切片偏离登记与-stage-fi-演进设计)、[总路线](../../roadmaps/autustry.md)、[AGE 2D 能力盘点](../../designs/age-2d-runtime.md#既有音频粒子与导航能力盘点)。
- **主线基线**：`D:/autostack/autustry` `main` `3d68ae5fe07f92bcf19da3f790a4adf755a7da56`（PLAN-029 已合入归档清理）。
- **授权范围**：仅在 `D:/autostack/.wt/autustry-030/autustry`（分支 `plan-030-onset-fog-minimap-pathfinder`）开发实施；不改动 `auto-ui` / `auto-lang`、不修改既有 `plan-019..029` 产物、不推送远端、不写 `specs.json`。

## 5. 详细设计

### 规范增量

- **SD-01 · `docs/designs/autustry-game.md`**：扩展 `examples/onset_play/` 至 Stage H，新增 `4×4` `fog` `TileLayerV2` 动态战争迷雾与切包揭雾重放、AGE `Minimap2dConfig` + 烘焙 `minimap_onset.png` 实时小地图、全峡谷 `onset.msav` 通行图与受界 `32×32` Grid BFS 绕障寻路（含不可达负例与路径点渲染）、RTS 两角拉框子集多选与定向移动，并关闭 PLAN-029 审查备忘 `N-02`。关联 `AC-01`–`AC-04`。
- **SD-02 · 底层引擎规范**：无增量（零改动 `auto-ui` / `auto-lang`）。

### 另行声明的文档更新

归档时同步更新 `docs/designs/autustry-game.md`、`docs/roadmaps/autustry.md`、`docs/roadmaps/autustry-game.md`、`examples/onset_play/README.md` 与 `docs/reports/030-onset-fog-minimap-pathfinder.md`。不写 `specs.json`。

## 6. 测试设计

以下初始均为**未执行**；work 执行并记录，review 独立复跑与核验。全部日常无 `--shots` 用例单项严格 `<= 10.000s`（`limit_sec = 9.4`）。

- **V01 · 清单与图层/小地图/通行网校验**：`test_onset_fog_rts.py --case fog_minimap_nav_manifest`，核对 `stage="H"`、主备 `fog` 图层索引一致、`minimap_onset.png` SHA-256、`project.json` `minimap.enabled == True` 与 `nav_corridor` 统计。
- **V02 · Stage H 迷雾/小地图/寻路/拉框 (`tests/inspection/test_onset_fog_rts.py`)**：6 项（`fog_minimap_nav_manifest`、`fog_of_war_shroud_and_dynamic_reveal`、`realtime_minimap_render_and_toggle`、`pathfinder_obstacle_avoidance_and_blocked_guard`、`rts_box_selection_subset_and_move`、`fallback_2048_fog_minimap_persist`）。
- **V03 · 截图高清目视核验**：`--shots` 导出 `01_fog_shroud_malis1.png`..`06_fog_minimap_2048.png` 至 `D:/autostack/plan-artifacts/plan-030/autustry-fog-rts/shots/`，确认迷雾遮罩与揭示对比、小地图与标记叠加清晰无遮挡、青色绕障路径点、绿框子集多选与 2048 保持。
- **V04 · 全阶段 42/42 回归、卫生检查与独立终审**：复跑 Stage H/G/F/E/D/C/B 全部 42 项用例（单项 `<= 10.000s`），检查 `py_compile`、Markdown 相对链接、`git diff --check`、`specs.json == 0`；`T-06` 出具 `pass`。

## 7. 验收标准

- **AC-01 · V01**：`metrics.json` `stage == "H"`，主备 `fog` 图层索引、`__fog_unseen` 编号、`minimap_onset.png` SHA-256 及 `nav_corridor` 一致且有效。
- **AC-02 · V02**：`test_onset_fog_rts.py` 6/6 全通过且单项 `<= 10.000s`，覆盖未探索迷雾遮蔽与动态揭雾亮度提升、`Fog` / `Map` 开关、`minimap_rendered` 状态、BFS 绕墙路径与不可达负例、RTS 拉框子集选中与定向移动、以及 Fallback 2048 迷雾/小地图保持。
- **AC-03 · V03**：6 张截图晚于最终构建并经高清目视核验通过，零 HUD 重叠且视觉语义清晰。
- **AC-04 · V04**：Stage G/F/E/D/C/B 36/36 既有回归全通过且单项 `<= 10.000s`；语法/链接/`git diff --check`/`specs.json` 检查通过。
- **AC-05 · V04**：独立 `T-06` 终审出具 `pass`。

## 8. 执行步骤

共享计划单写：`D:/autostack/autustry/docs/plans/030-onset-fog-minimap-pathfinder.md`。
工作树：`D:/autostack/.wt/autustry-030/autustry`（分支 `plan-030-onset-fog-minimap-pathfinder`）。
产物根：`D:/autostack/plan-artifacts/plan-030/autustry-fog-rts/`。

- [x] T-01 work · 依赖无 · 扩展 `examples/onset_play/build.py`（`fog_shroud.png` / `fog` 图层、`minimap_onset.png` / `minimap` 配置 / `mm_overlay`、`Map`/`Fog`/`Box Sel [B]` 按钮、全峡谷通行函数 `is_nav_passable`、`stage="H"`）。V01、AC-01。
- [x] T-02 work · 依赖 T-01 · 扩展 `examples/onset_play/onset_play.at`（动态揭雾与切包重放、小地图开关、受界 `32×32` Grid BFS 绕障寻路与青色路径点、两角拉框子集多选、修复 PLAN-029 `N-02`）。AC-02。
- [x] T-03 work · 依赖 T-02 · 重建 `main`/`compact`、生成 `Open-Onset-FogRTS.cmd`、新增并跑通 `tests/inspection/test_onset_fog_rts.py` 6/6、导出并高清目视核验 6 张截图。V02、V03、AC-02、AC-03。
- [x] T-04 work · 依赖 T-03 · 全阶段 42/42 日常回归（Stage H/G/F/E/D/C/B 均 `<= 10.000s`）。V04、AC-04。
- [x] T-05 work · 依赖 T-04 · 更新 `examples/onset_play/README.md`，通过语法/链接/`git diff --check`，工作树提交并置 `execution_done`。V04、AC-04。
- [x] T-06 review · 依赖 T-05 · 独立终审 AC-01–AC-05 与 SD-01，提交 `docs/reviews/030-onset-fog-minimap-pathfinder.md` 并置 `reviewed`。AC-05。
- [x] T-07 merge · 变基快进合入本地 `main`、发布 `docs/reports/030-onset-fog-minimap-pathfinder.md`、归档并执行受护清理（未推送远端）。

## 9. 复审记录

2026-12-30 · stage: new · PLAN-030 r1 · outcome: pass · next: work。PLAN-029（Stage G）已合入归档清理（`3d68ae5`），正式启动 Stage H（战争迷雾、实时小地图、网格寻路避障与拉框 RTS 指挥），零改动 `auto-ui` / `auto-lang`。语义基线为本计划首次提交的 §1 至 §8。

2026-12-30 · stage: work · PLAN-030 r1 · outcome: execution_done · next: review (T-06)。
- **工作树与提交**：`D:/autostack/.wt/autustry-030/autustry`（分支 `plan-030-onset-fog-minimap-pathfinder`），提交 `55d8db38f84100cb2492a3f4133198a929584e6c`（9 文件，`+1044 / -43`，含新增 `tests/inspection/test_onset_fog_rts.py`）。零改动 `auto-ui` / `auto-lang`；复用 PLAN-028 `--release` `age-2d-window.exe`。
- **关键工程发现与解决**：(1) 无头模式下 `minimap_rendered` 仅在执行 `shot()` 调用 `render.rs` 后更新，故 `realtime_minimap_render_and_toggle` 与 `fallback_2048_fog_minimap_persist` 显式发射 `shot(...)` 确保日常运行真实校验渲染状态 `True -> False -> True`；(2) `pathfinder_obstacle_avoidance_and_blocked_guard` 初版负例点击 `(299.5, 412.5)` 被右侧 `build_bar`（`x=1084..1268`）遮挡，修正为屏幕内可见岩壁 `(292.5, 404.5)`（`px=976.5`）；(3) `mean_luma` 切换至 Pillow `get_flattened_data()` 消除弃用警告；(4) 同步关闭 PLAN-029 审查备忘 `N-02`。
- **全阶段 42/42 日常回归（无 `--shots`，严格 `<= 10.000s`）**：
  - Stage H `test_onset_fog_rts.py`：**6/6 PASS**（`0.344s`–`7.135s`；`shrouded=4958, initial_revealed=116, fogRevealed=39, lumaShroud=35.33 -> lumaReveal=97.68, pathDetours=1, pathWaypoints=4, pathBlocked=1, tanks=3, boxSelections=1, selectedTanks=1, boxMovedCount=1, minimap_rendered=true`）
  - Stage G `test_onset_weapons_ai.py`：**6/6 PASS**（`0.184s`–`5.095s`）
  - Stage F `test_onset_audio_fx.py`：**6/6 PASS**（`0.077s`–`2.371s`）
  - Stage E `test_onset_combat.py`：**6/6 PASS**（`0.101s`–`2.349s`）
  - Stage D `test_onset_logistics.py`：**6/6 PASS**（`0.102s`–`2.144s`）
  - Stage C `test_onset_build.py`：**6/6 PASS**（`0.103s`–`1.997s`）
  - Stage B `test_onset_play.py`：**6/6 PASS**（`0.098s`–`2.082s`）
- **截图与卫生**：`01_fog_shroud_malis1.png`..`06_fog_minimap_2048.png` 6/6 高清目视核验通过（`04` 清晰展示青色 BFS 绕墙路径点，`05` 清晰展示绿框仅选中 `stell 0`）；`py_compile` 8/8 OK、`git diff --check` rc=0、`specs.json == False`。

2026-12-30 · stage: review · PLAN-030 r1 · outcome: pass · next: merge (T-07)。
- **终审身份**：`reviewed_commit: 55d8db38f84100cb2492a3f4133198a929584e6c`；独立终审报告 `docs/reviews/030-onset-fog-minimap-pathfinder.md`（提交 `3ddff066876177461960766abd5fe27bd04b3aca`）。
- **结论**：`verdict: pass`，0 阻断缺陷；独立复跑 **42/42 PASS**（`0.080s`–`6.301s`），6/6 高清截图通过，`py_compile` 8/8 与 Markdown 链接 `770/770` 全过；非阻断备忘 `N-01`（`auto-ui` `find_occupied_bounds` 边界）、`N-02`/`N-03`（UI 与注释微调）。

2026-12-30 · stage: merge (archived & cleaned) · PLAN-030 r1 · outcome: archived · next: Stage I (PLAN-031)。
- **合入身份**：变基至 `main`（`266696a`）并 `--ff-only` 快进合入至 `962bfe2`（`range-diff`: `55d8db3 = df44968`, `3ddff06 = 962bfe2`）；合入后冒烟 18/18 PASS（`0.077s`–`7.070s`）；未推送远端。
- **报告与归档**：发布 [交付报告](../../reports/030-onset-fog-minimap-pathfinder.md)，更新 [上层设计](../../designs/autustry-game.md)、[引擎设计](../../designs/age-2d-runtime.md)、[总路线](../../roadmaps/autustry.md) 与 [上层路线](../../roadmaps/autustry-game.md)，移入 `docs/plans/archived/030-onset-fog-minimap-pathfinder.md`，清理工作树/分支并登记 `autustry-030` 至 `policy.json`。

## 10. 待澄清事项

- 若 `mm_overlay` `TextureRect` 在 `strict_textures=True` 下报错或遮蔽 `Minimap2dConfig` 实时标记，需核对透明通道/层级并按需调整透明度。
- 若 `fog` 图层 JSON 体积或 BFS 扩展使任意日常用例超过 `9.0s`，立即暂停并上报耗时构成。
