---
plan_id: PLAN-031
status: archived
feature_name: onset-cte-mlog-save
author: [antigravity]
created_at: 2026-12-30
updated_at: 2026-12-30
plan_revision: 1
current_step: 7
total_steps: 7
depends_on: [PLAN-030]
affects: [autustry]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-031 · Stage I：CTE 实体注册/分组调度、原版 MLog 关卡目标、`evoke` 建造光束与 G7/E5 会话存读档

## 0. 变更摘要

按 [Stage F–I 演进设计](../../designs/autustry-game.md#stage-be-垂直切片偏离登记与-stage-fi-演进设计)，在已合入归档的 **Stage H · PLAN-030** 之上启动最终阶段 **Stage I（PLAN-031）**：**零改动 `auto-ui` / `auto-lang`**，直接复用 PLAN-028 独立构建的 `--release` `age-2d-window.exe`（`512 MiB` 栈储备），完成第一关完整闭环：
- **CTE 实体注册与分组调度（对齐 PLAN-017/018）**：在 `onset_play.at` 引入单调票号实体注册表（`serial`、`tickets`、槽位回收 `reused`、过期票号守卫）与四组确定性调度器（`1=economy, 2=combat, 3=mlog_world, 4=fx`，累计 `cteVisits`），覆盖全部玩家建筑（`ET_BORE..ET_BREACH`）与友军 `stell`（`ET_STELL`），并暴露 `kv.cteLive` / `kv.cteSerial` / `kv.cteReused` / `kv.cteVisits`。（诚实边界：运行时注册与调度对齐 `examples/cte/registry` 与 `examples/cte/scheduler`，多文件编译期生成仍由独立 `ac-av` 管线承担。）
- **原版 `onset.msav` `world-processor`（MLog）目标与标志引擎**：`build.py` 提取 `onset.msav` 内 4 段真实 zlib 压缩 MLog 脚本（`wp_defDone`, `wp_defStart`, `wp_breachAmmo`, `wp_openMap`）并导出 `mlog_processors` 摘要；`onset_play.at` 在 CTE 组 `3=mlog_world` 驱动 5 步第一关任务链（通电 -> 炮塔装弹 `breachAmmo` -> `defStart` 刷出 2 辆 Malis `stell` 突袭兵 -> 造 `stell` 达成 `defDone` -> 摧毁 Malis Base 1 达成 `openMap` -> 通关胜利），实时展示 `Obj {kv.mlogStep}/5: {kv.mlogObj}`。
- **`evoke` 核心建造光束**：建造或拆除建筑时生成金色 Sharded 建造光束（`evoke_build_beam`，持续 `4` ticks），自 `evoke` 指向目标格并递增 `kv.buildBeams`。
- **G7/E5 会话存读档（内存 + 跨进程落盘）**：配置 `project.json` `save_dir: "saves"`，在顶部 `res_bar` 右端新增 `Save` / `Load` 按钮（零移动既有按钮），基于 AGE `kv_save` / `kv_load` + `emit_signal:post_load` 实现无存档负例保护（`loadBlocked`、`No Save Found`）以及完整跨进程冷启动恢复（建筑、坦克、已擦除敌建筑、迷雾、CTE 票号与 MLog 任务进度）。
- **清理 PLAN-030 `T-06` 非阻断备忘（`N-02` / `N-03`）**：收窄 `b_fog` 避让 `b_acc` 琥珀边条，清理陈旧注释，完善 `path_dot_0..7` 抵达清除与中心对齐。

## 1. 目标

在零改动底层引擎、不修改任何 Stage B–H 既有按钮坐标且 100% 兼容既有 42 项回归的前提下，交付 CTE 实体注册/分组调度、原版 MLog 目标驱动、`evoke` 建造光束与 G7/E5 跨进程会话存读档闭环，通过 48/48 日常回归（单项 `<= 10.000s`）、6 张高清截图目视核验与独立终审。

## 2. 架构方案

- **复用底层（零改动 `auto-ui` / `auto-lang`）**：复用 `D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/bin/age-2d-window.exe`（SHA-256 `920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`，`512 MiB` 栈）。
- **`examples/onset_play/build.py`**：
  - `_extract_mlog_processors(msav)` 提取并校验 4 段真实 MLog 脚本及其标志名与 SHA-256。
  - `res_bar` 右端新增 `b_save` `(648, 6, 68, 26)` 与 `b_load` `(722, 6, 68, 26)`（`r_line` 收窄至 `626`）；`b_fog` 收窄至 `(95, 553, 73, 23)`；`status` 实时展示 `Obj {kv.mlogStep}/5: {kv.mlogObj}`；`project.json` 配置 `save_dir: "saves"`。
- **`examples/onset_play/onset_play.at`**：
  - CTE 实体注册池 `1800000..1800127`（`ticket`, `etype`, `grp`, `slot`, `ever`）与 4 组调度器 `cte_sched_tick(me)`。
  - MLog 处理器 `step_mlog_processors(me)` 驱动 `breachAmmo` / `defStart` / `defDone` / `openMap` 标志与突袭兵。
  - `spawn_build_beam` / `step_build_beam` 维护 `evoke_build_beam`。
  - `save_game` -> `kv_save|onset_s1`；`load_game` -> `kv_load|onset_s1;emit_signal|OnsetPlayCtrl|post_load` -> `on_sig` 检验 `saved_valid` 后 `try_warp_zone` 全量重建。

## 3. 技术栈

Windows x64，Python 3.14 + Pillow，Auto（`typed_ffi` / `Script3`），PLAN-028 预建 `--release` AGE 2D 二进制。

## 4. 需求分析与背景调查

- **来源与设计**：[上层设计 · Stage F–I 演进](../../designs/autustry-game.md#stage-be-垂直切片偏离登记与-stage-fi-演进设计)、[总路线](../../roadmaps/autustry.md)、[上层路线 G7](../../roadmaps/autustry-game.md)、[`examples/cte/registry`](../../../examples/cte/registry/manager.at)、[`examples/cte/scheduler`](../../../examples/cte/scheduler/world.at)、`onset.msav` 4 段嵌入式 zlib MLog。
- **主线基线**：`D:/autostack/autustry` `main` `e4b275e684031a62c815b186dd296428459b3d47`（PLAN-030 已合入归档清理）。
- **授权范围**：仅在 `D:/autostack/.wt/autustry-031/autustry`（分支 `plan-031-onset-cte-mlog-save`）开发实施；不改动 `auto-ui` / `auto-lang`、不修改既有 `plan-019..030` 产物、不推送远端、不写 `specs.json`。

## 5. 详细设计

### 规范增量

- **SD-01 · `docs/designs/autustry-game.md`**：扩展 `examples/onset_play/` 至 Stage I，引入对齐 PLAN-017/018 的票号实体注册表与 4 组调度器、嵌入提取的 4 段 `onset.msav` MLog 目标/标志引擎（含 `defStart` 刷突袭兵）、`evoke` 金色建造光束、基于 AGE `kv_save` / `kv_load` 的 G7/E5 跨进程会话存读档（含无存档负例守卫），并关闭 PLAN-030 非阻断备忘 `N-02` / `N-03`。关联 `AC-01`–`AC-04`。
- **SD-02 · 底层引擎规范**：无增量（零改动 `auto-ui` / `auto-lang`）。

### 另行声明的文档更新

归档时同步更新 `docs/designs/autustry-game.md`、`docs/roadmaps/autustry.md`、`docs/roadmaps/autustry-game.md`、`examples/onset_play/README.md` 与 `docs/reports/031-onset-cte-mlog-save.md`。不写 `specs.json`。

## 6. 测试设计

以下初始均为**未执行**；work 执行并记录，review 独立复跑与核验。全部日常无 `--shots` 用例单项严格 `<= 10.000s`（`limit_sec = 9.4`）。

- **V01 · 清单与 MLog/CTE/存档配置校验**：`test_onset_cte_mlog_save.py --case cte_mlog_save_manifest`，核对 `stage="I"`、`save_dir="saves"`、`mlog_processors.count == 4` 与 4 个标志名及 `cte_model`。
- **V02 · Stage I CTE/MLog/光束/存读档 (`tests/inspection/test_onset_cte_mlog_save.py`)**：6 项（`cte_mlog_save_manifest`、`cte_registry_tickets_reuse_and_scheduler`、`evoke_build_beam_on_place_and_decon`、`mlog_world_processor_objectives_and_raiders`、`session_save_load_cross_process_and_empty_guard`、`fallback_2048_cte_mlog_save_parity`）。
- **V03 · 截图高清目视核验**：`--shots` 导出 `01_cte_registry_build_beam.png`..`06_cte_mlog_save_2048.png` 至 `D:/autostack/plan-artifacts/plan-031/autustry-cte-mlog-save/shots/`。
- **V04 · 全阶段 48/48 回归、卫生检查与独立终审**：复跑 Stage I/H/G/F/E/D/C/B 全部 48 项用例（单项 `<= 10.000s`），检查 `py_compile`、Markdown 相对链接、`git diff --check`、`specs.json == False`；`T-06` 出具 `pass`。

## 7. 验收标准

- **AC-01 · V01**：`metrics.json` `stage == "I"`，4 段真实 `onset.msav` MLog 脚本标志、`save_dir="saves"` 与 `cte_model` 完整有效。
- **AC-02 · V02**：`test_onset_cte_mlog_save.py` 6/6 全通过且单项 `<= 10.000s`，覆盖 CTE 票号/回收/调度、建造光束、MLog 5 步目标与突袭兵、跨进程冷启动存读档与无存档负例、以及 Fallback 2048 对等性。
- **AC-03 · V03**：6 张截图晚于最终构建并经高清目视核验通过，零 HUD 重叠且金色建造光束、MLog 目标栏与存读档按钮清晰可见。
- **AC-04 · V04**：Stage H–B 42/42 既有回归全通过且单项 `<= 10.000s`；语法/链接/`git diff --check`/`specs.json` 检查通过。
- **AC-05 · V04**：独立 `T-06` 终审出具 `pass`。

## 8. 执行步骤

共享计划单写：`D:/autostack/autustry/docs/plans/031-onset-cte-mlog-save.md`。
工作树：`D:/autostack/.wt/autustry-031/autustry`（分支 `plan-031-onset-cte-mlog-save`）。
产物根：`D:/autostack/plan-artifacts/plan-031/autustry-cte-mlog-save/`。

- [x] T-01 work · 依赖无 · 扩展 `examples/onset_play/build.py`（`_extract_mlog_processors`、`save_dir="saves"`、`Save`/`Load` 按钮、MLog 目标状态栏、`b_fog` 收窄、`stage="I"`）。V01、AC-01。
- [x] T-02 work · 依赖 T-01 · 扩展 `examples/onset_play/onset_play.at`（CTE 票号注册表与 4 组调度器、`step_mlog_processors` 目标/标志/突袭兵、`evoke_build_beam`、`kv_save`/`kv_load` + `signal:post_load`、清理 PLAN-030 `N-03`）。AC-02。
- [x] T-03 work · 依赖 T-02 · 重建 `main`/`compact`、生成 `Open-Onset-Full.cmd`、新增并跑通 `tests/inspection/test_onset_cte_mlog_save.py` 6/6、导出并高清目视核验 6 张截图。V02、V03、AC-02、AC-03。
- [x] T-04 work · 依赖 T-03 · 全阶段 48/48 日常回归（Stage I–B 均 `<= 10.000s`）。V04、AC-04。
- [x] T-05 work · 依赖 T-04 · 更新 `examples/onset_play/README.md`，通过语法/链接/`git diff --check`，工作树提交并置 `execution_done`。V04、AC-04。
- [x] T-06 review · 依赖 T-05 · 独立终审 AC-01–AC-05 与 SD-01，提交 `docs/reviews/031-onset-cte-mlog-save.md` 并置 `reviewed`。AC-05。
- [x] T-07 merge · 变基快进合入本地 `main`、发布 `docs/reports/031-onset-cte-mlog-save.md`、归档并执行受护清理（未推送远端）。

## 9. 复审记录

2026-12-30 · stage: new · PLAN-031 r1 · outcome: pass · next: work。PLAN-030（Stage H）已合入归档清理（`e4b275e`），正式启动最终阶段 Stage I（CTE 实体注册/分组调度、原版 MLog 目标、`evoke` 建造光束与 G7/E5 会话存读档），零改动 `auto-ui` / `auto-lang`。语义基线为本计划首次提交的 §1 至 §8。

2026-12-30 · stage: work · PLAN-031 r1 · outcome: execution_done · next: review (T-06)。
- **工作树与提交**：`D:/autostack/.wt/autustry-031/autustry`（分支 `plan-031-onset-cte-mlog-save`），提交 `68e31474340fd988698880af502c8c1b2fc152ab`（10 文件，`+754 / -96`，含新增 `tests/inspection/test_onset_cte_mlog_save.py`）。零改动 `auto-ui` / `auto-lang`；复用 PLAN-028 `--release` `age-2d-window.exe`。
- **关键工程发现与解决**：(1) AGE `UiTree2d` 对缺省 `min_size` 的 `Button` 强制最小尺寸 `120×42`，导致 `Save`/`Load`（及 `Map`/`Fog`）重叠且 `b_load` 吞噬 `b_save` 点击；显式传入 `min_size` 后 5 个按钮全部像素级分离（一并彻底关闭 PLAN-030 `N-02`）；(2) `mlog_world_processor_objectives_and_raiders` 在放置 `breach` 与拆除之间补 `1` tick 确保 `step_mlog_processors` 执行并刷出 2 辆突袭兵；(3) `kv_load|onset_s1;emit_signal|OnsetPlayCtrl|post_load` 实测可在 `on_sig` 立即读回新载入的 `script3_state`，跨进程冷启动磁盘恢复与无存档负例均一次通过。
- **全阶段 48/48 日常回归（无 `--shots`，严格 `<= 10.000s`，结束后 `saves/` 已清理）**：
  - Stage I `test_onset_cte_mlog_save.py`：**6/6 PASS**（`0.070s`–`5.815s`；`mlog_count=4, cteSerial=4, cteReused=1, cteLive=3, cteVisits=12, buildBeams=2, mlogStep=5, mlogFlags=breachAmmo,defStart,defDone,openMap, mlogRaiders=2, loadBlocked=1, saves=1, loads=1, power=60, fogRevealed=50`）
  - Stage H `test_onset_fog_rts.py`：**6/6 PASS**（`0.308s`–`6.487s`）
  - Stage G `test_onset_weapons_ai.py`：**6/6 PASS**（`0.257s`–`4.498s`）
  - Stage F `test_onset_audio_fx.py`：**6/6 PASS**（`0.089s`–`2.4s`）
  - Stage E `test_onset_combat.py`：**6/6 PASS**（`0.100s`–`2.372s`）
  - Stage D `test_onset_logistics.py`：**6/6 PASS**（`0.098s`–`2.169s`）
  - Stage C `test_onset_build.py`：**6/6 PASS**（`0.114s`–`2.008s`）
  - Stage B `test_onset_play.py`：**6/6 PASS**（`0.098s`–`2.130s`）
- **截图与卫生**：`01_cte_registry_build_beam.png`..`06_cte_mlog_save_2048.png` 6/6 高清目视核验通过；`py_compile` 9/9 OK、Markdown 相对链接 `791/791`（0 失效）、`git diff --check` rc=0、`specs.json == False`。

2026-12-30 · stage: review · PLAN-031 r1 · outcome: pass · next: merge (T-07)。
- **终审身份**：`reviewed_commit: 68e31474340fd988698880af502c8c1b2fc152ab`；独立终审报告 `docs/reviews/031-onset-cte-mlog-save.md`（提交 `4ddb8012503ac04233c9e39e1df4dd408b5667f7`）。
- **结论**：`verdict: pass`，0 阻断缺陷；独立复跑 **48/48 PASS**（`0.067s`–`6.079s`，最大壁钟 `6.116s`），6/6 高清截图通过，`py_compile` 9/9 与 Markdown 链接 `791/791` 全过；非阻断备忘 `N-01`/`N-02` 与继承的 PLAN-030 `N-01`。

2026-12-30 · stage: merge (archived & cleaned) · PLAN-031 r1 · outcome: archived · next: Stage F–I complete (await user inspection / push decision)。
- **合入身份**：变基至 `main`（`a0b9eb5`）并 `--ff-only` 快进合入至 `37235c6`（`range-diff`: `68e3147 = ff397d2`, `4ddb801 = 37235c6`）；合入后冒烟 18/18 PASS（`0.067s`–`6.229s`）；未推送远端。
- **报告与归档**：发布 [交付报告](../../reports/031-onset-cte-mlog-save.md)，更新 [上层设计](../../designs/autustry-game.md)、[总路线](../../roadmaps/autustry.md) 与 [上层路线](../../roadmaps/autustry-game.md)，移入 `docs/plans/archived/031-onset-cte-mlog-save.md`，清理工作树/分支并登记 `autustry-031` 至 `policy.json`。

## 10. 待澄清事项

- 若 `kv_load|onset_s1;emit_signal|OnsetPlayCtrl|post_load` 在同一批命令中未能在 `on_sig` 读到新载入的 `script3_state`，立即改为 1-tick `load_pending` 延迟检验并核实 `script_cmd.rs` 派发顺序。
