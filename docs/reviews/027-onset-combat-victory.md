# PLAN-027 独立终审报告 · Stage E：单位制造、RTS 指挥、炮塔攻防与摧毁敌方核心通关

- **Plan ID & Revision**: `PLAN-027`（`onset-combat-victory`），`plan_revision: 1`
- **Review Scope**: `review_scope: final`（Round 2 聚焦复审闭环，保留 Round 1 `needs_fix` 历史记录）
- **Verdict**: **`pass`**（Round 2 聚焦复审通过，绑定 `reviewed_commit: ddf7e7d8a62568f8c9e7ed54ac67294ef7c855c4`；Round 1 `26500b561ad91117e7a6c9bc02816d4b27c5bb0f` 曾出具 `needs_fix`，见第 1–7 节历史记录）
- **Reviewer**: 独立终审子代理（与 T-01–T-05 及修复会话隔离，Round 1 + Round 2 独立代码与契约审计、全 6 张截图高清目视核验、3× 稳定性复测与 Stage E/D/C/B 24/24 全量实测复跑、`map_tile_kind` 3,484 格逐格等价验证与卫生核验；不修改任何代码、不改写 `D:/autostack/autustry/docs/plans/027-onset-combat-victory.md`、不合入、不推送）
- **Reviewed At**: 2026-12-30（Round 1 `needs_fix` @ `c6d027f59cca5442b06b77c790f069c2e1a337ad`；Round 2 focused re-review `pass`）

## 1. 冻结基线与范围核验

| 仓库 | 工作树 / 路径 | 分支 | 基线 commit | 精确 `reviewed_commit` | 工作树状态 | `git diff --check` | `specs.json` |
|---|---|---|---|---|---|---|---|
| `autustry`（共享计划） | `D:/autostack/autustry` | `main` | `c3bd4953f0e3cbc5c538b29abfb0b08ef33ddff8` | `b94bb4408b5f153ab9ff625d7c8d5edb63c78841`（PLAN-027 `execution_done`，`current_step: 5`） | 未改写 | — | — |
| `autustry`（实施工作树） | `D:/autostack/.wt/autustry-027/autustry` | `plan-027-onset-combat-victory` | `c3bd4953f0e3cbc5c538b29abfb0b08ef33ddff8` | `26500b561ad91117e7a6c9bc02816d4b27c5bb0f`（9 文件，`+1269 / -29`） | clean（审后仅新增本文件独立 doc-only commit） | exit `0` | `0` |
| `auto-ui` | `D:/autostack/auto-ui` | `master` | `f88589b27a85505290061980ccda3441a3965536` | 无 PLAN-027 提交（零改动，仅存用户并行 WIP） | 未触碰 | — | — |
| `auto-lang` | `D:/autostack/auto-lang` | `master` | `04a936b13fbb583b609d3b28c1f06f0f8cc3d701` | 无 PLAN-027 提交（零改动） | 未触碰 | — | — |

- **语义基线**：`D:/autostack/autustry/docs/plans/027-onset-combat-victory.md` `plan_revision: 1` 的 §1–§8 与 §10（`status: execution_done`）。
- **依赖与预建播放器**：
  - 复用 `PLAN-024` 预建播放器 `D:/autostack/plan-artifacts/plan-024/autustry-unit-control/bin/age-2d-window.exe`，独立计算 SHA-256 为 `AF6DBC5E3B6727D6C284CF04834511C8D150E12D563F17A1123F24EE8A5326FE`，与冻结基线完全一致。
  - 复用仓库内 Mindustry `40da0047` GPL-3.0 原始图集与 `onset.msav`。
- **产物溯源核验**：
  - 产物根：`D:/autostack/plan-artifacts/plan-027/autustry-combat-victory/`（含 `projects/{main,compact}`、`screenshots/01_fabricate_stell.png`–`06_combat_2048.png` 与 `Open-Onset-FullGame.cmd`）。
  - `projects/main/project/onset_play.at`（3,874 行）前 3,568 行与 `26500b561ad91117e7a6c9bc02816d4b27c5bb0f` 的 `examples/onset_play/onset_play.at` 逐行一致，末尾 306 行为 `build.py` 生成尾段；`projects/compact/project/onset_play.at` 与 `main` 仅相差第 3,570 行 `device_limit()`（`4096` vs `2048`）。
  - 产物时间戳严格递增：`projects/main/project/{project.json,onset_play.at}` 为 `2026-12-30 02:48:11`，`projects/compact/project/{project.json,onset_play.at}` 为 `2026-12-30 02:48:14`，全部 6 张截图均严格晚于两者（`02:48:25`–`02:49:09`）。
  - 工作树内 `specs.json` 数量为 `0`。
- **审阅限制**：按 `affects: [autustry]` 与零引擎改动契约未运行 `cargo build` / `cargo test`；全部自动化验证均在独立进程中基于预建播放器与 PLAN-027 预建工程直接执行，零隐式编译。

## 2. 验收标准（`AC-01`–`AC-05`）与代码证据映射

| AC | 结论 | 代码、契约与测试证据 |
|---|---|---|
| **AC-01** | **通过** | `examples/onset_play/build.py` 将 `UNIT_REGIONS` 扩展至 **43 个原版 AATLS 区域**（保留 Stage B+C+D 28 项 + 新增 Stage E 15 项：`tank-fabricator`/`tank-fabricator-top`、`stell`/`stell-cell`/`stell-treads`/`stell-weapon`、`breach`/`breach-heat`/`reinforced-block-3`、`shell`/`missile`、`rubble-4-0`/`scorch-1-0`、`block-select`/`circle`），主备 `4096 / 2048` 均完整写入 `metrics.json` 与图集 JSON（43/43）。本次独立复跑 `test_onset_combat.py --case manifest` 通过（内层 `0.099028s` / 外层 `0.1322s`），确认 `stage == "E"`、`512×512`、无残留 `.msav`、图集 SHA-256 一致且主备 43 区域齐全。 |
| **AC-02** | **通过**（注：边界裕量需随 `F-01` 一并优化） | 审计 `tests/inspection/test_onset_combat.py` 与 `tests/client/menu_probe.py` 全调用路径：**零隐式编译/构建回退**；日常无 `--shots` 严格强制 `limit_sec=9.4` 与 `end - START > 10.0` `TimeoutError`。完整覆盖行为不变量与负例：`fabricate_stell_tank`（未通电拒造负例 `fabBlocked=="1"` + 接电造车 `fabPowered=="1", tanks=="2", si=="10"`）、`rts_command_and_move`（`[G]` 全选与点击地图发布移动指令 `tanks=="3", selectedTanks=="2", cmdOrders=="1", tank0Moved=="1"`）、`breach_turret_and_damage`（玩家核心无敌负例 3 步 `0` 发 + Malis 1 东/南空地 5 步 `turretShots=="5"`, `turrets=="2", malis1Hp=="0", enemyDef1Hp=="0"`）、`destroy_malis_cores_victory`（连续摧毁两座 Malis 核心并触发守卫反击，`enemyCores=="0", malis1Hp=="0", malis2Hp=="0", victory=="true", enemyShots=="1"`）、`pack_2048_combat`（切包 `onset_2048` 完整保留 `fabs=="1", tanks=="3", selectedTanks=="2"`）。本次独立复跑 **6/6 PASS**，内层 `0.099028s`–`9.142093s`、外层 `0.1322s`–`9.1735s`（`destroy_malis_cores_victory` 追加 2 次稳定性复测亦 3/3 通过：`9.1735s / 9.2674s / 9.1626s` 外层，但距 `9.4s` 仅余 `0.13s–0.24s`）。 |
| **AC-03** | **通过** | `Open-Onset-FullGame.cmd` 存在且路径/参数准确（调用 PLAN-024 预建 `age-2d-window.exe --project "%~dp0projects\main\project" --window --staged-loading`）；全部 6 张截图（`02:48:25`–`02:49:09`）均严格晚于 `projects/{main,compact}`（`02:48:11`/`02:48:14`）；全部 6 张高清目视核验均清晰准确，四边 HUD、`combat_bar` 与 `victory_bar` 零重叠遮挡（详见第 5 节）。 |
| **AC-04** | **不通过（`needs_fix`）** | Stage C `test_onset_build.py` **6/6 PASS**（外层 `0.1289s`–`8.1505s`）、Stage B `test_onset_play.py` **6/6 PASS**（外层 `0.1309s`–`8.5768s`）、卫生检查全通过（`py_compile` 5/5 OK、Markdown 相对链接 `856/856` 零断链、`git diff --check` exit `0`、`specs.json == 0`）。**但 Stage D `test_onset_logistics.py::router_and_bridge_logistics` 在空闲宿主（`OCCUPANCY_IDLE`）下稳定复现超时失败 4/5**（`subprocess.TimeoutExpired` @ `9.332s–9.336s`，外层 `9.4666s–9.5020s`；仅 1 次以 `9.2339s` 内层 / `9.2672s` 外层擦边通过），且 `smelt_silicon_chain`（`9.1655s–9.2675s` 外层）同样逼近 `9.4s` 红线。直接触发 PLAN-027 §10 警示并违反 `AC-04`（详见第 6 节 `F-01`）。 |
| **AC-05** | **待复审（`needs_fix`）** | 因 `AC-04` 存在稳定可复现阻断项 `F-01`，本轮独立终审出具 **`needs_fix`**，待优化启动编译耗时 / 消除超时并完成聚焦复审后方可授予 `pass`。 |

## 3. 规范增量（`SD-01`）与文档核对

- **SD-01 · `docs/designs/autustry-game.md`**：准确记录 Stage E 零改动 `auto-ui`/`auto-lang`、43 个原版 AATLS 区域绑定、保留 Stage B/C/D 四边 HUD 坐标不变并新增顶部 `combat_bar` `(240, 54, 800, 50)` 与下居中 `victory_bar` `(320, 480, 640, 88)`、`tank-fabricator`（`30 Be`, `pt=6` 接入电网，未通电拒造 `fabBlocked=1`，`10 Be + 10 Si` 产 `stell` 坦克）、RTS 选队与移动/进攻指挥（`Select Stell [G]`、`circle` 光环、`Assault Malis`）、`breach` 重炮塔（`25 Be`、自动索敌 `shell` 与 `breach-heat`、无目标不误射）、`evoke` 等离子伤害与 Malis 守卫红色 `missile` 反击、两座 Malis 核心（`(288,314)` 与 `(294,223)`）摧毁弹坑废墟与 `VICTORY — THE ONSET CAPTURED!` 胜利判定及 `4096 ↔ 2048` 切包完整重建。与 `26500b561` 代码实现完全一致。
- **另行声明的文档更新**：`docs/roadmaps/autustry.md`、`examples/onset_play/README.md` 与 `README.md` 同步准确；`specs.json == 0`；`supersedes_spec_components: []`、`new_spec_components: []`、`touched_goals: []`。
- **非阻断注记**：`examples/onset_play/build.py` 第 31 行注释写为 `+ 14 Stage E regions`，实际新增 `15` 项（含 `circle`，合计 `5 + 9 + 14 + 15 = 43`），与代码/文档/清单无功能分歧，可在修复轮顺手改为 `+ 15 Stage E regions`。

## 4. 本次独立复跑实测结果与耗时

### 4.1 机器占用检查与会话执行总览

每批独立测试启动前均即时核查 `Win32_Process`（`cargo.exe` / `rustc.exe` / `rust-lld.exe` / `link.exe`），全部返回 **`OCCUPANCY_IDLE`**（资源等待 `0.0000s`）。全部测试复用预建 PLAN-024 播放器与 PLAN-027 工程，无隐式编译。

| 测试模块 / 实际范围 | 结果与执行/排除计数 | Preparation/build | Discovery | Tests (sum of inner) | Cleanup | Total wall time |
|---|---|---:|---:|---:|---:|---:|
| Stage E `tests/inspection/test_onset_combat.py`（6 项顺序执行，无 `--shots`） | **6/6 PASS**（0 skipped, 0 excluded） | `0.0000s` | N/A（显式 `--case`） | `39.5205s` | 含于各用例（`0.0027s`） | **`39.7161s`** |
| Stage D `tests/inspection/test_onset_logistics.py`（6 项顺序执行，无 `--shots`；`router_and_bridge_logistics` 首轮超时，随后 4 轮补测/复测） | **5/6 稳定 PASS + 1 项 `router_and_bridge_logistics` 4/5 TIMEOUT FAIL** | `0.0000s` | N/A | 含 `TimeoutExpired`（`9.332–9.336s`） | 含于各用例 | `~48.7s`（首轮+补跑）+ `28.43s`（3 次稳定性复测） |
| Stage C `tests/inspection/test_onset_build.py`（6 项顺序执行，无 `--shots`，针对 PLAN-027 工程） | **6/6 PASS**（0 skipped, 0 excluded） | `0.0000s` | N/A | `33.4468s` | 含于各用例（`0.0024s`） | **`33.6382s`** |
| Stage B `tests/inspection/test_onset_play.py`（6 项顺序执行，无 `--shots`，针对 PLAN-027 工程） | **6/6 PASS**（0 skipped, 0 excluded） | `0.0000s` | N/A | `39.5106s` | 含于各用例（`0.0039s`） | **`39.7025s`** |
| 边界用例稳定性复测（`smelt_silicon_chain` ×2、`destroy_malis_cores_victory` ×2） | **4/4 PASS**（均 `9.16s–9.27s` 外层，裕量仅 `0.13s–0.24s`） | `0.0000s` | N/A | `36.6816s` | 含于各用例（`0.0020s`） | **`36.87s`** |
| 卫生检查（`py_compile` 5 文件 + Markdown 相对链接 856 项 + `git diff --check` + `specs.json` + SHA-256 + 产物溯源） | **ALL PASS**（0 errors, 0 broken links） | `0.0000s` | — | `< 1.0s` | `0.0000s` | `< 1.0s` |

### 4.2 Stage E 新增用例逐项实测表（`tests/inspection/test_onset_combat.py` 6/6，无 `--shots`）

| New case ID | What behavior and oracle it tests | Profile | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | 外层 `wall_s` | Result / `<=10s` gate |
|---|---|---|---:|---:|---:|---:|---:|---|
| `test_onset_combat.py::manifest` | 校验主备 `512×512`、`stage=="E"`、`4096/2048`、无 `.msav`、图集 SHA-256 与主备全部 43 个 AATLS 区域 | prebuilt dev (`age-2d-window.exe`) | `0.064930` | `0.033855` | `0.000243` | `0.099028` | `0.1322` | **PASS**（`<= 10.000s`） |
| `test_onset_combat.py::fabricate_stell_tank` | 放置 `tank-fabricator` `(281,405)`，未通电推进 3 步断言负例 `fabBlocked=="1"`；接入涡轮 + 两座 `beam-node` 供电推进 5 步断言 `fabPowered=="1", tanks>=2 (2), si=="10"` | prebuilt dev | `0.065183` | `7.482952` | `0.000417` | `7.548552` | `7.5785` | **PASS**（`<= 10.000s`） |
| `test_onset_combat.py::rts_command_and_move` | 通电造车后按 `[G]`（`key_fish`）全选 `stell` 并点击 `(277.5,397.5)` 下达移动指令，推进 4 步断言 `tanks>=2 (3), selectedTanks>=2 (2), cmdOrders>=1 (1), tank0Moved=="1"` | prebuilt dev | `0.065834` | `7.866548` | `0.000700` | `7.933083` | `7.9674` | **PASS**（`<= 10.000s`） |
| `test_onset_combat.py::breach_turret_and_damage` | 玩家核心放 1 号 `breach`（无敌负例 3 步 `0` 发），切 Malis 1 放 2 号 `breach` `(294,317)` 推进 5 步，断言 `turrets=="2", turretShots>=2 (5), malis1Hp=="0", enemyDef1Hp=="0"` | prebuilt dev | `0.066807` | `6.664989` | `0.000416` | `6.732213` | `6.7627` | **PASS**（`<= 10.000s`） |
| `test_onset_combat.py::destroy_malis_cores_victory` | 造 `stell` 编队后两次点击 `Assault Malis` 依次摧毁 Malis 1/2 核心并触发守卫反击，断言 `enemyCores=="0", malis1Hp=="0", malis2Hp=="0", victory=="true", enemyShots=="1"` | prebuilt dev | `0.065134` | `9.076517` | `0.000442` | `9.142093` | `9.1735` | **PASS**（3/3 均 `9.16–9.27s <= 10.000s`，裕量偏紧） |
| `test_onset_combat.py::pack_2048_combat` | 通电造 `stell` 并选中编队后切 `Fallback 2048`，断言 `current_map=="onset_2048", pack=="fallback", fabs=="1", tanks>=2 (3), selectedTanks>=2 (2)` | prebuilt dev | `0.065463` | `7.999574` | `0.000444` | `8.065482` | `8.0966` | **PASS**（`<= 10.000s`） |

### 4.3 Stage D 回归逐项实测表（`tests/inspection/test_onset_logistics.py`，针对 PLAN-027 工程）

| Case ID | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | 外层 `wall_s` | 退出码 | 关键观测 | Result / `<=10s` |
|---|---:|---:|---:|---:|---:|---:|---|---|
| `manifest` | `0.067677` | `0.033533` | `0.000236` | `0.101446` | `0.1368` | `0` | 512×512、`stage in ("D","E")`、28 区域与 SHA-256 通过 | **PASS** |
| `power_grid_and_beam_node` | `0.065554` | `6.790955` | `0.000402` | `6.856911` | `6.8882` | `0` | `power: "60"`, `powerLinks: "3"`, `borePowered: "1"` | **PASS** |
| **`router_and_bridge_logistics`** | — (`0.065654`) | **TIMEOUT (`9.332–9.336s`)** (`9.167828`) | — (`0.000385`) | **FAIL 4/5** (`9.233868`) | **`9.4666–9.5020`** (`9.2672`) | **`1` (4/5)** | **4/5 触发 `subprocess.TimeoutExpired`（`limit_sec=9.4`）**；仅第 2 次擦边通过（`bridged: "5", routed: "5", mined: "1", be: "86"`） | **FAIL (`F-01`)** |
| `smelt_silicon_chain` | `0.065494` | `9.068043` | `0.000437` | `9.133974` | `9.1655` | `0` | `furnaceBlocked: "1", furnacePowered: "1", powerLinks: "3", smelted: "3", be: "1"`（3/3 通过：`9.17s / 9.27s / 9.17s`，裕量偏紧） | **PASS** |
| `evoke_mine_and_controls` | `0.066133` | `6.347835` | `0.000461` | `6.414429` | `6.4482` | `0` | `dirName: "East", walls: "0", beryllium: "153", mined: "3"` | **PASS** |
| `pack_2048_logistics` | `0.065191` | `7.267205` | `0.000437` | `7.332832` | `7.3679` | `0` | `pack: "fallback", powerLinks: "1", routers: "1", bridges: "2"` | **PASS** |

### 4.4 Stage C 回归逐项实测表（`tests/inspection/test_onset_build.py` 6/6，针对 PLAN-027 工程）

| Case ID | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | 外层 `wall_s` | 退出码 | 关键观测 | Result / `<=10s` |
|---|---:|---:|---:|---:|---:|---:|---|---|
| `manifest` | `0.062625` | `0.033033` | `0.000248` | `0.095907` | `0.1289` | `0` | `stage in ("C","D","E")`、14 区域与 SHA-256 通过 | **PASS** |
| `build_ghost_and_rotate` | `0.066337` | `5.902857` | `0.000371` | `5.969564` | `6.0009` | `0` | `bores: "1"`, `beryllium: "110"` | **PASS** |
| `mine_and_transport_to_core` | `0.065519` | `8.053167` | `0.000429` | `8.119115` | `8.1505` | `0` | `ducts: "9"`, `bores: "1"`, `mined: 3`, `beryllium: 104` | **PASS** |
| `turbine_power_on_vent` | `0.066037` | `5.993070` | `0.000389` | `6.059496` | `6.0907` | `0` | `power: "60"`, `beryllium: "90"` | **PASS** |
| `wall_and_deconstruct_refund` | `0.065549` | `6.093098` | `0.000423` | `6.159071` | `6.1908` | `0` | `walls: "0"`, `bores: "0"`, `beryllium: "150"` | **PASS** |
| `pack_2048_economy` | `0.066407` | `6.976681` | `0.000525` | `7.043612` | `7.0736` | `0` | `pack: "fallback"`, `bores: "1"`, `ducts: "3"`, `walls: "1"`, `beryllium: "101"` | **PASS** |

### 4.5 Stage B 回归逐项实测表（`tests/inspection/test_onset_play.py` 6/6，针对 PLAN-027 工程）

| Case ID | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | 外层 `wall_s` | 退出码 | 关键观测 | Result / `<=10s` |
|---|---:|---:|---:|---:|---:|---:|---|---|
| `manifest` | `0.066856` | `0.032928` | `0.000222` | `0.100006` | `0.1309` | `0` | 512×512、图集 SHA-256、Stage B 5 区域齐备 | **PASS** |
| `spawn_and_fly` | `0.065444` | `7.565819` | `0.000730` | `7.631993` | `7.6636` | `0` | `player_pos: [283.364, 397.636]`, `camera_center: [283.364, 397.636]` | **PASS** |
| `aim_and_fire` | `0.066677` | `7.660336` | `0.000769` | `7.727782` | `7.7574` | `0` | `shots: "1"`, `status: "Firing"` | **PASS** |
| `camera_modes` | `0.065600` | `7.825153` | `0.000729` | `7.891483` | `7.9215` | `0` | `follow: "true"`, `cam_center: [277.0, 404.0]` | **PASS** |
| `pack_2048` | `0.066772` | `7.546993` | `0.000698` | `7.614463` | `7.6495` | `0` | `player_pos: [280.818, 400.182]`, `pack: "fallback"` | **PASS** |
| `pack_switch_and_layers` | `0.066713` | `8.477455` | `0.000722` | `8.544890` | `8.5768` | `0` | `kept_dark_off: true`, `pack: "fallback"` | **PASS** |

## 5. 全部 6 张交付截图高清目视核验结论（`AC-03` PASS）

逐张以高分辨率读取 `D:/autostack/plan-artifacts/plan-027/autustry-combat-victory/screenshots/` 全部 6 张交付 PNG（`02:48:25`–`02:49:09`，均晚于 `projects/{main,compact}` `02:48:11`/`02:48:14`）：

- `01_fabricate_stell.png`（`02:48:25`）：3×3 原版 `tank-fabricator` 位于玩家 `core-bastion` 东侧，3 段金色 `laser` 电网光束连通涡轮 → 两座 `beam-node` → 坦克工厂；两辆复合贴图 `stell` 坦克（`stell-treads` + `stell` + `stell-weapon`）已生产就位。顶部 `res_bar`（`Be: 24 Gr: 50 Si: 10 Pwr: +60 (L:3)`）与 `combat_bar`（4 按钮 + `Stell:2 Malis:2/2`）、左侧 `rail`、右侧 `build_bar`（`b_mine` 与 `Gr+Sa+Pwr -> Silicon` 间距清晰）与底部 `status` 四边零重叠。
- `02_rts_command.png`（`02:48:36`）：顶部 `Select Stell [G]` 高亮激活，左侧 `State: Stell Moving` 单行显示；两辆被选中 `stell` 坦克履带下方呈现半透明绿色圆形选框光环（`circle`，`z=9`），正向西北方绿色圆形移动目标标记推进，四边 HUD 零重叠。
- `03_breach_combat.png`（`02:48:45`）：Malis Base 1 东/南空地部署原版 3×3 `breach` 重炮塔（`reinforced-block-3` 底座 + `breach` + 橙色 `breach-heat` 炮管发热），炮口瞄准已化为 `rubble-4-0` + `scorch-1-0` 弹坑废墟的 Malis Base 1 核心，`Malis: 1/2`、`Malis Core Destroyed!`，四边 HUD 零重叠。
- `04_malis1_siege.png`（`02:48:58`）：顶部 `Assault Malis` 高亮，左侧 `Mode: Siege Cam` / `State: Assaulting` 保持单行无换行遮挡；两辆带选框光环的 `stell` 坦克于 Malis Base 1 南侧开火进攻，可见金色 `shell` 弹丸飞行，四边 HUD 零重叠。
- `05_victory.png`（`02:48:58`）：左侧 `State: VICTORY` 单行清晰，顶部 `Malis: 0/2`；上方 Malis Base 2 核心完整露出 `rubble-4-0` + `scorch-1-0` 废墟弹坑与获胜 `stell` 坦克；下方居中弹出带亮绿顶边的 `victory_bar`（`VICTORY — THE ONSET CAPTURED! / Both Malis Cores Destroyed / Stell Built: 3 / Turrets: 0 / Press [Esc] for Core`），与上方废墟、左右侧栏及底部 `status` 均无任何重叠。
- `06_combat_2048.png`（`02:49:09`）：底部明确显示 `Fallback 2048`，切包后完整重建 `tank-fabricator`、金色电网光束、3 辆 `stell` 坦克（其中 2 辆保留圆形绿色选中光环）与核心上方的 `evoke` 飞船，四边 HUD 零重叠。

## 6. 阻断发现（Findings — `needs_fix`）

### F-01 · `AC-04`：Stage E 扩大 `onset_play.at` 导致启动编译耗时增加 `+0.50–0.70s`，使 Stage D 回归用例 `router_and_bridge_logistics` 在空闲宿主下稳定超时失败（4/5）

- **违反条款**：`AC-04`（“Stage E 项目通过 Stage D 6/6、Stage C 6/6 与 Stage B 6/6 全部回归（单项 `<= 10.000s`）”）与 PLAN-027 §10（“若 Stage E 新增代码导致 `onset_play.at` 编译耗时使任一日常用例接近或超过 `10.000s`，立即暂停精简优化后再继续”）。
- **复现输入与实测**：
  1. 在空闲宿主（`Win32_Process` 核查返回 `OCCUPANCY_IDLE`，无任何并行 `cargo`/`rustc`/`rust-lld`/`link.exe`）下执行：
     ```powershell
     python -B D:/autostack/.wt/autustry-027/autustry/tests/inspection/test_onset_logistics.py `
       --root D:/autostack/plan-artifacts/plan-027/autustry-combat-victory/projects `
       --player D:/autostack/plan-artifacts/plan-024/autustry-unit-control/bin/age-2d-window.exe `
       --case router_and_bridge_logistics
     ```
  2. 预期：在 `limit_sec=9.4` 及 `<= 10.000s` 门限内稳定通过（退出码 `0`），留有可靠执行裕量。
  3. 实际（连续 5 次空闲独立实测，**1 PASS / 4 TIMEOUT FAIL**）：
     - Run 1（全套回归首跑）：`rc=1`，`wall=9.5020s`，`subprocess.TimeoutExpired ... timed out after 9.3342s`
     - Run 2（补跑）：`rc=0`，内层 `9.233868s` / 外层 `9.2672s`（仅剩 `0.10s` 裕量）
     - Trial 1：`rc=1`，`wall=9.4961s`，`subprocess.TimeoutExpired ... timed out after 9.3323s`
     - Trial 2：`rc=1`，`wall=9.4674s`，`subprocess.TimeoutExpired ... timed out after 9.3359s`
     - Trial 3：`rc=1`，`wall=9.4666s`，`subprocess.TimeoutExpired ... timed out after 9.3338s`
  4. **同因伴生风险（高边界用例）**：Stage E 使 `onset_play.at`（含生成尾段）从 PLAN-026 的 `2,941` 行增至 `3,874` 行（`+31.7%`），实测全系列 24 个用例启动期脚本编译普遍增加 `+0.48s`–`+0.70s`（如 Stage C `build_ghost_and_rotate` `5.49s -> 6.00s`、Stage D `power_grid_and_beam_node` `6.36s -> 6.89s`、`router_and_bridge_logistics` `8.59s -> 9.27s–9.50s+`、`smelt_silicon_chain` `8.69s -> 9.17s–9.27s`；Stage E `destroy_malis_cores_victory` 亦位于 `9.16s–9.27s`）。
- **涉及路径**：
  - `examples/onset_play/onset_play.at`（3,568 行，大量重复的小型分支命名/状态辅助函数直接推高 Script3 一次性解析编译开销）
  - `examples/onset_play/build.py`（末尾 306 行自动生成函数 `reg_*` / `map_tile_kind`）
  - `tests/inspection/test_onset_logistics.py`（`router_and_bridge_logistics` 在 12 次空步下产出 `bridged=5, routed=5, mined=1`，显著超出断言下限 `bridged>=2, routed>=2, mined>=1`）
- **最小修复与复验**：
  1. **根因减负（首选）**：精简 `examples/onset_play/onset_play.at`（及/或 `build.py` 生成尾段）的冗余函数/语句体量（例如合并重复字符串/分支阶梯、精简 Stage E/D 辅助封装、压缩重复 `let _x = ...` 与冗余条件分支），使全部 24 项日常用例的启动编译耗时显著回落（建议目标：`router_and_bridge_logistics`、`smelt_silicon_chain`、`destroy_malis_cores_victory` 稳定 `<= 8.7s`），在不弱化任何行为断言与 `limit_sec=9.4` / `<= 10.000s` 门限的前提下恢复可靠裕量。（如 `router_and_bridge_logistics` 存在冗余末尾空步，亦可在不弱化 `bridged>=2, routed>=2, mined>=1` 断言的前提下微调空步数作为辅助，但不应替代 `.at` 瘦身，以免 `smelt_silicon_chain` 与 `destroy_malis_cores_victory` 仍贴近 `9.4s`。）
  2. 重建 `D:/autostack/plan-artifacts/plan-027/autustry-combat-victory/projects/{main,compact}`，并确认 6 张交付截图全部刷新且时间戳严格晚于新构建（满足 `AC-03`）。
  3. 复跑 `router_and_bridge_logistics` 连续 3/3 PASS、`smelt_silicon_chain` 连续 2/2 PASS、`destroy_malis_cores_victory` 连续 2/2 PASS，以及 Stage E 6/6 + Stage D 6/6 + Stage C 6/6 + Stage B 6/6 全量无 `--shots` 通过（均严格 `<= 10.000s`），再提交聚焦复审（Round 2）。

## 7. 冻结文档增量与待闭环门禁

- **当前 `reviewed_commit`**：`26500b561ad91117e7a6c9bc02816d4b27c5bb0f`（`autustry` 分支 `plan-027-onset-combat-victory`，9 文件，`+1269 / -29`）。本次审阅仅新增本文件 `docs/reviews/027-onset-combat-victory.md`（独立 documentation-only commit），未改动任何代码文件与共享计划。
- **下一步（`needs_fix`）**：由主协调会话更新共享计划 `D:/autostack/autustry/docs/plans/027-onset-combat-victory.md` §9 `stage: review` 回执并置 `status: executing`（重开受 `F-01` 影响的 `T-02`/`T-04` 与产物/截图同步，保留已核验的 `AC-01`、`SD-01` 及 `Open-Onset-FullGame.cmd` 等既有成果）；在实施工作树完成定向精简修复并验证后，提交 Round 2 聚焦复审（`T-06`），通过后再进入 `T-07 merge`。

---

## 8. Round 2 聚焦复审（Focused Re-Review · `verdict: pass`）

- **Round 2 基线**：
  - 共享计划（只读未改写）：`D:/autostack/autustry/docs/plans/027-onset-combat-victory.md`（`main` 提交 `5811d6356e5d8048cc9e09955d85f94e44cd9538`，`status: execution_done`，`current_step: 5`，`plan_revision: 1`）。
  - 实施工作树：`D:/autostack/.wt/autustry-027/autustry`（分支 `plan-027-onset-combat-victory`），基线 `c3bd4953f0e3cbc5c538b29abfb0b08ef33ddff8`，最新精确 **`reviewed_commit: ddf7e7d8a62568f8c9e7ed54ac67294ef7c855c4`**（相对 Round 1 审阅提交 `c6d027f59cca5442b06b77c790f069c2e1a337ad` 仅 3 文件 `+257 / -559`：`examples/onset_play/build.py`、`examples/onset_play/onset_play.at`、`tests/inspection/test_onset_logistics.py`）。
  - 复用播放器：`D:/autostack/plan-artifacts/plan-024/autustry-unit-control/bin/age-2d-window.exe`（SHA-256 `AF6DBC5E3B6727D6C284CF04834511C8D150E12D563F17A1123F24EE8A5326FE`，复用 Round 1 核验）。
  - 产物根：`D:/autostack/plan-artifacts/plan-027/autustry-combat-victory/`（`projects/{main,compact}`、`screenshots/01_fabricate_stell.png`–`06_combat_2048.png`、`Open-Onset-FullGame.cmd`）。

### 8.1 修复 Diff 审计与 `F-01` 闭环核验

- **`examples/onset_play/onset_play.at` 瘦身与语义等价性确认**：
  - 净减 `327` 行（`3,568 -> 3,241` 行；含生成尾段 `3,874 -> 3,511` 行，`-363` 行）：移除死函数 `pwr_center_x`，收紧过量对象池与 `*_name` 分支，抽取 `init_bldg`/`init_enemy`/`find_free_slot`/`find_1x1_at`/`find_2x2_at`/`mark_2x2`/`mark_3x3`/`kv_sub`。
  - 逐项审计 3 处脏检查/快退缓存，确认拆除与状态清理语义零回退：(1) `update_ghost` 缓存 `(ug_t, ug_d, ug_x, ug_y)`，并在 `tool <= 0`、`select_tool` 与 `fire_at` 三处正确失效；(2) `recompute_power_grid` 快退条件为 `nodes == 0 && powerLinks == 0`，拆除最后一座 `beam-node` 时因 `powerLinks > 0` 仍完整执行并清除光束与通电标志；(3) `recompute_bridges` 仅在 `bridges == 0` 时快退（拆除桥梁自身已隐藏其 `bridge_span_name`）。
- **`examples/onset_play/build.py` 贪心 2D 矩形合并等价性实证**：
  - 第 31 行注释已同步修正为 `+ 15 Stage E regions`（匹配实际 43 个 AATLS 区域）。
  - 独立对比 `c6d027f59` 与 `ddf7e7d8a` 两版 `_build_map_tile_kind(onset.msav)` 生成的 `map_tile_kind(tx, ty)`，对盆地及外扩 3 格边界共 **`3,484` 格逐格等价比对**：**`mismatches = 0`**，`if` 语句数由 `100` 降至 `64`（`wall_spans` `71 -> 48`），`core=16, ore=12, graph=9, vent=18` 元数据完全一致。
- **`tests/inspection/test_onset_logistics.py` 契约守恒确认**：
  - 仅精简 2 处冗余尾部空步（`router_and_bridge_logistics` `12 -> 9`，`smelt_silicon_chain` `6 -> 5`）；全部行为断言（`bridged>=2, routed>=2, mined>=1`、`furnaceBlocked=="1", furnacePowered=="1", powerLinks>=3, smelted>=2`）与严格门限（`limit_sec=9.4`、`> 10.0s` `TimeoutError`、零隐式编译）100% 保留。
- **产物溯源与刷新截图目视核验（`AC-03` 持续 PASS）**：
  - `projects/main/project/onset_play.at`（3,511 行）前 3,241 行与 `ddf7e7d8a` 逐行一致，与 `compact` 仅相差第 3,243 行 `device_limit()`（`4096` vs `2048`）。
  - 时间戳严格递增：`projects/main`（`03:11:50`）、`projects/compact`（`03:11:53`），全部 6 张截图（`03:12:55`–`03:13:39`）均严格晚于新构建（`ALL_SHOTS_STRICTLY_NEWER: True`）。
  - 高清目视抽检刷新后 `01_fabricate_stell.png`、`03_breach_combat.png`、`05_victory.png`、`06_combat_2048.png`：坦克工厂电网与 `stell` 复合贴图、`breach` 发热炮管与 Malis 1 废墟弹坑、`VICTORY — THE ONSET CAPTURED!` 下居中横幅、`Fallback 2048` 切包全重建均与 Round 1 同样清晰，四边 HUD 与 `combat_bar`/`victory_bar` 零遮挡零回退。

### 8.2 Round 2 独立复跑实测总览（`OCCUPANCY_IDLE`）

运行前即时核查 `Win32_Process`（`cargo.exe` / `rustc.exe` / `rust-lld.exe` / `link.exe`），返回 **`OCCUPANCY_IDLE`**（资源等待 `0.0000s`）。共执行 **27/27** 项独立实测（3× `router_and_bridge_logistics` 连续稳定性复测 + Stage D/E/C/B 全量 24/24，无 `--shots`），**全部 PASS 且单项严格 `<= 10.000s`**。

| 测试模块 / 实际范围 | 结果与执行/排除计数 | Preparation/build | Discovery | Tests (sum of inner) | Cleanup | Total wall time |
|---|---|---:|---:|---:|---:|---:|
| **Round 2 本次实测** · `router_and_bridge_logistics` 连续 3× 稳定性复测（无 `--shots`） | **3/3 PASS**（`8.5690s`–`8.6206s` 外层，`F-01` 彻底关闭） | `0.0000s` | N/A | `25.6941s` | `0.0014s` | **`25.7913s`** |
| **Round 2 本次实测** · Stage D `tests/inspection/test_onset_logistics.py`（6 项，无 `--shots`） | **6/6 PASS**（0 skipped, 0 excluded；外层 `0.1286s`–`8.9173s`） | `0.0000s` | N/A | `37.5946s` | `0.0030s` | **`37.7833s`** |
| **Round 2 本次实测** · Stage E `tests/inspection/test_onset_combat.py`（6 项，无 `--shots`） | **6/6 PASS**（0 skipped, 0 excluded；外层 `0.1495s`–`9.1013s`） | `0.0000s` | N/A | `40.0346s` | `0.1000s` | **`40.2220s`** |
| **Round 2 本次实测** · Stage C `tests/inspection/test_onset_build.py`（6 项，无 `--shots`） | **6/6 PASS**（0 skipped, 0 excluded；外层 `0.2243s`–`8.2158s`） | `0.0000s` | N/A | `34.7464s` | `0.0026s` | **`34.9403s`** |
| **Round 2 本次实测** · Stage B `tests/inspection/test_onset_play.py`（6 项，无 `--shots`） | **6/6 PASS**（0 skipped, 0 excluded；外层 `0.1298s`–`8.4049s`） | `0.0000s` | N/A | `40.9646s` | `0.0042s` | **`41.1569s`** |
| **Round 2 本次实测** · 卫生与等价核验（`py_compile` 5/5 + `git diff --check` rc=0 + `specs.json == 0` + 3,484 格 `map_tile_kind` 等价 + 时间戳/溯源） | **ALL PASS**（0 errors, 0 mismatches） | `0.0000s` | — | `< 1.0s` | `0.0000s` | `< 1.0s` |
| **复用 Round 1 未改动证据** · Markdown 相对链接（`856/856`, 0 断链）、`age-2d-window.exe` SHA-256、`SD-01` 文档与 `Open-Onset-FullGame.cmd`（`@26500b561` / `@c6d027f59`；`ddf7e7d8a` 未改动任何 `.md` 或 `.cmd`） | **ALL PASS**（复用证据） | — | — | `< 1.0s` | — | `< 1.0s`（Round 1） |

#### Round 2 关键用例逐项实测表（无 `--shots`，`@ddf7e7d8a`）

| Suite / Case ID | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | 外层 `wall_s` | 关键观测 | Result / `<=10s` |
|---|---:|---:|---:|---:|---:|---|---|
| Stability #1 `router_and_bridge_logistics` | `0.064533` | `8.496195` | `0.000405` | `8.561133` | `8.5955` | `bridged:"4", routed:"3", mined:"1", be:"86"` | **PASS** |
| Stability #2 `router_and_bridge_logistics` | `0.064643` | `8.527926` | `0.000541` | `8.593109` | `8.6206` | `bridged:"4", routed:"3", mined:"1", be:"86"` | **PASS** |
| Stability #3 `router_and_bridge_logistics` | `0.065712` | `8.473699` | `0.000439` | `8.539851` | `8.5690` | `bridged:"4", routed:"3", mined:"1", be:"86"` | **PASS** |
| Stage D `manifest` | `0.063043` | `0.033958` | `0.000214` | `0.097215` | `0.1286` | 512×512、`stage=="E"`、28 区域与 SHA-256 | **PASS** |
| Stage D `power_grid_and_beam_node` | `0.067936` | `6.552756` | `0.000434` | `6.621126` | `6.6519` | `power:"60", powerLinks:"3", borePowered:"1"` | **PASS** |
| Stage D `router_and_bridge_logistics` | `0.069710` | `8.452068` | `0.000400` | `8.522178` | `8.5511` | `bridged:"4", routed:"3", mined:"1", be:"86"`（合计 4/4 PASS） | **PASS** |
| Stage D `smelt_silicon_chain` | `0.065608` | `8.820275` | `0.000742` | `8.886625` | `8.9173` | `furnaceBlocked:"1", furnacePowered:"1", powerLinks:"3", smelted:"3", be:"1"` | **PASS** |
| Stage D `evoke_mine_and_controls` | `0.065572` | `6.210972` | `0.000801` | `6.277345` | `6.3090` | `dirName:"East", walls:"0", beryllium:"153", mined:"3"` | **PASS** |
| Stage D `pack_2048_logistics` | `0.067098` | `7.122609` | `0.000378` | `7.190085` | `7.2199` | `pack:"fallback", powerLinks:"1", routers:"1", bridges:"2"` | **PASS** |
| Stage E `manifest` | `0.083945` | `0.033982` | `0.000231` | `0.118158` | `0.1495` | 512×512、`stage=="E"`、主备 43 区域与 SHA-256 | **PASS** |
| Stage E `fabricate_stell_tank` | `0.065085` | `7.337543` | `0.000398` | `7.403026` | `7.4337` | `fabBlocked:"1", fabPowered:"1", tanks:"2", si:"10"` | **PASS** |
| Stage E `rts_command_and_move` | `0.064948` | `7.720677` | `0.000513` | `7.786138` | `7.8162` | `tanks:"3", selectedTanks:"2", cmdOrders:"1", tank0Moved:"1"` | **PASS** |
| Stage E `breach_turret_and_damage` | `0.065622` | `6.559038` | `0.000403` | `6.625063` | `6.6563` | `turrets:"2", turretShots:"5", malis1Hp:"0", enemyDef1Hp:"0"` | **PASS** |
| Stage E `destroy_malis_cores_victory` | `0.064367` | `9.006167` | `0.000452` | `9.070986` | `9.1013` | `enemyCores:"0", malis1Hp:"0", malis2Hp:"0", victory:"true", enemyShots:"1"` | **PASS** |
| Stage E `pack_2048_combat` | `0.066235` | `8.867044` | `0.097986` | `9.031265` | `9.0622` | `pack:"fallback", fabs:"1", tanks:"3", selectedTanks:"2"` | **PASS** |
| Stage C `test_onset_build.py`（6/6） | `0.0639`–`0.1557` | `0.0347`–`8.1200` | `0.0002`–`0.0007` | `0.1906`–`8.1843` | `0.2243`–`8.2158` | `manifest`, `build_ghost_and_rotate` (`6.2254s`), `mine_and_transport_to_core` (`8.2158s`), `turbine_power_on_vent` (`6.1955s`), `wall_and_deconstruct_refund` (`6.5004s`), `pack_2048_economy` (`7.5764s`) | **6/6 PASS** |
| Stage B `test_onset_play.py`（6/6） | `0.0634`–`0.0737` | `0.0339`–`8.2957` | `0.0003`–`0.0012` | `0.0982`–`8.3706` | `0.1298`–`8.4049` | `manifest`, `spawn_and_fly` (`8.1535s`), `aim_and_fire` (`8.0497s`), `camera_modes` (`8.4049s`), `pack_2048` (`8.3595s`), `pack_switch_and_layers` (`8.0573s`) | **6/6 PASS** |

### 8.3 最终验收结论、冻结文档增量与待闭环门禁

- **最终验收结论**：**`AC-01` PASS · `AC-02` PASS · `AC-03` PASS · `AC-04` PASS（`F-01` 已验证关闭）· `AC-05` PASS · `SD-01` PASS → Final Verdict: `pass`**。
- **冻结实施提交**：`ddf7e7d8a62568f8c9e7ed54ac67294ef7c855c4`（相对基线 `c3bd4953f0e3cbc5c538b29abfb0b08ef33ddff8` 包含 Stage E 实施 `26500b561` 与 `F-01` 定向性能优化 `ddf7e7d8a`；`docs/designs/autustry-game.md` `SD-01`、`docs/roadmaps/autustry.md`、`examples/onset_play/README.md`、`README.md` 均已冻结且无 `specs.json` 写入；`supersedes_spec_components: []`、`new_spec_components: []`、`touched_goals: []`；`auto-ui` / `auto-lang` 零改动）。本轮复审仅更新本文件 `docs/reviews/027-onset-combat-victory.md`（独立 documentation-only commit），`reviewed_commit` 保持不变。
- **待闭环门禁（`T-07 merge`）**：由主协调会话更新共享计划 `D:/autostack/autustry/docs/plans/027-onset-combat-victory.md` §9 简短 `stage: review`（`pass`）回执并置 `status: reviewed`；随后由 `T-07 merge` 执行本地 `main` 变基快进合入、Stage E 交付报告发布、计划归档与受护工作树清理（不推送远端）。
