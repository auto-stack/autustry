# PLAN-030 独立终审报告 · Stage H：战争迷雾、实时小地图、网格寻路避障与拉框 RTS 指挥

- **Plan ID & Revision**: `PLAN-030`（`onset-fog-minimap-pathfinder`），`plan_revision: 1`
- **Review Scope**: `review_scope: final`
- **Verdict**: **`pass`**（绑定 `reviewed_commit: 55d8db38f84100cb2492a3f4133198a929584e6c`）
- **Reviewer**: 独立终审子代理（与 `T-01`–`T-05` 实施会话隔离；独立完成代码/契约审计、`fog`/`minimap`/`nav_corridor` 清单与图块集核验、6 张高清截图逐张目视核验及像素级测量、7 套 42/42 日常回归独立复跑、静态卫生与只读 `auto-ui` 小地图投影核查；未修改任何代码、未改写主检出 `docs/plans/030-onset-fog-minimap-pathfinder.md`、未合入、未推送、未写入 `specs.json`）
- **Reviewed At**: 2026-12-30

## 1. 冻结基线与范围核验

| 仓库 | 工作树 / 路径 | 分支 | 基线 commit | 精确 `reviewed_commit` | 工作树状态 | `git diff --check` | `specs.json` |
|---|---|---|---|---|---|---|---|
| `autustry`（共享计划） | `D:/autostack/autustry` | `main` | `266696a3ca24afc717100218e7899c69432ebabd` | 主检出 `docs/plans/030-onset-fog-minimap-pathfinder.md`（`plan_revision: 1`, `status: execution_done`） | 未改写 | — | — |
| `autustry`（实施工作树） | `D:/autostack/.wt/autustry-030/autustry` | `plan-030-onset-fog-minimap-pathfinder` | `ebffff7` | **`55d8db38f84100cb2492a3f4133198a929584e6c`**（9 文件，`+1044 / -43`） | clean（审后仅新增本文件独立 doc-only commit） | exit `0` | `0` |
| `auto-ui` / `auto-lang` | — | — | — | 零改动（直接复用 PLAN-028 预建 `--release` `age-2d-window.exe`） | 未触碰 | — | — |

- **复用 `--release` 播放器核验**：
  - 路径：`D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/bin/age-2d-window.exe`
  - SHA-256：`920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`（与 PLAN-030 声明完全一致）。
- **产物与时间戳溯源核验（UTC）**：
  - `projects/main/metrics.json`：`2026-12-30T02:16:24.2305834Z`（`29730` bytes，`stage="H"`）。
  - `projects/compact/metrics.json`：`2026-12-30T02:16:28.0451829Z`（`29730` bytes，`stage="H"`）。
  - 6 张交付截图：`2026-12-30T02:16:30.5474514Z`–`2026-12-30T02:16:47.1357701Z`，**全部严格晚于 `projects/{main,compact}` 构建时间**。
  - `Open-Onset-FogRTS.cmd`：`2026-12-30T02:18:28.8450849Z`（`204` bytes；指向 PLAN-028 `age-2d-window.exe --window --project D:\autostack\plan-artifacts\plan-030\autustry-fog-rts\projects\main\project`）。
- **审阅限制**：未重新编译 Rust、未修改 `projects/`；全部 42 项日常回归均基于 PLAN-028 预建播放器与 PLAN-030 预建工程顺序独立复跑，零隐式编译。

## 2. 验收标准（`AC-01`–`AC-05`）与代码证据映射

| AC | 结论 | 代码、契约与测试证据 |
|---|---|---|
| **AC-01** | **通过** | `main` / `compact` `metrics.json` 均记录 `stage="H"`、`fog`（`layer_index=23, cell_size=4, shrouded=4958, initial_revealed=116, tile_id=2294`）、`minimap`（`atlas="minimap_onset", anchor_px=[196, 112, 148, 148], sha256="96275b31858625b1012ace78f05f741184aaa36a7e11d536a799bb02db2948e2"`）、`nav_corridor`（`bounds=[238, 340, 170, 432], rects=319`）。`tileset_4096.json` 与 `tileset_2048.json`（含 `main` / `compact`）注册完全一致的 `__fog_unseen`（`id=2294, solid=false, size_world=[4.0, 4.0], anchor=[0.125, 0.125]`）且全部瓦片 `solid: false`（`solid:true: 0`）。`project.json` `minimap.enabled == true`。`test_onset_fog_rts.py::fog_minimap_nav_manifest` 独立复跑通过（`0.433397s`）。 |
| **AC-02** | **通过** | 独立复跑 `tests/inspection/test_onset_fog_rts.py` **6/6 PASS**（无 `--shots`，`0.433397s`–`6.300914s`，严格 `<= 10.000s`）：完整覆盖未探索区域迷雾遮蔽与动态揭雾亮度提升（`fogRevealed=39, lumaShroud=35.33 -> lumaReveal=97.68, l_fog_after_toggle="false"`）、`Map` 开关与 `minimap_rendered` 状态切换（`True -> False -> True`）、受界 `32×32` Grid BFS 绕墙路径与不可达负例拒移（`tanks=2, pathDetours=1, pathWaypoints=4, pathBlocked=1, buildMsg="Path Blocked"`）、两角拉框子集多选与定向移动（`tanks=3, boxSelections=1, selectedTanks=1, boxMovedCount=1`）、以及 Fallback 2048 切包揭雾重放与小地图保持（`pack="fallback", fogRevealed=37, minimap_rendered=true`）。 |
| **AC-03** | **通过**（含注记 `N-01`–`N-03`） | 全部 6 张截图（`01_fog_shroud_malis1.png`..`06_fog_minimap_2048.png`）均严格晚于 `projects/{main,compact}` 并以 `MediaResolution: "high"` 逐张核验通过（详见第 5 节）。迷雾遮蔽/揭雾亮度对比鲜明、BFS 青色 4 拐点真实绕过 3 格铍墙、绿色选框仅选中 `stell 0`、`BUILD · STAGE H` 与状态栏文字清晰可读；已记录 `auto-ui` 非插画小地图投影裁切限制（`N-01`）及右下角 `Map`/`Fog` 装饰小点/边框细节（`N-02`）。 |
| **AC-04** | **通过** | 独立复跑 Stage G/F/E/D/C/B 全部 6 套既有回归（**36/36 PASS**，无 `--shots`，`0.080387s`–`4.183043s`），连同 Stage H 合计 **42/42 PASS** 且全部 `<= 10.000s`（含外层 `wall` 时间 `<= 6.366654s`）。卫生检查：`py_compile` 8/8 OK、`docs/` Markdown 相对链接 `770/770`（0 失效）、`git diff --check ebffff7..55d8db3` exit `0`、`specs.json` 数量为 `0`。 |
| **AC-05** | **通过** | 独立 `T-06` 终审结论为 **`pass`**，见第 6–7 节注记、冻结文档增量与合并门禁。 |

## 3. 代码 diff 关键不变量审计（`ebffff7..55d8db38f84100cb2492a3f4133198a929584e6c`）

- **零 Stage B–G HUD 按钮坐标回归**：`build.py` 中 `b_t0..b_mine`（`y=104..521`）、左侧栏（`b_fol..p2048`）及顶部战斗栏（`b_fab..b_atk`）坐标逐行核对完全未变；Stage H 新增 `b_mm` `(12, 553, 77, 23)`、`b_fog` `(95, 553, 77, 23)`、`b_box` `(12, 581, 160, 23)` 均位于原静态图例位 `y=553..604` 内。
- **真实动态战争迷雾与切包重放**：`reveal_fog_circle` 通过 `set_tile|layer_fog()|gx*4|gy*4|tile_empty_id()` 真实擦除 `fog` 层遮罩瓦片，记录 `1500000 + gx*128 + gy` 去重标志与有序重放数组 `1600000 + cnt`（上限 `1024`）；`zone_entered` 回调 `replay_fog_revealed`、`sync_fog`、`sync_minimap_flag`；高 ID 基址审计（`900000..1720000`）无跨表重叠。
- **真实 `Minimap2dConfig` + `mm_overlay`**：`project.json` 启用 `minimap`（`enabled: true, illustrated: false, anchor_px: [196.0, 112.0, 148.0, 148.0], show_nodes: true`），叠加透明背景 `minimap_onset.png`（`128×128`）`TextureRect`；`tog_minimap` 同步切换 `set_minimap` 与 `ui_show|mm_overlay`。
- **真实网格寻路避障与负例**：`is_nav_north` / `is_nav_mid` / `is_nav_south` / `is_nav_passable` 由 `onset.msav` 导出 `319` 个矩形；`nav_is_blocked` 叠加动态 `is_core_tile` 与 `is_occupied`（`occ_b == 1`）；`bfs_find_path` 含视线快路径与受界 `32×32` 世代标记 Grid BFS（`head < 512`, `tail < 1024`）及共线拐点简化（最多 `24` 点）。像素反解 `04_pathfinder_wall_detour.png` 确认 4 个青色拐点精准位于世界坐标 `(285, 404) -> (285, 402) -> (289, 402) -> (289, 404)`，真实绕开 `x=286, y=403..405` 的 3 格铍墙。不可达实心岩壁负例 `(292.5, 404.5)` 直接拦截并递增 `pathBlocked=1`。
- **PLAN-029 `N-02` 已修复**：`onset_play.at` lines 3488–3492 先计算 `ndx = vec2.norm_x(fx - ex, fy - ey)` 与 `ndy = vec2.norm_y(fx - ex, fy - ey)`，再更新 `ex` / `ey`。
- **真实两角拉框子集多选**：`fire_at`（`tool == 15`）先记录角点 1 并在 `update()` 实时绘制 `box_e0..3`，角点 2 对 `u=0..3` 逐辆执行矩形包含判断（框内 `sel=1`、框外 `sel=0`）并转入指挥模式，后续移动仅递增实际下令单位数 `boxMovedCount`。
- **安全与零抖动约束**：`camera_shake` / `cam_shake` 检索命中 `0` 次；`build.py` 无 `solid: true` 写入，构建产物 `tileset_4096.json` / `tileset_2048.json` 全部瓦片 `solid:true == 0`。
- **既有测试改动审计**：`test_onset_build.py`、`test_onset_combat.py`、`test_onset_logistics.py`、`test_onset_audio_fx.py`、`test_onset_weapons_ai.py` 仅在 `stage` 允许列表追加 `"H"`，零断言弱化。

## 4. 本次独立复跑实测结果与耗时（无 `--shots`，`<= 10.000s`）

全部 **42/42** 项用例均基于 PLAN-028 预建播放器与 PLAN-030 工程顺序独立复跑（未开启 `--shots`）：

### 4.1 Stage H `tests/inspection/test_onset_fog_rts.py`（6/6 PASS）

| Case ID | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | 外层 `wall` (s) | 关键输出 | Result |
|---|---:|---:|---:|---:|---:|---|---|
| `fog_minimap_nav_manifest` | `0.433160` | `0.000012` | `0.000225` | `0.433397` | `0.463264` | `layer=23, shrouded=4958, initial=116, rects=319` | **PASS** |
| `fog_of_war_shroud_and_dynamic_reveal` | `2.097988` | `2.163513` | `0.001094` | `4.262595` | `4.299805` | `fogRevealed=39, lumaShroud=35.33 -> 97.68, l_fog="false"` | **PASS** |
| `realtime_minimap_render_and_toggle` | `0.173485` | `6.126522` | `0.000907` | `6.300914` | `6.366654` | `on=true, off=true, restored=true` | **PASS** |
| `pathfinder_obstacle_avoidance_and_blocked_guard` | `0.067261` | `2.026624` | `0.000536` | `2.094420` | `2.126139` | `tanks=2, pathDetours=1, pathWaypoints=4, pathBlocked=1` | **PASS** |
| `rts_box_selection_subset_and_move` | `0.226950` | `2.091017` | `0.000450` | `2.318417` | `2.355861` | `tanks=3, boxSelections=1, selectedTanks=1, boxMovedCount=1` | **PASS** |
| `fallback_2048_fog_minimap_persist` | `0.145430` | `2.159965` | `0.000654` | `2.306049` | `2.340679` | `pack=fallback, fogRevealed=37, minimap_rendered=true` | **PASS** |

### 4.2 Stage G `tests/inspection/test_onset_weapons_ai.py`（6/6 PASS）

| Case ID | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | 外层 `wall` (s) | 关键输出 | Result |
|---|---:|---:|---:|---:|---:|---|---|
| `preset_743_manifest_and_layers` | `0.183709` | `0.000005` | `0.000213` | `0.183927` | `0.221181` | `total=743, tactical_malis=14` | **PASS** |
| `real_flying_projectile_armor_and_pierce` | `0.180045` | `1.954357` | `0.000478` | `2.134881` | `2.171328` | `projHits=11, pierceHits=4, malisBldgsDestroyed=1` | **PASS** |
| `enemy_malis_breach_counterfire_and_repair` | `0.112692` | `2.409484` | `0.000976` | `2.523152` | `2.570864` | `enemyTurretShots=1, stell0Hp=680, repaired=6` | **PASS** |
| `enemy_tank_fabricator_spawns_malis_stell` | `0.063385` | `2.052908` | `0.000379` | `2.116672` | `2.147804` | `enemyUnitsSpawned=2` | **PASS** |
| `core_destruction_chain_explosion_and_ammo_guard` | `1.922451` | `2.259882` | `0.000710` | `4.183043` | `4.218490` | `turretNoAmmo=1, chainDestroyed=12, malisBldgsDestroyed=14, victory=true` | **PASS** |
| `fallback_2048_destroyed_buildings_persist` | `0.064517` | `1.868266` | `0.000478` | `1.933260` | `1.964306` | `pack=fallback, malisBldgsDestroyed=2` | **PASS** |

### 4.3 Stage F `tests/inspection/test_onset_audio_fx.py`（6/6 PASS）

| Case ID | 内层 `seconds` | 外层 `wall` (s) | Result |
|---|---:|---:|---|
| `audio_assets_and_manifest_parity` | `0.080387` | `0.117056` | **PASS** |
| `ambient_bgm_and_build_sfx_fx` | `1.734031` | `1.763934` | **PASS** |
| `evoke_fire_and_mine_beam_fx` | `1.697750` | `1.731857` | **PASS** |
| `fabricate_stell_and_turret_fire_fx` | `2.008066` | `2.040215` | **PASS** |
| `malis_core_explosion_and_victory_audio` | `2.360352` | `2.394662` | **PASS** |
| `fallback_2048_audio_fx_parity` | `1.724053` | `1.754355` | **PASS** |

### 4.4 Stage E `tests/inspection/test_onset_combat.py`（6/6 PASS）

| Case ID | 内层 `seconds` | 外层 `wall` (s) | Result |
|---|---:|---:|---|
| `manifest` | `0.102179` | `0.133925` | **PASS** |
| `fabricate_stell_tank` | `1.929349` | `1.959737` | **PASS** |
| `rts_command_and_move` | `2.092367` | `2.123373` | **PASS** |
| `breach_turret_and_damage` | `1.881586` | `1.912704` | **PASS** |
| `destroy_malis_cores_victory` | `2.362337` | `2.393685` | **PASS** |
| `pack_2048_combat` | `2.134685` | `2.165673` | **PASS** |

### 4.5 Stage D `tests/inspection/test_onset_logistics.py`（6/6 PASS）

| Case ID | 内层 `seconds` | 外层 `wall` (s) | Result |
|---|---:|---:|---|
| `manifest` | `0.102128` | `0.132632` | **PASS** |
| `power_grid_and_beam_node` | `1.856685` | `1.890822` | **PASS** |
| `router_and_bridge_logistics` | `2.068179` | `2.099056` | **PASS** |
| `smelt_silicon_chain` | `2.181305` | `2.216975` | **PASS** |
| `evoke_mine_and_controls` | `1.869150` | `1.910365` | **PASS** |
| `pack_2048_logistics` | `1.996230` | `2.029251` | **PASS** |

### 4.6 Stage C `tests/inspection/test_onset_build.py`（6/6 PASS）

| Case ID | 内层 `seconds` | 外层 `wall` (s) | Result |
|---|---:|---:|---|
| `manifest` | `0.103255` | `0.137462` | **PASS** |
| `build_ghost_and_rotate` | `1.765752` | `1.797746` | **PASS** |
| `mine_and_transport_to_core` | `2.015971` | `2.047999` | **PASS** |
| `turbine_power_on_vent` | `1.777283` | `1.809810` | **PASS** |
| `wall_and_deconstruct_refund` | `1.872068` | `1.906443` | **PASS** |
| `pack_2048_economy` | `1.911953` | `1.945048` | **PASS** |

### 4.7 Stage B `tests/inspection/test_onset_play.py`（6/6 PASS）

| Case ID | 内层 `seconds` | 外层 `wall` (s) | Result |
|---|---:|---:|---|
| `manifest` | `0.117559` | `0.149799` | **PASS** |
| `spawn_and_fly` | `2.198845` | `2.228999` | **PASS** |
| `aim_and_fire` | `2.108646` | `2.141029` | **PASS** |
| `camera_modes` | `2.098236` | `2.130256` | **PASS** |
| `pack_2048` | `2.045919` | `2.077946` | **PASS** |
| `pack_switch_and_layers` | `2.074121` | `2.105579` | **PASS** |

## 5. 全部 6 张截图高清目视核验结论（`AC-03` PASS）

全部 6 张 PNG 均以 `MediaResolution: "high"` 逐张核验（时间戳均晚于 `projects/{main,compact}`）：

- `01_fog_shroud_malis1.png`（Main 4096）：右侧显示 `BUILD · STAGE H`，状态栏 `Fog: 0`；未探索的 Malis Base 1 区域被深暗迷雾层覆盖（对比 `02` 亮度差异显著），左上角小地图内 `minimap_onset.png` 清晰呈现峡谷、矿脉与基地位置（动态标记投影限制见 `N-01`）。
- `02_fog_revealed_advance.png`（Main 4096）：`evoke` 飞抵 Malis Base 1 核心，`Fog: 39`，同一区域迷雾真实清除、画面明亮清晰。
- `03_minimap_active.png`（Main 4096）：玩家核心盆地初始半径 `24` 明亮无雾，`Fog: 0`，小地图激活显示烘焙地形层（详见 `N-01` 与 `N-02`）。
- `04_pathfinder_wall_detour.png`（Main 4096）：清晰展示 `x=286, y=403..405` 三格铍墙与目标圈，**4 个青色路径点**准确描绘经北侧绕墙的 BFS 折线（像素反解 `(285,404) -> (285,402) -> (289,402) -> (289,404)`），`Stell:2 / Pwr:+60 (L:3) / Fog:12`。
- `05_rts_box_select_subset.png`（Main 4096）：清晰展示绿色四边拉框仅选中左上角 `stell 0`（带绿色选中圈），下方靠近 `tank-fabricator` 的 `stell 1` 未被选中；右侧提示 `Box Selected! Click move`，`Stell: 3 / Fog: 11`。左上框边按 HUD 层级位于小地图下方属预期表现。
- `06_fog_minimap_2048.png`（Fallback 2048）：左侧与底部均切换为 `Fallback 2048`（`Fog: 37 / BGM: ambient`），小地图与揭雾状态在切包后正常保持。

## 6. 非阻塞注记（Non-blocking Notes）

- **`N-01`（`auto-ui` 引擎既有边界：512×512 地图非插画小地图实时标记固定在右下角）**：只读核查 `D:/autostack/auto-ui/crates/autographics-auto-driver/src/window2d/render.rs:1931` 与 `mod.rs:5426` 确认：`illustrated: false` 分支调用 `find_occupied_bounds(&self.map)`，而该函数仅扫描 `[-64..128, -64..128]`，未使用 `zone.camera_bounds: [0, 0, 512, 512]`。因此在 `512×512` The Onset 地图上，实时 `evoke` 黄色方块（及相机视口框/节点标记）被 `proj()` 夹紧到 `(u=1.0, v=1.0)`——在 `01`..`06` 全部截图中黄色方块均位于小地图右下角。由于 PLAN-030 明确冻结“零改动 `auto-ui` / `auto-lang`”，建议在 Stage I 或独立 `auto-ui` 修复计划中让 `find_occupied_bounds` 覆盖完整地图（或非插画分支优先尊重 `zone.camera_bounds`），届时 `mm_overlay` 即可叠加精确对齐的实时视野框与单位点。
- **`N-02`（右下角新增按钮视觉微瑕）**：局部放大 `03_minimap_active.png` 可见：`dot_mm` / `dot_fog`（`y=561`）垂直位置高于 `Map` / `Fog` 文本基线，且 `b_fog`（`95, 553, 77, 23`）在 `y≈553..576` 区间轻微遮断了右侧琥珀色装饰边 `b_acc`（`x=180`）。文本仍清晰可读且全部点击测试命中准确，建议随 Stage I 统一微调尺寸与基线。
- **`N-03`（注释与小细节清理）**：
  - `examples/onset_play/build.py:189` 注释写 `2px TextureRect inset`，实际 `(200, 116, 140, 140)` 相对 `[196, 112, 148, 148]` 为四周 `4px` 内缩。
  - `examples/onset_play/onset_play.at:3580` 仍保留 PLAN-029 `N-01` 的过期注释 `(2 sub-steps/tick)`（实际代码运行 4 子步）。
  - `tests/inspection/test_onset_fog_rts.py:30-32` 按钮注释写 `(12, 552, 77, 25)` / `(95, 552, 77, 25)` / `(12, 580, 160, 24)`，与 `build.py` 实际 `(12, 553, 77, 23)` / `(95, 553, 77, 23)` / `(12, 581, 160, 23)` 差 `1–2px`（点击坐标均命中真实按钮内部）。
  - `step_combat` line 3386 仅在 `u == 0` 到达目标时调用 `hide_path_dots()`；`show_path_dots` 使用整数瓦片角点 `(wx, wy)` 而非瓦片中心 `(wx + 0.5, wy + 0.5)`（`04` 中可见约 `0.5` 格轻微偏移）。

## 7. 冻结文档增量与待闭环门禁（`T-07 merge`）

- **本轮评审提交**：独立 doc-only commit 仅新增 `docs/reviews/030-onset-fog-minimap-pathfinder.md`，保持 `reviewed_commit: 55d8db38f84100cb2492a3f4133198a929584e6c` 不变。
- **规范增量**：`SD-01`（`docs/designs/autustry-game.md` 扩至 Stage H；`SD-02` 底层引擎零增量）。`supersedes_spec_components: []`、`new_spec_components: []`、`touched_goals: []`；零 `specs.json` 写入。
- **T-07 merge 待办**：
  1. 在主检出 `D:/autostack/autustry` 更新 `docs/plans/030-onset-fog-minimap-pathfinder.md` §9 `stage: review` 回执与状态（`pass` → `reviewed` → `merged`）；
  2. 同步 `docs/designs/autustry-game.md`（并标注 `N-01` `auto-ui` 小地图边界）、`docs/roadmaps/autustry.md`、`docs/roadmaps/autustry-game.md` 与交付报告 `docs/reports/030-onset-fog-minimap-pathfinder.md`，归档计划至 `docs/plans/archive/`；
  3. 变基快进合入本地 `main`（不推送远端、不写 `specs.json`），受护清理工作树 `D:/autostack/.wt/autustry-030/autustry` 与分支 `plan-030-onset-fog-minimap-pathfinder`。
