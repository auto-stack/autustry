---
plan_id: PLAN-022
status: archived
delivered: true
feature_name: mindustry-assets-terrain
author: [antigravity]
created_at: 2026-12-29
updated_at: 2026-12-29
plan_revision: 1
current_step: 7
total_steps: 7
depends_on: [PLAN-020, PLAN-021]
affects: [autustry]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-022 · 导入 Mindustry 原始 GPL-3.0 素材并默认渲染原版分层地形贴图

## 0. 变更摘要

在 PLAN-021（可浏览分层地形渲染与 4096/2048 整页图集验证）的基础上，按用户明确授权将同属 `GPL-3.0` 协议的 Mindustry `40da0047` 已编译图集（主包 4096 + 备包 2048）与 `onset.msav` 正式导入仓库 `assets/` 并登记完整 SHA-256 归属表（`assets/ATTRIBUTION.md`），将 `examples/terrain/` 默认切换为直接绑定并渲染 **Mindustry 原始贴图**（保留 `--mode synthetic` 供诊断校验对照），补齐精确的 3×3 `-edge` 切分、2×2 `-large` 大墙切分、静态核心 `CoreBuild.draw()` 表现（无落地推进器）与 `BlockRenderer.drawShadows` 双线性阴影贴图（`shadow_map.png`），并复用 PLAN-021 已审 dev 播放器完成实测与截图目视核验。

## 1. 目标

让 Autustry 分层地形浏览器默认直接显示真实的 Mindustry Erekir（The Onset 核心窗口 X 259–294、Y 97–118）原始像素艺术贴图、无缝 8 向边缘混合、2×2 大墙、3×3 喷口、双线性平滑阴影、墙铍矿和 Sharded 队标核心，同时保持 `--mode synthetic` 原创测试纹理模式向后兼容，零改动 AGE 2D / Rust 引擎。

## 2. 架构方案

- **仓库资产层（`assets/`）**：字节级复制 Mindustry `40da0047` 编译产物（`assets/sprites/` 主 4096 包 4 页 + `sprites.aatls`、`assets/sprites/fallback/` 备 2048 包 8 页 + `sprites.aatls`、`assets/maps/erekir/onset.msav`），以 `assets/ATTRIBUTION.md` 记录上游版本、GPL-3.0 协议与全部 15 个文件的 SHA-256。
- **构建与规则层（`examples/terrain/build.py` + `terrain.at`）**：默认 `--mode mindustry` 且默认读取仓内 `assets/`（零 `--repo` 参数即可构建）；通过 `tools/aatls.py::load_atlas` 直接读取真实 AATLS `rect`（`tile_px: 32`），对 `*-edge`（96×96）做 3×3 子矩形切分，对 `*-large`（64×64）做 2×2 子矩形切分，用 `Pillow` 生成匹配 `BlockRenderer.drawShadows`（含 1 格边界填充、`alpha = 0.71`、双线性缩放裁剪）的 `shadow_map.png`（1152×704），并仅按引用原样拷入实际用到的 PNG 页（主包 `sprites.png` + `sprites2.png`，备包 `sprites3.png` + `sprites5.png`）。静态核心不发射落地推进器（`bldg_thruster1/2` 置空）。保留 `--mode synthetic` 完全兼容 PLAN-021。
- **底层引擎（零改动）**：直接复用 PLAN-021 已合入且独立终审的 `D:/autostack/plan-artifacts/plan-021/autustry-terrain/bin/age-2d-window.exe`（SHA-256 `49BDD896281EEB726B31D1EE032B920DD31FC90B8A6050F50B723ABAE91E210F`）。

## 3. 技术栈

Windows x64，Python 3.14 + Pillow，Auto，复用 PLAN-021 预建 dev `age-2d-window.exe`（wgpu / AGE 2D）。

## 4. 需求分析与背景调查

- 主线起点：`D:/autostack/autustry` `main` `aca825787c15d8c78d7611d82d5678433f0d1ece`（PLAN-021 已合入并归档）。
- 上游来源与协议：`E:/autustry-010-check/Mindustry/core/assets/`（Mindustry `40da0047`，`GNU GPL v3.0`，与本仓 [LICENSE](../../../LICENSE) `GPL-3.0-only` 兼容；用户已明确确认可直接拷贝 Mindustry 素材入库）。
- 实测核对的关键 AATLS 区域：主包 4 页 / 5200 区域（`sprites.png` 4096×4096、`sprites2.png` 2048×2048、`sprites3.png` 4096×2048、`sprites4.png` 2048×2048）；备包 8 页 / 5200 区域（均 2048×2048）。所涉 6 个渲染页均为 RGBA PNG，可直接被 AGE 2D 解码上传；`yellow-stone-edge`（96×96）3×3 alpha 分布验证 `col = 1 - dx`、`row = 1 + dy` 与 `Floor.edges[1-dx][2-(1-dy)]` 一致；`core-bastion` / `core-bastion-team-sharded` 为 128×128，无 `core-bastion-shadow`（阴影来自 `BlockRenderer.drawShadows` 全图 FBO + 双线性过滤）；落地推进器仅在 `thrusterTime > 0` 绘制，静止状态不绘制。
- 关联文档：`docs/plans/archived/021-layered-terrain.md`、`docs/reports/021-layered-terrain.md`、`docs/reports/java-terrain-rendering.md`、`docs/reports/java-atlas-loading.md`、`docs/designs/autustry-game.md`、`docs/roadmaps/autustry.md`、`examples/terrain/README.md`、`README.md`。
- 授权范围：在独立工作树 `D:/autostack/.wt/autustry-022/autustry`（分支 `plan-022-mindustry-assets`）实施与提交，完成 `T-06` 独立终审后停在 `status: reviewed`，不合入 `main`、不推送远端、不改动 `auto-ui` / `auto-lang` / `age-examples`、不关闭既有 019/020 窗口、不修改 019/020/021 产物目录、不写 `specs.json`。

## 5. 详细设计

### 规范增量

- **SD-01 · `docs/designs/autustry-game.md`**：更新资源来源与分层地形渲染契约，登记仓库内置的 GPL-3.0 Mindustry 编译素材（`assets/sprites/`、`assets/maps/erekir/onset.msav`、`assets/ATTRIBUTION.md`）以及 `examples/terrain/` 默认 `--mode mindustry` 渲染模式（保留 `--mode synthetic` 用于诊断对照），明确 AATLS 3×3 `-edge` / 2×2 `-large` 子矩形切分、静止核心表现（`core-bastion` + `core-bastion-team-sharded`）及双线性 `shadow_map.png` 阴影实现。关联 `AC-01`、`AC-02`、`AC-03`、`AC-04`。

### 另行声明的文档更新

同步更新 `docs/roadmaps/autustry.md`（登记 `PLAN-022 验证中`）、`examples/terrain/README.md`、`README.md` 与新增 `assets/ATTRIBUTION.md`。不写 `specs.json`。

## 6. 测试设计

以下初始均为**未执行**；work 执行并记录，review 独立复跑与核验。全部 `test_terrain.py` 用例使用预备项目与预建 `age-2d-window.exe`，禁止隐式编译，单项严格 `<= 10.000s`。

- **V01 · 资产导入与 AATLS 校验 (`manifest` + `tools/aatls.py`)**：核对 `assets/` 全部 15 个文件与 `E:/autustry-010-check/Mindustry/core/assets/` 字节 SHA-256 完全一致，`assets/ATTRIBUTION.md` 完整记录协议与摘要；两套 `sprites.aatls` 经 `load_atlas` 校验通过（各 5200 区域）；`mindustry` 项目嵌入的 `sprites.png` / `sprites2.png`（主）与 `sprites3.png` / `sprites5.png`（备）与源页 SHA-256 逐字节相等，`max_atlas_edge` 主 4096 / 备缺省；`synthetic` 模式保持原有零重叠校验。
- **V02 · 双模式渲染与交互 (`test_terrain.py`)**：在默认 `--mode mindustry` 下运行全部 6 项（`manifest`、`atlas_4096`、`atlas_2048`、`pack_switch`、`layers`、`camera`），并在 `--mode synthetic` 下复跑全部 6 项，均须通过且单项严格 `<= 10.000s`，独立上报 `gpu_max_texture_dimension_2d >= 4096`。
- **V03 · 实窗与截图目视核验**：捕获 Mindustry 真实贴图截图 `01_all_4096.png`..`11_camera_panned.png` 至 `D:/autostack/plan-artifacts/plan-022/autustry-mindustry-terrain/screenshots/`，目视抽检至少 5 张关键截图（边缘对齐、2×2 大墙、3×3 喷口、双线性阴影、墙铍矿、核心与队标、UI 排布）；实窗 `--window --staged-loading` 报告 `outcome: "ready"`；提供 `Open-Mindustry-Terrain-Viewer.cmd`。
- **V04 · 文档、语法、回归与独立终审**：`py_compile`、`git diff --check`、Markdown 相对链接检查（0 断裂）、既有检查回归（`test_survey.py` / `test_atlas.py` 或 `test_grid.py` / `test_aatls.py`）与 `T-06` 独立终审。

## 7. 验收标准

- **AC-01 · V01**：Mindustry `40da0047` 主 4096 / 备 2048 图集与 `onset.msav` 已完整导入 `assets/`，`assets/ATTRIBUTION.md` SHA-256 完整准确，`tools/aatls.py` 校验通过（两包各 5200 区域）。
- **AC-02 · V01、V02**：`examples/terrain/build.py` 默认 `--mode mindustry` 读取仓内 `assets/`，精确绑定 AATLS `rect`（`tile_px: 32`）、3×3 `-edge`、2×2 `-large`、3×3 喷口、4×4 核心（含 Sharded 队标、无落地推进器）与 1152×704 双线性 `shadow_map.png`；保留 `--mode synthetic` 兼容。
- **AC-03 · V02**：`test_terrain.py` 在 `--mode mindustry`（6/6）与 `--mode synthetic`（6/6）均通过，单项严格 `<= 10.000s`，真实 GPU 上限与注入 `--limit` 分离报告。
- **AC-04 · V03**：真实 Mindustry 贴图截图经目视核验无翻转/错位/渗色/遮挡问题，实窗启动 `ready`，并提供一键启动脚本。
- **AC-05 · V04**：既有 Autustry 检查无回归，文档更新完整、链接 0 断裂、`py_compile` 与 `git diff --check` 通过，独立终审 `pass`。

## 8. 执行步骤

共享计划单写：`D:/autostack/autustry/docs/plans/022-mindustry-assets-terrain.md`。
实现工作树：`D:/autostack/.wt/autustry-022/autustry`（分支 `plan-022-mindustry-assets`）。
产物根：`D:/autostack/plan-artifacts/plan-022/autustry-mindustry-terrain/`。
复用播放器：`D:/autostack/plan-artifacts/plan-021/autustry-terrain/bin/age-2d-window.exe`。

- [x] T-01 work · 依赖无 · 复制 Mindustry GPL-3.0 图集（主 4096 + 备 2048）与 `onset.msav` 至 `assets/`，编写 `assets/ATTRIBUTION.md`。V01、AC-01。
- [x] T-02 work · 依赖 T-01 · 更新 `examples/terrain/build.py` 与 `terrain.at` 实现默认 `--mode mindustry` 真实 AATLS 绑定、3×3/2×2 切分与双线性 `shadow_map.png`，保留 `--mode synthetic`。V01、V02、AC-02。
- [x] T-03 work · 依赖 T-02 · 更新 `tests/inspection/test_terrain.py` 支持 `--mode {mindustry,synthetic}`，生成双模式预备项目，跑通 6+6 用例、截图目视核验与实窗启动验证。V02、V03、AC-03、AC-04。
- [x] T-04 work · 依赖 T-03 · 生成 `Open-Mindustry-Terrain-Viewer.cmd`，更新设计/路线/README 文档，执行 `py_compile`、链接检查、`git diff --check` 及既有检查回归。V04、AC-05。
- [x] T-05 work · 依赖 T-04 · 工作树提交全部改动，更新共享计划 §9 为 `execution_done`。
- [x] T-06 review · 依赖 T-05 · 独立审查者核验 `AC-01`–`AC-05` 与 `SD-01`，独立复跑 6+6 用例并目视检查真实贴图截图，提交 `docs/reviews/022-mindustry-assets-terrain.md`，更新共享计划为 `reviewed`。
- [x] T-07 merge · 已按用户授权合入本地 `main`、出具交付报告并归档，未推送远端。

## 9. 复审记录

2026-12-29 · stage: new · PLAN-022 r1 · outcome: pass · next: work。用户明确说明 Mindustry 与 Autustry 均为 GPL-3.0，允许直接拷贝 Mindustry 素材并要求使用真实原始贴图渲染多层地貌。语义基线为本计划首次提交 `d374856ba77b026c8ffcae77d2b2e596a69ddc0f` §1 至 §8。

### 2026-12-29 · stage: work · PLAN-022 r1

- **工作树与提交**：`D:/autostack/.wt/autustry-022/autustry`，分支 `plan-022-mindustry-assets`，基线 `d374856ba77b026c8ffcae77d2b2e596a69ddc0f` → 实现提交 `7eba01e3c9013ea392e63b985e6c8636a6a56daf`（23 文件，+409/-109，含 `assets/` 下 15 个 Mindustry GPL-3.0 文件与 `assets/ATTRIBUTION.md`）。零改动 `auto-ui` / `auto-lang` / `age-examples`；复用 PLAN-021 预建 `age-2d-window.exe`（`49BDD896281EEB726B31D1EE032B920DD31FC90B8A6050F50B723ABAE91E210F`）。
- **V01 · 资产与 AATLS 校验**：15 个文件字节级复制自 `E:/autustry-010-check/Mindustry/core/assets/` 并登记 SHA-256；`onset.msav` 摘要 `9a24aece5659ca6a1bd1c537b2897e9204803ad9145ab553362e4725e3a2d3d7`；`test_aatls.py --sprites assets/sprites` 通过（`0.532s`，主/备各 5,200 区域）；`test_grid.py --maps E:/github/Mindustry/core/assets/maps/erekir` 通过（`0.526s`，29 项畸形输入拦截）。
- **V02 · 双模式 `test_terrain.py` 全 12 项（修复 880px 状态栏后重建复跑，均 `<= 10.000s`）**：
  - `mindustry` 6/6：`manifest` 0.104088s（外 0.1409s）、`atlas_4096` 4.117632s（外 4.1507s，`gpu_max: 32768`, `limit: 4096`）、`atlas_2048` 3.883474s（外 3.918s，`gpu_max: 32768`, `limit: 2048`）、`pack_switch` 5.398724s（外 5.4331s）、`layers` 6.707968s（外 6.976s，`layer_checks: 7`）、`camera` 5.613280s（外 5.6485s）。
  - `synthetic` 6/6：`manifest` 0.081941s（外 0.1165s）、`atlas_4096` 4.183651s（外 4.2164s）、`atlas_2048` 3.852346s（外 3.8884s）、`pack_switch` 5.383939s（外 5.4201s）、`layers` 6.834062s（外 6.8686s）、`camera` 6.117740s（外 6.1539s）。
- **V03 · 实窗与截图目视核验**：初轮目视发现 `02_all_2048.png` / `03_switch_2048_no_bldg.png` 底部状态栏因 `Mindustry Fallback 2048` 标签略长导致换行重叠，已将状态栏加宽至 `880px` 并重建重拍复核消除。实窗 `--window --staged-loading` 报告 `outcome: "ready"`，经 `WM_CLOSE` 正常退出（`EXIT=0`，`5.528s`）。截图目录：`D:/autostack/plan-artifacts/plan-022/autustry-mindustry-terrain/screenshots/`；启动入口：`D:/autostack/plan-artifacts/plan-022/autustry-mindustry-terrain/Open-Mindustry-Terrain-Viewer.cmd`。
- **V04 · 语法/链接/洁净度**：`py_compile` 4/4 通过，160 条 Markdown 相对链接 `0` 断裂，`git diff --check` 返回 `0`，`specs.json` 数量 `0`。

stage: work · outcome: execution_done · next: review。T-01 至 T-05 完成，待 T-06 独立终审。

### 2026-12-29 · stage: review · PLAN-022 r1

review_scope: final · outcome: pass · next: merge。独立审查者 `9b831110-62a0-4426-a898-050659b3b514` 未参与实现。正式复审报告位于开发树 `docs/reviews/022-mindustry-assets-terrain.md`（纯文档提交 `3a5fa2a05f6394255899382f3b06e079ac912733`，受审实现保持 `7eba01e3c9013ea392e63b985e6c8636a6a56daf`）。批准计划语义摘要 `d4ec2ebc4c7dac826cb79c5d4c224d92a42cc66543cb879206952f0bcb90d932` 核对一致。

- **独立核验**：复用播放器 `age-2d-window.exe`（`49BDD896…`）；`assets/` 全部 15 个文件与 `E:/autustry-010-check/Mindustry/core/assets/` 及 `assets/ATTRIBUTION.md` 字节/SHA-256 完全一致；`load_atlas` 主 4 页 / 备 8 页各 5,200 区域；`yellow-stone-edge` 3×3 质心与 `shadow_map.png` 双线性衰减核对一致。
- **独立复跑（顺序无 `--shots`，12/12 通过，全部 `<= 10.000s`）**：
  - `mindustry` 6/6：`manifest` 0.096860s（外 0.134s）、`atlas_4096` 4.165008s（外 4.1985s，`gpu_max: 32768`, `limit: 4096`）、`atlas_2048` 3.950559s（外 3.9848s，`gpu_max: 32768`, `limit: 2048`）、`pack_switch` 5.296090s（外 5.329s）、`layers` 6.761654s（外 6.7953s）、`camera` 5.655924s（外 5.6915s）。
  - `synthetic` 6/6：`manifest` 0.084800s（外 0.1173s）、`atlas_4096` 4.235330s（外 4.2682s）、`atlas_2048` 3.911599s（外 3.9465s）、`pack_switch` 5.341049s（外 5.376s）、`layers` 6.462044s（外 6.4949s）、`camera` 5.621691s（外 5.6556s）。
- **目视核验**：抽检 `01_all_4096.png`、`02_all_2048.png`、`03_switch_2048_no_bldg.png`、`05_floor_edges.png`、`06_with_shadows.png`、`07_walls_ores.png`、`09_picked_ore.png`、`10_camera_zoomed.png`，原版像素艺术、8 向边缘、2×2 大墙、3×3 喷口、双线性阴影、墙铍矿、静止 Sharded 核心及单行状态栏均清晰无误。`live-loading.json` 报告 `outcome: "ready"`（`4.594s`）。
- **洁净度与非阻断说明**：`py_compile` 4/4、Markdown 相对链接 160+13 条 0 断裂、`git diff --check` exit `0`、`specs.json` 数量 `0`。非阻断文字微瑕：`docs/designs/autustry-game.md:200` 的 `原原创测试纹理路径` 可在 T-07 收尾时顺手修正。
- T-06 通过，`status: reviewed`。T-07 留待用户审阅后授权合入与清理；本次未合入、未推送。

### 2026-12-29 · stage: merge · PLAN-022 r1

- **checkpoints**
  - `prepared`：复核 `status: reviewed`、终审 `outcome: pass`（[独立终审](../../reviews/022-mindustry-assets-terrain.md)）、语义基线 `d4ec2ebc…` 与干净工作树 `plan-022-mindustry-assets`（`3a5fa2a0`）一致。
  - `landed`：`plan-022-mindustry-assets` 变基至 `main`（`24986611`），`git range-diff` 完全等价（`7eba01e` → `870b0f1`、`3a5fa2a` → `fab21c6`），`git diff --check` 返回 `0`，`git merge --ff-only` 快进 `main` 至 `fab21c6a2acc69ca3014f90c0f7b1408c120e96e`。变基后在 `main` 复跑 `py_compile` 4/4、`test_aatls.py`（`0.772984s`）与 `test_terrain.py --mode mindustry` 全 6 项通过（均 `<= 10.000s`）：`manifest` `0.116845s`、`atlas_4096` `7.097683s`、`atlas_2048` `5.249602s`、`pack_switch` `7.010853s`、`layers` `9.098733s`、`camera` `7.314231s`。
  - `canonical_verified`：核验 `docs/designs/autustry-game.md`（顺手修正 `原原创` 叠字）、`assets/ATTRIBUTION.md`、`docs/reviews/022-mindustry-assets-terrain.md`、`examples/terrain/README.md`、`README.md`；`specs.json` 数量 `0`。
  - `archived`：出具[交付报告](../../reports/022-mindustry-assets-terrain.md)，更新 `docs/roadmaps/autustry.md` 状态为已交付，计划 `git mv` 归档至 `docs/plans/archived/022-mindustry-assets-terrain.md`，`status: archived`、`delivered: true`、`current_step: 7`、T-07 完成。未推送远端。
  - `cleaned`：工作树 `D:/autostack/.wt/autustry-022/autustry` 与空目录 `D:/autostack/.wt/autustry-022` 经 `wt-guard.ps1` 确认 `clean` 后移除，删除本地分支 `plan-022-mindustry-assets`。产物目录经 `wt-guard.ps1` 确认 `clean` 后清理 `projects-synthetic/`（26 个文件 / 4,797,422 字节 / 4.575 MiB），保留 41 个文件（17,932,388 字节 / 17.102 MiB：`projects/`、`screenshots/`、`Open-Mindustry-Terrain-Viewer.cmd`、`live-loading.json`）并于 `D:/autostack/plan-artifacts/.retention/policy.json` 登记 `autustry-022` 具名持有。清理后复跑 `manifest` 通过（`0.106218s`）。同步修正本文件归档后 `../../../LICENSE` 相对链接。归档提交 `39f45ccef664b67fb016e99aeac70c4dbd90d691`。

## 10. 待澄清事项

无阻断。若实际渲染发现原版 PNG 解码/上传异常或需要 AGE 2D 引擎级着色/渲染修改，则暂停并回到规划阶段决策。
