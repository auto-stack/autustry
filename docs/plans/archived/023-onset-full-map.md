---
plan_id: PLAN-023
status: archived
feature_name: onset-full-map
author: [antigravity]
created_at: 2026-12-29
updated_at: 2026-12-29
plan_revision: 1
current_step: 7
total_steps: 7
depends_on: [PLAN-021, PLAN-022]
affects: [autustry, auto-ui]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-023 · Stage A：The Onset 512×512 全图完整静态复刻与 AGE 大图支持

## 0. 变更摘要

按用户确认的 Stage A–E 路线，启动 **Stage A（PLAN-023）**：将第一关 **The Onset** 从 PLAN-022 的核心周边 36×22（792 格）扩展到完整 **512×512（262,144 格）**静态复刻，覆盖全部 15 种地表、2 种矿石、8 种静态墙、2 种高耸水晶、16 类预设建筑（676 个建筑中心，含 1 座玩家 Sharded 核心与 2 座敌方 Malis 基地）、墙体深层暗化（`World.getWallDarkness` `darkRadius = 4`）、双线性外阴影与 3 个基地快速跳转书签；并在 AGE 2D 底层做最小、通用、向后兼容的扩展（紧凑 `grid`/`rle` 地图格式与按视口懒构建分块、`rot90` 90° 四方向旋转、`camera_focus` 脚本命令）。

## 1. 目标

在同一个可浏览 AGE 2D 桌面窗口中流畅渲染完整的 The Onset 512×512 原版贴图地图（主包 4096 / 备包 2048 均可切换），准确呈现 3 座基地（Sharded 与 Malis）、朝向旋转的传送带/钻机/炮塔、水晶装饰及阴影/深层暗化层级，并完成既有回归与 WindRest Haven 兼容性回归及独立终审。

## 2. 架构方案

- **底层 AGE 2D（`auto-ui`）**：
  - `renderer/sprite.rs`：保持 `SpriteCmd` 结构 100% 不变，新增 `SpriteQuad`（含 `rot90: u8`）与 `SpritePipeline::render_quads_with`，在 WGSL 顶点着色器支持 0/90/180/270° 逆时针旋转（+Y 向下屏幕空间）。
  - `render2d/tilemap_v2.rs`：新增 `MAX_TILEMAP_JSON_BYTES = 16 MiB`（`tileset` 仍 4 MiB）与 `MAX_TILEMAP_GRID_CELLS = 1024 * 1024`，在 `age.tilemap/2` 中支持可选紧凑 `grid` 与 `rle`（`[tile_id, count]` 或 `[tile_id, count, rot90]`），JSON 载入结束后清空 `dirty_chunks` 以实现按视口**懒构建**分块（运行时 `set_tile` 仍保留即时标脏重烘）。
  - `window2d/{script_cmd.rs, mod.rs}`：新增 `camera_focus|<x>|<y>` 命令，在 `browse_camera` 模式下按当前缩放比例将镜头中心移至 `(x, y)` 并裁剪到 `camera_bounds`。
- **上层 Autustry（`tools/msav_inspect.py` + `examples/onset/`）**：
  - `tools/msav_inspect.py`：在 `Grid` 中补充 `building_meta: dict[int, tuple[int, int]]`（记录所有 `size >= 7` 建筑中心的 `(rotation, team)`，保留 `core_teams` 兼容）。
  - `examples/onset/`：`rules.py` 按 `Blocks.java` 精确注册顺序计算 15 种地表变体与混合组、8 种静态墙与 2×2 大墙、2 种矿石、2 种水晶（本体与阴影）、16 类建筑（含 `duct`/`reinforced-conduit` 连接位掩码与 `rot90`）、全图双线性 `shadow_map.png` 与 BFS 深层暗化 `dark_map.png`（各 2048×2048）；`build.py` 以紧凑 `grid`/`rle` 导出 512×512 地图；`onset.at` 提供 8 组图层开关、3 个基地书签和主备切包。

## 3. 技术栈

Windows x64，Python 3.14 + Pillow，Auto，Rust / wgpu dev/debug 增量构建的 AGE 2D 播放器。

## 4. 需求分析与背景调查

- 主线起点：`D:/autostack/autustry` `main` `61c49917a7461a3a56fe468e0dcc2bd35b4111b0`（PLAN-022 已合入并归档）；`D:/autostack/auto-ui` `refs/plan-delivery/plan-021-origin-master` `4590185b4bc967b2d61d457e6b826530d90b2a54`；`D:/autostack/auto-lang` 只读 `7e18869d7f76c880dc0a887d02f8265f8ee996ee`。
- `assets/maps/erekir/onset.msav` 实测盘点：512×512（262,144 格）；15 种地表、3 种覆盖（含 `air`、`ore-tungsten` 549、`ore-wall-beryllium` 125）、28 种方块（含 `air`、8 种静态墙、2 种水晶、16 类预设建筑共 676 个中心）。三座核心：Sharded `(276, 107)` rot=0、Malis `(287, 197)` rot=2、Malis `(293, 288)` rot=0。
- `sprites.aatls` 页引用：主包 4096 仅用 `sprites.png` + `sprites2.png`；备包 2048 使用 `sprites2.png` + `sprites3.png` + `sprites4.png` + `sprites5.png`。
- 授权范围：在 3 棵独立工作树开发与提交，完成 `T-06` 独立终审后停在 `status: reviewed`；不合入 `main`/`master`、不推送远端、不触碰主检出并行 WIP、不关闭既有 019/020 窗口、不修改 019–022 产物目录、不写 `specs.json`。

## 5. 详细设计

### 规范增量

- **SD-01 · `docs/designs/autustry-game.md`**：登记 `examples/onset/` 完整 512×512 The Onset 静态浏览器（15 种地表、2 种矿石、8 种静态墙、2 种高耸水晶、16 类建筑 / 676 中心、1 Sharded + 2 Malis 核心、`msav_inspect.py` 的 `Grid.building_meta`、`shadow_map.png` + `dark_map.png`、8 组图层开关与 3 基地书签）。关联 `AC-03`、`AC-04`。
- **SD-02 · `docs/designs/age-2d-runtime.md`**：新增 `age.tilemap/2` 可选紧凑 `grid`（`origin`、`width`、`height`、`tiles`）与 `rle`（`origin`、`width`、`height`、`runs`：`[tile_id, count]` 或 `[tile_id, count, rot90]`），`MAX_TILEMAP_JSON_BYTES = 16 MiB`（`tileset` 仍 4 MiB），`MAX_TILEMAP_GRID_CELLS = 1024 * 1024`，JSON 载入后清空 `dirty_chunks` 以按视口懒构建可见分块（不改变运行时 `set_tile` 语义）。关联 `AC-01`、`AC-03`。
- **SD-03 · `docs/designs/age-2d-runtime.md`**：新增 `TileCellV2.rot90` / `TileCellDoc.rot90`（`0..=3`，默认 `0`）与 `SpriteQuad` / `SpritePipeline::render_quads_with` 支持 90° 四方向逆时针旋转；保持 `SpriteCmd` 结构不变以确保 100% 源码向后兼容。关联 `AC-02`、`AC-03`。
- **SD-04 · `docs/designs/age-2d-runtime.md`**：新增 `window2d` 脚本命令 `camera_focus|<x>|<y>`，在 `browse_camera` 模式下将视口居中到 `(x, y)` 并裁剪至 `camera_bounds`，保留当前缩放比例。关联 `AC-02`、`AC-04`。

### 另行声明的文档更新

同步更新 `docs/roadmaps/autustry.md`、`docs/roadmaps/age-2d-runtime.md`、`README.md` 与新增 `examples/onset/README.md`。不写 `specs.json`。

## 6. 测试设计

以下初始均为**未执行**；work 执行并记录，review 独立复跑与核验。全部 `test_onset.py` 用例使用预备项目与预建 dev 二进制，禁止隐式编译，单项严格 `<= 10.000s`。

- **V01 · AGE 2D 原生测试 (`plan196_tilemap_v2`, `plan021_atlas_4096`, `plan023_tilemap_rle_rot90`, `window2d::`+`studio2d::`)**：验证默认 `SpriteCmd` 与现有测试 100% 兼容；验证 `grid`/`rle` 解析与越界/`count=0`/`rot90=4`/超限拒绝；验证 512×512 RLE 载入只构建视口内分块（`rebuilt_chunks` 远小于总分块）；验证 GPU 渲染 4 个 `rot90` 方向像素互异；验证 `camera_focus` 居中、裁剪与保留缩放。
- **V02 · 512×512 全图与 3 基地交互 (`tests/inspection/test_onset.py`)**：7 项（`manifest`、`full_4096`、`full_2048`、`bases_jump`、`layers`、`pack_switch`、`camera`），核验 262,144 格统计、未改字节的原版 PNG SHA-256、2048×2048 `shadow_map.png`/`dark_map.png`、3 座核心（Sharded 金黄与 Malis 紫红）跳转定位、8 组开关（含 `Darkness` 暗化墙体内部）、主备切包保留开关状态与相机复位；单项 `<= 10.000s`。
- **V03 · 实窗与截图目视核验**：实窗 `--window --staged-loading` 报告 `outcome: "ready"`，提供 `Open-Onset-Full-Viewer.cmd`；目视检查 `01_player_core_4096.png`、`02_player_core_2048.png`、`03_malis_base1.png`、`04_malis_base2.png`、`05_base1_no_darkness.png`、`08_base1_zoomed.png`。
- **V04 · 既有回归、WindRest Haven 兼容性与独立终审**：用新构建 `age-2d-window.exe` 跑 `test_terrain.py` 6/6、`test_aatls.py`、`test_grid.py`、`tests/age_boot/check.py` 及冻结 7 区 WindRest Haven 6/6 逐字节 SHA-256 对照（vs PLAN-021 基线 `49BDD896…`）与 `staged.py --external-project`；检查 `py_compile`、Markdown 链接、`git diff --check`；`T-06` 独立终审出具 `pass`。

## 7. 验收标准

- **AC-01 · V01**：`age.tilemap/2` 支持可选 `grid`/`rle`、`MAX_TILEMAP_JSON_BYTES = 16 MiB` 与 JSON 载入懒分块构建；`plan196_tilemap_v2` 4/4 与 `plan021_atlas_4096` 2/2 保持通过。
- **AC-02 · V01**：`SpriteCmd` 不变，`SpriteQuad` / `TileCellV2.rot90` 四方向 GPU 旋转通过；`camera_focus|<x>|<y>` 在 `browse_camera` 下精确居中、裁剪并保留缩放。
- **AC-03 · V02**：`msav_inspect.py` 正确提取 `building_meta`（676 中心）；`examples/onset/` 渲染完整 512×512 The Onset（15 地表、2 矿石、8 静态墙、2 水晶、16 类建筑、阴影与深层暗化），`test_onset.py` 7/7 通过且单项 `<= 10.000s`。
- **AC-04 · V02、V03**：三座核心与两座 Malis 基地跳转准确、视觉经目视核验清晰准确（旋转传送带/炮塔/钻机/暗化/状态栏无误），实窗 `ready`，提供一键启动脚本。
- **AC-05 · V04**：既有回归及冻结 7 区 WindRest Haven 6/6 帧 SHA-256 与基线完全一致（`state_diffs: {}`）；文档/语法/链接/`git diff --check` 通过；独立终审 `pass`。

## 8. 执行步骤

共享计划单写：`D:/autostack/autustry/docs/plans/023-onset-full-map.md`。
工作树：`D:/autostack/.wt/autustry-023/autustry`（`plan-023-onset-full-map`）、`D:/autostack/.wt/autustry-023/auto-ui`（`plan-023-age-world512`，基线 `refs/plan-delivery/plan-021-origin-master`）、`D:/autostack/.wt/autustry-023/auto-lang`（分离只读 `7e18869d7f76c880dc0a887d02f8265f8ee996ee`）。
产物根：`D:/autostack/plan-artifacts/plan-023/autustry-onset512/`。

- [x] T-01 work · 依赖无 · AGE 2D 扩展（`sprite.rs`、`tilemap_v2.rs`、`window2d/`、`plan023_tilemap_rle_rot90.rs`），构建 dev `age-2d-window.exe`/`age-2d-studio.exe` 并运行原生测试。V01、AC-01、AC-02。
- [x] T-02 work · 依赖无 · 扩展 `tools/msav_inspect.py`（`building_meta`）并创建 `examples/onset/`（`rules.py`、`build.py`、`onset.at`、`README.md`）。AC-03。
- [x] T-03 work · 依赖 T-01、T-02 · 创建 `tests/inspection/test_onset.py`，构建 512×512 主/备项目，跑通 9/9（拆分 `layers` 与 `pack_switch` 保持全覆盖且单项 `<= 10.000s`）、实窗 `ready`、截图目视核验与 `Open-Onset-Full-Viewer.cmd`。V02、V03、AC-03、AC-04。
- [x] T-04 work · 依赖 T-01、T-03 · 执行既有 Autustry 回归与冻结 7 区 WindRest Haven 6/6 逐字节兼容性回归。V04、AC-05。
- [x] T-05 work · 依赖 T-04 · 更新设计/路线/README 文档，检查语法/链接/`git diff --check`，两仓工作树提交并置 `execution_done`。V04、AC-05。
- [x] T-06 review · 依赖 T-05 · 独立终审 AC-01–AC-05、SD-01–SD-04，提交 `docs/reviews/023-onset-full-map.md` 并置 `reviewed`。
- [x] T-07 merge · 用户审阅满意后已授权执行本地主线合入、归档与受保护清理（未推送远端）。

## 9. 复审记录

2026-12-29 · stage: new · PLAN-023 r1 · outcome: pass · next: work。用户确认按 Stage A–E 路线推进并授权先执行 Stage A（The Onset 512×512 全图完整静态复刻）。语义基线为本计划首次提交的 §1 至 §8。

2026-12-29 · stage: work · PLAN-023 r1 · outcome: execution_done · next: review（T-06 独立终审）。
- **工作树提交**：`auto-ui` `plan-023-age-world512` `e38420bc5ab32a4c6d33c5d4e2b5f617140f6298`（基线 `refs/plan-delivery/plan-021-origin-master` `4590185b4bc967b2d61d457e6b826530d90b2a54`）；`autustry` `plan-023-onset-full-map` `732b035c5eb58cc96b17ddc746790c97ba81f417`（基线 `cec3d2f011eb42688762605deb80540cae261603`）。
- **预建二进制（均含 512 MiB `SizeOfStackReserve`）**：`age-2d-window.exe` SHA-256 `26092A234AB3357D8B776DB91147B1CB2C116E339F0C4D3111823EA6088CEF07`；`age-2d-studio.exe` SHA-256 `F51C262EDD561B37453CB6FFD76F032A4AC47B3F9C5C66DC2132C79B99452DDC`。
- **事实校正与实现备注**：(1) `assets/maps/erekir/onset.msav` 实测 `Grid.building_meta` 中心数为 **743**（与 PLAN-010 核验数一致，§0/§4/§7 原写 `676` 系笔误，保持基线原文不动并于此处注明）；(2) `shadow_map.png` 与 `dark_map.png` 保持单张 2048×2048 PNG，在 `build.py` 中按 `TileMapV2` `16×16` 分块切分为 `64×64` px 子矩形瓦片（仅输出非空分块），避免单张整图放在 `(0, 0)` 被分块裁剪跳过；(3) `test_onset.py` 将 `layers` 拆分为 `layers_ground`+`layers_top`、`pack_switch` 拆分为 `pack_to_2048`+`pack_to_4096`，共 **9/9** 项保持 100% 覆盖且单项严格 `<= 10.000s`。
- **V01 AGE 原生测试**：`plan196_tilemap_v2` 4/4（`0.38s`）、`plan021_atlas_4096` 2/2（`3.05s`）、`plan023_tilemap_rle_rot90` 2/2（`0.48s`）、`camera_focus_centers_and_clamps_preserving_zoom` 1/1（`window2d::`+`studio2d::` 前一轮 135/135）。
- **V02 `test_onset.py` 9/9（预备项目 + 预建 dev 播放器，外层秒）**：`manifest` `0.1775s`、`full_4096` `6.3174s`、`full_2048` `5.9347s`、`bases_jump` `7.1311s`、`layers_ground` `8.2021s`、`layers_top` `8.2504s`（`deep_wall_px: [238, 20]`）、`pack_to_2048` `6.6201s`、`pack_to_4096` `6.3581s`、`camera` `7.3395s`。紧凑 RLE 地图 `map_4096.tilemap.json` = `3,464,978` B，图块集 `tileset_4096.json` = `721,245` B。
- **V03 实窗与截图**：`tests/age_boot/staged.py --external-project` 于 512×512 Onset `PASS`（`4.8997s`，`ready@4296246us`）；已目视检查 `01_player_core_4096.png`、`02_player_core_2048.png`、`03_malis_base1.png`、`04_malis_base2.png`、`05_base1_no_darkness.png`、`06_core_floor_edges.png`、`07_switch_2048_no_bldg.png`、`08_base1_zoomed.png`，阴影、深层暗化、`core-zone-edge` 与 `duct` 旋转均准确；启动脚本 `D:/autostack/plan-artifacts/plan-023/autustry-onset512/Open-Onset-Full-Viewer.cmd`。
- **V04 回归与卫生检查**：`test_terrain.py` 6/6（`manifest` `0.1979s`、`atlas_4096` `6.2811s`、`atlas_2048` `4.9347s`、`pack_switch` `7.4933s`、`layers` 单跑 `8.9186s`、`camera` `7.7304s`）；`test_aatls.py` `0.6906s`、`age_boot/check.py` `2.601s`、`onset.msav` `building_meta` 校验 `743` 中心（`test_grid.py` 需完整 `erekir/` 含 `aegis.msav`，本仓仅收 `onset.msav`）；冻结 7 区 WindRest Haven 6/6 帧 SHA-256 与 PLAN-021 基线 `49BDD896…` 完全一致（`state_diffs: {}`，新 `8.5357s` / 基线 `8.5652s`，`windrest-parity/summary.json`）且 `staged.py` `PASS`（`3.8739s`）。`py_compile`、Markdown 相对链接（0 断链）、两仓 `git diff --check` 通过，`specs.json` 为 0。

2026-12-29 · stage: review · PLAN-023 r1 · `review_scope: final` · outcome: `pass` · next: `T-07` merge（待用户授权，本轮不合入、不推送）。
- **独立终审文档**：`D:/autostack/.wt/autustry-023/autustry/docs/reviews/023-onset-full-map.md`（仅文档提交 `46cc9eaefd7380649b72c45b35dafa2dcd9ad145` on `plan-023-onset-full-map`；受审实现 `auto-ui` `e38420bc5ab32a4c6d33c5d4e2b5f617140f6298`、`autustry` `732b035c5eb58cc96b17ddc746790c97ba81f417`）。
- **独立复跑**：4 个预建 AGE 原生测试全过（`plan196_tilemap_v2` 4/4 `0.6435s`、`plan021_atlas_4096` 2/2 `2.1541s`、`plan023_tilemap_rle_rot90` 2/2 `0.6040s`、`camera_focus_centers_and_clamps_preserving_zoom` 1/1 `0.2809s`）；`test_onset.py` 9/9 无 `--shots` 全部通过（外层 `0.1529s`–`8.1660s <= 10.000s`）；目视抽检 `01_player_core_4096.png`、`03_malis_base1.png`、`04_malis_base2.png`、`05_base1_no_darkness.png` 均 `PASS`；核验 `windrest-parity/summary.json` 6/6 一致（`state_diffs: {}`）与 `Open-Onset-Full-Viewer.cmd`；两仓 `git diff --check` 退出 `0`、`specs.json` 为 `0`。
- **非阻断备注**：(1) §0/§4/§7 原写 `676` 中心，实测为 `743`；(2) `buildings_by_type` 实含 17 项（16 类常规建筑 + 5 个 `world-processor`），`T-07` 文档收口时可顺带注明；(3) `test_onset.py` 拆分 7→9 项保持全覆盖且单项 `<= 10.000s`；(4) `camera_focus` 实落 `window2d/{script_cmd.rs, browse.rs}`。

2026-12-29 · stage: merge · PLAN-023 r1 · outcome: landed_and_archived · next: guarded cleanup。详见 [交付报告](../../reports/023-onset-full-map.md) 与 [独立终审](../../reviews/023-onset-full-map.md)。
- **Autustry `main` 变基与快进**：`732b035` → `608177ce`（实现）、`46cc9ea` → `38b8b765`（终审），`range-diff` 完全等价。
- **`auto-ui` 本地 `master` 受保护快进**：`origin/master` 轨道锚定 `refs/plan-delivery/plan-023-origin-master` → `e38420bc5`；本地 `master` `87ae2998d` → `0dfc6d233`（8/8 blob 完全一致，3/3 重叠 WIP 文件逆向合并逐字节一致，91 个非重叠 WIP 文件与 546 个未跟踪路径未改动，未推送）。
- **合入后 `main` 复跑**：`py_compile` 4/4；`test_onset.py` 9/9 全部通过（外层 `0.1794s`–`6.1346s <= 10.000s`）。

2026-12-29 · stage: merge · checkpoint: cleaned · PLAN-023 r1 · outcome: pass。3 棵工作树经 `wt-guard.ps1` 检查均为 clean，已移除 3 棵工作树、2 条本地分支（`plan-023-onset-full-map`、`plan-023-age-world512`）、空目录 `.wt/autustry-023` 及 `target/` 下 `7,903` 个构建缓存文件（`12,197,080,581` B / `11.359 GiB`，D 盘可用 `16.73 GB`）。保留 `44` 个自包含演示与核验文件（`228,186,590` B / `217.616 MiB`），已登记 `plan-artifacts/.retention/policy.json`（`id: autustry-023`，`archived (held)`）。

## 10. 待澄清事项

无阻断。若 `auto-ui` 构建受依赖漂移阻断或 512×512 地图加载/任一用例超过 `10.000s`，则暂停并回到规划阶段决策。
