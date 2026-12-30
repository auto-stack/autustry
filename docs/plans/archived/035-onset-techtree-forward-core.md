---
plan_id: PLAN-035
status: archived
feature_name: onset-techtree-forward-core
author: [antigravity]
created_at: 2026-12-30
updated_at: 2026-12-30
plan_revision: 1
current_step: 7
total_steps: 7
depends_on: [PLAN-034]
affects: [autustry]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-035 · Stage M：Erekir 科技树、前线核心建造与 Sector 88 `aegis` 解锁

## 0. 变更摘要

按 Mindustry `40da0047a1` 的 `ErekirTechTree.java`、`SectorPresets.java` 与 `CoreBlock.canPlaceOn`，在已推送主线（`276721c`）的 **Stage L · PLAN-034** 之上推进 **Stage M（PLAN-035）**：**零改动 `auto-ui` / `auto-lang`**，复用 PLAN-028 `--release` `age-2d-window.exe`（`512 MiB` 栈），补齐第一关与战役衔接闭环：
- **Erekir 12 节点科技树（`tech_modal`）**：右下对称补入 `tech_dock`（`Tech` + `Core` 按钮，填满 `(1186, 628, 82, 80)` 空角，零遮挡既有按钮）；展示 3 列科技树（`Duct`、`Router`、`Bridge`、`Plasma Bore` / `Turbine`、`Beam Node`、`Cliff Crusher`、`Arc Furnace` / `Tank Fab`、`Breach`、`Be Wall`、`Sector 88: Aegis`），严格执行 `ErekirTechTree.java` 前置 DAG 与真实 Core `Be`/`Gr`/`Si` 研发扣费；默认 `tech_lock=0` 保持 Stage B–L 全部 66 项回归高速直通，可一键切换 `Tech Lock: ON` 实测研究锁门控（未研发拒绝建造并提示 `"Research required!"`）。
- **前线核心建造（`tool = 16`, `onset.cores` + `CoreBlock.canPlaceOn`）**：从 `onset.msav` 自动导出全部 **4 处 `4×4` `core-zone` 簇**（共 `64` 格，生成 `is_core_zone(tx, ty)`）；建造费 `100 Be`，严格校验 `core-zone` 区域与敌方核心清除守卫（普通地板拒建、敌核存活拒建），成功后生成 Sharded `core-bastion` + `core-bastion-team-sharded` 前线基地、揭开 `24` 格迷雾并播放 `coreLand.ogg` / 尘爆 / 冲击波环 / 建造光束。
- **Erekir 战役解锁（`Sector 10: Onset -> Sector 88: Aegis`）**：当 `victory == 1` 且已研发 `duct-router` 与 `duct-bridge` 时，自动解锁 **`Sector 88: Aegis`**（严格对齐 `ErekirTechTree.java:377`）。
- **顺手收口 Stage L 非阻塞项 `N-02` / `N-03`**：`start_intro` 时隐藏 `cost_card` 与 `tech_modal`；`restart_sector` 调用 `sync_map_area` 并复位科技树与前线核心。

## 1. 目标

在零改动底层引擎、100% 兼容 Stage B–L 全部 66 项回归的前提下，交付 Erekir 科技树、`core-zone` 前线核心建造与 `Aegis` 解锁闭环，通过 **72/72** 日常回归（单项 `<= 10.000s`）、6 张高清截图目视核验与独立终审。

## 2. 架构方案

- **复用底层（零改动 `auto-ui` / `auto-lang`）**：复用 `D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/bin/age-2d-window.exe`。
- **`examples/onset_play/build.py`**：从 `onset.msav` 导出 `is_core_zone(tx, ty)` 与 `metrics.json` `core_zone_clusters`；新增 `tech_dock`（`b_tech`/`b_fcore`）与 `tech_modal`（12 节点按钮与状态标签，全部显式 `min_size`）；`metrics.json` `stage="M"`、`tech_nodes=12`、`core_zone_clusters=4`、`next_sector="aegis"`。
- **`examples/onset_play/onset_play.at`**：新增科技树节点桶 `1950000+n`、`tech_lock`、`try_research_node(me, n)`、`try_place_core(me, tx, ty)`、`fcore_b_0..1`/`fcore_t_0..1`、`check_aegis_unlock(me)` 及 `zone_entered`/`restart_sector`/`sync_game_state_ui` 同步。

## 3. 技术栈

Windows x64，Python 3.14 + Pillow，Auto（`typed_ffi` / `Script3`），PLAN-028 预建 `--release` AGE 2D 二进制。

## 4. 需求分析与背景调查

- **来源与设计**：`E:/autustry-010-check/Mindustry/core/src/mindustry/content/ErekirTechTree.java`、`SectorPresets.java`、[上层设计 · Stage M–O 规划](../../designs/autustry-game.md#stage-mo-战役推进与引擎体验升级规划)、[总路线](../../roadmaps/autustry.md)。
- **主线基线**：`D:/autostack/autustry` `main`（已推送 `origin/main` `276721c`）。
- **授权范围**：仅在 `D:/autostack/.wt/autustry-035/autustry`（分支 `plan-035-onset-techtree-forward-core`）开发实施；不改动 `auto-ui` / `auto-lang` / Mindustry 源仓、不修改 `plan-019..034` 产物、不推送 Stage M、不写 `specs.json`。

## 5. 详细设计

### 规范增量

- **SD-01 · `docs/designs/autustry-game.md`**：扩展 `examples/onset_play/` 至 Stage M，新增 Erekir 12 节点科技树（`tech_modal` + `Tech Lock`）、`onset.msav` 4 处 `core-zone` 前线核心建造（含双负例守卫）与 `Sector 88: Aegis` 解锁判定。关联 `AC-01`–`AC-04`。
- **SD-02 · 底层引擎规范**：无增量（零改动 `auto-ui` / `auto-lang`）。

### 另行声明的文档更新

归档时同步更新 `docs/designs/autustry-game.md`、`docs/roadmaps/autustry.md`、`docs/roadmaps/autustry-game.md`、`examples/onset_play/README.md` 与 `docs/reports/035-onset-techtree-forward-core.md`。不写 `specs.json`。

## 6. 测试设计

全部日常无 `--shots` 用例单项严格 `<= 10.000s`（`limit_sec = 9.4`）。

- **V01 · 清单校验**：`test_onset_techtree_core.py --case techtree_core_manifest`。
- **V02 · Stage M 科技树/研究锁/前线核心/Aegis 解锁 (`tests/inspection/test_onset_techtree_core.py`)**：6 项（`techtree_core_manifest`、`tech_tree_prerequisites_and_research_unlock`、`tech_lock_mode_blocks_and_unlocks_build`、`forward_core_zone_guards_and_placement`、`aegis_campaign_sector_unlock_on_victory`、`fallback_2048_techtree_core_parity`）。
- **V03 · 截图高清目视核验**：`--shots` 导出 `01_tech_tree_modal.png`..`06_techtree_core_2048.png`。
- **V04 · 全阶段 72/72 回归、卫生检查与独立终审**：复跑 Stage M–B 全部 72 项用例（单项 `<= 10.000s`），`py_compile` / Markdown 链接 / `git diff --check` / `specs.json == False`；`T-06` 出具 `pass`。

## 7. 验收标准

- **AC-01 · V01**：`metrics.json` `stage == "M"`、`tech_nodes == 12`、`core_zone_clusters == 4`、`next_sector == "aegis"`，`dialogs` 含 `"tech_modal"`。
- **AC-02 · V02**：`test_onset_techtree_core.py` 6/6 全通过且单项 `<= 10.000s`，证明前置依赖 DAG 阻断/放行、`Tech Lock` 门控、非 `core-zone` 与敌核存活双拒建、摧毁 Malis 核心后建造前线核心及 `Aegis` 解锁全部真实生效。
- **AC-03 · V03**：6 张高清截图晚于最终构建且目视无重叠/无截断。
- **AC-04 · V04**：Stage L–B 66/66 既有回归全通过且单项 `<= 10.000s`。
- **AC-05 · V04**：独立 `T-06` 终审出具 `pass`。

## 8. 执行步骤

工作树：`D:/autostack/.wt/autustry-035/autustry`（分支 `plan-035-onset-techtree-forward-core`）。
产物根：`D:/autostack/plan-artifacts/plan-035/autustry-techtree-core/`。

- [x] T-01 work · 依赖无 · 扩展 `examples/onset_play/build.py`（导出 `is_core_zone`、4 处 `core_zone_clusters`、`tech_dock`、`tech_modal`、显式 `min_size`、`stage="M"`）。V01、AC-01。
- [x] T-02 work · 依赖 T-01 · 扩展 `examples/onset_play/onset_play.at`（12 节点科技树 DAG + `Tech Lock` 门控、`tool=16` 前线核心建造与双守卫、`Aegis` 解锁、Stage L `N-02`/`N-03` 收口）。AC-02。
- [x] T-03 work · 依赖 T-02 · 构建 `main`/`compact`、生成 `Open-Onset-Campaign.cmd`、新增并跑通 `tests/inspection/test_onset_techtree_core.py` 6/6、高清核验 6 张截图。V02、V03、AC-02、AC-03。
- [x] T-04 work · 依赖 T-03 · 全阶段 72/72 日常回归（Stage M–B 均 `<= 10.000s`）。V04、AC-04。
- [x] T-05 work · 依赖 T-04 · 更新 `examples/onset_play/README.md`，卫生检查、工作树提交并置 `execution_done`。V04、AC-04。
- [x] T-06 review · 依赖 T-05 · 独立终审 AC-01–AC-05 与 SD-01，提交 `docs/reviews/035-onset-techtree-forward-core.md`。AC-05。
- [x] T-07 merge · 变基快进合入本地 `main`、发布 `docs/reports/035-onset-techtree-forward-core.md`、归档并受护清理（不推送 Stage M）。

## 9. 复审记录

2026-12-30 · stage: new · PLAN-035 r1 · outcome: pass · next: work。Stage J–L 已全部推送至远端 `origin/main`（`276721c`），正式启动 Stage M（Erekir 科技树、前线核心建造与 `Sector 88: Aegis` 解锁）。

2026-12-30 · stage: work · PLAN-035 r1 · commit: `345c2cb` (`345c2cb1642ccd66fd1ad6309b5fa4adbb02a5da`) · outcome: `execution_done` · next: `T-06` 独立终审。`72/72` 串行日常回归全部通过（`0.073s`–`7.324s`，全部 `<= 10.000s`）；补充 `10.000s` 守卫后复跑 `test_onset_techtree_core.py` `6/6 PASS`（`0.096s`–`4.842s`）；`py_compile 13/13 OK`、`git diff --check` 洁净、`saves/` 无残留；`6/6` 高清截图已生成于 `D:/autostack/plan-artifacts/plan-035/autustry-techtree-core/shots/`。

2026-12-30 · stage: review · PLAN-035 r1 · scope: `final` · reviewed_commit: `345c2cb` (`345c2cb1642ccd66fd1ad6309b5fa4adbb02a5da`) · outcome: `pass` · next: `T-07` merge。独立终审报告见 [035-onset-techtree-forward-core.md](../../reviews/035-onset-techtree-forward-core.md)。AC-01–AC-05 全通过；串行复跑 `72/72 PASS`（首轮 66/72，6 项因宿主机并发 `cargo`/`rustc`/`python` CPU 争抢超时，单项各重试 1 次 6/6 PASS；最终 reported `0.075s`–`8.649s`，全部 `<= 10.000s`）；`6/6` 高清截图目视无重叠/无截断；`py_compile 13/13 OK`、`git diff --check` exit `0`、`specs.json` 为 `0`、`saves/` 无残留；记录 3 项非阻塞注记 `N-01`–`N-03`。

2026-12-30 · stage: merge · PLAN-035 r1 · delivery_commit: `c28ffae` (`345c2cb` 变基 `range-diff` 等价快进合入本地 `main`，未推送) · outcome: `archived` · report: [035-onset-techtree-forward-core.md](../../reports/035-onset-techtree-forward-core.md)。合入后冒烟 `18/18 PASS`（`0.065s`–`5.592s`）；已登记 `autustry-035` 至留存策略并执行工作树/分支受护清理。
