---
plan_id: PLAN-024
status: archived
feature_name: onset-unit-control
author: [antigravity]
created_at: 2026-12-29
updated_at: 2026-12-30
plan_revision: 1
current_step: 7
total_steps: 7
depends_on: [PLAN-023]
affects: [autustry, auto-ui]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-024 · Stage B：玩家飞船 `evoke`、操控、镜头跟随与双联等离子射击

## 0. 变更摘要

按用户确认的 Stage A–E 路线，在已合入并归档的 **Stage A · PLAN-023**（512×512 全图完整静态复刻）之上启动 **Stage B（PLAN-024）**：在完整 **The Onset** 地图上接入玩家起始核心飞船 **`evoke`**（`UnitTypes.evoke` 飞行单位），实现 WASD/方向键全向飞行、360° 鼠标/航向平滑旋转、左键 / `X` 双联 Sharded 等离子射击、`Follow Ship [F]` 与自由侦察模式切换（含 Malis 基地快速跳转）、实时 HUD 遥测与主备 4096/2048 图集切换；并在 AGE 2D 底层补齐两项最小、通用、向后兼容的实时窗口脚本能力（`step_fixed` 派发 `on_update`、只读虚拟 `"Cursor"` 节点暴露 `pointer_world`）。

## 1. 目标

在同一个可交互 AGE 2D 桌面窗口中流畅驾驶 Mindustry 原版贴图的 **Evoke** 飞船穿梭于完整 512×512 The Onset 战场，完成飞行、瞄准旋转、双联等离子发射、镜头跟随/自由侦察切换及主备图集兼容，并通过既有回归（含 PLAN-023、PLAN-022 与 WindRest Haven 6/6 逐字节一致性）与独立终审。

## 2. 架构方案

- **底层 AGE 2D（`auto-ui`，最小通用扩展）**：
  - `window2d/mod.rs`：
    - 在 `Window2dSession::step_fixed`（仅非 `fixed_v1` 分支，`self.step_scripted(...)` 之后）派发 `if self.has_node_hook("update") { self.dispatch_node_scripts("update", "", 0)?; }`，使 60 Hz 实窗桌面循环与 `ScriptStep` 一致地执行节点 `on_update` 回调。
    - 新增 `pointer_world: Option<[f32; 2]>`（初始 `None`），在 `world_pointer(Move { position })` 与 `ui_pointer_move(px)` 中按当前视口与活动相机矩形将屏幕像素换算为世界坐标（`update_pointer_world_from_px`），支持实窗与无窗脚本 `WorldPointer::Move` 一致瞄准。
  - `window2d/script_cmd.rs`：在 `build_script3_shared` 中，当 `self.pointer_world` 为 `Some(cw)` 且场景中尚无 `"Cursor"` 节点时，注入只读虚拟节点 `Script3NodeRecord`（`name: "Cursor"`、`tag: "cursor"`、`x: cw[0]`、`y: cw[1]`）。无需新增 FFI opcode，零影响未使用光标的旧脚本。
- **上层 Autustry（`examples/onset_play/`）**：
  - `build.py`：复用 `examples/onset/rules.py` 与 `examples/onset/build.py` 生成完整 512×512 The Onset 地图，额外绑定原版 `evoke`、`evoke-cell`、`circle-shadow`、`bullet`、`bullet-back` 区域（主包 4096 位于 `sprites.png`，备包 2048 同时拷入 `fallback/sprites4.png` 与 `fallback/sprites.png`），将 AATLS 像素矩形注入 `onset_play.at`；配置 `player.speed = 9.0`（`radius = 0.4`，`spawn = [277.0, 404.0]`）与 `OnsetPlayCtrl`（`typed_ffi: true`）。
  - `onset_play.at`：在 `ready` 生成 `ship_shadow`、`ship_hull`、`ship_cell`；在 `update` 同步 `Player` 位移、按 `"Cursor"` 或速度向量计算航向角 `atan2(dy, dx) + pi/2` 并写入 `node2d.set_rot`，在 `follow == 1` 时下发 `camera_focus|<px>|<py>`；在 `fire_at` 从左右翼尖发射双联 Sharded 金黄等离子弹（12 发循环池 + `node_vel` + `cam_shake`）；在 `navigate` 处理 `Follow [F]`、`Return Core [Esc]`、`Malis Base 1/2` 侦察、`Fire Salvo [X]`、图层开关与 `Main 4096` / `Fallback 2048` 切包重建飞船节点。

## 3. 技术栈

Windows x64，Python 3.14 + Pillow，Auto（`typed_ffi` / `Script3`），Rust / wgpu dev/debug 构建（从 crate CWD 执行以加载 `.cargo/config.toml` 的 `512 MiB` 栈储备）。

## 4. 需求分析与背景调查

- 主线起点：`D:/autostack/autustry` `main` `e14c4bfd085e54fcdf4fa39f9d78b39bddedca0b`（PLAN-023 已归档并清理）；`D:/autostack/auto-ui` `refs/plan-delivery/plan-023-origin-master` `e38420bc5ab32a4c6d33c5d4e2b5f617140f6298`（本地 `master` `0dfc6d233b6812921b251db7f480ec414c843981`）；`D:/autostack/auto-lang` 只读 `7e18869d7f76c880dc0a887d02f8265f8ee996ee`。
- 已核验 AATLS 区域：`evoke`（54×54，offset `(1,0,56,54)`）、`evoke-cell`（16×52，offset `(20,1,56,54)`）、`circle-shadow`（201×201）、`bullet`（52×52）、`bullet-back`（52×52）均存在于主 4096（page 0 `sprites.png`）与备 2048（`evoke`/`evoke-cell`/`bullet`/`bullet-back` 在 page 3 `sprites4.png`，`circle-shadow` 在 page 0 `sprites.png`）。
- 授权范围：在 3 棵独立工作树开发与提交，完成 `T-06` 独立终审后停在 `status: reviewed`；不合入 `main`/`master`、不推送远端、不触碰主检出并行 WIP、不修改 PLAN-019–023 产物目录、不写 `specs.json`。

## 5. 详细设计

### 规范增量

- **SD-01 · `docs/designs/autustry-game.md`**：新增 Stage B `examples/onset_play/`，在完整 512×512 The Onset 上运行可操控 `evoke` 飞船（WASD/方向键 9.0 格/秒飞行、360° 鼠标/航向旋转、左键 / `X` 双联 Sharded 等离子射击、`Follow Ship [F]` 与自由侦察模式、实时 HUD 与主备图集切换）。关联 `AC-03`、`AC-04`。
- **SD-02 · `docs/designs/age-2d-runtime.md`**：(1) `Window2dSession::step_fixed`（非 `fixed_v1` 分支）在 `step_scripted` 后派发 `on_update` 节点脚本；(2) 新增 `pointer_world: Option<[f32; 2]>`，并在 `build_script3_shared` 中以只读虚拟 `"Cursor"` 节点暴露给 `Script3`（`node2d.find("Cursor")`），未移动过指针时不注入，兼容既有脚本与 `fixed_v1`。关联 `AC-01`、`AC-02`。

### 另行声明的文档更新

同步更新 `docs/roadmaps/autustry.md`、`docs/roadmaps/age-2d-runtime.md`、`README.md` 与新增 `examples/onset_play/README.md`。不写 `specs.json`。

## 6. 测试设计

以下初始均为**未执行**；work 执行并记录，review 独立复跑与核验。全部 `test_onset_play.py` 用例使用预备项目与预建 dev 二进制，禁止隐式编译，单项严格 `<= 10.000s`。

- **V01 · AGE 2D 原生测试**：新增 `window2d::tests::plan024_step_fixed_on_update_and_cursor_aim`，验证 `step_fixed` 派发 `on_update`、`WorldPointer::Move` 驱动 `"Cursor"` 虚拟节点且未移动时不注入；复跑 `camera_focus_centers_and_clamps_preserving_zoom`、`plan196_tilemap_v2` 4/4、`plan021_atlas_4096` 2/2、`plan023_tilemap_rle_rot90` 2/2。
- **V02 · `examples/onset_play/` 自动化验收 (`tests/inspection/test_onset_play.py`)**：6 项（`manifest`、`spawn_and_fly`、`aim_and_fire`、`camera_modes`、`pack_2048`、`pack_switch_and_layers`），验证 512×512 与飞船/子弹素材摘要、东北向飞行与镜头跟随、光标瞄准与双联等离子发射、Malis 基地自由侦察与 `Follow` 回锁、2048 备包飞行及切包保留图层状态且重建飞船；单项 `<= 10.000s`。
- **V03 · 实窗与截图目视核验**：实窗 `--window --staged-loading` 报告 `PASS`（`<= 10.000s`），提供 `Open-Onset-Play.cmd`；目视检查 `01_evoke_spawn.png`、`02_evoke_flying.png`、`03_evoke_firing.png`、`04_scout_malis1.png`、`05_refollow_ship.png`、`06_evoke_2048.png`。
- **V04 · 既有回归、WindRest Haven 兼容性与独立终审**：用新构建 `age-2d-window.exe` 跑 `test_onset.py` 9/9、`test_terrain.py` 6/6、`test_aatls.py`、`tests/age_boot/check.py` 及冻结 7 区 WindRest Haven 6/6 逐字节 SHA-256 对照（vs PLAN-023 基线 `26092A23…`）与 `staged.py`；检查 `py_compile`、Markdown 链接、`git diff --check`；`T-06` 独立终审出具 `pass`。

## 7. 验收标准

- **AC-01 · V01**：`step_fixed`（非 `fixed_v1`）稳定派发 `on_update`，`pointer_world` 正确映射至只读虚拟 `"Cursor"` 节点（未初始化时不存在）。
- **AC-02 · V01**：既有 AGE 原生测试（`plan196_tilemap_v2` 4/4、`plan021_atlas_4096` 2/2、`plan023_tilemap_rle_rot90` 2/2、`camera_focus` 1/1）全部保持通过。
- **AC-03 · V02**：`test_onset_play.py` 6/6 全部通过且单项 `<= 10.000s`，覆盖飞船生成、WASD 飞行、光标旋转、双联等离子发射、跟随/侦察切换、2048 备包与切包重建。
- **AC-04 · V03**：实窗分阶段启动 `PASS`，提供一键启动脚本，6 张截图经目视核验清晰准确（`evoke` 机头朝向正确、等离子弹自翼尖飞出、HUD 整洁无遮挡）。
- **AC-05 · V04**：`test_onset.py` 9/9、`test_terrain.py` 6/6、WindRest Haven 6/6 帧 SHA-256 完全一致（`state_diffs: {}`）；文档/语法/链接/`git diff --check` 通过；独立终审 `pass`。

## 8. 执行步骤

共享计划单写：`D:/autostack/autustry/docs/plans/024-onset-unit-control.md`。
工作树：`D:/autostack/.wt/autustry-024/autustry`（`plan-024-onset-unit-control`）、`D:/autostack/.wt/autustry-024/auto-ui`（`plan-024-age-unit-control`，基线 `refs/plan-delivery/plan-023-origin-master`）、`D:/autostack/.wt/autustry-024/auto-lang`（分离只读 `7e18869d7f76c880dc0a887d02f8265f8ee996ee`）。
产物根：`D:/autostack/plan-artifacts/plan-024/autustry-unit-control/`。

- [x] T-01 work · 依赖无 · AGE 2D 最小扩展（`window2d/{mod.rs, browse.rs, script_cmd.rs, tests.rs}`，含 `camera_focus|player`），从 crate CWD 构建 512 MiB 栈 dev 二进制并运行原生测试。V01、AC-01、AC-02。
- [x] T-02 work · 依赖 T-01 · 创建 `examples/onset_play/`（`build.py`、`onset_play.at`、`README.md`）并构建 512×512 主/备可玩项目。AC-03。
- [x] T-03 work · 依赖 T-01、T-02 · 创建并跑通 `tests/inspection/test_onset_play.py` 6/6、实窗 `PASS`、截图目视核验与 `Open-Onset-Play.cmd`。V02、V03、AC-03、AC-04。
- [x] T-04 work · 依赖 T-01、T-03 · 执行 `test_onset.py` 9/9、`test_terrain.py` 6/6、`test_aatls.py`、`age_boot/check.py` 与 WindRest Haven 6/6 逐字节兼容性回归。V04、AC-05。
- [x] T-05 work · 依赖 T-04 · 更新设计/路线/README 文档，检查语法/链接/`git diff --check`，两仓工作树提交并置 `execution_done`。V04、AC-05。
- [x] T-06 review · 依赖 T-05 · 独立终审 AC-01–AC-05、SD-01–SD-02，提交 `docs/reviews/024-onset-unit-control.md` 并置 `reviewed`。
- [x] T-07 merge · 本地合入、验证、交付报告、归档与受保护清理完成（未推送远端）。

## 9. 复审记录

2026-12-29 · stage: new · PLAN-024 r1 · outcome: pass · next: work。PLAN-023（Stage A）已合入归档清理，按用户批准的 Stage A–E 路线启动 Stage B（`evoke` 飞船操控、旋转瞄准、双联等离子射击与镜头跟随）。语义基线为本计划首次提交的 §1 至 §8。

2026-12-29 · stage: work · PLAN-024 r1 · outcome: execution_done · next: review（T-06 独立终审）。
- **工作树提交**：`auto-ui` `plan-024-age-unit-control` `6750c04ffa1276cb77d32050866d056f6e1ba882`（基线 `refs/plan-delivery/plan-023-origin-master` `e38420bc5ab32a4c6d33c5d4e2b5f617140f6298`）；`autustry` `plan-024-onset-unit-control` `91c8c04140d14e5c826eaaf7427969542022bc66`（基线 `86afbb0`）。
- **预建二进制（均含 512 MiB `SizeOfStackReserve`）**：`age-2d-window.exe` SHA-256 `AF6DBC5E3B6727D6C284CF04834511C8D150E12D563F17A1123F24EE8A5326FE`；`age-2d-studio.exe` SHA-256 `A780E27B2159E634B3463F06D803E84FBB7BD70073180107837DAB83E39AC886`。
- **实现说明**：(1) `typed_ffi` (`Script3`) 无 `str(x)` / `$x` 插值且区分 `str`/`Str`，因此新增最小 `HostScriptCmd::CameraFocusPlayer`（`camera_focus|player`）供零字符串跟随，并预生成 12 发隐藏等离子弹对象池（`bolt_a_0..5`、`bolt_b_0..5`），发射时以纯 `f32`/`bool` `node2d.set_pos`/`set_rot`/`set_vel`/`set_visible` 复用并在发射前回收复用槽位；(2) `browse.rs` 在 `Move` 分支调用 `update_pointer_world_from_px` 与 `ui_pointer_move` 共用。
- **V01 AGE 原生测试**：`plan024_step_fixed_on_update_and_cursor_aim` 1/1 PASS（含 `camera_focus|player` 断言）、`camera_focus_centers_and_clamps_preserving_zoom` 1/1 PASS、`plan021_atlas_4096` 2/2（`2.45s`）、`plan023_tilemap_rle_rot90` 2/2（`0.41s`）、`plan196_tilemap_v2` 4/4（`0.27s`）。
- **V02 `test_onset_play.py` 6/6（外层秒）**：`manifest` `0.135s`、`spawn_and_fly` `8.4741s`（`[283.364, 397.636]` 镜头零误差锁定）、`aim_and_fire` `8.687s`（`shots: "1"`、`status: "Firing"`）、`camera_modes` `8.9755s`、`pack_2048` `8.1246s`、`pack_switch_and_layers` `8.348s`。
- **V03 实窗与截图**：`staged.py --external-project` 于 `onset_play` `PASS`（`5.7400s`，`ready@4333602us`）；已目视确认 `01_evoke_spawn.png`、`02_evoke_flying.png`、`03_evoke_firing.png`、`04_scout_malis1.png`、`05_refollow_ship.png`、`06_evoke_2048.png` 清晰准确（`evoke` 机头朝向正确、双联金黄等离子弹从翼尖朝准星射出、HUD 整洁）；启动脚本 `D:/autostack/plan-artifacts/plan-024/autustry-unit-control/Open-Onset-Play.cmd`。
- **V04 回归与卫生检查**：`test_onset.py` 9/9（`0.1746s`–`7.9627s`）；`test_terrain.py` 6/6（`0.1034s`–`9.3310s`）；`test_aatls.py` `0.5439s`；`age_boot/check.py` `2.373s`；冻结 7 区 WindRest Haven 6/6 帧 SHA-256 与 PLAN-023 基线 `26092A23…` 完全一致（`state_diffs: {}`，新 `7.8498s` / 基线 `8.1954s`，`windrest-parity/summary.json`）且 `staged.py` `PASS`（`3.8685s`）。`py_compile`、Markdown 相对链接（0 断链）、两仓 `git diff --check` 通过，`specs.json` 为 0。

2026-12-29 · stage: review · PLAN-024 r1 · `review_scope: final` · outcome: `pass` · next: `T-07` merge（待用户授权，本轮不合入、不推送）。
- **独立终审文档**：`D:/autostack/.wt/autustry-024/autustry/docs/reviews/024-onset-unit-control.md`（仅文档提交 `a0d6dc14d3527ad62182beb576f9ac4304a598f6` on `plan-024-onset-unit-control`；受审实现 `auto-ui` `6750c04ffa1276cb77d32050866d056f6e1ba882`、`autustry` `91c8c04140d14e5c826eaaf7427969542022bc66`）。
- **独立复跑**：5 个预建 AGE 原生测试全过（`plan196_tilemap_v2` 4/4 `0.3397s`、`plan021_atlas_4096` 2/2 `1.9331s`、`plan023_tilemap_rle_rot90` 2/2 `0.4670s`、`plan024_step_fixed_on_update_and_cursor_aim` 1/1 `0.2772s`、`camera_focus_centers_and_clamps_preserving_zoom` 1/1 `0.0980s`）；`test_onset_play.py` 6/6 无 `--shots` 全过（外层 `0.1311s`–`8.6552s <= 10.000s`）；目视抽检 `01`–`06` 截图与原始 `evoke`/`evoke-cell` 图块均 `PASS`；核验 `windrest-parity/summary.json` 6/6 一致（`state_diffs: {}`）与 `Open-Onset-Play.cmd`；两仓 `git diff --check` 退出 `0`、`specs.json` 为 `0`、205 条相对链接 0 断链。
- **非阻断备注**：(1) `cull_bolt` 在 `launch_bolt` 前冗余但无害，可在 Stage C/D 改为定时生命周期回收；(2) `update_pointer_world_from_px` 在非 16:9 留黑边窗口下后续可改用内容矩形换算；(3) `pack_switch_and_layers` 未显式断言切包后 `ship_hull` 像素（已由 `on_sig` 与 `06_evoke_2048.png` 目视确认）。

2026-12-30 · stage: merge · PLAN-024 r1 · checkpoints: `prepared`/`landed`/`canonical_verified`/`archived` · outcome: `pass` · next: `cleaned`（待执行受保护工作树与 `target/` 清理）。
- **交付报告**：[024-onset-unit-control.md](../../reports/024-onset-unit-control.md)（路线图 `docs/roadmaps/autustry.md` 已更新为 `PLAN-024 已交付`；仅本地合入，未推送远端）。
- **落地身份与等价性**：`autustry` `main` 变基后快进合入实现 `15fba1b02c16a3a8547f6aed124f7ade670be5c9`（`91c8c04 = 15fba1b`）与终审 `a0bb43481e0521a5e69e53a057e37d755a83123b`（`a0d6dc1 = a0bb434`）；`auto-ui` `refs/plan-delivery/plan-024-origin-master` 锚定 `6750c04ffa1276cb77d32050866d056f6e1ba882`，本地 `master` 由 `0dfc6d233b6812921b251db7f480ec414c843981` 受保护三方快进至 `f88589b27a85505290061980ccda3441a3965536`（`6750c04ff = f88589b27`，4/4 blob 一致；92/92 非重叠 WIP SHA-256 未变，548 个未跟踪条目未变；`window2d/script_cmd.rs` 零冲突 `reverse_exact: true`，`window2d/mod.rs` 单处正交单行冲突保留 `update_pointer_world_from_px` 与 `ground_hover` 且逆向校验 `reverse_exact: true`）；`auto-lang` 未改动。
- **变基后 `main` 复跑（`test_onset_play.py` 6/6，无 `--shots`，外层 wall 秒）**：`manifest` `0.2045s`（内 `0.107302s`）、`spawn_and_fly` `6.7939s`（内 `6.750763s`）、`aim_and_fire` `6.3610s`（内 `6.316353s`）、`camera_modes` `6.4109s`（内 `6.368245s`）、`pack_2048` `5.8743s`（内 `5.831117s`）、`pack_switch_and_layers` `6.2214s`（内 `6.178229s`）；全部 `<= 6.7939s <= 10.000s`，`py_compile` 2/2 通过。

2026-12-30 · stage: merge · PLAN-024 r1 · checkpoint: `cleaned` · outcome: `pass`。
- **归档提交**：`1e3db4b2cd25a20e2820c1c369c79e962cf4d98e`（`docs/reports/024-onset-unit-control.md`、`docs/roadmaps/autustry.md`、`docs/plans/archived/024-onset-unit-control.md`）。
- **受保护清理**：3 棵工作树（`D:/autostack/.wt/autustry-024/{autustry,auto-ui,auto-lang}`）均通过 `wt-guard.ps1` clean 检查后移除；删除已合入本地分支 `plan-024-onset-unit-control` 与 `plan-024-age-unit-control`（保留 `refs/plan-delivery/plan-024-origin-master`）及空目录 `D:/autostack/.wt/autustry-024`。仅删除 `D:/autostack/plan-artifacts/plan-024/autustry-unit-control/target`（`7,903` 文件、`12,197,786,559` B / `11.360 GiB`），保留 `44` 个查看器与回执文件（`229,596,386` B / `218.960 MiB`，`bin/age-2d-window.exe` SHA-256 `AF6DBC5E3B6727D6C284CF04834511C8D150E12D563F17A1123F24EE8A5326FE`）。D 盘可用空间恢复至 `11.344 GiB`；已登记至 `D:/autostack/plan-artifacts/.retention/policy.json`（`id: autustry-024`，`status: archived (held)`）。

## 10. 待澄清事项

无阻断。若 `typed_ffi` / `Script3` 存在阻断 `evoke` 旋转或射击的宿主行为差异，或任一 `test_onset_play.py` 用例超过 `10.000s`，则暂停并回到规划阶段决策。
