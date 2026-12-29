# PLAN-021 · 可浏览分层地形渲染与 4096/2048 整页图集交付

2026-12-29 · [归档计划](../plans/archived/021-layered-terrain.md) · [独立终审](../reviews/021-layered-terrain.md) · [Java 分层走读](java-terrain-rendering.md) · [实现与用例](../../examples/terrain/README.md)

在 PLAN-019（文件格序与玩家核心定位）和 PLAN-020（主备图集索引绑定与 UV 诊断）的基础上，交付可交互、可逐层抓帧检查的分层地形渲染验证入口，并完成向后兼容的 AGE 2D 最小扩展。全部纹理为 100% 原创程序生成 RGBA8 测试纹理（4096×4096 双页主包与 2048×2048 双页备包），零原版图像字节入库。

- **上层 Autustry（`examples/terrain/`）**：沿用 The Onset 玩家核心 36×22 格坐标窗口（文件 X 259–294、Y 97–118；参考格 `(276, 107)` ↔ AGE 视觉中心 `(277, 404)`），`rules.py` 按经 `TerrainOracle.java`（Arc `2f367c89`）逐格核对的 `RandomXS128` 确定性规则生成 7 组逻辑渲染层（`floor`、`edges`、`vents`、`shadows`、`walls`、`overlays`、`buildings`，共 12 个有序 `TileLayerV2` 子层，推进器拆分为 `bldg_thruster1` / `bldg_thruster2` 避免同格覆盖）。`terrain.at` 持有包选择（`client_atlas(limit)`）、7 组图层布尔状态与点格查询，切包后在 `zone_entered` 信号中恢复图层开关状态。
- **底层 AGE 2D（`auto-ui`）**：保持默认 2048 限制不变，新增 opt-in `TileSetV2.max_atlas_edge`（`1..=4096`，解码上限 64 MiB）、`decode_png_bytes_with_max_side` / `preflight_with_max_side`、`SpriteStore::get_or_upload_with` 真实 GPU `max_texture_dimension_2d` 校验、`Game2dReport.gpu_max_texture_dimension_2d` 观测字段（与注入测试上限 `--limit` 分离），以及 `window2d` 脚本命令 `set_layer_visible|<layer_name_or_index>|<bool>`。

## 交付身份与等价映射

本次按用户授权仅合入本地主线，**未推送远端**。

| 仓库 / 轨道 | 基线 | 审定提交 | 落地提交 | `range-diff` / 等价校验 |
| --- | --- | --- | --- | --- |
| Autustry `main`（计划） | `57b981a6` | `ec8e7354`（r1 批准）/ `88a4b798` / `aa3d66a1` | `aa3d66a1`（历史直连） | 语义基线 SHA-256 `06152f1f…` 一致 |
| Autustry `main`（实现） | `57b981a6` | `899be750` | `e74786cd` | `899be75 = e74786c`（完全等价） |
| Autustry `main`（终审） | `899be750` | `8d5a5f7d` | `0599f18c` | `8d5a5f7 = 0599f18`（完全等价） |
| `auto-ui` `origin/master` 轨道 | `96fa0d27` | `4590185b` | `refs/plan-delivery/plan-021-origin-master` → `4590185b` | 未推送，保留待发布引用 |
| `auto-ui` 本地 `master` | `42a3350c` | `4590185b` | `87ae2998` | `4590185b4 = 87ae2998d`；11 个改动文件 blob 与 `crates/autographics-prototype` 树（`fc9e647a`）完全一致 |
| `auto-lang`（只读依赖） | `7e18869d` | 未改动 | 未改动 | 主检出 9 项并行 WIP 原样保留 |

- **`auto-ui` 受保护快进**：`master` 从 `42a3350c34177de234754bf7b2f6093d19fed013` 快进至 `87ae2998de06f65778035d8262836eb372fa2db9`（tree `47673f8a6676f55336266fcc2216483b9d7fe912`）。89 个非重叠已跟踪修改文件 SHA-256 逐一未变，68,041 个未跟踪路径完全一致，暂存区为空；5 个重叠 WIP 文件（`window2d/{mod.rs,schema.rs,script.rs,script_cmd.rs}`、`render2d/tilemap_v2.rs`）完成 LF 归一化三方合并、保留原 CRLF/LF 换行并通过逆向合并逐字节校验（`reverse_exact: true`）。

## 验证结果与耗时

预建 dev/debug 二进制：`age-2d-window.exe` SHA-256 `49BDD896281EEB726B31D1EE032B920DD31FC90B8A6050F50B723ABAE91E210F`；`age-2d-studio.exe` SHA-256 `F1E63799D42DAF16ECAC2685A327838E07D0A0D1DE693B7BEEF077FC0DB02396`。

### 变基后 `main` 复跑（`tests/inspection/test_terrain.py`，无并发构建，无隐式编译）

| 用例 | 准备秒 | 检查秒 | 清理秒 | 内层合计秒 | 外层秒 | 关键结果 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `manifest` | 0.086204 | 0.013655 | 0.000230 | 0.100090 | 0.1369 | 原创双页与摘要核验通过 |
| `atlas_4096` | 0.089122 | 4.411593 | 0.000595 | 4.501310 | 4.5337 | 真实 GPU `32768`，注入 `--limit: 4096` |
| `atlas_2048` | 0.085119 | 4.010387 | 0.000564 | 4.096070 | 4.1317 | 真实 GPU `32768`，注入 `--limit: 2048` |
| `pack_switch` | 0.141057 | 5.585985 | 0.000760 | 5.727802 | 5.7621 | `kept_layer_state_across_warp: true` |
| `layers` | 0.198656 | 6.654050 | 0.002338 | 6.855044 | 6.8932 | `layer_checks: 7` |
| `camera` | 0.080918 | 5.716810 | 0.001611 | 5.799339 | 5.8349 | `ore_click_px: [1134, 451]`，reset `[259.5, 394.15625, 35.0, 19.6875]` |

全部 6/6 通过，单项均严格 `<= 10.000s`。`py_compile` 覆盖 4 个 Python 文件通过。

### AGE 原生、回归与兼容性汇总

- **Java/Arc 确定性对照**：`TerrainOracle.java`（Arc `2f367c89`）792 格 SHA-256 `887f282b63a782e21b22f6e995d621a1f3ff7ebf18cdfa150a4fc0e8b1e842eb`，与 `rules.py` `ArcRand` 逐格一致。
- **AGE 2D 原生测试（独立终审复跑）**：`plan196_tilemap_v2` 4/4（内 0.30s / 外 0.384s）；`plan021_atlas_4096` 2/2（0.069s、1.917s）；`window2d::tests::set_layer_visible_toggles_named_and_indexed_layers_and_reports_gpu_limit`（0.323s）。工作阶段 `window2d::` + `studio2d::` 全组 134/134 通过（31.53s）。
- **既有 Autustry 回归（`autustry-regress.json`）**：**27/27 通过**（累计 `57.211s`）。
- **WindRest Haven 兼容性回归**：
  - 冻结 7 区样本（`windrest-parity/summary.json`）：**6/6 帧 SHA-256 逐字节一致**，`state_diffs: {}`，新 7.6012s / 基线 7.5378s，实测 GPU `32768`。`staged.py --external-project` 新 3.931s / 基线 4.019s。
  - 在研 `windrest-haven` 隔离副本（`windrest-regress.json`）：3 项无 `--runtime` 跳过，14 项及 `staged:external-windrest` 均因在研项目未提交扩展字段在新旧播放器上触发完全相同的 schema 拒绝，`verify_meadow_defense.py` 双方均缺 `--out`（rc=2），15/15 失败对照逐字一致，**零新回归**。
- **实窗启动（`live-loading.json`）**：`--window --staged-loading` 报告 `outcome: "ready"`（`[1440, 900]`，`ready` 完成 `3.979s`）。

## 演示入口与截图

- 一键启动：`D:/autostack/plan-artifacts/plan-021/autustry-terrain/Open-Terrain-Viewer.cmd`（已指向保留的 `bin/age-2d-window.exe`）。
- 截图目录：`D:/autostack/plan-artifacts/plan-021/autustry-terrain/screenshots/`（`01_all_4096.png`..`11_camera_panned.png`）。
- 终审已抽检 `01_all_4096.png`、`03_switch_2048_no_bldg.png`、`05_floor_edges.png`、`09_picked_ore.png`，界面排布、图层叠放、切包保留与透明边沿均清晰无渗色。

## 边界与非阻断说明

- **保留审定字节**：`auto-ui` 的 `crates/autographics-auto-driver/src/window2d/tests.rs:5170` 文件尾多 1 个空行，为保持 `reviewed_commit` `4590185b4` 完全不变未在合入时修改。
- **`extra_atlases` 范围**：当前仅 tileset 图集遵循 `max_atlas_edge`，`extra_atlases` 仍使用默认 2048 解码路径。
- **子层数量**：逻辑开关为 7 组，因 `buildings` 拆分推进器避免同格覆盖，实际有序 `TileLayerV2` 子层为 12 个（详见终审说明）。
- **远端推送**：本次仅完成本地主线合入与归档，未推送 `autustry` 或 `auto-ui` 到远端。
