# PLAN-024 · Stage B：玩家飞船 `evoke`、操控、镜头跟随与双联等离子射击交付

2026-12-30 · [归档计划](../plans/archived/024-onset-unit-control.md) · [独立终审](../reviews/024-onset-unit-control.md) · [实现与用例](../../examples/onset_play/README.md) · [素材归属](../../assets/ATTRIBUTION.md)

在 PLAN-023（Stage A · 512×512 The Onset 全图完整静态复刻）的基础上，交付第一关 **Stage B** 可交互玩家核心飞船 **`evoke`**（`UnitTypes.evoke`），并完成两项最小、向后兼容的 AGE 2D 实时窗口脚本扩展与零字符串镜头跟随指令。

- **上层 Autustry（`examples/onset_play/`）**：复用 `examples/onset/` 完整 512×512 地图，额外绑定原版 Mindustry AATLS 区域 `evoke`、`evoke-cell`、`circle-shadow`、`bullet`、`bullet-back`（主包 4096 位于 `sprites.png`，备包 2048 位于 `fallback/sprites4.png` 与 `fallback/sprites.png`）。`onset_play.at`（`typed_ffi: true`）实现 WASD/方向键全向飞行（`speed = 9.0`、`radius = 0.4`、`spawn = [277.0, 404.0]`）、基于 `"Cursor"` 或航向速度的 360° 平滑旋转（`atan2(dy, dx) + pi/2`）、12 发预生成隐藏对象池（`bolt_a_0..5`、`bolt_b_0..5`）双联 Sharded 金黄等离子发射、`Follow Ship [F]` 与自由侦察模式（`Player Core [Esc]`、`Malis Base 1/2`）、图层开关与主备 4096/2048 切包重建飞船。
- **底层 AGE 2D（`auto-ui`）**：保持既有 `fixed_v1` 与旧脚本路径完全兼容：(1) `Window2dSession::step_fixed`（仅非 `fixed_v1` 分支）在 `step_scripted` 之后派发 `on_update`；(2) 新增 `pointer_world: Option<[f32; 2]>`，由 `browse_pointer(Move)` 与 `ui_pointer_move` 共用 `update_pointer_world_from_px` 更新，并在 `build_script3_shared` 中仅当 `Some` 且无同名节点时注入只读虚拟 `"Cursor"` 节点；(3) 新增 `HostScriptCmd::CameraFocusPlayer`（`camera_focus|player`）复用 `focus_browse_camera` 保留缩放聚焦玩家。

## 交付身份与等价映射

本次按用户授权仅合入本地主线，**未推送远端**。

| 仓库 / 轨道 | 基线 | 审定提交 | 落地提交 | `range-diff` / 等价校验 |
| --- | --- | --- | --- | --- |
| Autustry `main`（计划） | `86afbb06` | `f7a8d0a4` | `f7a8d0a4`（直连） | 语义基线完整保留 |
| Autustry `main`（实现） | `86afbb06` | `91c8c041` | `15fba1b0` | `91c8c04 = 15fba1b`（完全等价） |
| Autustry `main`（终审） | `91c8c041` | `a0d6dc14` | `a0bb4348` | `a0d6dc1 = a0bb434`（完全等价） |
| `auto-ui` `origin/master` 轨道 | `e38420bc` | `6750c04f` | `refs/plan-delivery/plan-024-origin-master` → `6750c04f` | 未推送，保留待发布引用 |
| `auto-ui` 本地 `master` | `0dfc6d23` | `6750c04f` | `f88589b2` | `6750c04ff = f88589b27`；4/4 改动文件 blob 完全一致 |
| `auto-lang`（只读依赖） | `7e18869d` | 未改动 | 未改动 | 主检出并行 WIP 原样保留 |

- **`auto-ui` 受保护快进**：`master` 从 `0dfc6d233b6812921b251db7f480ec414c843981` 快进至 `f88589b27a85505290061980ccda3441a3965536`。92 个非重叠已跟踪修改文件 SHA-256 逐一未变，548 个未跟踪 `git status --porcelain=v1` 条目完全一致，暂存区为空。2 个重叠 WIP 文件中：`window2d/script_cmd.rs` 零冲突通过 LF 归一化三方合并与逆向逐字节校验（`reverse_exact: true`）；`window2d/mod.rs` 仅在 `ui_pointer_move` 首行存在 1 处完全正交的单行插入冲突（并行 WIP `self.ground_hover(px);` 与 PLAN-024 `self.update_pointer_world_from_px(px);`），已按 `theirs` 在前保留两行（`update_pointer_world_from_px` 仅写 `pointer_world`，`ground_hover` 仅读写 `ground_loot`），无冲突标记且去除该单行后通过逆向逐字节校验（`reverse_exact: true`），并行 WIP 零损失。

## 验证结果与耗时

预建 dev/debug 二进制（均含 `512 MiB` `SizeOfStackReserve`）：`age-2d-window.exe` SHA-256 `AF6DBC5E3B6727D6C284CF04834511C8D150E12D563F17A1123F24EE8A5326FE`；`age-2d-studio.exe` SHA-256 `A780E27B2159E634B3463F06D803E84FBB7BD70073180107837DAB83E39AC886`。

### 变基后 `main` 复跑（`tests/inspection/test_onset_play.py`，无 `--shots`）

| 用例 | 准备秒 | 检查秒 | 清理秒 | 内层合计秒 | 外层秒 | 关键结果 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `manifest` | 0.063760 | 0.043308 | 0.000234 | 0.107302 | 0.2045 | 512×512、无残留 `.msav`、图集 SHA-256 与 5 单位/弹药区域齐备 |
| `spawn_and_fly` | 0.063637 | 6.686372 | 0.000755 | 6.750763 | 6.7939 | `player_pos: [283.364, 397.636]`, `camera_center: [283.364, 397.636]` |
| `aim_and_fire` | 0.065116 | 6.250482 | 0.000754 | 6.316353 | 6.3610 | `shots: "1"`, `status: "Firing"` |
| `camera_modes` | 0.065647 | 6.301897 | 0.000701 | 6.368245 | 6.4109 | `follow: "true"`, `cam_center: [277.0, 404.0]` |
| `pack_2048` | 0.064429 | 5.766018 | 0.000669 | 5.831117 | 5.8743 | `player_pos: [280.818, 400.182]`, `pack: "fallback"` |
| `pack_switch_and_layers` | 0.064008 | 6.113560 | 0.000661 | 6.178229 | 6.2214 | `kept_dark_off: true`, `pack: "fallback"` |

全部 **6/6 通过**，单项外层 wall 时间严格 `<= 6.7939s`（远低于 `10.000s` 上限）。`py_compile` 2/2 通过。

### AGE 原生、回归与兼容性汇总

- **AGE 2D 原生测试（终审独立复跑）**：`plan196_tilemap_v2` 4/4（外 `0.3397s`）、`plan021_atlas_4096` 2/2（外 `1.9331s`）、`plan023_tilemap_rle_rot90` 2/2（外 `0.4670s`）、`plan024_step_fixed_on_update_and_cursor_aim` 1/1（外 `0.2772s`）、`camera_focus_centers_and_clamps_preserving_zoom` 1/1（外 `0.0980s`）。
- **实窗分阶段启动（work 阶段）**：`tests/age_boot/staged.py --external-project` 于 `onset_play` `PASS`（`5.7400s`，`ready@4333602us`）。
- **既有 Autustry 回归（work 阶段）**：`test_onset.py` 9/9（`0.1746s`–`7.9627s`）；`test_terrain.py` 6/6（`0.1034s`–`9.3310s`）；`test_aatls.py` `0.5439s`；`age_boot/check.py` `2.373s`。
- **WindRest Haven 冻结 7 区兼容性回归**：`windrest-parity/summary.json` **6/6 帧 SHA-256 与 PLAN-023 基线 `26092A23…` 完全一致**，`state_diffs: {}`（新 `7.8498s` / 基线 `8.1954s`，实测 GPU `32768`）；`staged.py` 于 `seven/` 副本 `PASS`（`3.8685s`）。

## 演示入口与截图

- 一键启动：`D:/autostack/plan-artifacts/plan-024/autustry-unit-control/Open-Onset-Play.cmd`（指向保留的 `bin/age-2d-window.exe`）。
- 截图目录：`D:/autostack/plan-artifacts/plan-024/autustry-unit-control/screenshots/`（`01_evoke_spawn.png`..`06_evoke_2048.png`）。

## 非阻断说明

- **`typed_ffi` / `Script3` 适配**：采用 `camera_focus|player` 零字符串跟随与 12 发预生成对象池是当前 `Script3` 类型系统（无 `str(x)` 且区分 `str`/`Str`）下的最小实现。
- **`cull_bolt` 简化**：`do_fire` 在 `launch_bolt` 前执行 `cull_bolt` 无害但冗余，后续 Stage C/D 增加弹道寿命管理时可改为定时回收。
- **非 16:9 留黑边光标映射**：`update_pointer_world_from_px` 在 `1280×720` 与等比视口下精确；后续若需支持任意比例黑边窗口，可改用实际内容矩形换算。
- **`pack_switch_and_layers` 断言粒度**：未显式断言切包后 `ship_hull` 像素，已由 `on_sig` 重建逻辑与 `06_evoke_2048.png` 目视确认，可在后续测试中补强。
- **远端推送**：本次仅完成本地主线合入与归档，未推送 `autustry` 或 `auto-ui` 到远端。
