# PLAN-024 独立终审报告 · Stage B：玩家飞船 `evoke`、操控、镜头跟随与双联等离子射击

- **Plan ID & Revision**: `PLAN-024`（`onset-unit-control`），`plan_revision: 1`
- **Review Scope**: `review_scope: final`
- **Verdict**: **`pass`**
- **Reviewer**: 独立终审子代理（与 T-01–T-05 实施会话隔离，只读代码审查 + 独立复跑预建二进制与 `test_onset_play.py` 6/6 + 截图目视核验；不修改代码、不合入、不推送、不编辑共享计划 `docs/plans/024-onset-unit-control.md`）
- **Reviewed At**: 2026-12-29

## 1. 冻结基线与范围核验

| 仓库 | 工作树 / 路径 | 分支 | 基线 commit | 精确 `reviewed_commit` | 工作树状态 | `git diff --check` | `specs.json` |
|---|---|---|---|---|---|---|---|
| `autustry`（共享计划） | `D:/autostack/autustry` | `main` | `86afbb0604a87c371d0485944bed9af0a0026d87` | `1519ec4f5c636e15467ed5e8c9b12474c5daab44`（PLAN-024 `execution_done`） | 未改写 | — | — |
| `auto-ui` | `D:/autostack/.wt/autustry-024/auto-ui` | `plan-024-age-unit-control` | `refs/plan-delivery/plan-023-origin-master` (`e38420bc5ab32a4c6d33c5d4e2b5f617140f6298`) | `6750c04ffa1276cb77d32050866d056f6e1ba882` | clean | exit `0` | `0` |
| `autustry` | `D:/autostack/.wt/autustry-024/autustry` | `plan-024-onset-unit-control` | `86afbb0604a87c371d0485944bed9af0a0026d87` | `91c8c04140d14e5c826eaaf7427969542022bc66` | clean（审后仅新增本文件独立 commit） | exit `0` | `0` |
| `auto-lang` | `D:/autostack/.wt/autustry-024/auto-lang` | detached `HEAD` | `7e18869d7f76c880dc0a887d02f8265f8ee996ee` | `7e18869d7f76c880dc0a887d02f8265f8ee996ee`（只读依赖） | clean | — | — |

- **语义基线**：`D:/autostack/autustry/docs/plans/024-onset-unit-control.md` `plan_revision: 1` 的 §1–§8（`status: execution_done`）。
- **依赖关系**：`PLAN-023`（Stage A，`e38420bc5ab32a4c6d33c5d4e2b5f617140f6298` / 播放器 `26092A234AB3357D8B776DB91147B1CB2C116E339F0C4D3111823EA6088CEF07`）与仓内 Mindustry `40da0047` GPL-3.0 原始图集及 `onset.msav`。
- **主检出隔离**：`D:/autostack/auto-ui` 与 `D:/autostack/auto-lang` 原有并行 WIP、`D:/autostack/autustry`（`main`）均未被本次终审改动。
- **审阅限制**：按规定未执行 `cargo build` / `cargo test`；直接复跑冻结产物目录下的预建测试可执行文件与 `test_onset_play.py` 6/6。`test_onset.py` 9/9、`test_terrain.py` 6/6、`test_aatls.py`、`age_boot/check.py` 与 `staged.py --external-project`（Onset Play `5.7400s`、WindRest `3.8685s`）为 §9 记录的前序 work 证据，本次终审未重复执行全量回归，仅针对性独立复跑 5 项预建原生测试、6/6 `test_onset_play.py`、二进制 SHA-256/PE 栈储备核验、`windrest-parity/summary.json` 对照（含复算 PLAN-023 基线 exe SHA-256）、`Open-Onset-Play.cmd` 核验、全部 6 张截图目视核验、`py_compile` 与 Markdown 链接检查。

## 2. 预建二进制与产物完整性核验

产物根：`D:/autostack/plan-artifacts/plan-024/autustry-unit-control/`

| 文件 | 大小 (B) | SHA-256 | PE 魔数 | `SizeOfStackReserve` | 与计划登记一致 |
|---|---:|---|---|---|---|
| `bin/age-2d-window.exe` | `86,689,280` | `AF6DBC5E3B6727D6C284CF04834511C8D150E12D563F17A1123F24EE8A5326FE` | `0x20B` (PE32+) | `536870912` (512 MiB) | 是 |
| `bin/age-2d-studio.exe` | `104,096,768` | `A780E27B2159E634B3463F06D803E84FBB7BD70073180107837DAB83E39AC886` | `0x20B` (PE32+) | `536870912` (512 MiB) | 是 |

- `Open-Onset-Play.cmd` 存在且内容正确：`start "" "%~dp0bin\age-2d-window.exe" --project "%~dp0projects\main\project" --window --staged-loading`。
- `projects/{main,compact}` 均存在，且本次 `test_onset_play.py --case manifest` 已复核主备包尺寸均为 `512×512`、无残留 `.msav`、图集 SHA-256 全匹配且 5 个单位/弹药区域（`evoke`、`evoke-cell`、`circle-shadow`、`bullet`、`bullet-back`）在主备两套 AATLS 中均齐备。

## 3. 验收标准（`AC-01`–`AC-05`）与代码证据映射

| AC | 结论 | 代码与测试证据 |
|---|---|---|
| **AC-01** | **通过** | `auto-ui` `crates/autographics-auto-driver/src/window2d/mod.rs`（`step_fixed`）：`if self.fixed.is_some()` 提前返回 `feed_fixed`，仅在非 `fixed_v1` 分支的 `self.step_scripted(...)` 之后调用 `if self.has_node_hook("update") { self.dispatch_node_scripts("update", "", 0)?; }`。`pointer_world: Option<[f32; 2]>` 初始化为 `None`，在 `browse.rs` `WorldPointer::Move` 与 `mod.rs` `ui_pointer_move` 共用 `update_pointer_world_from_px` 写入。`script_cmd.rs` `build_script3_shared` 仅在 `self.pointer_world` 为 `Some(cpos)` 且 `!seen_names.contains("Cursor")` 时注入全部 `dirty_* == false` 的只读虚拟 `"Cursor"` 节点。`HostScriptCmd::CameraFocusPlayer`（`camera_focus|player`）复用 `focus_browse_camera(ppos)` 保留当前缩放。本次独立复跑 `window2d::tests::plan024_step_fixed_on_update_and_cursor_aim` 1/1 PASS。 |
| **AC-02** | **通过** | 本次独立复跑 `plan196_tilemap_v2` 4/4、`plan021_atlas_4096` 2/2、`plan023_tilemap_rle_rot90` 2/2、`window2d::tests::camera_focus_centers_and_clamps_preserving_zoom` 1/1 全部通过（见第 5.1 节）。 |
| **AC-03** | **通过** | `examples/onset_play/{build.py, onset_play.at}` 实现完整 512×512 可玩工程：`player.speed = 9.0`、`radius = 0.4`、`spawn = [277.0, 404.0]`；因 `typed_ffi` (`Script3`) 区分 `str`/`Str` 且无浮点转串插值，采用 `camera_focus|player` 零字符串跟随及 12 发隐藏对象池（`bolt_a_0..5`、`bolt_b_0..5`）复用发射，并在 §9 清晰说明。本次独立复跑 `tests/inspection/test_onset_play.py` 6/6 全通过，内层与外层 wall 时间均严格 `<= 10.000s`（最大外层 wall `8.6552s`）。 |
| **AC-04** | **通过** | 全部 6 张冻结截图经目视核验通过（见第 6 节），`Open-Onset-Play.cmd` 正确指向预建 `age-2d-window.exe` 与 `projects\main\project`；实窗 `staged.py --external-project` `PASS`（`5.7400s`，`ready@4333602us`，引述 §9 work 证据）。 |
| **AC-05** | **通过** | 核验 `windrest-parity/summary.json`：`captures_match: true`、`captures: 6`、`state_diffs: {}`、`gpu_max: 32768`、`new_seconds: 7.8498`、`base_seconds: 8.1954`、`new_player_sha256` 匹配 `bin/age-2d-window.exe`（`AF6DBC5E…`）、`base_player_sha256` 匹配实算 PLAN-023 `bin/age-2d-window.exe`（`26092A23…`）。独立核验 `py_compile` 2/2 exit `0`、Markdown 相对链接 `205` 处 `0` 断链、两仓 `git diff --check` exit `0`、`specs.json` 为 `0`。`test_onset.py` 9/9、`test_terrain.py` 6/6、`test_aatls.py`、`age_boot/check.py` 引述 §9 前序 work 证据。 |

## 4. 规范增量（`SD-01`–`SD-02`）核对

- **SD-01 · `docs/designs/autustry-game.md`**：准确登记 Stage B `examples/onset_play/`（`evoke`、`evoke-cell`、`circle-shadow`、`bullet`/`bullet-back`、WASD 9.0 格/秒、360° 光标/速度旋转、12 发预生成对象池双联等离子射击、`Follow Ship [F]` 与自由侦察、切包重建飞船），与实际代码一致。
- **SD-02 · `docs/designs/age-2d-runtime.md`**：准确登记 `step_fixed`（非 `fixed_v1`）`on_update` 派发、`pointer_world` 与只读虚拟 `"Cursor"` 节点注入、`HostScriptCmd::CameraFocusPlayer`（`camera_focus|player`），与 `auto-ui` diff 逐项吻合。
- **另行声明的文档更新**：`README.md`、`docs/roadmaps/age-2d-runtime.md`、`docs/roadmaps/autustry.md`、`examples/onset_play/README.md` 均已同步更新且无断链，未写 `specs.json`。

## 5. 本次独立复跑实测结果与耗时

### 5.1 预建 AGE 原生测试（顺序执行）

| 可执行文件 / 过滤器 | 结果 | 内层耗时 | 外层 wall |
|---|---|---:|---:|
| `plan196_tilemap_v2-a4d314aa27a40ab9.exe` | 4/4 passed | `0.25s` | `0.3397s` |
| `plan021_atlas_4096-3a73eb653380dd5f.exe` | 2/2 passed | `1.84s` | `1.9331s` |
| `plan023_tilemap_rle_rot90-5ff7798fb852abd9.exe` | 2/2 passed | `0.38s` | `0.4670s` |
| `autographics_auto_driver-559ac58c8f0b92dc.exe plan024_step_fixed_on_update_and_cursor_aim` | 1/1 passed（191 filtered out） | `0.20s` | `0.2772s` |
| `autographics_auto_driver-559ac58c8f0b92dc.exe camera_focus_centers_and_clamps_preserving_zoom` | 1/1 passed（191 filtered out） | `0.02s` | `0.0980s` |

> 注：首次以 `--exact` 传入裸函数名返回 `0 passed; 192 filtered out`，移除 `--exact` 后正确匹配 `window2d::tests::*` 并实跑通过。

### 5.2 `tests/inspection/test_onset_play.py` 6/6（顺序执行，无 `--shots`）

| Case | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | 外层 `wall_s` | 退出码 | 关键观测 |
|---|---:|---:|---:|---:|---:|---:|---|
| `manifest` | `0.063938` | `0.031386` | `0.000216` | `0.09554` | `0.1311` | `0` | 512×512、图集 SHA-256、5 单位/弹药区域齐备 |
| `spawn_and_fly` | `0.064086` | `8.141039` | `0.001796` | `8.206921` | `8.2421` | `0` | `player_pos: [283.364, 397.636]`, `camera_center: [283.364, 397.636]` |
| `aim_and_fire` | `0.065024` | `8.37353` | `0.001327` | `8.439881` | `8.4837` | `0` | `shots: "1"`, `status: "Firing"` |
| `camera_modes` | `0.066508` | `8.543368` | `0.001618` | `8.611494` | `8.6552` | `0` | `follow: "true"`, `cam_center: [277.0, 404.0]` |
| `pack_2048` | `0.065475` | `7.678513` | `0.001054` | `7.745043` | `7.7849` | `0` | `player_pos: [280.818, 400.182]`, `pack: "fallback"` |
| `pack_switch_and_layers` | `0.064994` | `8.422334` | `0.001198` | `8.488526` | `8.5266` | `0` | `kept_dark_off: true`, `pack: "fallback"` |

全部 6 项内层与外层 wall 时间均严格 `<= 10.000s`（最大外层 wall `8.6552s`）。

### 5.3 其他核验与引述的前序证据

- **本次独立核验**：`py_compile` 2/2（`examples/onset_play/build.py`、`tests/inspection/test_onset_play.py`）exit `0`；Markdown 相对链接检查 7 份文档、205 处链接、`0` 断链；`windrest-parity/summary.json` 校验与 PLAN-023 基线 exe SHA-256 复算通过；`evoke` / `evoke-cell` 原始图集裁剪比对确认精灵朝向与渲染旋转角完全一致。
- **前序 work 证据（§9，未重跑）**：`test_onset.py` 9/9（`0.1746s`–`7.9627s`）；`test_terrain.py` 6/6（`0.1034s`–`9.3310s`）；`test_aatls.py` `0.5439s`；`age_boot/check.py` `2.373s`；`staged.py --external-project`（Onset Play `5.7400s` / WindRest `3.8685s`）。

## 6. 截图目视核验结论

**结论：通过。** 逐一检视 6 张冻结截图（并放大核对 `evoke` 原始贴图与飞行/开火裁剪图）：

- `screenshots/01_evoke_spawn.png`：原版 Mindustry `evoke` 机壳、Sharded 金黄 `evoke-cell` 与柔和阴影居中停靠在玩家 `core-bastion` 上；左侧栏 `UNIT · EVOKE`、`Mode: Follow Ship`、`State: Ready`、`Shots: 0`、`Follow [F]` / `Walls` / `Darkness` / `Buildings` 绿点齐全；底部状态栏清晰无重叠。
- `screenshots/02_evoke_flying.png`：飞船已向东北方飞离核心（核心退至左下），镜头居中锁定飞船，机头前尖金黄 V 型箭头准确指向东北飞行方向（已与 `evoke` 原图确认前尖/尾焰方向），`State: Flying`。
- `screenshots/03_evoke_firing.png`：飞船转向东偏北瞄准准星，两枚对称金黄等离子弹自双翼尖沿东偏北航线清晰飞出，`State: Firing`、`Shots: 1`，状态栏同步刷新。
- `screenshots/04_scout_malis1.png`：镜头跳转至敌方 Malis Base 1（紫色核心与导管传送带），左侧 `Malis Base 1` 高亮、`Follow [F]` 绿点熄灭，`Mode: Scout Malis 1`。
- `screenshots/05_refollow_ship.png`（额外检视）：回锁后与出生帧一致，`Follow [F]` 绿点恢复、`Mode: Follow Ship`。
- `screenshots/06_evoke_2048.png`（额外检视）：`Fallback 2048` 备包下飞船东北飞行清晰，底部状态栏正确显示 `Fallback 2048`。

## 7. 非阻断说明（Non-blocking Notes）

1. **`typed_ffi` / `Script3` 适配确认**：因 `Script3` 无浮点转串插值且区分 `str`/`Str`，采用 `HostScriptCmd::CameraFocusPlayer`（`camera_focus|player`）与 12 发预生成对象池（`bolt_a_0..5`、`bolt_b_0..5`）是最小且无 hack 的实现；`str`/`Str` 返回类型划分清晰。
2. **`cull_bolt` 可简化观察**：`do_fire` 在调用 `launch_bolt` 前先执行 `cull_bolt`，后者仅在距离 `> 28.0` 时清零重置，而紧随的 `launch_bolt` 会无条件覆写坐标、角度、速度与可见性。当前无害；后续 Stage C/D 若增加弹道寿命管理可改为每帧定时回收。
3. **非 16:9 缩放黑边光标映射**：`update_pointer_world_from_px` 按 `self.viewport` 归一化 `uv` 并映射到 `self.cam`，在 `1280×720` 与等比视口下精确；后续若需要支持任意比例窗口带黑边（letterbox）光标瞄准，可改为按实际内容矩形换算。
4. **`pack_switch_and_layers` 断言粒度**：当前断言校验了 `current_map == "onset_2048"`、`pack == "fallback"`、`l_dark == "false"` 并抓帧，但未显式断言切包后 `ship_hull` 节点存在或飞船像素可见；结合 `on_sig` 对 `zone_entered` 重建飞船与 `06_evoke_2048.png` 视觉确认当前无缺陷，可在后续扩展测试时补强。
5. **`go_core` 目标坐标**：`go_core`（`Player Core`）调用 `camera_focus|277|404` 回归基地核心位置，符合按钮语义；`Follow [F]` 与 `update` 跟随则调用 `camera_focus|player`。

## 8. 冻结文档增量与待闭环门禁

- **冻结文档增量**：`auto-ui` 提交 `6750c04ffa1276cb77d32050866d056f6e1ba882`（4 文件，+195/-1）；`autustry` 提交 `91c8c04140d14e5c826eaaf7427969542022bc66`（9 文件，+812，含 `README.md`、`docs/designs/{age-2d-runtime,autustry-game}.md`、`docs/roadmaps/{age-2d-runtime,autustry}.md`、`examples/onset_play/{README.md,build.py,onset_play.at}`、`tests/inspection/test_onset_play.py`）。本次终审仅新增本文件 `docs/reviews/024-onset-unit-control.md`（documentation-only commit）。
- **待闭环门禁（`T-07 merge`）**：按计划授权边界停在 `status: reviewed`（共享计划 `docs/plans/024-onset-unit-control.md` 由主会话更新 §9 简短回执并置状态），不合入 `main`/`master`、不推送远端、不清理工作树。
