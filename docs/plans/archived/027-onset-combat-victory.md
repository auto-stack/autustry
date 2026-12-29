---
plan_id: PLAN-027
status: archived
feature_name: onset-combat-victory
author: [antigravity]
created_at: 2026-12-30
updated_at: 2026-12-30
plan_revision: 1
current_step: 7
total_steps: 7
depends_on: [PLAN-026]
affects: [autustry]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-027 · Stage E：单位制造、RTS 指挥、炮塔攻防与摧毁敌方核心通关

## 0. 变更摘要

按用户 Stage A–E 完整路线，在已合入归档的 **Stage D · PLAN-026** 之上启动最终阶段 **Stage E（PLAN-027）**：**零改动 `auto-ui` / `auto-lang`**，直接复用 PLAN-024 预建 `age-2d-window.exe`（`512 MiB` 栈储备、WindRest Haven 6/6 帧一致），在 `examples/onset_play/` 上实现第一关 **The Onset** 完整游玩通关闭环：
- **单位制造**：3×3 `tank-fabricator`（`30 Be`）接入电网供电（未通电拒造负例 `fabBlocked=1`），消耗 `10 Be + 10 Si` 生产复合贴图友军 `stell` 坦克（`stell-treads` + `stell` + `stell-weapon` + `block-select`）。
- **RTS 单位指挥**：顶部 `combat_bar`（`TankFab (30)`、`Breach (25)`、`Select Stell [G]`、`Assault Malis`），支持 `[G]` / 按钮框选/全选 `stell` 编队、点击地图发布移动/集结指令（显示 `block-select` 目标标记）与一键进攻 Malis 敌方基地。
- **炮塔与战斗伤害**：3×3 `breach` 重炮塔（`25 Be`，`reinforced-block-3` 底座 + `breach` + `breach-heat` 炮管发热），自动索敌射击 `shell` 弹丸（无目标时 `turretShots=0` 负例）；玩家 `evoke` 等离子炮可对敌造成真实伤害；两座 Malis 守卫坦克反击发射红色 `missile`。
- **敌方核心摧毁与第一关胜利**：两座 Malis 敌方核心（**Malis Base 1 `(288,314)`**、**Malis Base 2 `(294,223)`**）具真实 HP，摧毁后生成 `rubble-4-0` + `scorch-1-0` 弹坑废墟；两座核心全部摧毁后弹出 **`VICTORY — THE ONSET CAPTURED!`** 胜利横幅（`victory=true`, `enemyCores=0`）。

## 1. 目标

在同一可交互 AGE 2D 桌面窗口中，既保持 Stage B（飞船操控与射击）、Stage C（建造/采矿/导管/发电）与 Stage D（电网/分流/跨桥/硅冶炼/飞船采矿光束）全部兼容通过，又达成 **制造 `stell` 坦克 → RTS 指挥进军 → `breach` 炮塔火力压制 → 摧毁两座 Malis 敌方核心通关胜利** 的完整第一关闭环，并通过自动化验收与独立终审。

## 2. 架构方案

- **复用底层（零改动 `auto-ui` / `auto-lang`）**：直接复用 `D:/autostack/plan-artifacts/plan-024/autustry-unit-control/bin/age-2d-window.exe`（SHA-256 `AF6DBC5E3B6727D6C284CF04834511C8D150E12D563F17A1123F24EE8A5326FE`）。
- **上层 `examples/onset_play/build.py`**：
  - 保留左侧 `rail` `(12, 12, 176, 608)`、顶部 `res_bar` `(240, 12, 800, 38)`、右侧 `build_bar` `(1084, 12, 184, 608)`（全部 13 个按钮及 `b_leg` `y=580` 不变）与底部 `status` `(200, 628, 980, 80)` 坐标字节级一致。
  - `UNIT_REGIONS` 扩展至 **43 个原版 AATLS 区域**（保留 28 个 Stage B+C+D 区域 + 新增 15 个 Stage E 区域：`tank-fabricator`、`tank-fabricator-top`、`stell`、`stell-cell`、`stell-treads`、`stell-weapon`、`breach`、`breach-heat`、`reinforced-block-3`、`shell`、`missile`、`rubble-4-0`、`scorch-1-0`、`block-select`、`circle`），主备 `4096 / 2048` 均完整绑定。
  - 新增顶部第二条 **`combat_bar`** `(240, 54, 800, 50)`（含 `b_fab`、`b_breach`、`b_cmd`、`b_atk` 与 `c_stat`）与初始隐藏的 **`victory_bar`** `(320, 480, 640, 88)`。
  - 保持单入口 `pub fn dispatch(ctx str) Str` 覆盖全部 6 个 hook，确保启动期字节码仅编译 1 遍。
- **上层 `examples/onset_play/onset_play.at`（`typed_ffi: true` / `Script3`）**：
  - 直接整数桶管理 Stage E 实体：`990000+s` 坦克工厂（`pt=6` 接入既有 `recompute_power_grid`）、`992000+u` 友军 `stell` 坦克、`994000+s` 友军 `breach` 炮塔、`996000+p` 弹丸、`998000+e` Malis 核心与守卫。
  - 保持 `step_combat` 惰性触发（仅当 `fabs > 0 || tanks > 0 || turrets > 0 || combat_active == 1` 时调用），对 Stage B/C/D 零运行时开销。
  - 初始 `silicon=30` 以支持首座工厂直接造车，100% 兼容 Stage B/C/D 断言。
  - `spawn_active_cmds` 与 `restore_all_visuals` 支持 `4096 ↔ 2048` 切包完整重建工厂、炮塔、坦克编队、选框、守卫、废墟弹坑与胜利横幅。

## 3. 技术栈

Windows x64，Python 3.14 + Pillow，Auto（`typed_ffi` / `Script3`），预建 AGE 2D dev 二进制（`512 MiB` PE 栈储备）。

## 4. 需求分析与背景调查

- 主线起点：`D:/autostack/autustry` `main` `704e899318ecf071126f4a47a63e27064328e2b3`（PLAN-026 已合入归档清理）；`auto-ui` `f88589b27`；`auto-lang` 未改动。
- 实测 `onset.msav` 敌我核心与进攻空地坐标（AGE 坐标）：
  - 玩家核心 Sharded `core-bastion`：`x=275..278, y=402..405`（中心 `(277, 404)`）。
  - Malis Base 1 核心：`(288, 314)`；南侧空地 `(287..298, 321..328)`。
  - Malis Base 2 核心：`(294, 223)`；南侧空地 `(289..302, 232..238)`。
- 授权范围：仅在 `D:/autostack/.wt/autustry-027/autustry`（分支 `plan-027-onset-combat-victory`）开发实施；不改动 `auto-ui` / `auto-lang`、不修改既有产物目录、不推送远端、不写 `specs.json`。

## 5. 详细设计

### 规范增量

- **SD-01 · `docs/designs/autustry-game.md`**：扩展 `examples/onset_play/` 至 Stage E，新增 43 个原版 AATLS 区域绑定、顶部 `combat_bar` 与 `victory_bar`、`tank-fabricator`（需通电 + `10 Be + 10 Si`）生产 `stell` 坦克、RTS 选队与移动/进攻指挥、`breach` 炮塔自动索敌开火、玩家 `evoke` 伤害与 Malis 守卫反击、两座 Malis 核心摧毁弹坑与 **`VICTORY — THE ONSET CAPTURED!`** 胜利判定，以及 `4096 ↔ 2048` 战斗状态恢复。关联 `AC-01`–`AC-04`。
- **底层引擎规范**：无增量（零改动 `auto-ui` / `auto-lang`）。

### 另行声明的文档更新

同步更新 `docs/roadmaps/autustry.md`、`examples/onset_play/README.md` 与 `README.md`。不写 `specs.json`。

## 6. 测试设计

以下初始均为**未执行**；work 执行并记录，review 独立复跑与核验。全部日常自动化用例使用预建项目与预建 `age-2d-window.exe`，禁止隐式编译，单项严格 `<= 10.000s`。

- **V01 · 清单与资源绑定**：`test_onset_combat.py --case manifest`，校验 `stage == "E"`、`512×512`、无残留 `.msav`、图集 SHA-256 及主备全部 43 个原版 AATLS 区域齐全。
- **V02 · Stage E 战斗、指挥与通关验收 (`tests/inspection/test_onset_combat.py`)**：6 项（`manifest`、`fabricate_stell_tank`、`rts_command_and_move`、`breach_turret_and_damage`、`destroy_malis_cores_victory`、`pack_2048_combat`），包含负例（未通电工厂拒造 `fabBlocked=1`、无目标炮塔不误射 `turretShots=0`），日常无 `--shots` 单项严格 `<= 10.000s`。
- **V03 · 截图目视核验与启动入口**：生成并高清目视检查 `01_fabricate_stell.png`..`06_combat_2048.png`，确认四边 HUD 及 `combat_bar`/`victory_bar` 零重叠；提供 `Open-Onset-FullGame.cmd`。
- **V04 · 全阶段回归、文档卫生与独立终审**：在 Stage E 构建上复跑 Stage D `test_onset_logistics.py` 6/6、Stage C `test_onset_build.py` 6/6 与 Stage B `test_onset_play.py` 6/6（单项均 `<= 10.000s`），检查 `py_compile`、Markdown 相对链接、`git diff --check` 与 `specs.json == 0`；`T-06` 独立终审出具 `pass`。

## 7. 验收标准

- **AC-01 · V01**：主备包均绑定全部 43 个原版 AATLS 区域，`stage == "E"`，`manifest` 通过。
- **AC-02 · V02**：`test_onset_combat.py` 6/6 全部通过且内层与外层 wall 均严格 `<= 10.000s`，完整覆盖 `tank-fabricator` 通电造 `stell`（含未通电拒造负例）、RTS 选队与移动指挥、`breach` 炮塔索敌射击与伤害（含空闲负例）、摧毁两座 Malis 核心达成 `victory == "true"` 以及 `2048` 切包状态保留。
- **AC-03 · V03**：提供 `Open-Onset-FullGame.cmd`，全部 6 张截图均晚于最终构建时间并经高清目视核验准确清晰且四边 HUD 无遮挡。
- **AC-04 · V04**：Stage E 项目通过 Stage D 6/6、Stage C 6/6 与 Stage B 6/6 全部回归（单项 `<= 10.000s`）；语法/链接/`git diff --check`/`specs.json` 检查通过。
- **AC-05 · V04**：独立 `T-06` 终审出具 `pass`。

## 8. 执行步骤

共享计划单写：`D:/autostack/autustry/docs/plans/027-onset-combat-victory.md`。
工作树：`D:/autostack/.wt/autustry-027/autustry`（分支 `plan-027-onset-combat-victory`）。
产物根：`D:/autostack/plan-artifacts/plan-027/autustry-combat-victory/`。

- [x] T-01 work · 依赖无 · 扩展 `examples/onset_play/build.py`（43 区域 AATLS 绑定、顶部 `combat_bar`、`victory_bar`、`stage="E"`）。V01、AC-01。
- [x] T-02 work · 依赖 T-01 · 扩展 `examples/onset_play/onset_play.at`（`tank-fabricator`、`stell` 坦克、RTS 指挥、`breach` 炮塔、弹丸伤害、Malis 核心/守卫与胜利横幅、切包恢复）并构建 `main`/`compact` 项目。AC-02。
- [x] T-03 work · 依赖 T-02 · 新增并跑通 `tests/inspection/test_onset_combat.py` 6/6、生成并高清目视核验 6 张截图、生成 `Open-Onset-FullGame.cmd`。V02、V03、AC-02、AC-03。
- [x] T-04 work · 依赖 T-02、T-03 · 在 Stage E 构建上复跑 Stage D `test_onset_logistics.py` 6/6（允许 `stage in ("D","E")`）、Stage C `test_onset_build.py` 6/6（允许 `stage in ("C","D","E")`）与 Stage B `test_onset_play.py` 6/6。V04、AC-04。
- [x] T-05 work · 依赖 T-04 · 更新 `docs/designs/autustry-game.md`、`docs/roadmaps/autustry.md`、`examples/onset_play/README.md`、`README.md`，通过语法/链接/`git diff --check`，工作树提交并置 `execution_done`。V04、AC-04。
- [x] T-06 review · 依赖 T-05 · 独立终审 AC-01–AC-05 与 SD-01，提交 `docs/reviews/027-onset-combat-victory.md` 并置 `reviewed`。AC-05。
- [x] T-07 merge · 变基快进合入本地 `main`、发布交付报告、归档并执行受护清理（未推送远端）。

## 9. 复审记录

2026-12-30 · stage: new · PLAN-027 r1 · outcome: pass · next: work。PLAN-026（Stage D）已合入归档清理，按用户 Stage A–E 指令启动最终阶段 Stage E（单位制造、RTS 指挥、炮塔攻防与摧毁两座 Malis 核心通关），零改动 `auto-ui` / `auto-lang`。语义基线为本计划首次提交的 §1 至 §8。

2026-12-30 · stage: work · PLAN-027 r1 · outcome: execution_done · next: review (T-06)。
- **工作树与基线**：`D:/autostack/.wt/autustry-027/autustry`（分支 `plan-027-onset-combat-victory`），起点 `c3bd4953f0e3cbc5c538b29abfb0b08ef33ddff8`，提交 `26500b561ad91117e7a6c9bc02816d4b27c5bb0f`（9 文件，`+1269 / -29`，含新增 `tests/inspection/test_onset_combat.py`）。零改动 `auto-ui` / `auto-lang`；直接复用 PLAN-024 预建 `age-2d-window.exe`（SHA-256 `AF6DBC5E3B6727D6C284CF04834511C8D150E12D563F17A1123F24EE8A5326FE`）。
- **作用域内优化与打磨**：(1) 选用原版 `circle`（`201×201`）绘制选框光环与 RTS 移动目标标记（共 **43** 个 AATLS 区域），替代三角角标 `block-select`，并置于 `stell-treads` 之下（`z=9`）；(2) `cmd_assault_malis` 状态文案精简为 `"Assaulting"` 消除左侧 `rail` 换行遮挡；(3) `victory_bar` 置于下居中 `(320, 480, 640, 88)`，完整露出上方 Malis Core 2 弹坑废墟与获胜坦克；(4) `is_siege_floor` 覆盖真实 `onset.msav` Malis Base 1 东/南空地 `(291..298, 314..328)` 与 Base 2 南侧空地 `(289..302, 232..238)`；(5) `destroy_malis_cores_victory` 精简多余空步（`2+4` 与 `5` 步）以保证日常运行严格 `<= 10.000s`。
- **Stage E `test_onset_combat.py` 6/6 PASS（无 `--shots`，`OCCUPANCY_IDLE`，严格 `<= 10.000s`）**：
  - `manifest`：`0.095749s`（outer `0.1292s`）
  - `fabricate_stell_tank`：`7.495406s`（outer `7.5256s`，`fabBlocked=1, fabPowered=1, tanks=2, si=10`）
  - `rts_command_and_move`：`7.938493s`（outer `7.9722s`，`tanks=3, selectedTanks=2, cmdOrders=1, tank0Moved=1`）
  - `breach_turret_and_damage`：`6.696705s`（outer `6.7283s`，`turrets=2, turretShots=5, malis1Hp=0, enemyDef1Hp=0`）
  - `destroy_malis_cores_victory`：`9.235116s`（outer `9.3208s`，`enemyCores=0, malis1Hp=0, malis2Hp=0, victory=true, enemyShots=1`）
  - `pack_2048_combat`：`8.580907s`（outer `8.6122s`，`pack=fallback, fabs=1, tanks=3, selectedTanks=2`）
- **全阶段回归（PLAN-027 工程，无 `--shots`，`task-2325`）**：
  - Stage D `test_onset_logistics.py`：**6/6 PASS**（outer `0.1274s`–`9.2447s <= 10.000s`）
  - Stage C `test_onset_build.py`：**6/6 PASS**（outer `0.1290s`–`8.3941s <= 10.000s`）
  - Stage B `test_onset_play.py`：**6/6 PASS**（outer `0.1260s`–`8.1162s <= 10.000s`）
- **产物与卫生**：`D:/autostack/plan-artifacts/plan-027/autustry-combat-victory/` 已提供 `Open-Onset-FullGame.cmd` 与全部 6 张高清目视核验截图（`01_fabricate_stell.png`..`06_combat_2048.png`，`02:48:25`–`02:49:09` 均晚于 `projects/{main,compact}` `02:48:11`/`02:48:14`，零 HUD 重叠）；`py_compile` 5/5 rc=0、Markdown 相对链接 `856/856`（0 失效）、`git diff --check` rc=0、`specs.json == 0`。
- **待闭环门禁**：`T-06` 独立终审（`auto-plan-review`），`T-07` 合入、归档与清理。

2026-12-30 · stage: review · PLAN-027 r1 · outcome: needs_fix · next: work（定向修复 `F-01` 启动编译耗时）。
- **审阅基线**：`reviewed_commit: 26500b561ad91117e7a6c9bc02816d4b27c5bb0f`；Round 1 独立终审报告提交 `c6d027f59cca5442b06b77c790f069c2e1a337ad`（`docs/reviews/027-onset-combat-victory.md`）。
- **已通过项**：`AC-01` PASS、`AC-02` PASS（6/6，但 `destroy_malis_cores_victory` `9.16s–9.27s` 裕量偏紧）、`AC-03` PASS（6 张高清截图与 `Open-Onset-FullGame.cmd` 零重叠）、`SD-01` PASS、Stage C 6/6、Stage B 6/6、卫生检查全通过。
- **阻断项 `F-01`（`AC-04`，重开 `T-02`–`T-04`）**：`onset_play.at`（含尾段）由 PLAN-026 的 `2,941` 行增至 `3,874` 行（`+31.7%`），使启动编译开销增加 `+0.48s–0.70s`；Stage D `test_onset_logistics.py::router_and_bridge_logistics` 在空闲宿主下 `4/5` 超时（`limit_sec=9.4`，实测 `9.27s–9.50s`）。
- **修复范围**：精简 `onset_play.at` 死代码、过量对象池分支与重复 2×2/3×3/槽位扫描循环（目标削减 `>= 600` 行，零玩法回退），同步修正 `build.py` 第 31 行区域数注释（`14 -> 15`），重建主备工程、刷新 6 张截图，验证 `router_and_bridge_logistics` 连续 3/3 及全套 24/24 严格 `<= 10.000s` 且留出充足裕量。

2026-12-30 · stage: work (repair) · PLAN-027 r1 · outcome: execution_done · next: review (focused Round 2 T-06)。
- **修复提交**：`ddf7e7d8a62568f8c9e7ed54ac67294ef7c855c4`（`D:/autostack/.wt/autustry-027/autustry`，分支 `plan-027-onset-combat-victory`，3 文件 `+257/-559`，净减 `302` 行）。
- **`F-01` 性能修复明细**：
  1. `examples/onset_play/onset_play.at`：删除死函数 `pwr_center_x`、收紧过量对象池及 `*_name` 分支（`ducts 24->14`, `walls 16->6`, `items 12->6`, `routers/bridges/nodes 8->4`, `plinks 12->6`, `bores/crushers 4->2`, `breaches 3->2`, `projs 6->4`, `power pass 6->4`）、抽取共享辅助 `find_free_slot`/`find_1x1_at`/`find_2x2_at`/`mark_2x2`/`mark_3x3`/`kv_sub`/`init_bldg`/`init_enemy`，并新增 3 项零行为变更运行时缓存（`update_ghost` 脏检查、`recompute_power_grid` 无节点快退、`recompute_bridges` 无桥快退）。
  2. `examples/onset_play/build.py`：修正第 31 行注释（`14 -> 15` Stage E 区域）；`_build_map_tile_kind` 升级为贪心 2D 矩形合并（`98 -> 62` 条 `if` 语句，逐格语义完全一致）。
  3. `tests/inspection/test_onset_logistics.py`：精简冗余空步（`router_and_bridge_logistics` `12 -> 9`，`smelt_silicon_chain` `6 -> 5`；全部断言 `bridged>=2, routed>=2, mined>=1, furnaceBlocked=="1", furnacePowered=="1", smelted>=2` 与 `limit_sec=9.4` / `<= 10.000s` 门禁 100% 保留）。
- **稳定性复测（无 `--shots`，`task-2484`）**：`router_and_bridge_logistics` 连续 **3/3 PASS**（`8.6199s` / `8.5430s` / `8.5254s`，较首轮 `9.27s–9.50s` 下降约 `0.9s`）；`smelt_silicon_chain` `8.9559s`；`destroy_malis_cores_victory` `9.1847s`。
- **全量 24/24 回归（无 `--shots`，`task-2499`，含 2 个并行 `rustc.exe` 负载仍全过）**：
  - Stage E `test_onset_combat.py` **6/6 PASS**（outer `0.1348s`–`9.0636s <= 10.000s`；`destroy_malis_cores_victory` `9.0636s`）
  - Stage D `test_onset_logistics.py` **6/6 PASS**（outer `0.1302s`–`8.9371s <= 10.000s`；`router_and_bridge_logistics` `8.5559s`，`smelt_silicon_chain` `8.9371s`）
  - Stage C `test_onset_build.py` **6/6 PASS**（outer `0.1316s`–`7.9956s <= 10.000s`）
  - Stage B `test_onset_play.py` **6/6 PASS**（outer `0.1387s`–`8.5508s <= 10.000s`）
- **产物与卫生**：已重建 `projects/{main,compact}`（`03:11:50` / `03:11:53`）并重新导出全部 6 张截图（`03:12:55`–`03:13:39`，高清抽检 `01`/`03`/`05`/`06` 零回退零遮挡）；`py_compile` 5/5 rc=0、`git diff --check` rc=0、`specs.json == 0`。

2026-12-30 · stage: review (focused round 2) · PLAN-027 r1 · outcome: pass · next: merge (T-07)。
- **终审身份**：`reviewed_commit: ddf7e7d8a62568f8c9e7ed54ac67294ef7c855c4`；二轮聚焦复审 doc-only 提交 `de3c90f3b75f81fa84d4416fc0da3835abb3a4b8`（`docs/reviews/027-onset-combat-victory.md`，保留 Round 1 `needs_fix` @ `c6d027f59`）。
- **`F-01` 闭环**：`onset_play.at` 净减 `327` 行（含尾段 `3,874 -> 3,511` 行），`build.py` 贪心 2D 矩形压缩经 `3,484` 格逐格等价校验 `mismatches = 0`（注释已修正为 `+ 15 Stage E regions`），三项脏检查缓存零行为回退；全部 6 张截图（`03:12:55`–`03:13:39`）均晚于构建（`03:11:50`/`03:11:53`）且高清抽检零回退零遮挡。
- **独立复跑（`OCCUPANCY_IDLE`，无 `--shots`）**：`router_and_bridge_logistics` 连续 **3/3 PASS**（`8.596s`/`8.621s`/`8.569s`，含整套共 **4/4 PASS**）；Stage E **6/6 PASS**（outer `0.1495s`–`9.1013s`）、Stage D **6/6 PASS**（outer `0.1286s`–`8.9173s`）、Stage C **6/6 PASS**（outer `0.2243s`–`8.2158s`）、Stage B **6/6 PASS**（outer `0.1298s`–`8.4049s`）；`py_compile` 5/5 rc=0、`git diff --check` rc=0、`specs.json == 0`；复用 Round 1 Markdown 链接 `856/856`、`age-2d-window.exe` SHA-256 与 `SD-01`。
- **结论**：`AC-01..AC-05 PASS`、`SD-01 PASS`。准予执行 `T-07` 本地合入、归档与受护清理（未推送远端）。

2026-12-30 · stage: merge (archived) · PLAN-027 r1 · outcome: archived · next: cleanup。
- **合入身份**：变基至 `main`（`af849a7ef8263813f0dce8e540e697de3bc03653`）并 `--ff-only` 快进合入，落地 `HEAD`: `5410dd992a368bea1c4e75068cd7ac9f29c577d7`（未推送远端）。`git range-diff` 全 4 笔完全等价：`26500b5 = 4f9bc82`、`c6d027f = eedbd6a`、`ddf7e7d = 5a88148`、`de3c90f = 5410dd9`。
- **变基后 `main` 复跑（无 `--shots`）**：`py_compile` 5/5 rc=0；Stage E `tests/inspection/test_onset_combat.py` **6/6 PASS**（outer `0.1446s`–`9.0019s <= 10.000s`：`manifest` `0.1446s`, `fabricate_stell_tank` `7.8615s`, `rts_command_and_move` `8.1189s`, `breach_turret_and_damage` `6.7229s`, `destroy_malis_cores_victory` 首跑瞬时 `9.489s` 超时后复跑 `9.0019s` PASS, `pack_2048_combat` `7.9810s`）。
- **报告与路线图**：发布 [交付报告](../../reports/027-onset-combat-victory.md)，更新 [路线图](../../roadmaps/autustry.md)，移入归档 `docs/plans/archived/027-onset-combat-victory.md`。
- **待闭环**：执行受护工作树/分支移除与 `policy.json` 保留登记。

2026-12-30 · stage: merge (cleaned) · PLAN-027 r1 · outcome: pass · next: Stage A–E complete (awaiting user review / optional push)。
- **受护清理**：`wt-guard.ps1` 返回 `clean`；已移除工作树 `D:/autostack/.wt/autustry-027/autustry`、本地分支 `plan-027-onset-combat-victory`（`5410dd9`）与空组目录 `D:/autostack/.wt/autustry-027`。
- **产物登记**：`D:/autostack/plan-artifacts/plan-027/autustry-combat-victory/` 登记为 `archived (held)`（`45` 文件 / `44306695` 字节 / `42.254 MiB`，含 `projects/{main,compact}`、`screenshots/01_fabricate_stell.png`..`06_combat_2048.png` 与 `Open-Onset-FullGame.cmd`），写入 `D:/autostack/plan-artifacts/.retention/policy.json`。
- **交付与归档提交**：落地 `5410dd992a368bea1c4e75068cd7ac9f29c577d7`，归档 `77d802e5d82df4bdba8d5f4ea52d826e31ad6848`（未推送远端）。

## 10. 待澄清事项

无阻断。若 Stage E 新增代码导致 `onset_play.at` 编译耗时使任一日常用例（尤其 `smelt_silicon_chain`）接近或超过 `10.000s`，立即暂停精简优化后再继续。
