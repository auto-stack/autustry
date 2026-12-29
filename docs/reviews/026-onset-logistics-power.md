# PLAN-026 独立终审报告 · Stage D：物流、电网、硅冶炼生产链与飞船采矿光束

- **Plan ID & Revision**: `PLAN-026`（`onset-logistics-power`），`plan_revision: 1`
- **Review Scope**: `review_scope: final`（Round 2 聚焦复审闭环，保留 Round 1 `needs_fix` 历史记录）
- **Verdict**: **`pass`**（Round 2 聚焦复审通过，绑定 `reviewed_commit: 301c4bf491e13c66d7bde443f02e05abbee4c578`；Round 1 `6a2bd80d44595fb2cfd2897b743ee6cf52ca3bc1` 曾出具 `needs_fix`，见第 1–7 节历史记录）
- **Reviewer**: 独立终审子代理（与 T-01–T-05 及修复会话隔离，Round 1 + Round 2 独立只读审计、独立实测复跑、全部 5 张截图高分辨率目视与像素级核验；不修改任何代码、不编辑 `D:/autostack/autustry/docs/plans/026-onset-logistics-power.md`、不合入、不推送）
- **Reviewed At**: 2026-12-30（Round 1 `needs_fix` @ `1bfe1dfa3bc6b8a197fa988872bc355ec6aef216`；Round 2 focused re-review `pass`）

## 1. 冻结基线与范围核验

| 仓库 | 工作树 / 路径 | 分支 | 基线 commit | 精确 `reviewed_commit` | 工作树状态 | `git diff --check` | `specs.json` |
|---|---|---|---|---|---|---|---|
| `autustry`（共享计划） | `D:/autostack/autustry` | `main` | `990686c3e6679278b7f8e9210cbb43fea7d07151` | `45db9d96c10124a5c47520b6360f642479aa2def`（PLAN-026 `execution_done`，`current_step: 5`） | 未改写 | — | — |
| `autustry`（实施工作树） | `D:/autostack/.wt/autustry-026/autustry` | `plan-026-onset-logistics-power` | `990686c3e6679278b7f8e9210cbb43fea7d07151` | `6a2bd80d44595fb2cfd2897b743ee6cf52ca3bc1` | clean（审后仅新增本文件独立 doc-only commit） | exit `0` | `0` |
| `auto-ui` | `D:/autostack/auto-ui` | `master` | `f88589b27a85505290061980ccda3441a3965536` | 无 PLAN-026 提交（零改动，仅存在用户原有并行 WIP） | 未触碰 | — | — |
| `auto-lang` | `D:/autostack/auto-lang` | `master` | `04a936b13fbb583b609d3b28c1f06f0f8cc3d701` | 无 PLAN-026 提交（零改动） | 未触碰 | — | — |

- **语义基线**：`D:/autostack/autustry/docs/plans/026-onset-logistics-power.md` `plan_revision: 1` 的 §1–§8（`status: execution_done`）。
- **依赖关系**：复用 `PLAN-024` 预建播放器 `D:/autostack/plan-artifacts/plan-024/autustry-unit-control/bin/age-2d-window.exe`（实测 SHA-256 `AF6DBC5E3B6727D6C284CF04834511C8D150E12D563F17A1123F24EE8A5326FE`，与基线一致）及仓内 Mindustry `40da0047` GPL-3.0 原始图集与 `onset.msav`。
- **产物溯源核验**：
  - 产物根：`D:/autostack/plan-artifacts/plan-026/autustry-logistics-power/`（含 `projects/{main,compact}`、`screenshots/01_power_grid.png`–`05_logistics_2048.png` 与 `Open-Onset-Logistics.cmd`）。
  - `projects/main/project/onset_play.at` 前 2,698 行与 `6a2bd80d44595fb2cfd2897b743ee6cf52ca3bc1` 的 `examples/onset_play/onset_play.at` 逐行一致，末尾 243 行为 `build.py` 自动生成的 `device_limit()`、`reg_*()`、`is_core_tile()` 与 `map_tile_kind()`；`compact` 与 `main` 仅相差 `device_limit() -> 2048`。
  - **产物时间戳不一致（见 Finding F-01）**：`projects/main/project` 生成时间为 `2026-12-30 02:19:00–02:19:02`，而 `screenshots/` 下全部 5 张截图均早于该构建（`02:14:59`–`02:17:53`），且实测存在显著视觉差异（缺失电网光束、旧版换行文本与旧 `Smelt` 计数）。
  - 工作树内 `specs.json` 数量为 `0`。
- **审阅限制**：按 `affects: [autustry]` 与测试纪律未执行 `cargo build` / `cargo test`；本次独立完成代码与契约审计、Stage D 6/6 + Stage C 6/6 + Stage B 6/6 无截图复跑（全量实测耗时）、全部 5 张交付截图与临时复拍对照目视核验、`Open-Onset-Logistics.cmd` 检查及 `py_compile` / Markdown 链接 / `git diff --check` / `specs.json` 卫生核验。

## 2. 验收标准（`AC-01`–`AC-05`）与代码证据映射

| AC | 结论 | 代码、契约与测试证据 |
|---|---|---|
| **AC-01** | **通过** | `examples/onset_play/build.py` 将 `UNIT_REGIONS` 扩展至 28 个原版 AATLS 区域（保留 Stage B+C 14 项 + 新增 Stage D 14 项），经 `_inject_unit_pages` 完整写入并校验 SHA-256 至 `tileset_4096.json` 与 `tileset_2048.json`；`BASIN_BOUNDS = (245, 305, 385, 430)` 自动扫描 `onset.msav` 生成 `map_tile_kind(tx, ty)`（含 `5=graphitic-wall`）。本次独立复跑 `test_onset_logistics.py --case manifest` 通过（内层 `0.094484s` / 外层 `0.1283s`），确认 512×512、`stage=="D"`、无 `.msav`、图集 SHA-256 全部一致、`ore_wall_beryllium_basin >= 6`、`graphitic_wall_basin >= 8`、`vent_basin_tiles >= 18` 及主备 28 区域齐备。 |
| **AC-02** | **通过** | 审计 `tests/inspection/test_onset_logistics.py` 与依赖 `tests/client/menu_probe.py` 全调用路径（含错误与缓存未命中分支）：**零隐式编译/构建回退**，仅调用预建 `age-2d-window.exe` 与预建工程；强制 `limit_sec=9.4` 子进程超时与 `> 10.0s` `TimeoutError`。完整覆盖行为不变量与负例：`power_grid_and_beam_node`（`power=="60", powerLinks>=3 (3), borePowered=="1"`）、`router_and_bridge_logistics`（跨实心 `beryllium-wall` 桥接与路由器分流，`bridged=="5", routed=="5", mined=="1", be=="86"`）、`smelt_silicon_chain`（显式未通电负例 `furnaceBlocked=="1"` + 接电后 `furnacePowered=="1", powerLinks=="3", smelted=="3"`）、`evoke_mine_and_controls`（`Q`/`R` 双向旋转回到 `East`、飞船采矿激光入库 `beryllium=="153", mined=="3"`、悬停右键拆除 `walls=="0"`）、`pack_2048_logistics`（切包 `onset_2048` 保留电网/节点/路由/桥状态）。本次独立复跑 6/6 全通过，内层 `0.094484s`–`8.679211s`、外层 `0.1283s`–`8.7103s`，全部严格 `<= 10.000s`。 |
| **AC-03** | **不通过（`needs_fix`）** | `Open-Onset-Logistics.cmd` 存在且命令准确（调用 PLAN-024 预建 `age-2d-window.exe --project "%~dp0projects\main\project" --window --staged-loading`）。但目视与像素核验发现两项明确阻断缺陷：**F-01**（全部 5 张交付截图均早于 `02:19:02` 最终构建，导致 `05_logistics_2048.png` 缺失金色电网光束、`02_router_bridge.png` 与 `05_logistics_2048.png` 残留旧版两行折行文案 `"Gr+Sa+Pwr -> Si | RMB:\nDel"`、`03_silicon_smelt.png` 显示旧值 `Smelt: 2`，且 `router_and_bridge_logistics --shots` 触发 `9.4s` 超时）与 **F-02**（在 `02:19:02` 最终构建与交付截图中，右侧 `build_bar` 底部 `b_mine` `Mine Beam [M]` 按钮渲染框 `screen y=533..574` 与 `b_leg` `"Gr+Sa+Pwr -> Silicon"` 文字 `screen y=565..574` 发生 100% 垂直重叠，违反“四边 HUD 无遮挡”）。详见第 5、6 节。 |
| **AC-04** | **通过** | 本次独立复跑 Stage C `test_onset_build.py` 6/6（外层 `0.1269s`–`7.6520s <= 10.000s`）与 Stage B `test_onset_play.py` 6/6（外层 `0.1305s`–`7.2715s <= 10.000s`）全部通过；卫生检查 `py_compile` 4/4 OK、Markdown 相对链接 `847/847`（`0` 失效）、`git diff --check` exit `0`、`specs.json == 0`。 |
| **AC-05** | **待复审（`needs_fix`）** | 因 `AC-03` 存在可复现阻断项（`F-01`、`F-02`），本轮独立终审出具 **`needs_fix`**，待定向修复并完成聚焦复审后方可授予 `pass`。 |

## 3. 规范增量（`SD-01`）与文档核对

- **SD-01 · `docs/designs/autustry-game.md`**：准确记录 Stage D 零改动 `auto-ui`/`auto-lang` 复用 PLAN-024 播放器、28 个原版 AATLS 区域绑定、盆地扩展至 `(245..305, 385..430)` 含 `5=graphitic-wall`、`beam-node` 四向正交 10 格光束电网与不动点连通性传播、`duct-router` 轮询分流、`duct-bridge` 2–4 格跨墙桥梁、`cliff-crusher`（`10 Be`）产砂、`plasma-bore` 采石墨、`silicon-arc-furnace`（`20 Be`，`1 Gr + 1 Sand -> 1 Silicon`，未通电拒炼）、`Q/E/R` 旋转、右键拆除/取消、`evoke` `Mine Beam [M]` 与 4096↔2048 切包全状态重建。与实现代码一致（`Crusher (10)` / `ArcFurnace (20)` 相对 Plan §2 初稿的 `20/50` 细化已在 §9 与 `SD-01` 明确对齐，无契约漂移）。
- **另行声明的文档更新**：`docs/roadmaps/autustry.md`、`examples/onset_play/README.md`、`README.md` 同步准确，未写入 `specs.json`。`supersedes_spec_components: []`、`new_spec_components: []`、`touched_goals: []`。

## 4. 本次独立复跑实测结果与耗时

### 4.1 机器占用检查与会话执行总览

两批独立测试执行前均即时核查 `Win32_Process`（`cargo.exe` / `rustc.exe` / `rust-lld.exe` / `link.exe`），均返回 **`OCCUPANCY_IDLE`**（资源等待 `0.0000s`）。全部使用预建 PLAN-024 dev 播放器（`age-2d-window.exe`）与预建 PLAN-026 工程，无任何隐式编译。

| 测试模块 / 实际范围 | 结果与执行/排除计数 | Preparation/build | Discovery | Tests (sum of inner) | Cleanup | Total wall time |
|---|---|---:|---:|---:|---:|---:|
| Stage D `tests/inspection/test_onset_logistics.py`（6 项顺序执行，无 `--shots`） | **6/6 PASS**（0 skipped, 0 excluded） | `0.0000s`（复用预建产物） | N/A（显式 `--case`） | `36.3151s` | 含于各用例（`0.0023s`） | **`36.5113s`** |
| Stage C `tests/inspection/test_onset_build.py`（6 项顺序执行，无 `--shots`，针对 PLAN-026 工程） | **6/6 PASS**（0 skipped, 0 excluded） | `0.0000s`（复用预建产物） | N/A（显式 `--case`） | `30.8223s` | 含于各用例（`0.0024s`） | **`31.0196s`** |
| Stage B `tests/inspection/test_onset_play.py`（6 项顺序执行，无 `--shots`，针对 PLAN-026 工程） | **6/6 PASS**（0 skipped, 0 excluded） | `0.0000s`（复用预建产物） | N/A（显式 `--case`） | `35.6891s` | 含于各用例（`0.0035s`） | **`35.8842s`** |
| 卫生检查（`py_compile` 4 文件 + Markdown 相对链接 847 项 + `git diff --check` + `specs.json` + SHA-256 + 产物溯源） | **ALL PASS**（0 errors, 0 broken links） | `0.0000s` | — | `< 1.0s` | `0.0000s` | `< 1.0s` |
| 诊断性复拍对照（`test_onset_logistics.py --shots <scratch>`，3 项：`router_and_bridge_logistics`、`evoke_mine_and_controls`、`pack_2048_logistics`） | **2 PASS / 1 TIMEOUT**（`router_and_bridge_logistics` 于 `9.3338s` 超时） | `0.0000s` | N/A | `17.5476s`（2 项通过）+ `9.3338s` 超时 | 含于各用例 | `~27s` |

### 4.2 新增用例逐项实测表（`tests/inspection/test_onset_logistics.py` 6/6，无 `--shots`）

| New case ID | What behavior and oracle it tests | Profile | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | 外层 `wall_s` | Result / `<=10s` gate |
|---|---|---|---:|---:|---:|---:|---:|---|
| `test_onset_logistics.py::manifest` | 校验主备 `512×512`、`stage=="D"`、无 `.msav`、图集 SHA-256、`ore_wall_beryllium_basin>=6`、`graphitic_wall_basin>=8`、`vent_basin_tiles>=18` 及主备全部 28 个 AATLS 区域 | prebuilt dev (`age-2d-window.exe`) | `0.064274` | `0.029996` | `0.000215` | `0.094484` | `0.1283` | **PASS**（`<= 10.000s`） |
| `test_onset_logistics.py::power_grid_and_beam_node` | 建造 `(289,395)` 涡轮、`(288,405)` 钻头与两座 `(285,395)`/`(285,405)` 光束节点，验证四向正交 10 格多跳电网传播，断言 `power=="60", powerLinks>=3 (3), borePowered=="1"` | prebuilt dev | `0.064242` | `6.268245` | `0.000426` | `6.332912` | `6.3643` | **PASS**（`<= 10.000s`） |
| `test_onset_logistics.py::router_and_bridge_logistics` | 于 `(285,405)` 放置实心铍墙阻断，布置西向 `duct-bridge` 对 `(286,405)->(284,405)` 跨墙直连与 `(283,405)` `duct-router` 双支路分流至核心，断言 `bridged>=2 (5), routed>=2 (5), mined>=1 (1)` | prebuilt dev | `0.067828` | `8.337559` | `0.000414` | `8.405802` | `8.4388` | **PASS**（`<= 10.000s`） |
| `test_onset_logistics.py::smelt_silicon_chain` | 南侧搭建石墨钻头 + 碎岩机 + 电弧炉与进出导管：先在无电态推进 4 步验证负例 `furnaceBlocked=="1"`，再连南侧喷口涡轮与两座光束节点推进 6 步，断言 `furnacePowered=="1", powerLinks>=3 (3), smelted>=2 (3)` | prebuilt dev | `0.067359` | `8.611449` | `0.000403` | `8.679211` | `8.7103` | **PASS**（`<= 10.000s`） |
| `test_onset_logistics.py::evoke_mine_and_controls` | 测试 `R`/`Q` 双向旋转复原 `East`，启用 `Mine Beam [M]` 采集 `(290,405)` 铍矿入核心（`beryllium>=152` 实测 `153`, `mined=="3"`），放置墙体后悬停触发右键 `key_use_item` 拆除并退款（`walls=="0"`） | prebuilt dev | `0.064910` | `5.876963` | `0.000421` | `5.942294` | `5.9755` | **PASS**（`<= 10.000s`） |
| `test_onset_logistics.py::pack_2048_logistics` | 建造涡轮 + 光束节点 + 路由器 + 桥对后切换 `Fallback 2048`，断言 `current_map=="onset_2048", pack=="fallback", power=="60", nodes=="1", routers=="1", bridges=="2", powerLinks>=1 (1)` | prebuilt dev | `0.064477` | `6.795543` | `0.000405` | `6.860426` | `6.8909` | **PASS**（`<= 10.000s`） |

### 4.3 Stage C 回归逐项实测表（`tests/inspection/test_onset_build.py` 6/6，针对 PLAN-026 工程）

| Case ID | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | 外层 `wall_s` | 退出码 | 关键观测 | Result / `<=10s` |
|---|---:|---:|---:|---:|---:|---:|---|---|
| `manifest` | `0.063474` | `0.030239` | `0.000223` | `0.093935` | `0.1269` | `0` | 512×512、`stage in ("C","D")`、图集 SHA-256、Stage B+C 14 区域齐备 | **PASS** |
| `build_ghost_and_rotate` | `0.063858` | `5.396767` | `0.000422` | `5.461047` | `5.4915` | `0` | `bores: "1"`, `beryllium: "110"` | **PASS** |
| `mine_and_transport_to_core` | `0.070852` | `7.548918` | `0.000511` | `7.620281` | `7.6520` | `0` | `ducts: "9"`, `bores: "1"`, `mined: 3`, `beryllium: 104` | **PASS** |
| `turbine_power_on_vent` | `0.064157` | `5.413877` | `0.000455` | `5.478489` | `5.5109` | `0` | `power: "60"`, `beryllium: "90"` | **PASS** |
| `wall_and_deconstruct_refund` | `0.063344` | `5.557518` | `0.000420` | `5.621282` | `5.6538` | `0` | `walls: "0"`, `bores: "0"`, `beryllium: "150"` | **PASS** |
| `pack_2048_economy` | `0.064814` | `6.482074` | `0.000397` | `6.547285` | `6.5812` | `0` | `pack: "fallback"`, `bores: "1"`, `ducts: "3"`, `walls: "1"`, `beryllium: "101"` | **PASS** |

### 4.4 Stage B 回归逐项实测表（`tests/inspection/test_onset_play.py` 6/6，针对 PLAN-026 工程）

| Case ID | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | 外层 `wall_s` | 退出码 | 关键观测 | Result / `<=10s` |
|---|---:|---:|---:|---:|---:|---:|---|---|
| `manifest` | `0.064988` | `0.030866` | `0.000231` | `0.096085` | `0.1305` | `0` | 512×512、图集 SHA-256、Stage B 5 区域齐备 | **PASS** |
| `spawn_and_fly` | `0.063317` | `6.996143` | `0.000727` | `7.060187` | `7.0960` | `0` | `player_pos: [283.364, 397.636]`, `camera_center: [283.364, 397.636]` | **PASS** |
| `aim_and_fire` | `0.065202` | `7.066919` | `0.000708` | `7.132829` | `7.1632` | `0` | `shots: "1"`, `status: "Firing"` | **PASS** |
| `camera_modes` | `0.064326` | `7.175051` | `0.000691` | `7.240068` | `7.2715` | `0` | `follow: "true"`, `cam_center: [277.0, 404.0]` | **PASS** |
| `pack_2048` | `0.063381` | `6.982660` | `0.000572` | `7.046614` | `7.0773` | `0` | `player_pos: [280.818, 400.182]`, `pack: "fallback"` | **PASS** |
| `pack_switch_and_layers` | `0.064315` | `7.048442` | `0.000543` | `7.113300` | `7.1441` | `0` | `kept_dark_off: true`, `pack: "fallback"` | **PASS** |

## 5. 全部 5 张交付截图目视核验结论

逐张高清读取 `D:/autostack/plan-artifacts/plan-026/autustry-logistics-power/screenshots/` 下 5 张冻结截图并与 `02:19:02` 最终工程临时复拍对照：

- `01_power_grid.png`（`02:17:33`）：3 段金色 `laser` 电网连线精准连通 `(289,395)` 涡轮 → `(285,395)` 光束节点 → `(285,405)` 光束节点 → `(288,405)` 钻头，HUD 显示 `Be: 34 Pwr: +60 (L:3)`。**缺陷**：右下角 `b_leg` `"Gr+Sa+Pwr -> Silicon"` 紧压并侵入 `Mine Beam [M]` 按钮渲染框底部（见 `F-02`）；且截图早于 `02:19:02` 构建。
- `02_router_bridge.png`（`02:14:59`）：地图中实心 `beryllium-wall` 被西向 `duct-bridge` 桥跨清晰越过，`duct-router` 分出北向与西向双支路并可见铍矿进入核心（`Mined: 1, Be: 86`）。**缺陷**：属旧构建过期截图，右下角仍显示已删改的两行折行文本 `"Gr+Sa+Pwr -> Si | RMB:\nDel"`（见 `F-01`）。
- `03_silicon_smelt.png`（`02:17:53`）：南侧 `plasma-bore` 采集蓝色 `graphitic-wall`、`cliff-crusher` 破碎岩壁、双导管接入 3×3 `silicon-arc-furnace`、3 段金色光束自 `(272,425)` 涡轮经两座节点通电至电弧炉，画面清晰。**缺陷**：早于 `02:19:02` 构建，顶部显示 `Smelt: 2`（当前构建实测 `smelted: "3"`），且右下角存在 `b_mine`/`b_leg` 重叠（见 `F-01`、`F-02`）。
- `04_evoke_mine.png`（`02:17:41`）：`evoke` 飞船朝东向 `(290,405)` `ore-wall-beryllium` 发射清晰绿金色 `minelaser` 采矿光束，顶部 `Be: 153 Mined: 3`。**缺陷**：当 `Mine Beam [M]` 按钮处于高亮激活态时，按钮焦点框（实测 `screen y=533..574`）完整覆盖 `"Gr+Sa+Pwr -> Silicon"` 全部字形行（`screen y=565..574`），HUD 遮挡极为明显（在 `02:19:02` 最终构建复拍中 100% 复现，见 `F-02`）。
- `05_logistics_2048.png`（`02:15:20`）：切入 `Fallback 2048` 后核心、路由器与桥跨重建可见。**缺陷**：属旧构建过期截图——(a) 顶部 `(285,395)` 光束节点与 `(289,395)` 涡轮之间**完全未绘制金色电网光束**（尽管 HUD 显示 `Pwr: +60 (L:1)`；而在 `02:19:02` 构建上复拍时金色光束已正常显示！）；(b) 右下角仍显示旧版两行折行文案 `"Gr+Sa+Pwr -> Si | RMB:\nDel"`（见 `F-01`）。

## 6. 阻断发现（Findings — `needs_fix`）

### F-01 · `AC-03`：交付截图全部早于 `02:19:02` 最终构建，存在缺失电网光束与旧文案残留

- **违反条款**：`AC-03`（“全部 5 张截图经目视核验准确清晰且四边 HUD 无遮挡”）与产物一致性要求。
- **复现输入与实测**：
  1. 检查 `D:/autostack/plan-artifacts/plan-026/autustry-logistics-power/` 时间戳：`projects/main/project/{onset_play.at,project.json}` 为 `2026-12-30 02:19:02`，而 5 张交付截图分别为 `02:14:59`（`02`）、`02:15:20`（`05`）、`02:17:33`（`01`）、`02:17:41`（`04`）、`02:17:53`（`03`）。
  2. 预期：5 张截图均由最终冻结构建生成，画面与最终 `build.py` / `onset_play.at` 完全一致；`05_logistics_2048.png` 在 `Pwr: +60 (L:1)` 下清晰显示光束节点与涡轮间的金色光束。
  3. 实际：
     - 交付 `05_logistics_2048.png`（`02:15:20`）中 `(285,395)` 节点与 `(289,395)` 涡轮之间**无金色光束**（独立于临时目录复跑 `python -B tests/inspection/test_onset_logistics.py --root D:/autostack/plan-artifacts/plan-026/autustry-logistics-power/projects --player D:/autostack/plan-artifacts/plan-024/autustry-unit-control/bin/age-2d-window.exe --case pack_2048_logistics --shots <tmp>` 确认 `02:19:02` 工程实际已正常渲染该光束）。
     - 交付 `02_router_bridge.png` 与 `05_logistics_2048.png` 右下角仍显示旧文案 `"Gr+Sa+Pwr -> Si | RMB:\nDel"`，与 `6a2bd80d4` 的 `examples/onset_play/build.py`（`"Gr+Sa+Pwr -> Silicon"`）不符。
     - 独立尝试使用 `--shots` 刷新 `router_and_bridge_logistics` 时，`tests/inspection/test_onset_logistics.py` 的 `limit_sec=9.4` 触发 `subprocess.TimeoutExpired`（`9.3338s`，因离屏 PNG 抓取在 `8.4388s` 基础上增加约 `~2s` 开销）。
- **涉及路径**：
  - `D:/autostack/plan-artifacts/plan-026/autustry-logistics-power/screenshots/01_power_grid.png`–`05_logistics_2048.png`
  - `tests/inspection/test_onset_logistics.py`（`router_and_bridge_logistics` 与 `--shots` 抓取路径）
- **最小修复与复验**：在修复 `F-02` 并重建 `projects/{main,compact}` 后，确保 `test_onset_logistics.py` 全部 5 个截图用例（包括 `router_and_bridge_logistics`）可稳定刷新全部 5 张截图且不超时（注意无 `--shots` 日常用例仍必须严格 `<= 10.000s`），重新逐张目视核验全部 5 张新截图。

### F-02 · `AC-03`：右侧 `build_bar` 中 `b_mine`（`Mine Beam [M]`）与 `b_leg`（`Gr+Sa+Pwr -> Silicon`）发生 100% 垂直重叠

- **违反条款**：`AC-03`（“四边 HUD 无遮挡”）。
- **复现输入与实测**：
  1. 在 `examples/onset_play/build.py`（lines 97–128）中，`build_bar` 为 `(1084, 12, 184, 592)`，`b_mine` 位于 `(12, 521, 160, 28)`，`b_leg` 位于 `text("b_leg", 12, 560, 160, "[color=#93aec5]Gr+Sa+Pwr -> Silicon[/color]", .54)`。
  2. 对 `02:19:02` 最终工程复拍的 `04_evoke_mine.png` 逐行像素检测显示：AGE 将 `b_mine` 按钮高亮框按最小高度 `42 px` 渲染于 **`screen y = 533..574`**（按钮文字 `Mine Beam [M]` 在 `y = 550..563`），而 `b_leg` 的 `"Gr+Sa+Pwr -> Silicon"` 字形像素位于 **`screen y = 565..574`**——全部 10 行文字均落在 `b_mine` 按钮框内部（`y = 575..603` 反而留有 29 px 空面板区）。
  3. 预期：`b_leg` 位于 `b_mine` 渲染框底边（`screen y = 574`）之下并保留清晰间距，任何工具激活高亮时均零遮挡；同时保持所有 Stage C/D 按钮点击坐标不变。
- **涉及路径**：`examples/onset_play/build.py`（`build_bar` 高度与 `b_leg` 的 `y` 坐标；例如将 `build_bar` 高度由 `592` 调为与左侧 `rail` 对称的 `608`，并将 `b_leg` 的 `y` 由 `560` 下移至 `576` 或 `580`，不改动任何按钮坐标）。
- **最小修复与复验**：调整 `b_leg`（及 `build_bar` 高度，不动任何按钮坐标）→ 重建 `projects/{main,compact}` → 刷新全部 5 张截图并目视+像素核验 `b_mine` 高亮框与 `b_leg` 零重叠 → 复跑 Stage D 6/6（无 `--shots`，`<= 10.000s`）与 Stage C/B 受影响校验 → 进入聚焦复审。

## 7. 冻结文档增量与待闭环门禁

- **当前 `reviewed_commit`**：`6a2bd80d44595fb2cfd2897b743ee6cf52ca3bc1`（`autustry` 分支 `plan-026-onset-logistics-power`，8 文件，+2125/-373）。本次审阅仅追加本文件 `docs/reviews/026-onset-logistics-power.md`（独立 documentation-only commit），未改动任何代码文件与共享计划。
- **下一步（`needs_fix`）**：由主协调会话更新 `D:/autostack/autustry/docs/plans/026-onset-logistics-power.md` §9 `stage: review` 回执并置 `status: executing`（重开受 `AC-03` 影响的 `T-03` / 关联任务，保留已通过的 `AC-01`、`AC-02`、`AC-04` 与 `SD-01` 证据）；实施工作树完成 `F-01` 与 `F-02` 定向修复后，提交聚焦复审（`T-06`），通过后再进入 `T-07 merge`。

---

## 8. Round 2 聚焦复审（Focused Re-Review · `verdict: pass`）

- **Round 2 基线**：
  - 共享计划（只读未改写）：`D:/autostack/autustry/docs/plans/026-onset-logistics-power.md`（`main` 提交 `55e72f5ae6cb293dacc8f268df4576194d3e50c6`，`status: execution_done`，`current_step: 5`，`plan_revision: 1`）。
  - 实施工作树：`D:/autostack/.wt/autustry-026/autustry`（分支 `plan-026-onset-logistics-power`），基线 `990686c3e6679278b7f8e9210cbb43fea7d07151`，最新精确 **`reviewed_commit: 301c4bf491e13c66d7bde443f02e05abbee4c578`**（相对 Round 1 审阅提交 `1bfe1dfa3bc6b8a197fa988872bc355ec6aef216` 仅 2 文件 `+10 / -9`：`examples/onset_play/build.py` 与 `tests/inspection/test_onset_logistics.py`）。
  - 复用播放器：`D:/autostack/plan-artifacts/plan-024/autustry-unit-control/bin/age-2d-window.exe`（SHA-256 `AF6DBC5E3B6727D6C284CF04834511C8D150E12D563F17A1123F24EE8A5326FE`，复用 Round 1 核验）。
  - 产物根：`D:/autostack/plan-artifacts/plan-026/autustry-logistics-power/`（`projects/{main,compact}`、`screenshots/01_power_grid.png`–`05_logistics_2048.png`、`Open-Onset-Logistics.cmd`）。

### 8.1 修复 Diff 与阻断项闭环核验（`F-01`、`F-02` 全部关闭）

- **`F-02` 关闭（`AC-03` HUD 零遮挡）**：
  - 审阅 `git diff 1bfe1dfa3bc6b8a197fa988872bc355ec6aef216..301c4bf491e13c66d7bde443f02e05abbee4c578 -- examples/onset_play/build.py`：`build_bar` 与 `b_acc` 高度由 `592` 扩至与左侧 `rail` 对称的 `608`，`b_leg`（`"[color=#93aec5]Gr+Sa+Pwr -> Silicon[/color]"`）由 `y=560` 下移至 `y=580`；**全部 Stage B/C/D 按钮坐标零改动**。
  - 核对产物 `projects/main/project/project.json` 与 `projects/compact/project/project.json`：`build_bar` 均为 `[1084, 12, 1268, 620]`，`b_acc` 均为 `[180, 0, 184, 608]`，`b_mine` 均为 `[12, 521, 172, 549]`，`b_leg` 均为 `[12, 580, 172, 623]`。
  - 对刷新后 `screenshots/04_evoke_mine.png` 逐行像素检测：`b_mine` 高亮焦点框位于 `screen y = 533..574`，`b_leg` 字形位于 `screen y = 582..590`，两者之间存在 **7 px 清晰空隙**（`y = 575..581`），逐行 `overlaps_b_mine = False`，零遮挡。
- **`F-01` 关闭（`AC-03` 截图与最终构建完全同步）**：
  - 审阅 `git diff 1bfe1dfa3..301c4bf4 -- tests/inspection/test_onset_logistics.py`：`limit = 18.0 if shots_dir else 9.4` 与 `if not args.shots and end - START > 10.0:` 严格限定于显式 `--shots` 导出路径；日常无 `--shots` 运行完整保留 `limit_sec=9.4` 与严格 `<= 10.000s` 校验，零隐式编译。
  - 时间戳溯源核验：`projects/main/project/project.json`（`02:30:36`）、`projects/main/project/onset_play.at`（`02:30:36`）、`projects/compact/project/project.json`（`02:30:39`），全部 5 张截图均严格晚于构建时间：`01_power_grid.png`（`02:30:51`）、`04_evoke_mine.png`（`02:31:18`）、`05_logistics_2048.png`（`02:31:27`）、`02_router_bridge.png`（`02:32:41`）、`03_silicon_smelt.png`（`02:32:52`）。
  - 高分辨率逐张目视核验全部 5 张刷新截图：
    - `01_power_grid.png`：3 段金色光束精准连通涡轮 → 两座光束节点 → 钻头，`Be: 34 Pwr: +60 (L:3)`，右下角 `Gr+Sa+Pwr -> Silicon` 与 `Mine Beam [M]` 清晰分离。
    - `02_router_bridge.png`：桥跨越过实心 `beryllium-wall`、`duct-router` 双支路分流、`Mined: 1, Be: 86`，右下角已更新为单行 `Gr+Sa+Pwr -> Silicon` 且零重叠。
    - `03_silicon_smelt.png`：顶部显示最新 `Smelt: 3` 与 `Pwr: +60 (L:3)`，石墨钻头 + 碎岩机 + 3×3 电弧炉 + 3 段金色电网光束完整清晰，右下角零重叠。
    - `04_evoke_mine.png`：`evoke` 采矿激光直连 `ore-wall-beryllium`、`Be: 153 Mined: 3`，高亮激活的 `Mine Beam [M]` 与下方 `Gr+Sa+Pwr -> Silicon` 清晰分离零遮挡。
    - `05_logistics_2048.png`：`Fallback 2048` 切包后顶部 `(285,395)` 光束节点与 `(289,395)` 涡轮之间**金色电网光束清晰可见**（`Pwr: +60 (L:1)`），路由器与桥跨重建完整，右下角已更新为单行 `Gr+Sa+Pwr -> Silicon` 且零重叠。

### 8.2 Round 2 独立复跑实测与复用证据总览

运行前即时核查 `Win32_Process`（`cargo.exe` / `rustc.exe` / `rust-lld.exe` / `link.exe`），返回 **`OCCUPANCY_IDLE`**（资源等待 `0.0000s`）。

| 测试模块 / 实际范围 | 结果与执行/排除计数 | Preparation/build | Discovery | Tests (sum of inner) | Cleanup | Total wall time |
|---|---|---:|---:|---:|---:|---:|
| **Round 2 本次实测** · Stage D `tests/inspection/test_onset_logistics.py`（6 项，无 `--shots`，针对 `301c4bf4` 重建产物） | **6/6 PASS**（0 skipped, 0 excluded） | `0.0000s`（复用预建产物） | N/A（显式 `--case`） | `36.4277s` | 含于各用例（`0.0026s`） | **`36.6207s`** |
| **Round 2 本次实测** · 卫生与产物核验（`py_compile` 4 文件 + `git diff --check` + `specs.json == 0` + 时间戳/JSON/像素核验） | **ALL PASS**（0 errors） | `0.0000s` | — | `< 1.0s` | `0.0000s` | `< 1.0s` |
| **复用 Round 1 独立实测（未改动范围）** · Stage C `test_onset_build.py` 6/6（`@6a2bd80d4` / `@1bfe1dfa3`；`301c4bf4` 未改动任何按钮坐标或 `.at` 逻辑，且 work 修复轮亦已复跑 6/6 PASS `0.1264s`–`7.7278s`） | **6/6 PASS**（复用证据） | `0.0000s` | N/A | `30.8223s` | `0.0024s` | `31.0196s`（Round 1） |
| **复用 Round 1 独立实测（未改动范围）** · Stage B `test_onset_play.py` 6/6（`@6a2bd80d4` / `@1bfe1dfa3`；左侧栏坐标与 `.at` 逻辑零改动） | **6/6 PASS**（复用证据） | `0.0000s` | N/A | `35.6891s` | `0.0035s` | `35.8842s`（Round 1） |
| **复用 Round 1 独立核验（未改动范围）** · Markdown 相对链接（`847/847`, 0 断链）、`age-2d-window.exe` SHA-256 与 `SD-01` 文档核对（`@6a2bd80d4` / `@1bfe1dfa3`） | **ALL PASS**（复用证据） | — | — | `< 1.0s` | — | `< 1.0s`（Round 1） |

#### Round 2 新增用例逐项实测表（`tests/inspection/test_onset_logistics.py` 6/6，无 `--shots`，`@301c4bf4`）

| New case ID | What behavior and oracle it tests | Profile | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | 外层 `wall_s` | Result / `<=10s` gate |
|---|---|---|---:|---:|---:|---:|---:|---|
| `test_onset_logistics.py::manifest` | 校验 `512×512`、`stage=="D"`、无 `.msav`、图集 SHA-256、盆地资源与主备 28 个 AATLS 区域 | prebuilt dev (`age-2d-window.exe`) | `0.064344` | `0.030844` | `0.000219` | `0.095407` | `0.1284` | **PASS**（`<= 10.000s`） |
| `test_onset_logistics.py::power_grid_and_beam_node` | 四向正交 10 格多跳光束电网，`power=="60", powerLinks=="3", borePowered=="1"` | prebuilt dev | `0.064976` | `6.257858` | `0.000571` | `6.323405` | `6.3536` | **PASS**（`<= 10.000s`） |
| `test_onset_logistics.py::router_and_bridge_logistics` | 跨实心铍墙 `duct-bridge` 直连 + `duct-router` 分流，`bridged=="5", routed=="5", mined=="1", be=="86"` | prebuilt dev | `0.064451` | `8.499961` | `0.000421` | `8.564832` | `8.5971` | **PASS**（`<= 10.000s`） |
| `test_onset_logistics.py::smelt_silicon_chain` | 负例 `furnaceBlocked=="1"` + 接电后 `furnacePowered=="1", powerLinks=="3", smelted=="3", be=="1"` | prebuilt dev | `0.066137` | `8.592138` | `0.000408` | `8.658683` | `8.6903` | **PASS**（`<= 10.000s`） |
| `test_onset_logistics.py::evoke_mine_and_controls` | `R`/`Q` 双向旋转、`Mine Beam [M]` 采矿入库（`be=="153", mined=="3"`）与悬停右键拆除退款（`walls=="0"`） | prebuilt dev | `0.063857` | `5.848517` | `0.000526` | `5.912901` | `5.9438` | **PASS**（`<= 10.000s`） |
| `test_onset_logistics.py::pack_2048_logistics` | 切入 `onset_2048` 保留 `pack=="fallback", power=="60", nodes=="1", routers=="1", bridges=="2", powerLinks=="1"` | prebuilt dev | `0.068765` | `6.803264` | `0.000450` | `6.872479` | `6.9043` | **PASS**（`<= 10.000s`） |

### 8.3 最终验收结论、冻结文档增量与待闭环门禁

- **最终验收结论**：**`AC-01` PASS · `AC-02` PASS · `AC-03` PASS（`F-01`、`F-02` 已验证关闭）· `AC-04` PASS · `AC-05` PASS · `SD-01` PASS → Final Verdict: `pass`**。
- **冻结实施提交**：`301c4bf491e13c66d7bde443f02e05abbee4c578`（相对基线 `990686c3e6679278b7f8e9210cbb43fea7d07151` 包含 Stage D 实施 `6a2bd80d4` 与 `AC-03` 定向修复 `301c4bf4`；`docs/designs/autustry-game.md` `SD-01`、`docs/roadmaps/autustry.md`、`examples/onset_play/README.md`、`README.md` 均已冻结且无 `specs.json` 写入；`supersedes_spec_components: []`、`new_spec_components: []`、`touched_goals: []`）。本轮复审仅更新本文件 `docs/reviews/026-onset-logistics-power.md`（独立 documentation-only commit），`reviewed_commit` 保持不变。
- **待闭环门禁（`T-07 merge`）**：由主协调会话更新共享计划 `D:/autostack/autustry/docs/plans/026-onset-logistics-power.md` §9 简短 `stage: review`（`pass`）回执并置 `status: reviewed`；随后由 `T-07 merge` 执行本地 `main` 变基快进合入、交付报告发布、计划归档与受护工作树清理（不推送远端）。
