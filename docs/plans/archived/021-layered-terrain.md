---
plan_id: PLAN-021
status: archived
delivered: true
feature_name: layered-terrain
author: [antigravity]
created_at: 2026-12-29
updated_at: 2026-12-29
plan_revision: 1
current_step: 7
total_steps: 7
depends_on: [PLAN-019, PLAN-020]
affects: [autustry, auto-ui]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-021 · 可浏览的分层地形渲染与 4096/2048 整页图集验证

## 0. 变更摘要

在 PLAN-019（文件格序与玩家核心定位）和 PLAN-020（主备图集索引绑定与 UV 诊断）的基础上，于同一可浏览 AGE 2D 坐标窗口中验证 4096/2048 整页图集上传、真实 GPU 纹理上限校验与报告、Auto 运行时按层开关以及分层地形合成（地表变体、边缘混合、喷口、阴影、岩壁与 2×2 大墙、墙矿覆盖层、核心建筑与队标/推进器）。使用 100% 原创程序生成 RGBA8 测试纹理，不引入原版受保护素材。

## 1. 目标

建立可复跑、可交互、可逐层抓帧检查的 Autustry 分层地形渲染验证入口，同时只做最小、通用、向后兼容的 AGE 2D 引擎扩展，验证其在真实桌面 GPU 上的整页上传、透明边沿、跨页采样、分层顺序与浏览相机行为，并完成 WindRest Haven 隔离兼容性回归与独立终审。

## 2. 架构方案

遵循 SourcePorting 分层：
- **上层 Autustry（`examples/terrain/`）**：`rules.py` 复用 `tools/msav_inspect.py` 与 `examples/survey/chart.py` 读取 The Onset 玩家核心 36×22 格数据并按 Java/Arc 确定性随机规则计算变体、边缘、喷口、大墙、矿石、投影与核心组件；`textures.py` 生成 100% 原创的 4096×4096 双页主包与 2048×2048 双页备包 RGBA8 测试纹理；`terrain.at` 持有包选择（`client_atlas(limit)`）、7 组图层布尔状态与点格检查逻辑，通过 `set_layer_visible` 和 `try_warp_zone` 驱动宿主。
- **底层 AGE 2D（`auto-ui`）**：保持默认 2048 限制不变，新增 opt-in `TileSetV2.max_atlas_edge`（至多 4096、解码 64 MiB）、`SpriteStore::get_or_upload_with` 真实 GPU `max_texture_dimension_2d` 校验、`Game2dReport.gpu_max_texture_dimension_2d` 观测字段，以及 `window2d` 脚本命令 `set_layer_visible|<layer_name_or_index>|<bool>`。其余相机、跨页渲染、透明混合与 UI 全部复用既有 AGE 2D。

## 3. 技术栈

Windows x64，Python 3.14 + Pillow，JDK 17（仅用于独立 `TerrainOracle.java` 对照本地 Arc `2f367c89`），Auto，Rust / wgpu dev/debug 增量构建的 AGE 2D 播放器。

## 4. 需求分析与背景调查

- 主线起点：`D:/autostack/autustry` `main` `57b981a6d764ff0d183434285bea0c4833467076`；`D:/autostack/auto-lang` `master` `7e18869d7f76c880dc0a887d02f8265f8ee996ee`（主检出保留 9 项并行状态不动）；`D:/autostack/auto-ui` `origin/master` `96fa0d27b24f7e8576779241d3edcab74831af14`（主检出保留 626 项并行状态不动）。
- 关联文档：`docs/reports/013-020-integration.md`、`docs/plans/archived/019-msav-survey.md`、`docs/plans/archived/020-atlas-binding.md`、`docs/reviews/020-atlas-binding.md`、`docs/designs/autustry-game.md`、`docs/designs/age-2d-runtime.md`、`docs/roadmaps/autustry.md`、`docs/reports/java-atlas-loading.md`。
- 本机只读参考：`E:/github/Mindustry` 与 `E:/autustry-010-check/Mindustry`（均为 `40da0047`），`arc-core`（`2f367c89`）。The Onset 玩家核心参考格 `(276, 107)` ↔ AGE 视觉中心 `(277, 404)`；坐标窗口 X 259–294、Y 97–118（36×22 = 792 格）。
- 实测既有缺口：`png.rs` 的 `MAX_SIDE` 与 `tileset.rs` 的 `MAX_TILESET_ATLAS_EDGE` 均为 2048，阻断 4096 整页上传；`SpriteStore::get_or_upload_with` 未显式校验 `device.limits().max_texture_dimension_2d`；`Game2dReport` 未暴露真实 GPU 纹理上限；`window2d` 脚本命令未暴露 `TileMapV2::set_layer_visible`。
- 授权范围：在独立工作树本地提交，完成后保持 `reviewed`（待合入状态），不合入 `main`/`master`、不推送远端、不触碰主检出并行修改、不关闭既有 019/020 演示窗口。

## 5. 详细设计

### 规范增量

- **SD-01 · `docs/designs/autustry-game.md`**：在资源与图层验证章节登记 PLAN-021 独立入口 `examples/terrain/`，说明 7 组逻辑渲染层（`floor`、`edges`、`vents`、`shadows`、`walls`、`overlays`、`buildings`）与 11 个有序 tilemap 子层的归属、原创测试纹理隔离原则及 Java/Arc `RandomXS128` 确定性对照边界。关联 `AC-02`、`AC-03`、`AC-04`。
- **SD-02 · `docs/designs/age-2d-runtime.md`**：新增可选 `TileSetV2.max_atlas_edge`（默认 2048 不变，显式允许 `1..=4096` 与 64 MiB 解码上限），`decode_png_bytes_with_max_side` / `preflight_with_max_side`，`SpriteStore::get_or_upload_with` 的真实 GPU `max_texture_dimension_2d` 检查，以及 `Game2dReport.gpu_max_texture_dimension_2d`（与注入测试上限分离）。关联 `AC-01`、`AC-02`。
- **SD-03 · `docs/designs/age-2d-runtime.md`**：新增 `window2d` 脚本命令 `set_layer_visible|<layer_name_or_index>|<bool>`，复用 `TileMapV2::set_layer_visible`，按图层名优先、数字索引回退，未知图层安全忽略。关联 `AC-03`、`AC-04`。

### 另行声明的文档更新

落地或审定后同步更新 `docs/roadmaps/autustry.md`、`docs/roadmaps/age-2d-runtime.md`、`README.md` 与新增 `docs/reports/java-terrain-rendering.md`、`examples/terrain/README.md`。不写 `specs.json`。

## 6. 测试设计

以下初始均为**未执行**；work 执行并记录，review 独立复跑与核验。全部新增用例使用预备项目与预建 dev 二进制，测试体内禁止隐式编译，单项含 setup/cleanup 严格 `<= 10.000s`。

- **V01 · Java/Arc 确定性规则对照 (`TerrainOracle.java` + `manifest`)**：对照 `arc-core` 的 `Mathf.randomSeed(Point2.pack(x, y), 0, max)` 与 `Mathf.randomSeed(Point2.pack(rx, ry))` 验证 792 格变体索引与 2×2 大墙结果逐格一致；核对原创测试纹理 SHA-256 与原版图集零重叠、4096/2048 尺寸与原点/远角裁切矩形。
- **V02 · AGE 2D 原生测试 (`plan196_tilemap_v2`, `plan021_atlas_4096`, `window2d::`, `studio2d::`)**：默认 tileset 仍拒绝 4096，`max_atlas_edge: 4096` 接受 4096×4096、拒绝 4097/0；真实 GPU 上传 4096×4096 并校验原点 `[0,0,128,128]` 与远角 `[3968,3968,128,128]` 及半透明混合无渗色；`set_layer_visible` 按名/按索引开关并安全忽略未知层；`gpu_max_texture_dimension_2d` 报告实测 GPU 上限。
- **V03 · 整页图集与切包回放 (`atlas_4096`, `atlas_2048`, `pack_switch`)**：区分实测 GPU 上限与注入 `--limit`；验证 4096/2048 跨页采样、原点/远角裁切、透明边沿；验证先关 `buildings` 层后切换备包/主包仍保留隐藏状态。
- **V04 · 逐层渲染与相机交互 (`layers`, `camera`, `live`)**：固定相机逐层抓帧与像素区分断言（地表变体、边缘混合、3×3 喷口、阴影位于地面之上/建筑之下、2×2 大墙、墙矿覆盖层、核心本体与队标/推进器）；中键平移、指针锚定缩放、左键点格坐标读数、复位恢复；实窗启动加载报告 `ready` 并保存实际运行截图到 `D:/autostack/plan-artifacts/plan-021/autustry-terrain/screenshots/`。
- **V05 · 既有回归与 WindRest Haven 兼容性回归**：使用新构建 dev `age-2d-window.exe` / `age-2d-studio.exe` 运行 `tests/age_boot/check.py`、`staged.py` 关键用例、`tests/client/world_probe.py`、`tests/inspection/test_survey.py`、`tests/inspection/test_atlas.py`，并在隔离临时副本执行 WindRest Haven 兼容性回归（含 `staged.py --external-project` 与 `tools/verify_*.py`），如实保留原始失败并与旧播放器基线对照。
- **V06 · 文档、语法、链接、Git 状态与独立终审**：检查 Markdown 链接、`py_compile`、`git diff --check`、工作树隔离及无原版素材入库。

## 7. 验收标准

- **AC-01 · V01、V02**：默认 2048 行为完全向后兼容；显式 `max_atlas_edge: 4096` 可真实解码、GPU 上传并准确渲染 4096×4096 整页纹理；`SpriteStore` 校验真实 GPU 上限，`Game2dReport` 独立报告 `gpu_max_texture_dimension_2d`。
- **AC-02 · V01、V03**：`rules.py` 的 792 格变体与 2×2 大墙结果与 `TerrainOracle.java`（Arc `2f367c89`）逐格一致；主 4096 / 备 2048 双页原创纹理与原版零重叠；跨页、原点、远角、透明边沿均通过像素断言。
- **AC-03 · V02、V03、V04**：`set_layer_visible` 可在 Auto 运行时独立开关全部 7 组逻辑层（11 个子层），切包后状态保留；固定相机逐层抓帧证明所有层级顺序与混合正确。
- **AC-04 · V04**：可浏览相机支持中键平移、指针锚定滚轮缩放、左键点格显示文件/AGE 坐标与层信息、核心居中复位；提供一键启动脚本与实际运行截图。
- **AC-05 · V05、V06**：全部新增用例 `<= 10.000s`、无隐式构建；既有回归及 WindRest Haven 隔离兼容性回归结果如实完整记录且无本轮引入的新回归；独立复审出具终审 `pass`。

## 8. 执行步骤

共享计划单写：`D:/autostack/autustry/docs/plans/021-layered-terrain.md`。
实现工作树：`D:/autostack/.wt/autustry-021/autustry`（分支 `plan-021-layered-terrain`）、`D:/autostack/.wt/autustry-021/auto-ui`（分支 `plan-021-age-terrain`）、`D:/autostack/.wt/autustry-021/auto-lang`（分离只读 `7e18869d7f76c880dc0a887d02f8265f8ee996ee`）。
证据与隔离构建根：`D:/autostack/plan-artifacts/plan-021/autustry-terrain/`。

- [x] T-01 work · 依赖无 · Java/Arc 分层地形走读、`tests/inspection/TerrainOracle.java` 与 `docs/reports/java-terrain-rendering.md`。V01、AC-02。
- [x] T-02 work · 依赖无 · AGE 2D 最小扩展（`png.rs`、`assets/mod.rs`、`tileset.rs`、`tilemap_v2.rs`、`sprite.rs`、`window2d/`）及原生测试 `plan021_atlas_4096.rs` / `window2d::tests`。V02、AC-01、AC-03。
- [x] T-03 work · 依赖 T-01 · `examples/terrain/`（`rules.py`、`textures.py`、`terrain.at`、`build.py`、`README.md`）。V01、V03、AC-02、AC-03、AC-04。
- [x] T-04 work · 依赖 T-02、T-03 · `tests/inspection/test_terrain.py`、实窗截图与 `Open-Terrain-Viewer.cmd`。V03、V04、AC-02、AC-03、AC-04。
- [x] T-05 work · 依赖 T-02、T-04 · 既有回归与 WindRest Haven 隔离兼容性回归、文档更新（设计/路线/README）与两仓工作树提交。V05、V06、AC-05。
- [x] T-06 review · 依赖 T-05 · 独立终审 AC-01 至 AC-05、SD-01 至 SD-03，出具 `docs/reviews/021-layered-terrain.md`。
- [x] T-07 merge · 已按授权合入本地主线、出具交付报告并归档，未推送远端。

## 9. 复审记录

2026-12-29 · stage: new · PLAN-021 r1 · outcome: pass · next: work。用户授权从最新主线制定并执行 PLAN-021，允许扩展 AGE 通用能力，保留所有并行修改，修改 AGE 后完整执行 WindRest Haven 兼容性回归。语义基线为本计划首次提交 `ec8e7354517e68536df423d62c7d1b5026a94cb1` §1 至 §8。

### 2026-12-29 · stage: work · PLAN-021 r1

- **工作树与提交**
  - Autustry：`D:/autostack/.wt/autustry-021/autustry`，分支 `plan-021-layered-terrain`，基线 `57b981a6d764ff0d183434285bea0c4833467076` → 提交 `899be7500f55e1297eee0e0f4d5bc44678cac05e`（13 文件，+1521/-1）。
  - auto-ui：`D:/autostack/.wt/autustry-021/auto-ui`，分支 `plan-021-age-terrain`，基线 `origin/master` `96fa0d27b24f7e8576779241d3edcab74831af14` → 提交 `4590185b4bc967b2d61d457e6b826530d90b2a54`（11 文件，+375/-20）。
  - auto-lang（只读分离依赖）：`D:/autostack/.wt/autustry-021/auto-lang` @ `7e18869d7f76c880dc0a887d02f8265f8ee996ee`。
  - 主检出 `auto-lang`（9 项并行改动）、`auto-ui`（626 项并行改动）与 `age-examples` 均未触碰；未关闭既有 019/020 演示窗口。
- **构建产物（隔离 `CARGO_TARGET_DIR=D:/autostack/plan-artifacts/plan-021/autustry-terrain/target`，dev/debug 增量）**
  - `age-2d-window.exe` SHA-256：`49BDD896281EEB726B31D1EE032B920DD31FC90B8A6050F50B723ABAE91E210F`
  - `age-2d-studio.exe` SHA-256：`F1E63799D42DAF16ECAC2685A327838E07D0A0D1DE693B7BEEF077FC0DB02396`
  - 基线复跑（PLAN-020 dev 播放器 `3AC9A23D…`）：`test_grid` 1.637s、`test_aatls` 0.677s、`test_atlas manifest` 0.141s、`test_atlas main` 5.093s，均通过。
- **V01 · Java/Arc 确定性对照**
  - `TerrainOracle.java`（JDK 17 + `arc-core 2f367c89`）：792 格 SHA-256 `887f282b63a782e21b22f6e995d621a1f3ff7ebf18cdfa150a4fc0e8b1e842eb`。
  - `examples/terrain/rules.py` `ArcRand` 逐格一致：`MATCH: True`。
  - 统计：792 格、792 地面变体、275 边缘放置（`edge_0`: 0, `edge_1`: 14, `edge_2`: 261）、1 个 3×3 喷口中心 `(289,116)`、81 阴影格、65 岩墙格（21 格属 2×2 大墙）、6 墙铍矿格、1 个 4×4 核心建筑（12 个有序 `TileLayerV2` 子层，含拆分的 `bldg_thruster1` / `bldg_thruster2`）。
- **V02 · AGE 2D 原生测试（预建二进制，无隐式编译）**
  - `plan196_tilemap_v2`：4/4 通过，0.77s（外层 0.963s）。默认 2048 拒绝 4096 保持不变。
  - `plan021_atlas_4096`（新增 2 项）：2/2 通过，1.92s（外层 2.114s），真实 GPU 4096×4096 上传、原点 `[0,0,128,128]` / 远角 `[3968,3968,128,128]` 采样、透明边沿零红渗色。
  - `window2d::tests::set_layer_visible_toggles_named_and_indexed_layers_and_reports_gpu_limit`（新增 1 项）：通过，0.32s（外层 0.728s）。
  - `window2d::` + `studio2d::` 全组：134/134 通过，31.53s（外层 31.640s）。
- **V03 / V04 · `test_terrain.py` 与实窗截图（无并发构建，每项 <= 10.000s）**
  - `manifest`：0.097s 通过（`prep` 0.076 / `checks` 0.022 / `cleanup` 0.000），与原版图集 SHA-256 零重叠。
  - `atlas_4096`：4.914s 通过（`gpu_max_texture_dimension_2d: 32768`，注入 `--limit: 4096`）。
  - `atlas_2048`：4.359s 通过（`gpu_max_texture_dimension_2d: 32768`，注入 `--limit: 2048`）。
  - `pack_switch`：6.765s 通过（`kept_layer_state_across_warp: true`）。
  - `layers`：8.560s 通过（`layer_checks: 7`）。
  - `camera`：7.110s 通过（点选 `(290, 105)` 更新 `File (290, 105)   AGE (290, 406) / floor=yellow-stone1 / ore-wall-beryllium1`，指针锚定缩放、中键平移、复位 `[259.5, 394.15625, 35.0, 19.6875]`）。
  - 实窗 `--window --staged-loading`：`outcome: "ready"`，`[1440, 900]`，原 HWND 复用，`WM_CLOSE` 正常退出，4.214s（`live-loading.json`）。
  - 截图目录：`D:/autostack/plan-artifacts/plan-021/autustry-terrain/screenshots/`（`01_all_4096.png`..`11_camera_panned.png`）；一键入口：`D:/autostack/plan-artifacts/plan-021/autustry-terrain/Open-Terrain-Viewer.cmd`。
- **V05 · 既有回归与 WindRest Haven 隔离兼容性回归**
  - 既有 Autustry 回归（`run_regress.py`，58s）：**27/27 通过**（`boot:check*` 4/4、`staged:*` 6/6、`client:build` + `world:*` 6/6、`survey:*` 4/4、`atlas:*` 7/7）。
  - 冻结 7 区 WindRest Haven 样本（`plan-008/autustry-menu/seven`）：`staged.py --external-project` 新 3.931s / 基线 4.019s 均通过；`wind-desktop` 新 3.844s 通过；**37 动作 7 区无窗回放 6/6 帧 SHA-256 逐字节一致**（新 7.601s / 基线 7.538s，`state diffs: {}`）。
  - 在研 `age-examples/games/windrest-haven` 隔离副本（`windrest-iso/`）：14 个带 `--runtime` 的验证脚本与 `staged.py --external-project` 在新播放器与基线播放器（`3AC9A23D…`）上均报完全相同的未知字段 schema 拒绝（`equipment_catalog`, `loot_tables`, `affix_pool` 等，因在研项目依赖主检出未提交扩展）；`verify_meadow_defense.py` 双方均缺 `--out`（rc=2）；3 个无 `--runtime` 标志跳过。**未发现本轮 AGE 改动引入的新回归。**
- **V06 · 语法/链接检查**：`py_compile` 通过，`git diff --check` 通过，195 条 Markdown 相对链接 0 断裂。
- **过程修正留档**：修复 Auto 跨行 `+` 语法、将 792 分支 `lookup_cell` 拆分为 22 个按行函数避免 16 MiB MIR 所有权预算溢出、修复 `kv.coord` 含 `,404;` 与行分发子串碰撞、拆分 `bldg_thruster1/2` 消除同格覆盖、将 `player.atlas` 改为透明 `blank.png`、调整阴影探针至 `(278.95, 405.95)` 并优化左侧竖栏与底部状态栏间距。首轮并发编译时的 3 项超时及所有初跑诊断记录保留于会话日志。

stage: work · outcome: execution_done · next: review。T-01 至 T-05 完成。保留 T-06 独立终审与 T-07 后续授权合入。

### 2026-12-29 · stage: review · PLAN-021 r1

review_scope: final · outcome: pass · next: merge。独立审查者 `538eec38-94e3-43ef-8240-74b95ce641bb` 未参与实现。正式复审报告位于开发树 `docs/reviews/021-layered-terrain.md`（纯文档提交 `8d5a5f7df86435c879ca3426c3dd32cbeeec9008`，受审实现保持 `autustry` `899be7500f55e1297eee0e0f4d5bc44678cac05e`、`auto-ui` `4590185b4bc967b2d61d457e6b826530d90b2a54`）。批准计划语义摘要 `06152f1f73273623aed4502fd062d835ad273585b786e6056bd73e6a55dfd87a` 核对一致。

- 独立复跑：`plan196_tilemap_v2` 4/4（内 0.30s / 外 0.384s）；`plan021_atlas_4096` 2/2（0.069s、1.917s）；`set_layer_visible_toggles_named_and_indexed_layers_and_reports_gpu_limit`（0.323s）；`test_terrain.py` 6/6（`manifest` 0.183s、`atlas_4096` 4.805s、`atlas_2048` 4.509s、`pack_switch` 7.051s、`layers` 8.419s、`camera` 7.458s），全部 `<= 10.000s`，无隐式构建。
- `ArcRand` 与 `terrain-oracle.txt`（`887f282b…`）一致；`py_compile` 4/4、Markdown 相对链接 195/195 通过；`01_all_4096.png`、`03_switch_2048_no_bldg.png`、`05_floor_edges.png`、`09_picked_ore.png` 目视核验通过；`autustry-regress.json` 27/27、`windrest-parity` 6/6 SHA-256 一致（`state diffs: {}`）、`live-loading.json` `ready` 均已核对。
- 非阻断说明：`auto-ui` `window2d/tests.rs:5170` 文件尾多 1 个空行（合入时可顺手清理）；`buildings` 因防止同格覆盖拆为 4 个子层，实际总子层为 12（7 组逻辑开关）；`extra_atlases` 仍维持默认 2048 解码。
- T-06 通过，`status: reviewed`。T-07 留待后续授权合入与清理；本次未合入、未推送、未触碰主检出并行修改。

### 2026-12-29 · stage: merge · PLAN-021 r1

- **checkpoints**
  - `prepared`：复核 `status: reviewed`、终审 `outcome: pass`（[独立终审](../../reviews/021-layered-terrain.md)）、语义基线 `06152f1f…` 与三棵干净工作树一致；将预建 dev 二进制拷入 `D:/autostack/plan-artifacts/plan-021/autustry-terrain/bin/` 并校验 SHA-256（`age-2d-window.exe` `49BDD896…`、`age-2d-studio.exe` `F1E63799…`），更新 `Open-Terrain-Viewer.cmd`。记录 `auto-lang` 主检出 9 项并行 WIP。
  - `landed`（Autustry `main`）：`plan-021-layered-terrain` 变基至 `aa3d66a1`，`git range-diff` 完全等价（`899be750` → `e74786cd`、`8d5a5f7d` → `0599f18c`），`git diff --check` 返回 `0`，`git merge --ff-only` 快进 `main` 至 `0599f18c4db5febb143c5ff63fcdc0b774fd764d`。变基后在 `main` 上顺序复跑 `py_compile` 与 `test_terrain.py` 全 6 项通过（均 `<= 10.000s`）：`manifest` 0.100090s（外 0.1369s）、`atlas_4096` 4.501310s（外 4.5337s）、`atlas_2048` 4.096070s（外 4.1317s）、`pack_switch` 5.727802s（外 5.7621s）、`layers` 6.855044s（外 6.8932s）、`camera` 5.799339s（外 5.8349s）。
  - `landed`（`auto-ui`）：`refs/plan-delivery/plan-021-origin-master` 锚定审定提交 `4590185b4bc967b2d61d457e6b826530d90b2a54`（未推送）。基于本地 `master` `42a3350c34177de234754bf7b2f6093d19fed013` 拣选生成 `87ae2998de06f65778035d8262836eb372fa2db9`（tree `47673f8a6676f55336266fcc2216483b9d7fe912`），`range-diff` 完全等价（`4590185b4 = 87ae2998d`），11 个改动文件 blob 与 `crates/autographics-prototype` 树（`fc9e647a90e381fefbe61558cee955a069beb9a7`）逐字节一致。经 `protected_ff.py` 完成受保护快进：89 个非重叠修改文件 SHA-256 不变、68,041 个未跟踪路径一致、暂存区为空；5 个重叠 WIP 文件三方合并保留原 CRLF/LF 并通过逆向合并逐字节校验（`reverse_exact: true`）。
  - `canonical_verified`：核验 `docs/designs/autustry-game.md`（`6d4ef8ac…`）、`docs/designs/age-2d-runtime.md`（`9c52c085…`）、`docs/roadmaps/age-2d-runtime.md`（`d36c6427…`）、`docs/reports/java-terrain-rendering.md`（`c76b9e27…`）、`docs/reviews/021-layered-terrain.md`（`e86ac9f0…`）、`examples/terrain/README.md`（`e3b61e3a…`）、`README.md`（`3e6488fb…`）；`specs.json` 数量为 `0`。
  - `archived`：出具[交付报告](../../reports/021-layered-terrain.md)，更新 `docs/roadmaps/autustry.md` 状态为已交付，计划 `git mv` 归档至 `docs/plans/archived/021-layered-terrain.md`，`status: archived`、`delivered: true`、`current_step: 7`、T-07 完成。未推送远端。
  - `cleaned`：三棵工作树（`autustry`、`auto-ui`、`auto-lang`）与空目录 `D:/autostack/.wt/autustry-021` 经 `wt-guard.ps1` 逐一确认 `clean` 后移除，删除本地分支 `plan-021-layered-terrain`、`plan-021-age-local` 与 `plan-021-age-terrain`（保留待发布引用 `refs/plan-delivery/plan-021-origin-master` → `4590185b4bc967b2d61d457e6b826530d90b2a54`）。产物目录经 `wt-guard.ps1` 确认 `clean` 后清理 `target/`、`windrest-iso/`、`reg-scratch/`、`baseline/`、`wip-backup/`、`windrest-parity/` 非摘要文件及临时脚本与日志，共删除 17,099 个文件（19,274,736,778 字节 / 17.951 GiB）；保留 45 个文件（197,081,077 字节 / 187.951 MiB：`bin/`、`projects/`、`screenshots/`、`Open-Terrain-Viewer.cmd` 及 JSON 摘要回执）并在 `D:/autostack/plan-artifacts/.retention/policy.json` 登记 `autustry-021` 具名持有。清理后复跑 `test_terrain.py --case manifest` 通过（`0.07833s`）。归档提交 `377195c5f5c170931ab105e7111d93ee2c2d1783`。

## 10. 待澄清事项

无阻断。若实测本机 GPU `max_texture_dimension_2d < 4096` 或 `auto-ui origin/master` 与 `auto-lang 7e18869d7f` 存在不可直接编译的接口冲突，则暂停并回到规划阶段决策。
