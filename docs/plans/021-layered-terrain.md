---
plan_id: PLAN-021
status: executing
feature_name: layered-terrain
author: [antigravity]
created_at: 2026-12-29
updated_at: 2026-12-29
plan_revision: 1
current_step: 0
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

- [ ] T-01 work · 依赖无 · Java/Arc 分层地形走读、`tests/inspection/TerrainOracle.java` 与 `docs/reports/java-terrain-rendering.md`。V01、AC-02。
- [ ] T-02 work · 依赖无 · AGE 2D 最小扩展（`png.rs`、`assets/mod.rs`、`tileset.rs`、`tilemap_v2.rs`、`sprite.rs`、`window2d/`）及原生测试 `plan021_atlas_4096.rs` / `window2d::tests`。V02、AC-01、AC-03。
- [ ] T-03 work · 依赖 T-01 · `examples/terrain/`（`rules.py`、`textures.py`、`terrain.at`、`build.py`、`README.md`）。V01、V03、AC-02、AC-03、AC-04。
- [ ] T-04 work · 依赖 T-02、T-03 · `tests/inspection/test_terrain.py`、实窗截图与 `Open-Terrain-Viewer.cmd`。V03、V04、AC-02、AC-03、AC-04。
- [ ] T-05 work · 依赖 T-02、T-04 · 既有回归与 WindRest Haven 隔离兼容性回归、文档更新（设计/路线/README）与两仓工作树提交。V05、V06、AC-05。
- [ ] T-06 review · 依赖 T-05 · 独立终审 AC-01 至 AC-05、SD-01 至 SD-03，出具 `docs/reviews/021-layered-terrain.md`。
- [ ] T-07 merge · 留待后续授权合入与清理，本轮不合入、不推送。

## 9. 复审记录

2026-12-29 · stage: new · PLAN-021 r1 · outcome: pass · next: work。用户授权从最新主线制定并执行 PLAN-021，允许扩展 AGE 通用能力，保留所有并行修改，修改 AGE 后完整执行 WindRest Haven 兼容性回归。语义基线为本计划首次提交 §1 至 §8。

## 10. 待澄清事项

无阻断。若实测本机 GPU `max_texture_dimension_2d < 4096` 或 `auto-ui origin/master` 与 `auto-lang 7e18869d7f` 存在不可直接编译的接口冲突，则暂停并回到规划阶段决策。
