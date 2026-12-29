---
plan_id: PLAN-025
status: archived
feature_name: onset-build-economy
author: [antigravity]
created_at: 2026-12-30
updated_at: 2026-12-30
plan_revision: 1
current_step: 7
total_steps: 7
depends_on: [PLAN-024]
affects: [autustry]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-025 · Stage C：建造、采集、导管运输、发电与核心入库

## 0. 变更摘要

按用户确认的 Stage A–E 路线，在已合入并归档的 **Stage B · PLAN-024**（512×512 The Onset + 可操控玩家飞船 `evoke`）之上启动 **Stage C（PLAN-025）**：**零改动 `auto-ui` / `auto-lang`**，直接复用 PLAN-024 预建 `age-2d-window.exe`（`512 MiB` 栈储备、WindRest Haven 6/6 逐字节一致），在 `examples/onset_play/` 上实现完整的起始核心经济闭环：顶部核心资源栏、右侧建造工具栏（`[1]` 飞行/射击、`[2]` 导管 `duct`、`[3]` 等离子钻头 `plasma-bore`、`[4]` 涡轮冷凝器 `turbine-condenser`、`[5]` 铍墙 `beryllium-wall`、`[6]` 拆除、`[R]` 旋转）、吸附网格的绿/红预览虚影、源自 `onset.msav` 的地形合法性校验、墙矿激光开采、沿旋转导管平滑运输铍物品入库核心、地热喷口发电（`+60` 并使钻头 2× 加速）、全额拆除退款（含多格建筑子格命中）以及保留全部建造状态的主备 `4096 ↔ 2048` 切包重建。

## 1. 目标

在同一个可交互 AGE 2D 桌面窗口中，既保留 Stage B 的 `evoke` 飞行、瞄准与双联等离子射击，又能围绕玩家起始 `core-bastion` 完成选型旋转、虚影预览、建造校验、激光采矿、导管运矿入库核心、喷口发电加速与拆除退款，并通过 Stage C/B/A 自动化回归与独立终审。

## 2. 架构方案

- **复用底层（零改动 `auto-ui` / `auto-lang`）**：直接复用 `D:/autostack/plan-artifacts/plan-024/autustry-unit-control/bin/age-2d-window.exe`（SHA-256 `AF6DBC5E3B6727D6C284CF04834511C8D150E12D563F17A1123F24EE8A5326FE`）。
- **上层 `examples/onset_play/build.py`**：
  - 保留左侧导航栏 `(12, 12, 176, 608)` 与全部按钮坐标不变，确保 `test_onset_play.py` 6/6 零改动兼容。
  - 新增顶部资源栏 `res_bar (310, 12, 660, 38)` 显示 `Be`、`Gr`、`Pwr`、`Mined`、`Bores`、`Ducts`。
  - 新增右侧建造栏 `build_bar (1084, 12, 184, 444)` 提供 `1–6` 工具选择（含绿色激活点）与 `Rotate [R]`。
  - `UNIT_REGIONS` 扩展至 14 个原版 AATLS 区域（保留 5 个 Stage B 区域 + 新增 9 个 Stage C 区域：`duct-bottom`、`duct-top-0`、`plasma-bore`、`plasma-bore-top`、`minelaser`、`turbine-condenser`、`turbine-condenser-rotator`、`beryllium-wall`、`item-beryllium`），主包 4096 与备包 2048 均完整绑定。
  - 从 `onset.msav` 自动生成起始盆地（`x in 255..305, y in 385..420`）的 `map_tile_kind(tx, ty) -> int`（`0` 空地、`1` 喷口、`2` 静态墙/障碍、`3` `ore-wall-beryllium`、`4` `core-bastion`），以水平区间压缩静态墙，零手写硬编码地图。
- **上层 `examples/onset_play/onset_play.at`（`typed_ffi: true` / `Script3`）**：
  - 预生成 Stage C 精灵对象池（9 个虚影、24 段导管底/顶、4 座钻头底/顶/激光、2 座涡轮底/转子、16 格铍墙、12 个移动铍矿物品），严格遵守 `str` vs `Str` 与常量名称查询函数，无 `str(x)` 依赖。
  - 建筑贴图朝向经原图核验：`duct-bottom`、`duct-top-0`、`plasma-bore`、`plasma-bore-top`、`minelaser` 在 `rot = 0` 均朝 **东 (+X)**（东 `0`、北 `-pi/2`、西 `pi`、南 `+pi/2`）。
  - `update` 保持 `O(active)`：无建造物且 `tool == 0` 时零额外遍历，确保 Stage B `test_onset_play.py` 6/6 与 Stage C `test_onset_build.py` 6/6 均远低于 `10.000s`。
  - `on_sig("zone_entered")` 重建飞船、子弹与 Stage C 对象池，并从持久化 `state.*` 完整恢复所有已建导管、钻头、涡轮、墙体与运输中物品。

## 3. 技术栈

Windows x64，Python 3.14 + Pillow，Auto（`typed_ffi` / `Script3`），预建 AGE 2D dev 二进制（`512 MiB` PE 栈储备）。

## 4. 需求分析与背景调查

- 主线起点：`D:/autostack/autustry` `main` `9bcd0430d9effaded1903873c629a07bf17e1a7b`（PLAN-024 已合入归档并清理）；`auto-ui` 本地 `master` `f88589b27a85505290061980ccda3441a3965536`（`refs/plan-delivery/plan-024-origin-master` `6750c04f`）；`auto-lang` 未改动。
- 起始盆地 `onset.msav` 实测坐标（AGE 坐标系）：
  - 玩家核心 `core-bastion`：`x=275..278, y=402..405`（中心 `(277, 404)`）。
  - 墙铍矿 `ore-wall-beryllium`：`(294,401), (293,402), (292,403), (291,404), (290,405), (290,406)`。
  - 地热喷口 `3×3`：`x=288..290, y=394..396`（中心 `(289, 395)`）。
- 授权范围：仅在 `D:/autostack/.wt/autustry-025/autustry`（分支 `plan-025-onset-build-economy`）开发实施；不改动 `auto-ui` / `auto-lang`、不修改 PLAN-019–024 产物目录、不合入主线、不推送远端、不写 `specs.json`。

## 5. 详细设计

### 规范增量

- **SD-01 · `docs/designs/autustry-game.md`**：扩展 `examples/onset_play/` 至 Stage C，新增顶部核心资源栏、右侧建造工具栏（`1–6` 工具 + `R` 旋转）、吸附网格绿/红虚影预览、源自 `onset.msav` 的地形校验、`plasma-bore` 墙矿激光采集、`duct` 链平滑运矿入 `core-bastion`、`turbine-condenser` 喷口发电与钻头 2× 加速、全额拆除退款及主备 `4096 ↔ 2048` 切包状态保留。关联 `AC-01`–`AC-04`。
- **底层引擎规范**：无增量（零改动 `auto-ui`，直接复用 PLAN-024 播放器）。

### 另行声明的文档更新

同步更新 `docs/roadmaps/autustry.md`、`examples/onset_play/README.md` 与 `README.md`。不写 `specs.json`。

## 6. 测试设计

以下初始均为**未执行**；work 执行并记录，review 独立复跑与核验。全部自动化用例使用预建项目与预建 `age-2d-window.exe`，禁止隐式编译，单项严格 `<= 10.000s`。

- **V01 · 清单与资源绑定**：`test_onset_build.py --case manifest`，校验 `512×512`、无残留 `.msav`、图集 SHA-256 及主备 14 个原版 AATLS 区域完整齐全。
- **V02 · Stage C 经济与建造自动化验收 (`tests/inspection/test_onset_build.py`)**：6 项（`manifest`、`build_ghost_and_rotate`、`mine_and_transport_to_core`、`turbine_power_on_vent`、`wall_and_deconstruct_refund`、`pack_2048_economy`），覆盖虚影吸附与旋转、负例拒建、钻头采集+导管运矿入核心实时增数、喷口涡轮发电+非喷口拒建、墙体与多格钻头子格拆除全额退款、主备切包保留全部建造状态；单项 `<= 10.000s`。
- **V03 · 实窗启动与截图目视核验**：`tests/age_boot/staged.py --external-project` `PASS`（`<= 10.000s`），提供 `Open-Onset-Economy.cmd`；目视检查 `01_build_ghost.png`..`06_economy_2048.png` 确认虚影、激光采矿、导管与移动铍矿、涡轮喷口、拆除退款、2048 备包与四边 HUD 无遮挡。
- **V04 · Stage B/A 回归、文档卫生与独立终审**：用新构建的 Stage C 项目跑 `test_onset_play.py` 6/6（单项 `<= 10.000s`），复跑 `test_onset.py` 9/9，检查 `py_compile`、Markdown 相对链接、`git diff --check`、`specs.json == 0`；`T-06` 独立终审出具 `pass`。

## 7. 验收标准

- **AC-01 · V01**：主备包均绑定全部 14 个原版 AATLS 区域，`map_tile_kind` 由 `onset.msav` 自动生成，`manifest` 通过。
- **AC-02 · V02**：`test_onset_build.py` 6/6 全部通过且内层与外层 wall 均严格 `<= 10.000s`，完整覆盖建造虚影/旋转/拒建、激光采矿/导管运输/核心入库、喷口发电、拆除全额退款及 2048 切包状态保留。
- **AC-03 · V03**：实窗分阶段启动 `PASS`，提供 `Open-Onset-Economy.cmd`，全部 6 张截图经目视核验准确清晰且 HUD 无重叠。
- **AC-04 · V04**：新项目通过 Stage B `test_onset_play.py` 6/6（单项 `<= 10.000s`）且 `test_onset.py` 9/9 通过；语法/链接/`git diff --check`/`specs.json` 检查通过。
- **AC-05 · V04**：独立 `T-06` 终审出具 `pass`。

## 8. 执行步骤

共享计划单写：`D:/autostack/autustry/docs/plans/025-onset-build-economy.md`。
工作树：`D:/autostack/.wt/autustry-025/autustry`（分支 `plan-025-onset-build-economy`）。
产物根：`D:/autostack/plan-artifacts/plan-025/autustry-build-economy/`。

- [x] T-01 work · 依赖无 · 扩展 `examples/onset_play/build.py`（顶部资源栏、右侧建造栏、14 区域 AATLS 绑定、`onset.msav` 生成的 `map_tile_kind` 与 `metrics.json`）。V01、AC-01。
- [x] T-02 work · 依赖 T-01 · 扩展 `examples/onset_play/onset_play.at`（虚影预览、旋转、校验、对象池、钻头激光采矿、导管运矿入核心、涡轮发电加速、拆除全额退款与切包恢复）并构建 `main`/`compact` 项目。AC-02。
- [x] T-03 work · 依赖 T-02 · 新增并跑通 `tests/inspection/test_onset_build.py` 6/6、实窗 `staged.py` `PASS`、6 张截图目视核验与 `Open-Onset-Economy.cmd`。V02、V03、AC-02、AC-03。
- [x] T-04 work · 依赖 T-02、T-03 · 用新构建 Stage C 项目复跑 `test_onset_play.py` 6/6 并复跑 `test_onset.py` 9/9。V04、AC-04。
- [x] T-05 work · 依赖 T-04 · 更新 `docs/designs/autustry-game.md`、`docs/roadmaps/autustry.md`、`examples/onset_play/README.md`、`README.md`，通过语法/链接/`git diff --check`，工作树提交并置 `execution_done`。V04、AC-04。
- [x] T-06 review · 依赖 T-05 · 独立终审 AC-01–AC-05 与 SD-01，提交 `docs/reviews/025-onset-build-economy.md` 并置 `reviewed`。AC-05。
- [x] T-07 merge · 留待用户审阅后授权合入与清理，本轮不合入、不推送。

## 9. 复审记录

2026-12-30 · stage: new · PLAN-025 r1 · outcome: pass · next: work。PLAN-024（Stage B）已合入归档清理，按用户批准的 Stage A–E 路线启动 Stage C（建造 / 采集 / 运输 / 发电与核心入库），零改动 `auto-ui` / `auto-lang`。语义基线为本计划首次提交的 §1 至 §8。

2026-12-30 · stage: work · PLAN-025 r1 · outcome: execution_done · next: review (T-06)。
- **工作树与基线**：`D:/autostack/.wt/autustry-025/autustry`（分支 `plan-025-onset-build-economy`），起点 `874baf866e3bc4b5f6359fc734ad091ed7edf2e1`，提交 `55763deff109144aad6e43a8e8ecf57e92d384b1`（7 文件：`README.md`、`docs/designs/autustry-game.md`、`docs/roadmaps/autustry.md`、`examples/onset_play/README.md`、`examples/onset_play/build.py`、`examples/onset_play/onset_play.at`、`tests/inspection/test_onset_build.py`）。零改动 `auto-ui` / `auto-lang`；直接复用 PLAN-024 预建播放器 `D:/autostack/plan-artifacts/plan-024/autustry-unit-control/bin/age-2d-window.exe`（SHA-256 `AF6DBC5E3B6727D6C284CF04834511C8D150E12D563F17A1123F24EE8A5326FE`）。
- **作用域内等价优化**：针对 `script_vm.rs` 按唯一 hook 名重复编译字节码的机制，改为单入口 `pub fn dispatch(ctx str) Str` 统一分发 5 个回调（`on_ready`/`on_update`/`on_tile_click`/`on_ui_action`/`on_signal`），将空载无头启动从 `5.528s` 降至 `3.350s`（PLAN-024 基线 `2.987s`）；采用按需懒生成对象池（`zone_gen` 追踪）、单张不透明 `duct-top-0` 精灵（仍完整绑定含 `duct-bottom` 在内的全部 14 个 AATLS 区域）、`minelaser` `+pi/2` 朝向校准、直接整数桶 `state.*` 与 O(1) 瓦片占用表 `"occ_b"`（含多格建筑全占地清理）、导管预计算 `cx/cy/fx/fy`、`is_core_tile` 与节点 ID 缓存（`nid_pl/sh/hu/ce` 与物品 `nid/ng`）。
- **Stage C 验收 `test_onset_build.py` 6/6（无截图，`HOST_IDLE`，`task-1839`）**：全部 `PASS` 且严格 `<= 10.000s`：
  - `manifest`：`0.259315s`（outer `0.2924s`）
  - `build_ghost_and_rotate`：`5.390747s`（outer `5.4224s`）
  - `mine_and_transport_to_core`：`8.704398s`（outer `8.7393s`，`ducts=9, bores=1, mined=3, beryllium=104`）
  - `turbine_power_on_vent`：`5.097029s`（outer `5.1294s`，`power=60, beryllium=90`）
  - `wall_and_deconstruct_refund`：`5.079866s`（outer `5.1182s`，`walls=0, bores=0, beryllium=150`）
  - `pack_2048_economy`：`6.097066s`（outer `6.1266s`，`pack=fallback, bores=1, ducts=3, walls=1, beryllium=101`）
- **Stage B 回归 `test_onset_play.py` 6/6（PLAN-025 工程，`HOST_IDLE`，`task-1839`）**：全部 `PASS` 且 `<= 10.000s`：`manifest` `0.147581s`、`spawn_and_fly` `7.411413s`、`aim_and_fire` `9.268386s`、`camera_modes` `7.448981s`、`pack_2048` `6.873995s`、`pack_switch_and_layers` `7.659260s`。
- **Stage A 回归 `test_onset.py` 9/9（PLAN-023 `autustry-onset512/projects`，复用 `task-1802` 证据）**：全部 `PASS`（`0.219514s`–`7.143864s`，outer `0.2592s`–`7.1853s`）。
- **实窗启动与 6 张截图**：清醒桌面下 `staged.py --external-project` 实测 `PASS`（`6.6800s`，`ready@5.234803s`）；在最终单入口 `dispatch` 构建的 `01:53` DWM 4 Hz（`250ms`/present）节流时段下，直跑 `--window --staged-loading` 于 `ready@8.633s` / handoff `8.683s` 完成并 `WM_CLOSE` 正常退出（`rc=0`，快于同条件下未改动的 PLAN-024 对照 `9.281s` 超时；`staged.py` 自身 ~9.0s 上限在两者上同时触顶）。`D:/autostack/plan-artifacts/plan-025/autustry-build-economy/` 下已提供 `Open-Onset-Economy.cmd` 与全部从最终 `plan25_dispatch` 构建刷新的 6 张截图（`01_build_ghost.png` `7.261s`、`02_mining_and_ducts.png` `9.312s` 单帧 `be=101/mined=0`、`03_core_delivered.png` `9.413s` 单帧 `be=104/mined=3`、`04_turbine_vent.png` `7.247s`、`05_deconstruct_refund.png` `7.423s`、`06_economy_2048.png` `9.363s`；`test_onset_build.py` 严格 `limit_sec=9.4` 未放宽）。
- **卫生检查**：`py_compile` 3/3 OK、Markdown 相对链接 749/749（0 失效）、`specs.json == 0`、`git diff --check` rc=0。
- **待闭环门禁**：`T-06` 独立终审（`auto-plan-review`），`T-07` 合入与清理（仅用户审阅授权后执行，本轮未合入、未推送）。

2026-12-30 · stage: review · PLAN-025 r1 · scope: final · outcome: pass · next: merge (T-07, awaiting user authorization). 独立终审子代理 `58390b04-9a15-4a7d-adea-e3a0e2e0e08d` 核验冻结提交 `55763deff109144aad6e43a8e8ecf57e92d384b1`（`AC-01`–`AC-05`、`SD-01`），仅文档提交评审报告 [025-onset-build-economy.md](../../reviews/025-onset-build-economy.md)（分支 `plan-025-onset-build-economy`，`REVIEW_COMMIT` `e647998ba8adbb202293c6e60584d3f458dbfd9f`，合入时发布）。`OCCUPANCY_IDLE` 下独立复跑：Stage C `test_onset_build.py` 6/6 `PASS`（outer `0.1388s`–`7.7362s <= 10.000s`），Stage B `test_onset_play.py` 6/6 `PASS`（outer `0.2250s`–`8.5553s <= 10.000s`），Stage A `test_onset.py` 9/9 复用通过（`0.2592s`–`7.1853s`）；6 张最终截图目视核验零 HUD 重叠；卫生检查 `py_compile` 3/3、Markdown 相对链接 838/838（0 失效）、`git diff --check` rc=0、`specs.json == 0`；`auto-ui`/`auto-lang` 零 PLAN-025 改动；非阻断备注（DWM 4 Hz 节流、`turbine_power_on_vent` 未同测 2× 钻头加速、切包后虚影按点击重建、8 物品池与 `duct-bottom` 绑定说明）已载入评审报告。待闭环门禁：`T-07` 本地合入、归档与工作树清理（待用户审阅确认）。

2026-12-30 · stage: merge · PLAN-025 r1 · checkpoints: `prepared`, `landed`, `canonical_verified`, `archived`, `cleaned` · `status: archived`。已变基并快进合入本地 `main`（未推送远端）：`range-diff` 完全等价（实现 `55763de = 6601e19eb4ea8849e5a22dd9a3f97b06b99f9a67`、终审 `e647998 = 36977c0a8ebd74f4d897ab924a45cf4ace24ec47`）；`auto-ui`/`auto-lang` 零改动。变基后 `main` 在 `HOST_IDLE` 下复跑 `test_onset_build.py` 6/6 全部 `PASS`：`manifest` `0.1267s`（outer `0.2191s`）、`build_ghost_and_rotate` `5.0770s`（outer `5.1118s`）、`mine_and_transport_to_core` `7.8847s`（outer `7.9173s`，`mined=3, be=104`）、`turbine_power_on_vent` `5.4265s`（outer `5.4597s`，`power=60, be=90`）、`wall_and_deconstruct_refund` `5.6130s`（outer `5.6472s`，`be=150`）、`pack_2048_economy` `6.6193s`（outer `6.6515s`，`fallback`）。交付报告：[025-onset-build-economy.md](../../reports/025-onset-build-economy.md)。

2026-12-30 · stage: cleanup · PLAN-025 r1 · outcome: pass。`wt-guard.ps1` 核验 `clean` 后移除工作树 `D:/autostack/.wt/autustry-025/autustry`、已合入本地分支 `plan-025-onset-build-economy` 及空目录 `D:/autostack/.wt/autustry-025`。`plan-025/` 下无 Cargo `target`；紧凑演示产物 `41` 文件 / `40,278,879` 字节（`38.413 MiB`）已在 `D:/autostack/plan-artifacts/.retention/policy.json` 登记为 `archived (held)`，保留供用户检阅与 Stage D（PLAN-026）交接。

## 10. 待澄清事项

无阻断。若 `typed_ffi` / `Script3` 对象池更新导致任一 `test_onset_build.py` 或 `test_onset_play.py` 用例超过 `10.000s`，则暂停优化热路径或回到规划阶段决策。
