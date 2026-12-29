# PLAN-023 独立终审报告 · Stage A：The Onset 512×512 全图完整静态复刻与 AGE 大图支持

- **Plan ID & Revision**: `PLAN-023`（`onset-full-map`），`plan_revision: 1`
- **Review Scope**: `review_scope: final`
- **Verdict**: **`pass`**
- **Reviewer**: 独立终审子代理（与 T-01–T-05 实施会话隔离，只读代码审查 + 独立复跑预建二进制与测试脚本 + 截图目视核验；不修改代码、不合入、不推送、不编辑共享计划 `docs/plans/023-onset-full-map.md`）
- **Reviewed At**: 2026-12-29

## 1. 冻结基线与范围核验

| 仓库 | 工作树 / 路径 | 分支 | 基线 commit | 精确 `reviewed_commit` | 工作树状态 | `git diff --check` | `specs.json` |
|---|---|---|---|---|---|---|---|
| `autustry`（共享计划） | `D:/autostack/autustry` | `main` | `cec3d2f011eb42688762605deb80540cae261603` | `4cae5fe4396a0f1232c80cce0cc8ba51fb23bb8d`（PLAN-023 `execution_done`） | 未改写 | — | — |
| `auto-ui` | `D:/autostack/.wt/autustry-023/auto-ui` | `plan-023-age-world512` | `refs/plan-delivery/plan-021-origin-master` (`4590185b4bc967b2d61d457e6b826530d90b2a54`) | `e38420bc5ab32a4c6d33c5d4e2b5f617140f6298` | clean | exit `0` | `0` |
| `autustry` | `D:/autostack/.wt/autustry-023/autustry` | `plan-023-onset-full-map` | `cec3d2f011eb42688762605deb80540cae261603` | `732b035c5eb58cc96b17ddc746790c97ba81f417` | clean（审后仅新增本文件独立 commit） | exit `0` | `0` |
| `auto-lang` | `D:/autostack/.wt/autustry-023/auto-lang` | detached `HEAD` | `7e18869d7f76c880dc0a887d02f8265f8ee996ee` | `7e18869d7f76c880dc0a887d02f8265f8ee996ee`（只读依赖） | clean | — | — |

- **语义基线**：`D:/autostack/autustry/docs/plans/023-onset-full-map.md` `plan_revision: 1` 的 §1–§8（`status: execution_done`）。
- **依赖关系**：`PLAN-021`（`4096` 图集 opt-in 与 `set_layer_visible`，基线播放器 `49BDD896281EEB726B31D1EE032B920DD31FC90B8A6050F50B723ABAE91E210F`）、`PLAN-022`（仓内 Mindustry `40da0047` GPL-3.0 原始图集与 `onset.msav` SHA-256 `9a24aece5659ca6a1bd1c537b2897e9204803ad9145ab553362e4725e3a2d3d7`）。
- **主检出隔离**：`D:/autostack/auto-ui`（`87ae2998de06f65778035d8262836eb372fa2db9`）、`D:/autostack/auto-lang`（`7e18869d7f76c880dc0a887d02f8265f8ee996ee`）、`D:/autostack/autustry`（`main`）未被本次终审改动。
- **审阅限制**：按规定未执行 `cargo build` / `cargo test`；直接复跑冻结产物目录下的预建测试可执行文件与 `test_onset.py`。`window2d::`+`studio2d::` 全量 135/135 与 `test_terrain.py` 6/6 / `test_aatls.py` / `age_boot/check.py` / `staged.py` 为 §9 记录的前序 work 证据，本次终审未重复启动窗口全套，仅针对性独立复跑 4 个预建原生测试可执行文件、9/9 `test_onset.py`、二进制 SHA-256/PE 核验、`windrest-parity/summary.json` 校验、`msav_inspect.load_grid` 核验、`py_compile` 与 Markdown 链接检查。

## 2. 预建二进制与产物完整性核验

产物根：`D:/autostack/plan-artifacts/plan-023/autustry-onset512/`

| 文件 | 大小 (B) | SHA-256 | PE 魔数 | `SizeOfStackReserve` | 与计划登记一致 |
|---|---:|---|---|---|---|
| `bin/age-2d-window.exe` | `86,650,880` | `26092A234AB3357D8B776DB91147B1CB2C116E339F0C4D3111823EA6088CEF07` | `0x20B` (PE32+) | `0x20000000` (512 MiB) | 是 |
| `bin/age-2d-studio.exe` | `104,021,504` | `F51C262EDD561B37453CB6FFD76F032A4AC47B3F9C5C66DC2132C79B99452DDC` | `0x20B` (PE32+) | `0x20000000` (512 MiB) | 是 |

- `Open-Onset-Full-Viewer.cmd` 存在且指向 `"%~dp0bin\age-2d-window.exe" --project "%~dp0projects\main\project" --window --staged-loading`。
- `projects/main/metrics.json` 实测：`size: [512, 512]`、`cells: 262144`、`floors: 15`、`overlays: 2`、`blocks: 27`（非空气）、`edge_placements: 75041`、`vents: 68`、`floor_overlays: 549`、`walls: 247532`（`large_wall_cells: 115316`）、`wall_overlays: 125`、`tall_blocks: 14`、`building_centers: 743`、`cores: 3`、`map_json_bytes: {main: 3464978, fallback: 3464978}`（远低于 `16 MiB` 上限）。

## 3. 验收标准（`AC-01`–`AC-05`）与代码证据映射

| AC | 结论 | 代码与测试证据 |
|---|---|---|
| **AC-01** | **通过** | `auto-ui` `crates/autographics-prototype/src/render2d/tilemap_v2.rs` 新增 `MAX_TILEMAP_JSON_BYTES = 16 MiB`（`tileset` 仍 4 MiB）、`MAX_TILEMAP_GRID_CELLS = 1024 * 1024`、`TileLayerGridDoc`、`TileLayerRleDoc`/`TileRleRun`（`[tile_id, count]` 或 `[tile_id, count, rot90]`），拒绝 `count=0`、`rot90>3`、运行溢出与超限网格；JSON 载入结束执行 `map.dirty_chunks.clear()` 实现按视口懒分块（`set_tile` 仍标脏重烘）。本次独立复跑 `plan196_tilemap_v2` 4/4、`plan021_atlas_4096` 2/2、`plan023_tilemap_rle_rot90` 2/2（含 `assert_eq!(renderer.rebuilt_chunks, 2)` 远小于 1024 总分块）全通过。 |
| **AC-02** | **通过** | 核查 `auto-ui` `crates/autographics-prototype/src/renderer/sprite.rs` diff：`pub struct SpriteCmd` 与 `SpritePipeline::render_with` 签名为 100% 原样保留；新增 `SpriteQuad`、`From<&SpriteCmd> for SpriteQuad` 与 `render_quads_with`，实例缓冲步长 48→64 字节（`rot_pad: vec4<f32>`），WGSL 按 `u32(s.rot_pad.x + 0.5) & 3u` 执行 0/90/180/270° 逆时针旋转。`window2d/{browse.rs, script_cmd.rs}` 新增 `focus_browse_camera` 与 `camera_focus|<x>|<y>`，校验有限数、保留 `cam.width`/`cam.height` 并调用 `clamp`。本次独立复跑 `lazy_512x512_rle_and_gpu_rot90_orientations`（TL 四色互异）及 `window2d::tests::camera_focus_centers_and_clamps_preserving_zoom` 1/1 全通过。 |
| **AC-03** | **通过** | `tools/msav_inspect.py` 新增 `Grid.building_meta: dict[int, tuple[int, int]]`（`size >= 7` 时写入 `(payload[5] & 0x7F, payload[6])`），保留 `core_teams` 兼容；独立运行 `msav_inspect.load_grid` 校验 `onset.msav` 实得 `building_meta=743`、`core_teams={55060: 1, 101151: 3, 147749: 3}`（Sharded `(276, 107)` rot=0，Malis `(287, 197)` rot=2、`(293, 288)` rot=0）。`examples/onset/build.py` 按 `16×16` 分块将 2048×2048 `shadow_map.png`/`dark_map.png` 切片为 `64×64` px 子矩形瓦片（仅输出非空分块），避免整图放在 `(0,0)` 被分块剔除。`test_onset.py` 9/9 独立复跑全通过，单项外层 wall `<= 8.1660s`（严格 `<= 10.000s`）。 |
| **AC-04** | **通过** | `bases_jump`、`layers_ground`、`layers_top`（`deep_wall_px: [238, 20]`）、`pack_to_2048`、`pack_to_4096`、`camera` 独立复跑全通过；`01`、`03`、`04`、`05` 四张截图目视核验通过（见第 6 节）；`Open-Onset-Full-Viewer.cmd` 存在且路径正确；实窗 `staged.py --external-project` `PASS`（`4.8997s`，`ready@4296246us`，引述 §9 work 证据）。 |
| **AC-05** | **通过** | 核验 `windrest-parity/summary.json`：`captures_match: true`、`captures: 6`、`state_diffs: {}`、`gpu_max: 32768`、`new_seconds: 8.5357`、`base_seconds: 8.5652`、`new_player_sha256` 精确匹配 `bin/age-2d-window.exe`、`base_player_sha256` 精确匹配 PLAN-021 `49BDD896281EEB726B31D1EE032B920DD31FC90B8A6050F50B723ABAE91E210F`。独立核验 `py_compile`（4/4）、Markdown 相对链接（6 文件、0 断链）、两仓 `git diff --check` exit `0`、`specs.json` 为 `0`。 |

## 4. 规范增量（`SD-01`–`SD-04`）核对

- **SD-01 · `docs/designs/autustry-game.md`**：已准确登记 `examples/onset/` 512×512 完整静态复刻、`Grid.building_meta`（保留 `core_teams`）、15 地表、2 矿石、8 静态墙、2 水晶、`743` 中心、3 核心、`shadow_map.png`/`dark_map.png` 2048×2048 分块切片、8 组开关与 3 基地书签；与实际代码一致（见第 7 节建筑类型数微调说明）。
- **SD-02 · `docs/designs/age-2d-runtime.md`**：已登记 `MAX_TILEMAP_JSON_BYTES = 16 MiB`、`MAX_TILEMAP_GRID_CELLS = 1,048,576`、`grid`/`rle` 与 `from_doc` 后懒分块；与 `tilemap_v2.rs` 一致。
- **SD-03 · `docs/designs/age-2d-runtime.md`**：已登记 `SpriteCmd` 不变、`SpriteQuad`/`render_quads_with`（64 B 步长）与 `TileCellV2.rot90`；与 `sprite.rs`/`tilemap_v2.rs` 一致。
- **SD-04 · `docs/designs/age-2d-runtime.md`**：已登记 `focus_browse_camera` 与 `camera_focus|<x>|<y>`；与 `browse.rs`/`script_cmd.rs` 一致。
- **文档更新声明**：`README.md`、`docs/roadmaps/age-2d-runtime.md`、`docs/roadmaps/autustry.md`、`examples/onset/README.md` 均已更新且无断链，未写 `specs.json`。

## 5. 本次独立复跑实测结果与耗时

### 5.1 预建 AGE 原生测试（顺序执行）

| 可执行文件 / 过滤器 | 结果 | 内层耗时 | 外层 wall |
|---|---|---:|---:|
| `plan196_tilemap_v2-8ed5b024cc9d2478.exe` | 4/4 passed | `0.38s` | `0.6435s` |
| `plan021_atlas_4096-e06f3cd7572e96da.exe` | 2/2 passed | `2.06s` | `2.1541s` |
| `plan023_tilemap_rle_rot90-ee03e1a35d2dc485.exe` | 2/2 passed | `0.46s` | `0.6040s` |
| `autographics_auto_driver-d10d8acd56009dc7.exe camera_focus_centers_and_clamps_preserving_zoom` | 1/1 passed（190 filtered out） | `0.21s` | `0.2809s` |

> 注：首次以 `--exact` 传入裸函数名过滤得到 `0 passed; 191 filtered out`，去掉 `--exact` 后正确命中 `window2d::tests::camera_focus_centers_and_clamps_preserving_zoom` 并实跑通过。

### 5.2 `tests/inspection/test_onset.py` 9/9（顺序执行，无 `--shots`）

| Case | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | 外层 `wall_s` | 退出码 | 关键观测 |
|---|---:|---:|---:|---:|---:|---:|---|
| `manifest` | `0.06669` | `0.04884` | `0.000236` | `0.115766` | `0.1529` | `0` | SHA-256、262,144 格、743 中心、2048×2048 阴影/暗化图 |
| `full_4096` | `0.065455` | `6.225838` | `0.001148` | `6.292441` | `6.3329` | `0` | `gpu_max_texture_dimension_2d: 32768`, `injected_limit: 4096` |
| `full_2048` | `0.06796` | `5.809239` | `0.000997` | `5.878196` | `5.9236` | `0` | `gpu_max_texture_dimension_2d: 32768`, `injected_limit: 2048` |
| `bases_jump` | `0.067176` | `7.035153` | `0.001755` | `7.104083` | `7.1467` | `0` | `bases_verified: 3` |
| `layers_ground` | `0.068179` | `8.056911` | `0.002297` | `8.127388` | `8.1660` | `0` | `layer_checks: 5` |
| `layers_top` | `0.06239` | `7.764446` | `0.002046` | `7.828882` | `7.8650` | `0` | `layer_checks: 3`, `deep_wall_px: [238, 20]` |
| `pack_to_2048` | `0.062372` | `6.270141` | `0.001048` | `6.33356` | `6.3708` | `0` | `4096->2048`, `kept_layer_state_across_warp: true` |
| `pack_to_4096` | `0.06239` | `5.812214` | `0.001057` | `5.875661` | `5.9141` | `0` | `2048->4096`, `kept_layer_state_across_warp: true` |
| `camera` | `0.061783` | `7.457922` | `0.00186` | `7.521565` | `7.5601` | `0` | `camera_reset: [265.8, 397.7, 22.4, 12.599999]` |

全部 9 项内层与外层 wall 时间均严格 `<= 10.000s`（最大外层 wall `8.1660s`）。

### 5.3 其他核验与引述的前序证据

- **本次独立核验**：`py_compile` 4/4（`tools/msav_inspect.py`、`examples/onset/rules.py`、`examples/onset/build.py`、`tests/inspection/test_onset.py`）通过；Markdown 相对链接 6 文件、0 断链；`msav_inspect.load_grid` 实测 `building_meta=743`、`core_teams={55060: 1, 101151: 3, 147749: 3}`；`windrest-parity/summary.json` 校验通过。
- **前序 work 证据（§9，未重跑）**：`window2d::`+`studio2d::` 135/135；`test_terrain.py` 6/6（最大 `layers` `8.9186s`）；`test_aatls.py` `0.6906s`；`age_boot/check.py` `2.601s`；`staged.py --external-project`（Onset `4.8997s` / WindRest `3.8739s`）。

## 6. 截图目视核验结论

**结论：通过。** 逐一检视 4 张冻结截图：

- `screenshots/01_player_core_4096.png`：原版 Mindustry 贴图清晰；中央为 Sharded 金黄色 `core-bastion`，右侧可见 `ore-wall-beryllium` 墙矿与深层墙体暗化，右上可见 3×3 喷口；左侧图层/基地/切包面板与底部状态栏 `The Onset 512x512 / Main 4096 / Player Core (Sharded) File (276, 107) AGE (277, 404)` 排版整洁无重叠。
- `screenshots/03_malis_base1.png`：中央为 Malis 紫红色 `core-bastion`（周围可见 `core-zone-edge` 金黄齿边）；南北与东西向 `duct` 及拐角旋转方向准确，右上可见 `turbine-condenser` 与 `reinforced-conduit` 连接；顶部 2×2 大墙及 1×1 墙群带有明显深层暗化梯度；底部状态栏精确对应 `File (287, 197) AGE (288, 314)`。
- `screenshots/04_malis_base2.png`：中央为第二座 Malis 紫红色 `core-bastion`，周边多方向 `duct`、`duct-router`、`duct-bridge` 连接与旋转准确清晰；底部状态栏精确对应 `File (293, 288) AGE (294, 223)`。
- `screenshots/05_base1_no_darkness.png`：左侧 `Darkness` 按钮处于关闭高亮态（无绿点），对比 `03_malis_base1.png`，顶部与左下墙体内部暗化梯度完全移除，其余图层与建筑保持不变。

## 7. 非阻断说明（Non-blocking Notes）

1. **基线建筑中心数笔误校正**：PLAN-023 原文 §0/§4/§7 记载 `676` 个建筑中心；`assets/maps/erekir/onset.msav` 实测 `Grid.building_meta` 为 **`743`** 个中心（§9 已作校正），与 PLAN-010 及 `test_onset.py` 断言一致。
2. **建筑类型计数口径细化**：`metrics.json` 的 `buildings_by_type` 含 **17** 个键（16 类可交互/设施建筑 + `world-processor`: 5）；与 8 种静态墙、2 种高耸水晶合计为 `27` 种非空气方块（含 `air` 为 `28`）。文档中沿用“16 类预设建筑 / 743 中心”系未单列 `world-processor`，可在后续 `T-07` 交付报告或文档微调时统一注明为“17 类（含 `world-processor`）”。
3. **`test_onset.py` 用例拆分（7 → 9）**：原规划 7 项中的 `layers` 与 `pack_switch` 拆分为 `layers_ground`+`layers_top` 与 `pack_to_2048`+`pack_to_4096`，保持 100% 覆盖且全部 9 项严格 `<= 10.000s`。
4. **文档小差异留待 `T-07` 观察**：`docs/plans/023-onset-full-map.md` §2 提及 `window2d/{script_cmd.rs, mod.rs}`，实际实现置于 `window2d/{script_cmd.rs, browse.rs}`（职责更内聚，无功能缺陷）。
5. **`test_grid.py` 环境限制**：如 §9 所述，本仓仅收录 `onset.msav`，不包含 `aegis.msav`，因此 `test_grid.py` 不适用于本仓完整执行；已通过直接 `msav_inspect.load_grid` 对 `onset.msav` 独立校验替代。

## 8. 冻结文档增量与待闭环门禁

- **冻结文档增量**：`auto-ui` 提交 `e38420bc5ab32a4c6d33c5d4e2b5f617140f6298`（仅代码与测试，8 文件）；`autustry` 提交 `732b035c5eb58cc96b17ddc746790c97ba81f417`（代码、测试及 `README.md`、`docs/designs/{age-2d-runtime,autustry-game}.md`、`docs/roadmaps/{age-2d-runtime,autustry}.md`、`examples/onset/README.md`，共 11 文件）。本次终审仅新增本文件 `docs/reviews/023-onset-full-map.md`（documentation-only commit）。
- **待闭环门禁（`T-07 merge`）**：按计划授权边界停在 `status: reviewed`，不合入 `main`/`master`、不推送远端、不清理工作树；留待用户审阅后另行授权 `T-07` 合入、发布报告、归档与工作树清理。
