---
plan_id: PLAN-032
status: archived
feature_name: onset-menu-pause-hotkeys
author: [antigravity]
created_at: 2026-12-30
updated_at: 2026-12-30
plan_revision: 1
current_step: 7
total_steps: 7
depends_on: [PLAN-031]
affects: [autustry]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-032 · Stage J：系统菜单、真暂停、多槽存读档、设置面板与完整快捷键

## 0. 变更摘要

按 [Mindustry `40da0047a1` 第一关 UX/系统层源码分析](../../reports/java-onset-ux-systems.md)，在已合入归档的 **Stage I · PLAN-031** 之上启动 **Stage J（PLAN-032）**：**零改动 `auto-ui` / `auto-lang`**，复用 PLAN-028 `--release` `age-2d-window.exe`（`512 MiB` 栈），补齐系统菜单与键位闭环：
- **`GameState.State` 真暂停状态机**：`0=menu`、`1=playing`、`2=paused`；非 `playing` 时 `update()` 与 `fire_at()` 立即早退（零 `cteVisits` / 经济 / 战斗推进，零世界点击渗透）。
- **`PausedDialog` 暂停菜单**：`Esc` 弹出/逐级关闭（含 `Resume`、`Sector Objective [J]`、`Settings [O]`、`Restart Sector`、3 槽位 `Save/Load Slot 1–3`、`Quit to Main Menu`）。
- **`SettingsMenuDialog` 设置面板**：真实调用 AGE `audio_bus_vol` 调节 Master / Music / SFX 总线音量（0%–100%，步进 25%）；画质开关（`Fog` / `Dark` / `Map` / `4096` / `2048`）及 `Binding.java` 完整键位说明。
- **`MenuFragment` 桌面主菜单覆层**：左栏（`Continue`、`New Sector (Reset)`、`Load Slot 1–3`、`Settings`）+ 右侧 Erekir Sector 10 战役卡片与 `minimap_onset` 预览。
- **`SectorPresets` + `bundle.properties` 原版目标弹窗**：`objective_modal` 展示 `Commence the conquest of Erekir...` 与实时 MLog 进度。
- **完整快捷键映射**：接入 `P`（真暂停）、`Esc`（菜单/返回）、`O`（设置）、`J`（目标）、`N`（小地图）、`B`（拉框）、`H`（TankFab）、`T`（Breach）、`V`（回核心）、`F5`/`F9`（活动槽快存/快读）；保留全部 Stage B–I 既有键位与按钮坐标不变（新按钮均显式设置 `min_size`）。

## 1. 目标

在零改动底层引擎、100% 兼容 Stage B–I 全部 48 项回归的前提下，交付系统菜单、真暂停、3 槽存读档、设置面板（含真实总线音量）、目标弹窗与完整键位映射，通过 **54/54** 日常回归（单项 `<= 10.000s`）、6 张高清截图目视核验与独立终审。

## 2. 架构方案

- **复用底层（零改动 `auto-ui` / `auto-lang`）**：复用 `D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/bin/age-2d-window.exe`（SHA-256 `920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`）。
- **`examples/onset_play/build.py`**：左栏底部新增 `Pause [P]` / `Menu`（显式 `min_size=[73, 21]`），新增 `paused_banner` 与 4 个启动时默认隐藏的模态面板（`pause_modal`、`settings_modal`、`objective_modal`、`menu_modal`），零改动既有按钮坐标；`stage="J"`。
- **`examples/onset_play/onset_play.at`**：`gameState` + `modal` + `ret_modal` 状态机、`sync_game_state_ui`、`adjust_vol`（`audio_bus_vol`）、`do_save_slot` / `do_load_slot`（`onset_s1..3`）、全量清零重置 `restart_sector`、完整 `Binding` 快捷键路由。

## 3. 技术栈

Windows x64，Python 3.14 + Pillow，Auto（`typed_ffi` / `Script3`），PLAN-028 预建 `--release` AGE 2D 二进制。

## 4. 需求分析与背景调查

- **来源与设计**：[Java UX/系统层源码分析](../../reports/java-onset-ux-systems.md)、[上层设计 · Stage J–L 规划](../../designs/autustry-game.md#stage-jl-原版-ux-与系统层演进规划)、[总路线](../../roadmaps/autustry.md)。
- **主线基线**：`D:/autostack/autustry` `main` `fc7ea0b3edfc21c54fd76c2eda40baf4885f56df`。
- **授权范围**：仅在 `D:/autostack/.wt/autustry-032/autustry`（分支 `plan-032-onset-menu-pause-hotkeys`）开发实施；不改动 `auto-ui` / `auto-lang` / Mindustry 源仓、不修改 `plan-019..031` 产物、不推送远端、不写 `specs.json`。

## 5. 详细设计

### 规范增量

- **SD-01 · `docs/designs/autustry-game.md`**：扩展 `examples/onset_play/` 至 Stage J，新增 `GameState` 三态机与真暂停冻结、`PausedDialog`、`SettingsMenuDialog`（`audio_bus_vol`）、`objective_modal`、`MenuFragment` 覆层、3 槽独立存读档、`Restart Sector` 全量重置与 `Binding.java` 快捷键映射（诚实记录 `Space` 在 `age-2d-window.rs:627` 与 `KeyE` 共用 `interact`）。关联 `AC-01`–`AC-04`。
- **SD-02 · 底层引擎规范**：无增量（零改动 `auto-ui` / `auto-lang`）。

### 另行声明的文档更新

归档时同步更新 `docs/designs/autustry-game.md`、`docs/roadmaps/autustry.md`、`examples/onset_play/README.md` 与 `docs/reports/032-onset-menu-pause-hotkeys.md`。不写 `specs.json`。

## 6. 测试设计

以下初始均为**未执行**；work 执行并记录，review 独立复跑与核验。全部日常无 `--shots` 用例单项严格 `<= 10.000s`（`limit_sec = 9.4`）。

- **V01 · 清单校验**：`test_onset_menu_pause.py --case menu_pause_hotkeys_manifest`。
- **V02 · Stage J 系统菜单/真暂停/多槽/音量/快捷键 (`tests/inspection/test_onset_menu_pause.py`)**：6 项（`menu_pause_hotkeys_manifest`、`true_pause_freezes_simulation_and_resumes`、`esc_pause_dialog_objective_and_settings_audio`、`multi_slot_save_load_and_restart_sector`、`menu_fragment_roundtrip_and_hotkeys`、`fallback_2048_menu_settings_parity`）。
- **V03 · 截图高清目视核验**：`--shots` 导出 `01_paused_freeze_banner.png`..`06_menu_pause_2048.png`。
- **V04 · 全阶段 54/54 回归、卫生检查与独立终审**：复跑 Stage J–B 全部 54 项用例（单项 `<= 10.000s`），`py_compile` / Markdown 链接 / `git diff --check` / `specs.json == False`；`T-06` 出具 `pass`。

## 7. 验收标准

- **AC-01 · V01**：`metrics.json` `stage == "J"`，`java_source_ref == "40da0047a1"`，`save_slots == 3`，4 个模态面板与键位清单完整。
- **AC-02 · V02**：`test_onset_menu_pause.py` 6/6 全通过且单项 `<= 10.000s`，证明真暂停期间模拟与点击完全冻结、总线音量真实下发、3 槽存读档彼此独立、`Restart Sector` 彻底清空、主菜单往返与全部快捷键有效。
- **AC-03 · V03**：6 张截图晚于最终构建并经高清目视核验通过，零按钮重叠。
- **AC-04 · V04**：Stage I–B 48/48 既有回归全通过且单项 `<= 10.000s`。
- **AC-05 · V04**：独立 `T-06` 终审出具 `pass`。

## 8. 执行步骤

共享计划单写：`D:/autostack/autustry/docs/plans/032-onset-menu-pause-hotkeys.md`。
工作树：`D:/autostack/.wt/autustry-032/autustry`（分支 `plan-032-onset-menu-pause-hotkeys`）。
产物根：`D:/autostack/plan-artifacts/plan-032/autustry-menu-pause/`。

- [x] T-01 work · 依赖无 · 扩展 `examples/onset_play/build.py`（`Pause`/`Menu`、`paused_banner`、4 个模态对话框、显式 `min_size`、`stage="J"`）。V01、AC-01。
- [x] T-02 work · 依赖 T-01 · 扩展 `examples/onset_play/onset_play.at`（`GameState` 三态机、真暂停早退、`audio_bus_vol`、3 槽存读档、`restart_sector`、完整快捷键）。AC-02。
- [x] T-03 work · 依赖 T-02 · 重建 `main`/`compact`、生成 `Open-Onset-Menu.cmd`、新增并跑通 `tests/inspection/test_onset_menu_pause.py` 6/6、高清核验 6 张截图。V02、V03、AC-02、AC-03。
- [x] T-04 work · 依赖 T-03 · 全阶段 54/54 日常回归（Stage J–B 均 `<= 10.000s`）。V04、AC-04。
- [x] T-05 work · 依赖 T-04 · 更新 `examples/onset_play/README.md`，卫生检查、工作树提交并置 `execution_done`。V04、AC-04。
- [x] T-06 review · 依赖 T-05 · 独立终审 AC-01–AC-05 与 SD-01，提交 `docs/reviews/032-onset-menu-pause-hotkeys.md`。AC-05。
- [x] T-07 merge · 变基快进合入本地 `main`、发布 `docs/reports/032-onset-menu-pause-hotkeys.md`、归档并受护清理（未推送远端）。

## 9. 复审记录

2026-12-30 · stage: new · PLAN-032 r1 · outcome: pass · next: work。Java `40da0047a1` UX/系统层源码分析已完成（`fc7ea0b`），正式启动 Stage J（系统菜单、真暂停、3 槽存读档、设置面板与完整快捷键）。语义基线为本计划首次提交的 §1 至 §8。
2026-12-30 · stage: work · PLAN-032 r1 · outcome: execution_done · next: review。已交付 Stage J 全部功能并在截图核验中修复 `menu_modal` 打开时底层 HUD 穿透问题（`sync_game_state_ui` 在 `gameState == 0` 时隐藏 HUD 与小地图）；`py_compile` 10/10、`git diff --check` 零告警、54/54 日常回归全通过（首轮 52/54，2 项 Stage B 瞬时 I/O 超时复跑 3.682s/3.498s，`turbine_power_on_vent` 复跑 2.488s），6 张高清 PNG 全部晚于最终构建且复核无重叠，`saves/` 无残留。
2026-12-30 · stage: review · PLAN-032 r1 · outcome: pass · reviewed_commit: `6fc6f53`（review commit `1ed1c03`）· 独立终审首轮 **54/54** 全通过（`0.074s`–`8.948s`），6 张 PNG 复核通过。详见 [审查记录](../../reviews/032-onset-menu-pause-hotkeys.md)。
2026-12-30 · stage: merge · PLAN-032 r1 · outcome: archived · delivery: `28df76a` / `72901e1`（`range-diff` 等价）· 合入后 18/18 冒烟全通过（`max=9.244s`）。交付报告见 [032-onset-menu-pause-hotkeys.md](../../reports/032-onset-menu-pause-hotkeys.md)。未推送远端。

## 10. 待澄清事项

- 若 `test_onset_menu_pause.py` 中 `pause_modal` / `menu_modal` 的 `button` 未能阻止底层世界接收 `tile_click`，立即以 `gameState != 1` 拦截并复核可见性遮蔽。
