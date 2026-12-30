---
plan_id: PLAN-033
status: archived
feature_name: onset-hud-config-hp
author: [antigravity]
created_at: 2026-12-30
updated_at: 2026-12-30
plan_revision: 1
current_step: 7
total_steps: 7
depends_on: [PLAN-032]
affects: [autustry]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-033 · Stage K：分类图标建造 HUD、造价卡、建筑检查/配置面板、射程圈与血条

## 0. 变更摘要

按 [Mindustry `40da0047a1` 第一关 UX/系统层源码分析](../../reports/java-onset-ux-systems.md#二stage-kplan-033-原版风格建造-hud建筑检查配置面板与血条)，在已合入归档的 **Stage J · PLAN-032** 之上推进 **Stage K（PLAN-033）**：**零改动 `auto-ui` / `auto-lang`**，复用 PLAN-028 `--release` `age-2d-window.exe`（`512 MiB` 栈），补齐建造 HUD、建筑检查配置与战场血条：
- **分类图标建造面板（`PlacementFragment.java`）**：新增可开关的 `Build HUD [Z]`（复用 `age-2d-window.rs` 常开路由 `trade_use`，因 `KeyK` 仅在 `has_outfits()` 启用）分类图标建造面板（`cat_palette_modal`），按 Mindustry Java `Category`（`turret` / `production` / `distribution` / `power` / `defense` / `crafting` / `units`）展示真实 AATLS `TextureRect` 图标按钮；100% 保留 Stage B–J 既有右侧 `build_bar` 与全部按钮坐标不变。
- **选中建筑造价与属性卡（`cost_card`）**：当选中可建工具（`1..4, 6..10, 12..13`）时，自动显示紧凑造价卡（位置避开全部既有按钮与小地图）：显示尺寸（`1x1`/`2x2`/`3x3`）、Be/Gr/Si 精确造价、电力/弹药/产出属性及当前库存可负担状态（绿/红）。
- **建筑检查/配置面板（`Block.buildConfiguration`）**：当 `tool == 0`（`Fly / Fire`）点击已建玩家建筑（`breach`、`tank-fabricator`、`silicon-arc-furnace`、`turbine-condenser`、`plasma-bore`、`cliff-crusher`、`duct-router`、`duct-bridge`、`beam-node`）时打开 `inspect_panel`（点击空地/敌人仍照常开火，零影响 Stage B–J 战斗测试），提供 `Close`、定向方块 `Rotate`（`duct-bridge` 旋转后自动重连跨桥）、`Deconstruct` 及实时遥测：
  - `breach`：弹药余量（`Be`）、状态（`Ready`/`No Ammo`）、射程（`15.0 tiles`），并绘制半透明 **Turret 射程圈**（`turret_range_ring`）。
  - `tank-fabricator`：配方（`Stell: 10 Be + 10 Si`，建造费 `30 Be`）、供电状态、制造进度 `%` 及暂停/继续制造切换。
  - `silicon-arc-furnace`：供电状态、`Gr` + `Sa` 原料缓冲与熔炼进度。
  - `turbine-condenser`：`+60 Pwr` 产出与当前连接节点数。
  - `duct-bridge` / `duct-router`：朝向、目标跨度与 `Rotate` 重连。
- **单位与建筑实时血条（`Entity` HP bars）**：使用原版 AATLS `white` 1×1 区域调色渲染 `hp_bg_*` / `hp_fg_*` 世界空间血条（友军 `stell` `0..3` 与敌方 Malis 核心/炮塔/工厂 `0..9`），在选中或受损时动态显示比例长度并随死亡隐藏。
- **顺手收口 Stage J 非阻塞项 `N-01`/`N-02`/`N-03`**：更新 `paused_banner` 文案（`[P] RESUME · [ESC] MENU`）、在打开 `settings_modal`/`objective_modal` 时自动隐藏小地图（不改变既有弹窗按钮坐标）与移除未读 `pending_load_slot` 变量。

## 1. 目标

在零改动底层引擎、100% 兼容 Stage B–J 全部 54 项回归的前提下，交付分类图标建造面板、选中造价卡、建筑检查/配置面板、炮塔射程圈与动态单位/建筑血条，通过 **60/60** 日常回归（单项 `<= 10.000s`）、6 张高清截图目视核验与独立终审。

## 2. 架构方案

- **复用底层（零改动 `auto-ui` / `auto-lang`）**：复用 `D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/bin/age-2d-window.exe`。
- **`examples/onset_play/build.py`**：新增 `white` 区域绑定（供血条与 UI 纯色指示使用）及图标化分类建造面板所需 AATLS `icon_*` 静态裁剪导出；新增 `b_hud`（`Build HUD [Z]`）、`cost_card`、`cat_palette_modal` 与 `inspect_panel`（全部显式设置 `min_size=[w, h]`），零改动既有按钮坐标；`metrics.json` `stage="K"`。
- **`examples/onset_play/onset_play.at`**：新增 `cost_card` 动态刷新、`try_inspect_bldg(me, tx, ty)`、`inspect_panel` 状态与 `Rotate`/`Decon`/`Toggle Pause Fab` 动作、`turret_range_ring` 世界节点、以及 `sync_hp_bars(me, pack)` 动态血条池；`fire_at()` 在 `tool == 0` 时优先检测点击是否落在已建玩家建筑上（空地/敌人保持原有射击语义）。

## 3. 技术栈

Windows x64，Python 3.14 + Pillow，Auto（`typed_ffi` / `Script3`），PLAN-028 预建 `--release` AGE 2D 二进制。

## 4. 需求分析与背景调查

- **来源与设计**：[Java UX/系统层源码分析](../../reports/java-onset-ux-systems.md)、[上层设计](../../designs/autustry-game.md#stage-jl-原版-ux-与系统层演进规划)、[总路线](../../roadmaps/autustry.md)。
- **主线基线**：`D:/autostack/autustry` `main` `2ef38a73d77c1f982e2f43c1c0e59fe2198d6a62`。
- **授权范围**：仅在 `D:/autostack/.wt/autustry-033/autustry`（分支 `plan-033-onset-hud-config-hp`）开发实施；不改动 `auto-ui` / `auto-lang` / Mindustry 源仓、不修改 `plan-019..032` 产物、不推送远端、不写 `specs.json`。

## 5. 详细设计

### 规范增量

- **SD-01 · `docs/designs/autustry-game.md`**：扩展 `examples/onset_play/` 至 Stage K，新增分类图标建造面板（`cat_palette_modal`）、实时造价与属性卡（`cost_card`）、建筑检查/配置面板（`inspect_panel`）、`breach` 射程圈（`turret_range_ring`）与动态单位/建筑血条；诚实记录点击建筑打开检查面板与 `tool == 0` 开火的边界约定。关联 `AC-01`–`AC-04`。
- **SD-02 · 底层引擎规范**：无增量（零改动 `auto-ui` / `auto-lang`）。

### 另行声明的文档更新

归档时同步更新 `docs/designs/autustry-game.md`、`docs/roadmaps/autustry.md`、`docs/roadmaps/autustry-game.md`、`examples/onset_play/README.md` 与 `docs/reports/033-onset-hud-config-hp.md`。不写 `specs.json`。

## 6. 测试设计

全部日常无 `--shots` 用例单项严格 `<= 10.000s`（`limit_sec = 9.4`）。

- **V01 · 清单校验**：`test_onset_hud_config.py --case hud_config_manifest`。
- **V02 · Stage K 建造 HUD/检查配置/射程圈/血条 (`tests/inspection/test_onset_hud_config.py`)**：6 项（`hud_config_manifest`、`category_palette_and_cost_card`、`inspect_breach_range_ring_and_ammo`、`inspect_fab_and_bridge_rotate_config`、`unit_and_malis_hp_bars_dynamic`、`fallback_2048_hud_config_parity`）。
- **V03 · 截图高清目视核验**：`--shots` 导出 `01_category_palette_cost.png`..`06_hud_config_2048.png`。
- **V04 · 全阶段 60/60 回归、卫生检查与独立终审**：复跑 Stage K–B 全部 60 项用例（单项 `<= 10.000s`），`py_compile` / Markdown 链接 / `git diff --check` / `specs.json == False`；`T-06` 出具 `pass`。

## 7. 验收标准

- **AC-01 · V01**：`metrics.json` `stage == "K"`，`categories`、`inspectable_blocks`、`hp_bars_max`、`range_ring_enabled == True` 完整。
- **AC-02 · V02**：`test_onset_hud_config.py` 6/6 全通过且单项 `<= 10.000s`，证明分类图标建造栏、造价可负担状态、`breach` 检查+射程圈、`tank-fabricator` 暂停/恢复、`duct-bridge` 旋转重连及动态血条均真实生效。
- **AC-03 · V03**：6 张高清截图晚于最终构建且目视无重叠/无截断。
- **AC-04 · V04**：Stage J–B 54/54 既有回归全通过且单项 `<= 10.000s`。
- **AC-05 · V04**：独立 `T-06` 终审出具 `pass`。

## 8. 执行步骤

工作树：`D:/autostack/.wt/autustry-033/autustry`（分支 `plan-033-onset-hud-config-hp`）。
产物根：`D:/autostack/plan-artifacts/plan-033/autustry-hud-config/`。

- [x] T-01 work · 依赖无 · 扩展 `examples/onset_play/build.py`（`white` 区域、图标导出、`cat_palette_modal`、`cost_card`、`inspect_panel`、显式 `min_size`、`stage="K"`、微调 `paused_banner` 与 `settings/objective` 偏移）。V01、AC-01。
- [x] T-02 work · 依赖 T-01 · 扩展 `examples/onset_play/onset_play.at`（分类切换、造价卡刷新、`try_inspect_bldg`、`inspect_panel` 交互与 `fab` 启停/`bridge` 旋转重连、`turret_range_ring`、动态血条池）。AC-02。
- [x] T-03 work · 依赖 T-02 · 构建 `main`/`compact`、生成 `Open-Onset-HUD.cmd`、新增并跑通 `tests/inspection/test_onset_hud_config.py` 6/6、高清核验 6 张截图。V02、V03、AC-02、AC-03。
- [x] T-04 work · 依赖 T-03 · 全阶段 60/60 日常回归（Stage K–B 均 `<= 10.000s`）。V04、AC-04。
- [x] T-05 work · 依赖 T-04 · 更新 `examples/onset_play/README.md`，卫生检查、工作树提交并置 `execution_done`。V04、AC-04。
- [x] T-06 review · 依赖 T-05 · 独立终审 AC-01–AC-05 与 SD-01，提交 `docs/reviews/033-onset-hud-config-hp.md`。AC-05。
- [x] T-07 merge · 变基快进合入本地 `main`、发布 `docs/reports/033-onset-hud-config-hp.md`、归档并受护清理（未推送远端）。

## 9. 复审记录

2026-12-30 · stage: new · PLAN-033 r1 · outcome: pass · next: work。Stage J（PLAN-032）已本地归档（`2ef38a7`），正式启动 Stage K（分类图标建造 HUD、造价卡、建筑检查/配置面板、射程圈与血条）。
2026-12-30 · stage: work · PLAN-033 r1 · outcome: execution_done · next: review。已交付 Stage K 全部功能并修复 `05_unit_malis_hp_bars.png` 中 Malis 核心血条偏低遮挡（抬升至 `2.85` 格并放大至 `2.80×0.34`）；`py_compile` 11/11、`git diff --check` 零告警、首轮 **60/60** 日常回归全通过（`0.068s`–`8.949s`，Stage K `0.068s`–`3.746s`），6 张高清 PNG 均晚于最终构建且无重叠，`saves/` 无残留。
2026-12-30 · stage: review · PLAN-033 r1 · outcome: pass · reviewed_commit: `0c5678a`（review commit `ae671a7`）· 独立终审首轮 **60/60** 全通过（`0.064s`–`6.604s`），6 张 PNG 复核通过。详见 [审查记录](../../reviews/033-onset-hud-config-hp.md)。
2026-12-30 · stage: merge · PLAN-033 r1 · outcome: archived · delivery: `96b8571` / `8e59708`（`range-diff` 等价）· 同步对齐 `N-01`（配方 `10 Be + 10 Si`、射程 `15.0` 格）。交付报告见 [033-onset-hud-config-hp.md](../../reports/033-onset-hud-config-hp.md)。未推送远端。
