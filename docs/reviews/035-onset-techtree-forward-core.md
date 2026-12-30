# PLAN-035 独立终审报告 · Stage M：Erekir 科技树、前线核心建造与 Sector 88 `aegis` 解锁

- **Plan ID & Revision**: `PLAN-035`（`onset-techtree-forward-core`），`plan_revision: 1`
- **Review Scope**: `review_scope: final`
- **Verdict**: **`pass`**（绑定 `reviewed_commit: 345c2cb1642ccd66fd1ad6309b5fa4adbb02a5da`）
- **Reviewer**: 独立终审子代理（`T-06`，与 `T-01`–`T-05` 实施会话隔离；独立完成 git 基线与 diff 审计、复用 `--release` 播放器 SHA-256 核验、`metrics.json` 校验、`ErekirTechTree.java` DAG 逐节点对照、`core-zone` 簇与双负例守卫审计、`tech_dock`/`tech_modal` 按钮显式 `min_size` 与几何重叠检查、Stage L `N-02`/`N-03` 收口检查、`py_compile` 13/13 与 `git diff --check`、全部 6 张高清截图逐张目视核验、12 套 **72/72** 日常回归串行复跑（含宿主机 CPU 争抢引起的 6 项超时单项各重试一次通过）及 `saves/` 残留核验；未修改任何实现代码、未合入工作树、未推送远端、未写入 `specs.json`）
- **Reviewed At**: 2026-12-30

## 1. 冻结基线与范围核验

| 仓库 | 工作树 / 路径 | 分支 | 基线 commit | 精确 `reviewed_commit` | 工作树状态 | `git diff --check` | `specs.json` |
|---|---|---|---|---|---|---|---|
| `autustry`（共享计划） | `D:/autostack/autustry` | `main` | `88a7d4e7920b573268328351e74e3885b2a41ddb`（`origin/main` `276721c` ahead 2） | 主检出 `docs/plans/035-onset-techtree-forward-core.md`（`plan_revision: 1`, 审前 `status: execution_done`） | 审后仅提交本评审与 Plan §9 doc-only commit | — | `0` |
| `autustry`（实施工作树） | `D:/autostack/.wt/autustry-035/autustry` | `plan-035-onset-techtree-forward-core` | `e814f82`（`plan(035): add Stage M-O campaign roadmap and onset-techtree-forward-core plan`） | **`345c2cb1642ccd66fd1ad6309b5fa4adbb02a5da`**（14 文件，`+790 / -52`） | clean（未改动、未合入） | exit `0` | `0` |
| `auto-ui` / `auto-lang` / Rust | — | — | — | PLAN-035 零改动（直接复用 PLAN-028 预建 `--release` `age-2d-window.exe`） | 未触碰 | — | — |

- **复用 `--release` 播放器核验**：
  - 路径：`D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/bin/age-2d-window.exe`
  - SHA-256：`920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`（精确匹配冻结基线）。
- **产物与时间戳溯源核验**：
  - `projects/main/project/onset_play.at`：`2026-12-30 12:55:17`（289,285 B），`metrics.json`：`12:55:17`（37,565 B）
  - `projects/compact/project/onset_play.at`：`2026-12-30 12:55:22`（289,285 B），`metrics.json`：`12:55:22`（37,565 B）
  - `Open-Onset-Campaign.cmd`：指向 `plan-028` 播放器与 `plan-035/autustry-techtree-core/projects/main/project`
  - 6 张交付截图：`2026-12-30 12:55:49`–`12:56:15`（**全部严格晚于最终 `main`/`compact` 构建**）
  - `projects/main/project/saves` 与 `projects/compact/project/saves` 在复审前及 72/72 回归后均不存在（无残留）。
- **审阅限制**：未重新编译 Rust、未修改 `projects/`；全部 72 项日常回归均基于 PLAN-028 预建播放器与 PLAN-035 预建工程串行（1 worker）复跑，零隐式编译。

## 2. 验收标准（`AC-01`–`AC-05`）与代码证据映射

| AC | 结论 | 代码、契约与测试证据 |
|---|---|---|
| **AC-01** | **通过** | `main` 与 `compact` 的 `metrics.json` 均记录 `stage="M"`、`tech_nodes=12`、`next_sector="aegis"`、`len(core_zone_clusters)=4`（每簇 `16` 格、合计 `64` 格：`[286..289,312..315]`、`[371..374,252..255]`、`[87..90,223..226]`、`[292..295,221..224]`），`"tech_modal"` 在 `dialogs` 中。`techtree_core_manifest` 独立复跑通过（reported `0.181894s`, wall `0.268s`）。 |
| **AC-02** | **通过** | 独立复跑 `tests/inspection/test_onset_techtree_core.py` **6/6 PASS**（无 `--shots`，reported `0.181894s`–`5.024008s`，wall `0.268s`–`5.086s`，全部严格 `<= 10.000s`）：证明 12 节点前置 DAG 阻断/放行、`Tech Lock: ON` 建造门控与解锁、`core-zone` 普通地板/敌核存活双拒建（`coreZoneBlocked=2`）、摧毁 Malis Base 1 核心后落位前线核心（`playerCores=2`）、`victory == 1 && duct-router && duct-bridge` 解锁 `Sector 88: Aegis` 及 Fallback 2048 对等性。 |
| **AC-03** | **通过** | 全部 6 张高清 PNG（`01_tech_tree_modal.png`..`06_techtree_core_2048.png`）严格晚于最终构建，经 `MediaResolution: "high"` 逐张目视核验通过（详见第 5 节），零重叠、零文字截断。 |
| **AC-04** | **通过** | 独立复跑 Stage L–B 全部 11 套既有回归 **66/66 PASS**，连同 Stage M 合计 **72/72 PASS**（首轮 66/72 PASS，6 项因宿主机并发 `cargo`/`rustc`/`python` CPU 争抢触发 `TimeoutExpired`，检查进程后各单项重试 1 次 **6/6 PASS**，0 断言或脚本错误；最终通过耗时 reported `0.075115s`–`8.648559s`）。卫生检查：`py_compile` 13/13 exit `0`、`git diff --check e814f82..345c2cb` exit `0`、`specs.json` 计数 `0`、`saves/` 无残留。 |
| **AC-05** | **通过** | 独立 `T-06` 终审结论为 **`pass`**，见第 6–7 节注记、冻结文档增量与待闭环门禁。 |

## 3. 代码 diff 关键不变量审计（`e814f82..345c2cb1642ccd66fd1ad6309b5fa4adbb02a5da`）

- **`ErekirTechTree.java` 12 节点 DAG 与扣费对照**：
  - `duct (0)` / `plasmaBore (3)` / `turbineCondenser (4)` 为根节点（`true`）；
  - `ductRouter (1)` ← `duct`；`ductBridge (2)` ← `ductRouter`；
  - `beamNode (5)` / `cliffCrusher (6)` ← `turbineCondenser`；`siliconArcFurnace (7)` ← `cliffCrusher`；
  - `tankFabricator (8)` ← `siliconArcFurnace && plasmaBore && turbineCondenser`；
  - `breach (9)` ← `siliconArcFurnace && tankFabricator`；`berylliumWall (10)` ← `breach`；
  - `aegis (11)` ← `victory == 1 && ductRouter && ductBridge`（精确对齐 `ErekirTechTree.java:377`）。
  - 扣费逻辑 `tn_cost_be/gr/si` 与卡片标题标签 100% 一致（`furnace: 25 Be / 10 Gr`、`fab: 30 Be / 10 Si` 等）。
- **前线核心 `core-zone` 守卫（`tool = 16`）**：
  - `build.py::_build_core_zones` 从 `onset.msav` 导出全部 4 处 `4×4` 簇（`64` 格），生成 `core_zone_cluster(tx, ty)` 与 `is_core_zone(tx, ty)`；
  - `try_place_core` 依次拒绝非 `core-zone`（`Requires core-zone!`）、敌方核心存活簇（`cl == 0 && 998000.a == 1` 或 `cl == 3 && 998001.a == 1` → `Clear enemy core first!`）、重复已建簇及不足 `100 Be`；
  - 成功后生成 `fcore_b_s`/`fcore_t_s`（Sharded `core-bastion`）、揭开 `24` 格迷雾、触发尘爆/冲击波环/`sfx_core_land` 并推进 `guide_idx=21`（`onset.cores`）。
- **显式 `min_size`、布局与 `10.000s` 守卫**：
  - `tech_dock (1186, 628, 82, 80)` 填补右下空角（`status` 止于 `x=1180`，`build_bar` 止于 `y=620`），`tech_modal (356, 116, 712, 496)` 与 `mm_overlay`（右缘 `x=344`）、`combat_bar`（下缘 `y=104`）、`build_bar`（左缘 `x=1084`）、`status`（上缘 `y=628`）均无重叠；新增全部 16 个按钮（`b_tech`/`b_fcore`/`tm_lock`/`tm_cls`/`tn_bt_0..11`）均显式声明 `min_size=[w, h]`。
  - `tests/inspection/test_onset_techtree_core.py` 末尾含严格 `if not args.shots and t_end - START > 10.0: raise TimeoutError(...)` 守卫。
- **Stage L `N-02`/`N-03` 收口**：
  - `start_intro` 显式下发 `ui_show|cost_card|false;ui_show|tech_modal|false`（视觉已完全隐藏；`tech_open` 整数位见非阻塞注记 `N-01`）；
  - `restart_sector` 显式复位 `tech_open`/`tech_lock`/`tech_blocked`/`player_cores`/`core_zone_blocked`/`aegis_unlocked`、`1950000..1950011`、`1960000..1960001`、隐藏 `fcore_*`，并调用 `sync_map_area(me, pack)` 与 `sync_tech_ui(me)`。
- **既有测试改动审计**：10 套既有 `test_onset_*.py` 仅将 `stage` 允许列表扩入 `"M"`，零核心断言弱化。

## 4. 本次独立复跑实测结果与耗时（无 `--shots`，`<= 10.000s`）

全部 **72/72** 用例均基于 PLAN-028 预建播放器与 PLAN-035 工程串行（1 worker）复跑：
- **首轮运行**：66/72 PASS，6 项出现 `TimeoutExpired`（零断言/脚本错误）。检查进程确认宿主机当时存在并发 `cargo`（PID `56192`/`58404`）、`rustc`（PID `12908`）及多路 `python` 后台任务（例如 `menu_fragment_roundtrip_and_hotkeys` 在 `8.711s` 子进程超时配置下挂起至 `wall=24.141s`，`multi_slot_save_load_and_restart_sector` 第二子进程仅剩 `3.410s` 预算）。
- **单次重试**：按规程对上述 6 项超时用例各重试 1 次，**6/6 PASS**（`2.957s`–`8.605s`）。
- **最终汇总**：**72/72 PASS**，reported min `0.075115s` / max `8.648559s` / sum `259.723s`；通过运行 wall min `0.114s` / max `8.836s`；**0 项超过 `10.000s`**。

### 4.1 Stage M `tests/inspection/test_onset_techtree_core.py`（6/6 PASS）

| Case ID | 内层 `seconds` | 外层 `wall` (s) | 轮次 | Result |
|---|---:|---:|---|---|
| `techtree_core_manifest` | `0.181894` | `0.268` | initial | **PASS** |
| `tech_tree_prerequisites_and_research_unlock` | `2.590275` | `2.636` | initial | **PASS** |
| `tech_lock_mode_blocks_and_unlocks_build` | `2.521204` | `2.579` | initial | **PASS** |
| `forward_core_zone_guards_and_placement` | `3.579479` | `3.631` | retry (1/1) | **PASS** |
| `aegis_campaign_sector_unlock_on_victory` | `5.024008` | `5.086` | initial | **PASS** |
| `fallback_2048_techtree_core_parity` | `3.106292` | `3.155` | initial | **PASS** |

### 4.2 Stage L–B 既有回归汇总（66/66 PASS）

| 测试脚本 | Case 数 | reported min (s) | reported max (s) | wall max (s) | 单次重试 | 结果 |
|---|---:|---:|---:|---:|---:|---|
| `test_onset_audio_fx.py` | 6 | `0.262183` | `7.857073` | `7.933` | 0 | **6/6 PASS** |
| `test_onset_build.py` | 6 | `0.937539` | `5.945392` | `6.036` | 0 | **6/6 PASS** |
| `test_onset_combat.py` | 6 | `0.159840` | `4.843734` | `4.889` | 2 | **6/6 PASS** |
| `test_onset_cte_mlog_save.py` | 6 | `0.163136` | `6.278854` | `6.315` | 0 | **6/6 PASS** |
| `test_onset_fog_rts.py` | 6 | `0.314806` | `8.414653` | `8.504` | 0 | **6/6 PASS** |
| `test_onset_hud_config.py` | 6 | `0.075115` | `4.595138` | `4.641` | 0 | **6/6 PASS** |
| `test_onset_intro_guide.py` | 6 | `0.120532` | `6.689966` | `6.740` | 0 | **6/6 PASS** |
| `test_onset_logistics.py` | 6 | `0.101574` | `5.303515` | `5.379` | 0 | **6/6 PASS** |
| `test_onset_menu_pause.py` | 6 | `0.162211` | `8.648559` | `8.836` | 2 | **6/6 PASS** |
| `test_onset_play.py` | 6 | `0.116370` | `7.751524` | `7.881` | 1 | **6/6 PASS** |
| `test_onset_weapons_ai.py` | 6 | `0.327653` | `8.196894` | `8.248` | 0 | **6/6 PASS** |

- **6 项 CPU 争抢单次重试明细**：
  - `test_onset_combat.py::fabricate_stell_tank` → `2.957222s` (wall `3.005s`)
  - `test_onset_combat.py::rts_command_and_move` → `3.428220s` (wall `3.468s`)
  - `test_onset_menu_pause.py::multi_slot_save_load_and_restart_sector` → `8.604599s` (wall `8.836s`)
  - `test_onset_menu_pause.py::menu_fragment_roundtrip_and_hotkeys` → `5.669717s` (wall `5.714s`)
  - `test_onset_play.py::pack_switch_and_layers` → `3.517712s` (wall `3.570s`)
  - `test_onset_techtree_core.py::forward_core_zone_guards_and_placement` → `3.579479s` (wall `3.631s`)

### 4.3 最慢 Top 5

1. `test_onset_menu_pause.py::true_pause_freezes_simulation_and_resumes` — `8.649s`（initial）
2. `test_onset_menu_pause.py::multi_slot_save_load_and_restart_sector` — `8.605s`（retry 1/1）
3. `test_onset_fog_rts.py::realtime_minimap_render_and_toggle` — `8.415s`（initial）
4. `test_onset_weapons_ai.py::core_destruction_chain_explosion_and_ammo_guard` — `8.197s`（initial）
5. `test_onset_audio_fx.py::malis_core_explosion_and_victory_audio` — `7.857s`（initial）

## 5. 全部 6 张截图高清目视核验结论（`AC-03` PASS）

全部 6 张 PNG 均以 `MediaResolution: "high"` 逐张核验（时间戳 `12:55:49`–`12:56:15`，全部严格晚于 `main`/`compact` 构建）：

- `01_tech_tree_modal.png`（406,664 B）：右下 `tech_dock`（`Tech` / `Core`）对称贴合状态栏右侧；`EREKIR TECH TREE · 3/12 UNLOCKED` 弹窗与小地图、顶部 `combat_bar`、右侧 `build_bar`、底部 `status` 零重叠；12 张卡片文字清晰无截断（`Duct`/`Router`/`Bridge` `UNLOCKED`，`Bore`/`Turbine` `Ready`，其余 `Locked`），底栏 `Be:115 Gr:50 Si:30 / Cores:1 / Aegis: Locked (Win+Rtr+Brg)` 完整可读。
- `02_tech_lock_and_unlock.png`（473,609 B）：研究 `Router` 后解除 `Tech Lock` 门控并成功落位（`Tool: Router`、`Placed Router`、`Be: 132`、`CTE:1`），`cost_card` 排版干净无重叠。
- `03_forward_core_malis1.png`（538,027 B）：摧毁 Malis Base 1 核心后 Sharded 前线 `core-bastion` 落位于 `core-zone`（`Be: 9`、`Malis:1/2`、`Fog:108`、`CTE:2`、`BGM:combat`）；顶部 `Guide 21/24 (onset.cores): New cores can be placed on core tiles.` toast 清晰无遮挡；核心上的半透明红框准确反映指针悬停时再次落位受阻（已占簇且 `Be=9 < 100`）。
- `04_aegis_campaign_unlocked.png`（500,167 B）：`VICTORY — THE ONSET CAPTURED!`、`Stell:2 Malis:0/2`、`Be: 84`、`Fog:160`、`BGM:victory` 与 `Guide 20/24 (onset.attack)` toast 清晰无重叠。
- `05_tech_tree_aegis_ready.png`（442,292 B）：`EREKIR TECH TREE · 4/12 UNLOCKED`，`Duct`/`Router`/`Bridge`/`Sector 88 · Aegis` 均为 `UNLOCKED`，底栏 `Aegis: UNLOCKED!`，右侧 `b_msg` 两行折行 `Sector 88 Aegis` / `Unlocked!` 完整无截断；`victory_bar` 在科技树弹窗开启时按设计自动隐藏。
- `06_techtree_core_2048.png`（408,265 B）：底栏明确显示 `Fallback 2048`，`EREKIR TECH TREE · 2/12 UNLOCKED`，`Duct` 与 `Router` 为 `UNLOCKED`、`Bridge` 为 `Ready (Req: Router)`、`Be: 135`，与 `Main 4096` 完全对等、零重叠。

## 6. 非阻塞注记（Non-blocking Notes）

- **`N-01`（`start_intro` 未清零 `tech_open` 状态位）**：`start_intro` 已显式 `ui_show|tech_modal|false`（视觉修复 Stage L `N-02`），但未同步 `state.set_i32(me, "tech_open", 0)`；若玩家在 `tech_modal` 打开时主动点击 `Intro`，后续 `sync_game_state_ui` 会依据残留 `tech_open=1` 重新打开弹窗。建议在 Stage N 顺手补入 `let _to = state.set_i32(me, "tech_open", 0)`。
- **`N-02`（科技树与前线核心未纳入 `kv_save`/`kv_load` 槽位序列化）**：Stage M 状态（`1950000..1950011`、`tech_lock`、`player_cores`、`1960000..1960001`、`aegis_unlocked`）在 `restart_sector` 与 `4096 ↔ 2048` 切包（`replay_fcores` + `sync_tech_ui`）下均完整保持或复位，但尚未写入 Slot 1–3 跨进程存档（PLAN-035 `AC-01..AC-05` 未要求）。建议随 Stage N 跨扇区战役存档一并接入。
- **`N-03`（已解锁卡片按钮文案保持静态）**：节点解锁后状态文本已清晰显示绿色 `UNLOCKED`，按钮文案仍为 `Research Router` / `Check Unlock`（`01`/`05`/`06`），属于轻量 UI 打磨项。

## 7. 冻结文档增量与待闭环门禁（`T-07 merge`）

- **规范增量**：`SD-01`（`docs/designs/autustry-game.md` 将 Stage M 由规划态更新为已交付；`SD-02` 底层引擎零增量）。`supersedes_spec_components: []`、`new_spec_components: []`、`touched_goals: []`；零 `specs.json` 写入。
- **本轮评审提交**：在 `D:/autostack/autustry` `main` 提交 doc-only commit，包含 `docs/reviews/035-onset-techtree-forward-core.md` 与 `docs/plans/035-onset-techtree-forward-core.md`（`status: reviewed`, `current_step: 6`, `T-06` 勾选及 §9 `stage: review` 回执）；不改写工作树与 `reviewed_commit: 345c2cb1642ccd66fd1ad6309b5fa4adbb02a5da`，不推送远端。
- **T-07 merge 待办**：
  1. 变基快进合入本地 `main`（不推送 Stage M、不写 `specs.json`）；
  2. 发布 `docs/reports/035-onset-techtree-forward-core.md`，同步 `docs/designs/autustry-game.md`、`docs/roadmaps/autustry.md`、`docs/roadmaps/autustry-game.md`；
  3. 归档 `docs/plans/035-onset-techtree-forward-core.md` 至 `docs/plans/archive/` 并受护清理工作树 `D:/autostack/.wt/autustry-035/autustry` 与分支 `plan-035-onset-techtree-forward-core`。
