# PLAN-031 独立终审报告 · Stage I：CTE 实体注册/分组调度、原版 MLog 关卡目标、`evoke` 建造光束与 G7/E5 会话存读档

- **Plan ID & Revision**: `PLAN-031`（`onset-cte-mlog-save`），`plan_revision: 1`
- **Review Scope**: `review_scope: final`
- **Verdict**: **`pass`**（绑定 `reviewed_commit: 68e31474340fd988698880af502c8c1b2fc152ab`）
- **Reviewer**: 独立终审子代理（`T-06`，与 `T-01`–`T-05` 实施会话隔离；独立完成 git 基线与代码 diff 审计、`onset.msav` MLog 与 `cte_model`/`save_dir` 清单核验、6 张高清截图逐张目视核验、8 套 **48/48** 日常回归独立复跑、静态卫生检查与 `saves/` 残留核验；未修改任何代码、未改写主检出 `docs/plans/031-onset-cte-mlog-save.md`、未合入、未推送、未写入 `specs.json`）
- **Reviewed At**: 2026-12-30

## 1. 冻结基线与范围核验

| 仓库 | 工作树 / 路径 | 分支 | 基线 commit | 精确 `reviewed_commit` | 工作树状态 | `git diff --check` | `specs.json` |
|---|---|---|---|---|---|---|---|
| `autustry`（共享计划） | `D:/autostack/autustry` | `main` | `a0b9eb57cd7bee34ecdf5dcdfe85d849eb41fa07` | 主检出 `docs/plans/031-onset-cte-mlog-save.md`（`plan_revision: 1`, `status: execution_done`） | 未改写 | — | `False` |
| `autustry`（实施工作树） | `D:/autostack/.wt/autustry-031/autustry` | `plan-031-onset-cte-mlog-save` | `cac2a72` | **`68e31474340fd988698880af502c8c1b2fc152ab`**（10 文件，`+754 / -96`） | clean（审后仅新增本文件独立 doc-only commit） | exit `0` | `False` |
| `auto-ui` / `auto-lang` | — | — | — | 零改动（直接复用 PLAN-028 预建 `--release` `age-2d-window.exe`） | 未触碰 | — | — |

- **复用 `--release` 播放器核验**：
  - 路径：`D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/bin/age-2d-window.exe`
  - SHA-256：`920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`（与 PLAN-031 声明完全一致）。
- **产物与时间戳溯源核验**：
  - `projects/` 最新文件 mtime：`1798597883.278`；
  - 6 张交付截图 mtime：`1798597886.204`–`1798597901.302`（**全部严格晚于 `projects/{main,compact}` 最终构建**）；
  - `Open-Onset-Full.cmd` 指向 PLAN-028 `age-2d-window.exe --window --project "D:\autostack\plan-artifacts\plan-031\autustry-cte-mlog-save\projects\main\project"`；
  - `tileset_4096.json` / `tileset_2048.json`（`main` / `compact` 共 4 份）均包含 `2294` 瓦片且 `solid_true=0, solid_false=2294`；
  - `projects/main/project/saves` 与 `projects/compact/project/saves` 在独立 48 项回归结束后均为 `False`（无残留）。
- **审阅限制**：未重新编译 Rust、未修改 `projects/`；全部 48 项日常回归均基于 PLAN-028 预建播放器与 PLAN-031 预建工程顺序独立复跑，零隐式编译。

## 2. 验收标准（`AC-01`–`AC-05`）与代码证据映射

| AC | 结论 | 代码、契约与测试证据 |
|---|---|---|
| **AC-01** | **通过** | `main` / `compact` `metrics.json` 均记录 `stage="I"`、`save_dir="saves"`、`mlog_processors`（`count=4`, `flags=["breachAmmo", "defStart", "defDone", "openMap"]`，offset `132709/132869/133033/150994`，字节数 `120/166/127/134` 及对应 SHA-256）、`cte_model`（`registry_capacity=128`, `groups=["economy", "combat", "mlog_world", "fx"]`, 12 类实体）。`project.json`（`main` / `compact`）均配置 `save_dir="saves"`。`test_onset_cte_mlog_save.py::cte_mlog_save_manifest` 独立复跑通过（`inner=0.067201s`, `wall=0.096997s`）。 |
| **AC-02** | **通过** | 独立复跑 `tests/inspection/test_onset_cte_mlog_save.py` **6/6 PASS**（无 `--shots`，`0.067201s`–`5.565019s`，全部严格 `<= 10.000s`）：完整覆盖 CTE 票号单调递增、槽位回收与 4 组调度（`cteSerial=4, cteReused=1, cteLive=3, cteVisits=12`）、放置与拆除金色 `evoke_build_beam`（`buildBeams=2`）、MLog 5 步目标链与 2 辆 Malis `stell` 突袭兵（`mlogStep=5, mlogObj="Destroy Malis Base 2", mlogFlags="breachAmmo,defStart,defDone,openMap", mlogRaiders=2`）、无存档冷启动 `Load` 负例保护（`loadBlocked=1, buildMsg="No Save Found", beryllium="150"`）与跨进程冷启动落盘恢复（`saves=1, loads=1, power=60, fogRevealed=50, cteLive=3, mlogStep=2`）、以及 Fallback 2048 对等性（`pack="fallback", loads=1, cteLive=1, mlogStep=2`）。 |
| **AC-03** | **通过** | 全部 6 张截图（`01_cte_registry_build_beam.png`..`06_cte_mlog_save_2048.png`）均严格晚于最终构建并以 `MediaResolution: "high"` 逐张核验通过（详见第 5 节）。`Save`/`Load`、`Map`/`Fog`/`Box Sel [B]` 均像素级分离且零遮挡琥珀边条（关闭 PLAN-030 `N-02`）；金色建造光束、MLog 目标栏与存读档反馈文字清晰可读。 |
| **AC-04** | **通过** | 独立复跑 Stage H–B 全部 7 套既有回归（**42/42 PASS**，无 `--shots`，`0.078123s`–`6.078859s`），连同 Stage I 合计 **48/48 PASS** 且全部严格 `<= 10.000s`（最大内层 `6.079s`，最大外层 `6.116s`）。卫生检查：`py_compile` 9/9 OK、`docs/` Markdown 相对链接 `791/791`（0 失效）、`git diff --check cac2a72..68e3147` exit `0`、`specs.json` 均为 `False`。 |
| **AC-05** | **通过** | 独立 `T-06` 终审结论为 **`pass`**，见第 6–7 节注记、冻结文档增量与待闭环门禁。 |

## 3. 代码 diff 关键不变量审计（`cac2a72..68e31474340fd988698880af502c8c1b2fc152ab`）

- **零 Stage B–H HUD 按钮坐标回归 & 关闭 PLAN-030 `N-02`**：
  - 既有左侧栏、战斗栏、`b_t0..b_mine`（`y=104..521`）坐标完全未变；
  - `res_bar` `(240, 12, 800, 38)` 右端新增 `b_save` `(648, 6, 68, 26)` 与 `b_load` `(722, 6, 68, 26)`，显式传入 `min_size=[68, 26]`（`r_line` 收窄至 `w=626`，间距分别为 `8px` / `6px` / 右留 `10px`）；
  - `b_mm` `(12, 553, 77, 23)`、`b_fog` `(95, 553, 73, 23)`、`b_box` `(12, 581, 160, 23)` 均显式传入匹配 `min_size`，`b_fog` 右缘 `168` 距琥珀边条 `b_acc`（`x=180`）留出 `12px` 净空。
- **真实 CTE 票号注册表与 4 组调度器（高 ID 无冲突）**：
  - 实体池 `1800000..1800127` 与既有高 ID 基址（最高 `1720000`）完全无重叠；
  - `cte_reg_spawn` / `cte_reg_despawn` 实现单调 `cteSerial`、槽位回收计数 `cteReused` 及过期/非法票号守卫（`ticket <= 0` 与精确 `tk == ticket`）；
  - 逐行核对 11 类玩家建筑（`duct`, `bore`, `turb`, `wall`, `router`, `bridge`, `node`, `crusher`, `furn`, `fab`, `breach`，`L2298..L2751`）与友军 `stell`（`L3400` 死亡、`L3575` 制造）均完整成对挂载 spawn/despawn；
  - `cte_sched_tick`（`update()` 统一入口）每 tick 递增 `cteVisits += 4`，确定性依次推进 `economy`、`combat`（含 `evoke` `RepairBeamWeapon`）、`mlog_world`、`fx`（含 `step_build_beam`）；
  - **诚实范围边界**：`examples/onset_play/README.md` 已明确标注运行时注册与调度对齐 PLAN-017/018（`examples/cte/registry` / `scheduler`），多文件编译期代码生成仍保留在独立 `ac-av` 管线。
- **原版 `onset.msav` MLog 提取与目标/突袭兵引擎**：
  - `build.py::_extract_mlog_processors` 真实扫描并 zlib 解压 `onset.msav` 中 4 段包含 `breachAmmo` / `defStart` / `defDone` / `openMap` 的脚本，校验数量与标志集合并输出 offset/bytes/SHA-256；
  - `step_mlog_processors` 在 CTE 第 3 组驱动 5 步任务链，`defStart` 触发时于 `(286.0 + r*2.5, 366.0)` 刷出 2 辆 Malis `stell` 突袭兵并同步 `mlogStep` / `mlogObj` / `mlogFlags` / `mlogRaiders`。
- **真实金色 `evoke_build_beam`**：`wrap_place_fx` 在 `Placed` 与 `Removed` 分支均调用 `spawn_build_beam(me, tx, ty, pack)`（`#FFD37FEE`，持续 `4` ticks，递增 `buildBeams`），`step_build_beam` 在第 4 组更新中心与旋转角并在归零后隐藏。
- **真实 G7/E5 跨进程会话存读档**：`project.json` 配置 `save_dir: "saves"`；`save_game` 置 `saved_valid=1` 并执行 `kv_save|onset_s1`；`load_game` 执行 `kv_load|onset_s1;emit_signal|OnsetPlayCtrl|post_load`；`on_sig` 检验 `saved_valid == 0` 时拒载并写 `loadBlocked` / `No Save Found`，有效时递增 `loads` 并 `try_warp_zone` 按当前 `pack` 重建场景。
- **PLAN-030 `N-03` 清理核验**：
  - `build.py:192` 注释已修正为 `4px inner offset`；
  - `onset_play.at:3822` 注释已修正为 `(4 sub-steps/tick)`；
  - `onset_play.at:800` `show_path_dots` 已追加 `.5` 瓦片中心偏移；
  - `onset_play.at:3628` 改为 `if state.get_i32(uid, "wp_n", 1) >= 2 { let _hp = hide_path_dots() }`（不再限定 `u == 0`）；
  - `tests/inspection/test_onset_fog_rts.py:31-33` 按钮注释已更新为实际尺寸 `(12, 553, 77, 23)` / `(95, 553, 73, 23)` / `(12, 581, 160, 23)`。
- **安全与零抖动约束**：`onset_play.at` 与 `build.py` 中 `cam_shake` / `camera_shake` 命中 `0` 次；`build.py` `solid=False: 2, solid=True: 0`，产物全部 4 份 tileset JSON `solid_true=0`。
- **既有测试改动审计**：Stage H–D 5 套既有测试仅在 `stage` 允许列表追加 `"I"`，零断言弱化。

## 4. 本次独立复跑实测结果与耗时（无 `--shots`，`<= 10.000s`）

全部 **48/48** 项用例均基于 PLAN-028 预建播放器与 PLAN-031 工程顺序独立复跑（未开启 `--shots`）：

### 4.1 Stage I `tests/inspection/test_onset_cte_mlog_save.py`（6/6 PASS）

| Case ID | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | 外层 `wall` (s) | 关键输出 | Result |
|---|---:|---:|---:|---:|---:|---|---|
| `cte_mlog_save_manifest` | `0.067009` | `0.000011` | `0.000181` | `0.067201` | `0.096997` | `mlog_count=4, groups=[economy,combat,mlog_world,fx]` | **PASS** |
| `cte_registry_tickets_reuse_and_scheduler` | `0.064619` | `1.786560` | `0.000426` | `1.851604` | `1.881750` | `cteSerial=4, cteReused=1, cteLive=3, cteVisits=12` | **PASS** |
| `evoke_build_beam_on_place_and_decon` | `0.067039` | `1.678390` | `0.000391` | `1.745820` | `1.777282` | `buildBeams=2` | **PASS** |
| `mlog_world_processor_objectives_and_raiders` | `0.066169` | `2.262460` | `0.000490` | `2.329120` | `2.359265` | `mlogStep=5, mlogObj="Destroy Malis Base 2", mlogFlags=breachAmmo,defStart,defDone,openMap, mlogRaiders=2` | **PASS** |
| `session_save_load_cross_process_and_empty_guard` | `3.464833` | `2.099152` | `0.001034` | `5.565019` | `5.601177` | `loadBlocked=1, saves=1, loads=1, power=60, fogRevealed=50, cteLive=3, mlogStep=2` | **PASS** |
| `fallback_2048_cte_mlog_save_parity` | `0.065800` | `2.165022` | `0.000527` | `2.231349` | `2.263418` | `pack=fallback, loads=1, cteLive=1, mlogStep=2` | **PASS** |

### 4.2 Stage H `tests/inspection/test_onset_fog_rts.py`（6/6 PASS）

| Case ID | 内层 `seconds` | 外层 `wall` (s) | 关键输出 | Result |
|---|---:|---:|---|---|
| `fog_minimap_nav_manifest` | `0.322544` | `0.354406` | `layer=23, shrouded=4958, initial=116, rects=319` | **PASS** |
| `fog_of_war_shroud_and_dynamic_reveal` | `4.161954` | `4.196926` | `fogRevealed=39, lumaShroud=35.33 -> 97.68` | **PASS** |
| `realtime_minimap_render_and_toggle` | `6.078859` | `6.116455` | `on=true, off=true, restored=true` | **PASS** |
| `pathfinder_obstacle_avoidance_and_blocked_guard` | `2.085047` | `2.116825` | `tanks=2, pathDetours=1, pathWaypoints=4, pathBlocked=1` | **PASS** |
| `rts_box_selection_subset_and_move` | `2.152327` | `2.184045` | `tanks=3, boxSelections=1, selectedTanks=1, boxMovedCount=1` | **PASS** |
| `fallback_2048_fog_minimap_persist` | `2.125268` | `2.160521` | `pack=fallback, fogRevealed=37, minimap_rendered=true` | **PASS** |

### 4.3 Stage G `tests/inspection/test_onset_weapons_ai.py`（6/6 PASS）

| Case ID | 内层 `seconds` | 外层 `wall` (s) | 关键输出 | Result |
|---|---:|---:|---|---|
| `preset_743_manifest_and_layers` | `0.184663` | `0.218126` | `total=743, tactical_malis=14` | **PASS** |
| `real_flying_projectile_armor_and_pierce` | `1.910629` | `1.941647` | `projHits=11, pierceHits=4, malisBldgsDestroyed=1` | **PASS** |
| `enemy_malis_breach_counterfire_and_repair` | `2.437197` | `2.468269` | `enemyTurretShots=1, stell0Hp=680, repaired=6` | **PASS** |
| `enemy_tank_fabricator_spawns_malis_stell` | `2.171056` | `2.204343` | `enemyUnitsSpawned=2` | **PASS** |
| `core_destruction_chain_explosion_and_ammo_guard` | `4.357499` | `4.394151` | `turretNoAmmo=1, chainDestroyed=12, malisBldgsDestroyed=14, victory=true` | **PASS** |
| `fallback_2048_destroyed_buildings_persist` | `2.035485` | `2.067365` | `pack=fallback, malisBldgsDestroyed=2` | **PASS** |

### 4.4 Stage F `tests/inspection/test_onset_audio_fx.py`（6/6 PASS）

| Case ID | 内层 `seconds` | 外层 `wall` (s) | Result |
|---|---:|---:|---|
| `audio_assets_and_manifest_parity` | `0.078123` | `0.110969` | **PASS** |
| `ambient_bgm_and_build_sfx_fx` | `1.736241` | `1.766459` | **PASS** |
| `evoke_fire_and_mine_beam_fx` | `1.854608` | `1.887193` | **PASS** |
| `fabricate_stell_and_turret_fire_fx` | `2.088270` | `2.119253` | **PASS** |
| `malis_core_explosion_and_victory_audio` | `2.405434` | `2.438307` | **PASS** |
| `fallback_2048_audio_fx_parity` | `1.775543` | `1.808383` | **PASS** |

### 4.5 Stage E `tests/inspection/test_onset_combat.py`（6/6 PASS）

| Case ID | 内层 `seconds` | 外层 `wall` (s) | Result |
|---|---:|---:|---|
| `manifest` | `0.099692` | `0.131518` | **PASS** |
| `fabricate_stell_tank` | `1.947380` | `1.977680` | **PASS** |
| `rts_command_and_move` | `2.075865` | `2.107185` | **PASS** |
| `breach_turret_and_damage` | `1.914989` | `1.945057` | **PASS** |
| `destroy_malis_cores_victory` | `2.387874` | `2.419349` | **PASS** |
| `pack_2048_combat` | `2.440896` | `2.472634` | **PASS** |

### 4.6 Stage D `tests/inspection/test_onset_logistics.py`（6/6 PASS）

| Case ID | 内层 `seconds` | 外层 `wall` (s) | Result |
|---|---:|---:|---|
| `manifest` | `0.103595` | `0.135148` | **PASS** |
| `power_grid_and_beam_node` | `1.862046` | `1.893849` | **PASS** |
| `router_and_bridge_logistics` | `2.101604` | `2.133219` | **PASS** |
| `smelt_silicon_chain` | `2.166102` | `2.198918` | **PASS** |
| `evoke_mine_and_controls` | `1.848528` | `1.889482` | **PASS** |
| `pack_2048_logistics` | `1.946676` | `1.979188` | **PASS** |

### 4.7 Stage C `tests/inspection/test_onset_build.py`（6/6 PASS）

| Case ID | 内层 `seconds` | 外层 `wall` (s) | Result |
|---|---:|---:|---|
| `manifest` | `0.100048` | `0.131313` | **PASS** |
| `build_ghost_and_rotate` | `1.767480` | `1.799194` | **PASS** |
| `mine_and_transport_to_core` | `2.033619` | `2.094941` | **PASS** |
| `turbine_power_on_vent` | `1.774003` | `1.805748` | **PASS** |
| `wall_and_deconstruct_refund` | `1.793843` | `1.826710` | **PASS** |
| `pack_2048_economy` | `1.881402` | `1.913384` | **PASS** |

### 4.8 Stage B `tests/inspection/test_onset_play.py`（6/6 PASS）

| Case ID | 内层 `seconds` | 外层 `wall` (s) | Result |
|---|---:|---:|---|
| `manifest` | `0.099122` | `0.130315` | **PASS** |
| `spawn_and_fly` | `2.076800` | `2.107024` | **PASS** |
| `aim_and_fire` | `2.104164` | `2.136526` | **PASS** |
| `camera_modes` | `2.550471` | `2.581502` | **PASS** |
| `pack_2048` | `2.283211` | `2.315442` | **PASS** |
| `pack_switch_and_layers` | `2.639397` | `2.680020` | **PASS** |

## 5. 全部 6 张截图高清目视核验结论（`AC-03` PASS）

全部 6 张 PNG 均以 `MediaResolution: "high"` 逐张核验（时间戳全部晚于 `projects/{main,compact}`）：

- `01_cte_registry_build_beam.png`（Main 4096）：`Save` / `Load` 与 `Map` / `Fog` / `Box Sel [B]` 全部像素级分离，右侧琥珀边条 `b_acc` 全程连续无遮挡（确认 PLAN-030 `N-02` 已关闭）；`evoke` 向下发射清晰的金色建造光束指向铍墙，`Be:76 Gr:50 Si:30 Pwr:+60 (L:1)`、`CTE:3`、`Obj 2/5: Build Breach & Load Ammo` 均清晰可读。
- `02_evoke_build_beam.png`（Main 4096）：`evoke` 停于玩家核心上方，金色建造光束斜向东北指向新建铍墙；`Obj 1/5: Build Turbine (+60 Pwr)`、`CTE:1`、`Fog:0`。
- `03_mlog_objectives_raiders.png`（Main 4096）：`TankFab`、2 辆 `stell`、`Stell:2 Malis:2/2`、`CTE:6`、`Obj 4/5: Destroy Malis Base 1`，能源光束清晰连接。
- `04_mlog_openmap_base1.png`（Main 4096）：`Malis Core Destroyed!`、`Stell:3 Malis:1/2`、`Fog:82`、`CTE:7`、`BGM:combat`、`Obj 5/5: Destroy Malis Base 2`，友军 `stell` 带选中圈停于 Malis Base 1 爆炸烟尘旁。
- `05_save_load_restored.png`（Main 4096）：跨进程冷启动 `Load` 后明确显示 `Session Loaded`、`Be: 76 Gr: 50 Si: 30 Pwr: +60 (L:1)`、`Fog:50`、`CTE:3`、`Obj 2/5: Build Breach & Load Ammo`，新建铍墙真实重建。
- `06_cte_mlog_save_2048.png`（Fallback 2048）：左侧与底部均显示 `Fallback 2048`，`Session Loaded`、`Be:90 Gr:50 Si:30 Pwr:+60 (L:0)`、`Fog:11`、`CTE:1`、`Obj 2/5: Build Breach & Load Ammo`，右上可见金色建造光束，HUD 零重叠。

## 6. 非阻塞注记（Non-blocking Notes）

- **`N-01`（`mlog_breachAmmo` 简化条件）**：`examples/onset_play/onset_play.at:1119` 使用 `state.get_i32(me, "turrets", 0) >= 1 && (ready_turret == 1 || state.get_i32(me, "beryllium", 0) >= 2)` 触发 `breachAmmo` / `defStart` 并刷出 2 辆 Malis `stell` 突袭兵。因玩家初始有 `150` Be，放置 `breach` 后下一 tick 即推进目标而不强制铺设钻机/传送带装弹。该行为与本计划 `V02` 测试契约一致；若后续做玩法精修，可收紧为仅检验 `ready_turret == 1`。
- **`N-02`（内部守卫覆盖与建造光束首帧取整）**：`cte_reg_despawn` 的过期票号守卫（`ticket <= 0` 与精确 `tk == ticket`）已通过源码审计确认，但因无对应 UI 入口，集成测试仅验证槽位回收路径（`cteSerial=4, cteReused=1, cteLive=3`）而未直接触发过期票号二次销毁；另 `spawn_build_beam` 初次 `node_spawn` 对中点 `(mx, my)` 使用 `f32_to_i32` 整数截断，需至下一 tick 由 `step_build_beam` 写入精确浮点坐标与旋转角（实测截图与日常回归均已正确对齐）。
- **继承边界**：PLAN-030 `N-01`（`auto-ui` `find_occupied_bounds` 在 `512×512` 地图非插画小地图分支中将实时黄色标记夹紧至右下角）因 PLAN-031 零改动 `auto-ui` / `auto-lang` 而按预期保留为上游引擎边界；`docs/designs/autustry-game.md` 同步时继续保留说明即可。

## 7. 冻结文档增量与待闭环门禁（`T-07 merge`）

- **本轮评审提交**：独立 doc-only commit 仅新增 `docs/reviews/031-onset-cte-mlog-save.md`，保持 `reviewed_commit: 68e31474340fd988698880af502c8c1b2fc152ab` 不变。
- **规范增量**：`SD-01`（`docs/designs/autustry-game.md` 扩至 Stage I；`SD-02` 底层引擎零增量）。`supersedes_spec_components: []`、`new_spec_components: []`、`touched_goals: []`；零 `specs.json` 写入。
- **T-07 merge 待办**：
  1. 在主检出 `D:/autostack/autustry` 更新 `docs/plans/031-onset-cte-mlog-save.md` §9 `stage: review` 回执与状态（`pass` → `reviewed` → `merged`）；
  2. 同步 `docs/designs/autustry-game.md`、`docs/roadmaps/autustry.md`、`docs/roadmaps/autustry-game.md` 与交付报告 `docs/reports/031-onset-cte-mlog-save.md`，归档计划至 `docs/plans/archive/`；
  3. 变基快进合入本地 `main`（不推送远端、不写 `specs.json`），受护清理工作树 `D:/autostack/.wt/autustry-031/autustry` 与分支 `plan-031-onset-cte-mlog-save`。
