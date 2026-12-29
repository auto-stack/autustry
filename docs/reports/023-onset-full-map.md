# PLAN-023 · Stage A：The Onset 512×512 全图完整静态复刻交付

2026-12-29 · [归档计划](../plans/archived/023-onset-full-map.md) · [独立终审](../reviews/023-onset-full-map.md) · [实现与用例](../../examples/onset/README.md) · [素材归属](../../assets/ATTRIBUTION.md)

在 PLAN-021（可浏览分层地形渲染与 4096/2048 整页图集）和 PLAN-022（Mindustry `40da0047` GPL-3.0 原始编译素材导入）的基础上，交付第一关 **The Onset** 完整 **512×512（262,144 格）**静态可浏览复刻，并完成向后兼容的 AGE 2D 大图与旋转最小扩展。

- **上层 Autustry（`tools/msav_inspect.py` + `examples/onset/`）**：`Grid.building_meta` 解析全部建筑中心的 `(rot & 0x7F, team)` 并保留既有 `core_teams`；`rules.py` 按 `Blocks.java` 精确注册顺序生成 **15 种地表**（`blendId = 0..10` 混合边缘）、**2 种矿石覆盖层**（`ore-tungsten` 549 格、`ore-wall-beryllium` 125 格）、**8 种静态墙**（含 2×2 `-large` 拆分）、**2 种高耸水晶**（本体与阴影）、**16 类常规建筑 + 5 个 `world-processor`（共 743 个建筑中心）**与 **3 座核心**（Sharded `(276, 107)` ↔ AGE `(277, 404)`；Malis `(287, 197)` ↔ `(288, 314)`、`(293, 288)` ↔ `(294, 223)`）。`shadow_map.png` 与 `dark_map.png`（`World.getWallDarkness`、`darkRadius = 4`）为 2048×2048 双线性 PNG，并按 `TileMapV2` 的 `16×16` 分块切分为 `64×64` px 子矩形瓦片（仅输出非空分块）以适配分块裁剪。`onset.at` 提供 8 组图层开关、3 个基地书签和主备切包状态保留。
- **底层 AGE 2D（`auto-ui`）**：保持既有 `SpriteCmd` 与旧 `cells` 格式完全不变，新增可选 `grid`/`rle` 瓦片层与 `MAX_TILEMAP_JSON_BYTES = 16 MiB`（`tileset` 仍 4 MiB）、`from_doc` 后清空 `dirty_chunks` 实现按视口懒构建分块（运行期 `set_tile` 仍即时标脏重建）、`SpriteQuad` / `render_quads_with`（64 字节实例步长，WGSL `rot90` 逆时针 90° 旋转）以及 `camera_focus|<x>|<y>` 保留缩放聚焦命令。

## 交付身份与等价映射

本次按用户授权仅合入本地主线，**未推送远端**。

| 仓库 / 轨道 | 基线 | 审定提交 | 落地提交 | `range-diff` / 等价校验 |
| --- | --- | --- | --- | --- |
| Autustry `main`（计划） | `61c49917` | `cec3d2f0` / `4cae5fe4` / `9219f9ba` | `9219f9ba`（直连） | 语义基线完整保留 |
| Autustry `main`（实现） | `cec3d2f0` | `732b035c` | `608177ce` | `732b035 = 608177c`（完全等价） |
| Autustry `main`（终审） | `732b035c` | `46cc9eae` | `38b8b765` | `46cc9ea = 38b8b76`（完全等价） |
| `auto-ui` `origin/master` 轨道 | `4590185b` | `e38420bc` | `refs/plan-delivery/plan-023-origin-master` → `e38420bc` | 未推送，保留待发布引用 |
| `auto-ui` 本地 `master` | `87ae2998` | `e38420bc` | `0dfc6d23` | `e38420bc5 = 0dfc6d233`；8/8 改动文件 blob 完全一致 |
| `auto-lang`（只读依赖） | `7e18869d` | 未改动 | 未改动 | 主检出并行 WIP 原样保留 |

- **`auto-ui` 受保护快进**：`master` 从 `87ae2998de06f65778035d8262836eb372fa2db9` 快进至 `0dfc6d233b6812921b251db7f480ec414c843981`。91 个非重叠已跟踪修改文件 SHA-256 逐一未变，546 个未跟踪路径完全一致，暂存区为空；3 个重叠 WIP 文件（`window2d/script_cmd.rs`、`render2d/tilemap_v2.rs`、`renderer/mod.rs`）完成 LF 归一化三方合并，零冲突并通过逆向合并逐字节校验（`reverse_exact: true`）。

## 验证结果与耗时

预建 dev/debug 二进制（均含 `512 MiB` `SizeOfStackReserve`）：`age-2d-window.exe` SHA-256 `26092A234AB3357D8B776DB91147B1CB2C116E339F0C4D3111823EA6088CEF07`；`age-2d-studio.exe` SHA-256 `F51C262EDD561B37453CB6FFD76F032A4AC47B3F9C5C66DC2132C79B99452DDC`。

### 变基后 `main` 复跑（`tests/inspection/test_onset.py`，无 `--shots`）

| 用例 | 准备秒 | 检查秒 | 清理秒 | 内层合计秒 | 外层秒 | 关键结果 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `manifest` | 0.081085 | 0.067469 | 0.000215 | 0.148769 | 0.1794 | 512×512 统计、原版 PNG SHA-256 与 2048×2048 阴影/暗化图核验通过 |
| `full_4096` | 0.048292 | 5.448537 | 0.000743 | 5.497572 | 5.5266 | 真实 GPU `32768`，注入 `--limit: 4096` |
| `full_2048` | 0.049036 | 4.760259 | 0.000647 | 4.809941 | 4.8456 | 真实 GPU `32768`，注入 `--limit: 2048` |
| `bases_jump` | 0.056541 | 5.472722 | 0.000881 | 5.530144 | 5.5649 | `bases_verified: 3`（Sharded 金黄与 Malis 紫红） |
| `layers_ground` | 0.050745 | 6.051737 | 0.001097 | 6.103579 | 6.1346 | `layer_checks: 5` |
| `layers_top` | 0.051442 | 6.020425 | 0.001041 | 6.072908 | 6.1048 | `layer_checks: 3`，`deep_wall_px: [238, 20]` |
| `pack_to_2048` | 0.049002 | 4.719659 | 0.000554 | 4.769215 | 4.7989 | `4096->2048`，`kept_layer_state_across_warp: true` |
| `pack_to_4096` | 0.049197 | 4.811724 | 0.000575 | 4.861496 | 4.8938 | `2048->4096`，`kept_layer_state_across_warp: true` |
| `camera` | 0.051104 | 5.268329 | 0.000877 | 5.320310 | 5.3537 | `camera_reset: [265.8, 397.7, 22.4, 12.599999]` |

全部 **9/9 通过**，单项均严格 `<= 6.1346s`（远低于 `10.000s` 上限）。`py_compile` 4/4 通过。

### AGE 原生、回归与兼容性汇总

- **AGE 2D 原生测试（终审独立复跑）**：`plan196_tilemap_v2` 4/4（外 `0.6435s`）、`plan021_atlas_4096` 2/2（外 `2.1541s`）、`plan023_tilemap_rle_rot90` 2/2（外 `0.6040s`）、`camera_focus_centers_and_clamps_preserving_zoom` 1/1（外 `0.2809s`）。工作阶段 `window2d::`+`studio2d::` 全组 135/135 通过。
- **实窗分阶段启动**：`tests/age_boot/staged.py --external-project` 于 512×512 Onset `PASS`（`4.8997s`，`ready@4296246us`）。
- **既有 Autustry 回归**：`test_terrain.py` 6/6（`manifest` `0.1979s`、`atlas_4096` `6.2811s`、`atlas_2048` `4.9347s`、`pack_switch` `7.4933s`、`layers` `8.9186s`、`camera` `7.7304s`）；`test_aatls.py` `0.6906s`；`age_boot/check.py` `2.601s`；`onset.msav` `building_meta` 校验 `743` 中心与 3 座核心。
- **WindRest Haven 冻结 7 区兼容性回归**：`windrest-parity/summary.json` **6/6 帧 SHA-256 逐字节一致**，`state_diffs: {}`（新 `8.5357s` / 基线 `8.5652s`，实测 GPU `32768`）；`staged.py` 于 `seven/` 副本 `PASS`（`3.8739s`）。

## 演示入口与截图

- 一键启动：`D:/autostack/plan-artifacts/plan-023/autustry-onset512/Open-Onset-Full-Viewer.cmd`（指向保留的 `bin/age-2d-window.exe`）。
- 截图目录：`D:/autostack/plan-artifacts/plan-023/autustry-onset512/screenshots/`（`01_player_core_4096.png`..`08_base1_zoomed.png`）。

## 非阻断说明

- **建筑统计口径**：`onset.msav` 实测 `Grid.building_meta` 中心数为 **743**（PLAN-023 原文 §0/§4/§7 笔误为 `676`），`buildings_by_type` 含 17 项（16 类常规建筑 + 5 个 `world-processor`）。
- **用例拆分**：为确保每项严格 `<= 10.000s`，`test_onset.py` 将原 `layers` 拆为 `layers_ground`+`layers_top`，将 `pack_switch` 拆为 `pack_to_2048`+`pack_to_4096`（覆盖度无损）。
- **实现位置**：`camera_focus` 实际位于 `window2d/{script_cmd.rs, browse.rs}`。
- **`test_grid.py` 外部依赖**：该旧脚本需要本仓未收录的 `aegis.msav`，本轮直接校验了仓内 `onset.msav` 的 `building_meta` 与核心表。
- **远端推送**：本次仅完成本地主线合入与归档，未推送 `autustry` 或 `auto-ui` 到远端。
