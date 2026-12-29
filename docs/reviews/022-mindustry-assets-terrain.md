---
plan_id: PLAN-022
plan_revision: 1
review_scope: final
reviewer: Antigravity (independent final reviewer subagent)
reviewed_at: 2026-12-29
outcome: pass
approved_plan: d374856ba77b026c8ffcae77d2b2e596a69ddc0f
work_handoff: 7eba01e3c9013ea392e63b985e6c8636a6a56daf
base_commit: d374856ba77b026c8ffcae77d2b2e596a69ddc0f
reviewed_commit: 7eba01e3c9013ea392e63b985e6c8636a6a56daf
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-022 r1 · Mindustry GPL-3.0 素材导入与默认原版贴图渲染独立终审

**通过。** 15 个导入的 Mindustry `40da0047` 素材文件与本地上游及 [ATTRIBUTION.md](../../assets/ATTRIBUTION.md) 的字节数和 SHA-256 完全一致；主/备 `sprites.aatls` 经 `tools/aatls.py::load_atlas` 校验通过（分别 4 页 / 8 页、各 5,200 区域）；`examples/terrain/` 默认 `--mode mindustry` 的 3×3 `-edge`、2×2 `-large`、3×3 喷口、双线性 `shadow_map.png` 及静止 `core-bastion`（无推进器）数学与视觉均核验一致，且 `--mode synthetic` 向后兼容；`test_terrain.py` 在 `mindustry`（6/6）和 `synthetic`（6/6）共 12 项独立顺序复跑全部通过，单项严格 `<= 10.000s`（最大内层 `6.761654s`、最大外层 `6.7953s`）；关键运行截图目视核验清晰、无翻转/错位/渗色/状态栏换行重叠。未发现阻断缺陷或本轮引入的回归。

## 基线与依赖

独立审查者未参与实现，按 `auto-plan-review`（技能文件 SHA-256 `190740984be43036d887bb2523db015300aa80517506b59ea3aa1d992fcf3489`）冻结基线并复核实际变更与测试。未修改任何实现代码，未编辑共享计划 `docs/plans/022-mindustry-assets-terrain.md`，未合入、推送或改动 `auto-ui` / `auto-lang` / `age-examples` / `specs.json`。

- 共享计划：`D:/autostack/autustry/docs/plans/022-mindustry-assets-terrain.md`（当前 `main` `5a8e783`，`status: execution_done`）。批准基线 `d374856ba77b026c8ffcae77d2b2e596a69ddc0f` 与当前共享计划将任务勾选还原为空后的 `§1` 至 `§9` 标题前 UTF-8 SHA-256 同为 `d4ec2ebc4c7dac826cb79c5d4c224d92a42cc66543cb879206952f0bcb90d932`（完全一致）。
- 实现工作树：`D:/autostack/.wt/autustry-022/autustry`，分支 `plan-022-mindustry-assets`，基线 `d374856ba77b026c8ffcae77d2b2e596a69ddc0f` 为 `7eba01e3c9013ea392e63b985e6c8636a6a56daf` 的祖先（23 文件，+409/-109）。审查前工作树干净；本次仅新增并提交本评审文档。
- 仓库洁净度：工作树内 `specs.json` 数量 `0`；`git diff --check d374856b..7eba01e3` 退出码 `0`；未触碰 `auto-ui` / `auto-lang` / `age-examples`。
- 复用播放器（未重编）：`D:/autostack/plan-artifacts/plan-021/autustry-terrain/bin/age-2d-window.exe`，SHA-256 `49BDD896281EEB726B31D1EE032B920DD31FC90B8A6050F50B723ABAE91E210F`（与计划声明一致）。
- 产物根目录：`D:/autostack/plan-artifacts/plan-022/autustry-mindustry-terrain/`（含 `projects/`、`projects-synthetic/`、`screenshots/`、`live-loading.json`、`Open-Mindustry-Terrain-Viewer.cmd`）。
- 本地源对照目录：`E:/autustry-010-check/Mindustry/core/assets/`。

## 验收与规范映射

- **AC-01 · V01（`assets/` 与归属校验）通过。** 独立脚本逐一比对 `assets/` 下全部 15 个非归属文件（主包 4 PNG + `sprites.aatls`、备包 8 PNG + `sprites.aatls`、`maps/erekir/onset.msav`）与 `E:/autustry-010-check/Mindustry/core/assets/` 及 [ATTRIBUTION.md](../../assets/ATTRIBUTION.md) 清单：行数 `15`、文件数 `15`、字节数与 SHA-256 全部一致。经 `tools/aatls.py::load_atlas` 校验：主包 `sprites/sprites.aatls` 为 `4` 页 / `5200` 区域，备包 `sprites/fallback/sprites.aatls` 为 `8` 页 / `5200` 区域。
- **AC-02 · V01、V02（默认 `--mode mindustry` 与 `--mode synthetic` 兼容）通过。** 核对 [build.py](../../examples/terrain/build.py) 与 [terrain.at](../../examples/terrain/terrain.at)：默认 `--mode mindustry` 读取仓内 `assets/`（无需 `--repo`）；按 `tile_px: 32` 绑定 AATLS `rect`；`*-edge`（96×96）3×3 切分与实测 `yellow-stone-edge` alpha 质心分布一致（`(0,0)` → `(25.8,26.0)`、`(1,0)` → `(15.5,24.5)`、`(2,0)` → `(5.3,25.4)`、`(0,1)` → `(23.8,15.7)`、`(2,1)` → `(6.4,15.5)`、`(0,2)` → `(25.5,5.3)`、`(1,2)` → `(15.5,6.8)`、`(2,2)` → `(5.2,5.4)`，与 `col = 1 - dx, row = 1 + dy` 吻合）；`*-large`（64×64）2×2 切分、`yellow-stone-vent1/2`（96×96）、`core-bastion` 与 `core-bastion-team-sharded`（128×128、`size_world=[4,4]`、`anchor=[0.375,0.625]` 居中覆盖 AGE `275..278 × 402..405`）准确；静止核心 `bldg_thruster1/2` 在 `mindustry` 模式下输出 `cells = []`；`shadow_map.png`（`1152×704` RGBA）主/备 SHA-256 一致，核心中心像素 `alpha = 181`（`round(0.71 * 255)`）并向边界双线性衰减（`(278,405)` 中心 `175`、`(279,404)` 中心 `0`）。主包仅拷入 `main_sprites.png` + `main_sprites2.png` 并设 `max_atlas_edge: 4096`，备包仅拷入 `fallback_sprites3.png` + `fallback_sprites5.png` 并保持默认 2048。`--mode synthetic` 路径完整保留并复跑通过。
- **AC-03 · V02（双模式 `test_terrain.py` 全 12 项）通过。** 在无 `--shots` 标志下顺序复跑全部 6+6 用例，12/12 退出码 `0`，单项内/外层耗时全部严格 `<= 10.000s`，`gpu_max_texture_dimension_2d: 32768` 与注入 `injected_limit`（`4096` / `2048`）分离上报。
- **AC-04 · V03（截图目视与实窗入口）通过。** 核验 `live-loading.json` 为 `outcome: "ready"`（`[1200, 750]`，`ready` 事件 `elapsed_us: 4593837`），`Open-Mindustry-Terrain-Viewer.cmd` 的 `PLAYER` 与 `PROJECT` 目标均存在。目视审阅全部 6 张必检截图及 2 张补充截图，无翻转、错位、渗色或状态栏重叠。
- **AC-05 · V04（语法、链接、文档与规范增量）通过。** `py_compile` 4/4 通过；5 份新增/改动 Markdown 共 `160` 条相对链接 `0` 断裂；`git diff --check d374856b..7eba01e3` 返回 `0`；`specs.json` 数量 `0`。**SD-01** 与实际实现一致，已落入 [autustry-game.md](../designs/autustry-game.md) 与相关文档。

## 独立复跑实测

均为预建 dev `age-2d-window.exe`、无并发构建、顺序单进程执行，未传 `--shots` 以保留既有 `screenshots/`。

### [test_terrain.py](../../tests/inspection/test_terrain.py) · `--mode mindustry`（6/6）

| 用例 | 准备秒 | 检查秒 | 清理秒 | 内层合计秒 | 外层合计秒 | 关键结果 | 10 秒门槛 |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| `manifest` | 0.074536 | 0.022096 | 0.000227 | 0.09686 | 0.134 | 5200 区域与源页 SHA-256 匹配 | 通过 |
| `atlas_4096` | 0.07982 | 4.084588 | 0.0006 | 4.165008 | 4.1985 | `gpu_max: 32768`, `limit: 4096` | 通过 |
| `atlas_2048` | 0.078581 | 3.871373 | 0.000604 | 3.950559 | 3.9848 | `gpu_max: 32768`, `limit: 2048` | 通过 |
| `pack_switch` | 0.079399 | 5.21584 | 0.000851 | 5.29609 | 5.329 | `kept_layer_state_across_warp: true` | 通过 |
| `layers` | 0.077879 | 6.68191 | 0.001865 | 6.761654 | 6.7953 | `layer_checks: 7` | 通过 |
| `camera` | 0.079383 | 5.57481 | 0.001731 | 5.655924 | 5.6915 | `ore_click_px: [1134, 451]`, reset 一致 | 通过 |

### [test_terrain.py](../../tests/inspection/test_terrain.py) · `--mode synthetic`（6/6）

| 用例 | 准备秒 | 检查秒 | 清理秒 | 内层合计秒 | 外层合计秒 | 关键结果 | 10 秒门槛 |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| `manifest` | 0.076545 | 0.008053 | 0.000203 | 0.0848 | 0.1173 | 原创页与零原图重叠核验通过 | 通过 |
| `atlas_4096` | 0.079721 | 4.155071 | 0.000538 | 4.23533 | 4.2682 | `gpu_max: 32768`, `limit: 4096` | 通过 |
| `atlas_2048` | 0.076189 | 3.834869 | 0.000541 | 3.911599 | 3.9465 | `gpu_max: 32768`, `limit: 2048` | 通过 |
| `pack_switch` | 0.08014 | 5.260178 | 0.000732 | 5.341049 | 5.376 | `kept_layer_state_across_warp: true` | 通过 |
| `layers` | 0.08079 | 6.379843 | 0.001411 | 6.462044 | 6.4949 | `layer_checks: 7` | 通过 |
| `camera` | 0.07664 | 5.544086 | 0.000965 | 5.621691 | 5.6556 | `ore_click_px: [1134, 451]`, reset 一致 | 通过 |

### 视觉抽检

使用 `read_file` 独立核验 `D:/autostack/plan-artifacts/plan-022/autustry-mindustry-terrain/screenshots/` 下 6 张必检截图及 2 张补充截图：

- `01_all_4096.png`：真实 Mindustry Erekir 像素艺术渲染清晰；中央 `core-bastion` + Sharded 队标完整且无落地推进器；右下 2×2 大墙无缝拼接，墙铍矿晶体准确贴合 1×1 岩墙；顶部状态栏单行显示 `Mindustry Main 4096 (sprites.aatls) / The Onset Core (X 259-294, Y 97-118)` 无换行。
- `02_all_2048.png`：与主包 4096 视觉一致，状态栏单行完整显示 `Mindustry Fallback 2048 (fallback/sprites.aatls)`，880px 状态面板右侧留白充足、无重叠。
- `03_switch_2048_no_bldg.png`：切换至 `Fallback 2048` 后 `Buildings` 维持关闭（指示灯熄灭），`core-bastion` 隐藏并露出平滑的双线性 4×4 投影，其余图层保留。
- `05_floor_edges.png`：仅开启 `Floor` 与 `Edges`，流纹岩 / 粗糙流纹岩 / 黄石三种地表间 8 向半透明边缘自然衔接、无翻转或接缝错误。
- `06_with_shadows.png`：开启 `Vents` 与 `Shadows`，右上 3×3 `yellow-stone-vent` 喷口完整居中，核心与右侧墙边界投影呈现平滑双线性衰减。
- `09_picked_ore.png`：点选 `(290, 105)` 墙铍矿格，黄色高亮框准确包裹目标格，状态栏输出 `File (290, 105) AGE (290, 406) / floor=yellow-stone1 / ore-wall-beryllium1`。
- 补充 `07_walls_ores.png` 与 `10_camera_zoomed.png`：墙体与矿石孤立层、放大后的像素边缘与 core 细节均锐利对齐。

## 非阻断发现与审查边界

1. **文档微瑕（非阻断）**：[autustry-game.md](../designs/autustry-game.md#L200) 末句存在叠字 `原原创测试纹理路径`，可在 T-07 合入收尾时顺手修正为 `原创测试纹理路径`。
2. **审查边界**：未在本轮终审重新执行 `test_aatls.py`（work 报告 `0.532s`）与 `test_grid.py`（work 报告 `0.526s`），但已独立通过 `tools/aatls.py::load_atlas` 核验主/备两包均为 `5200` 区域且 15 个文件字节级一致；未在终审启动可见交互式 GUI 窗口（依赖 `live-loading.json` 与 8 张运行截图）。

## 冻结文档增量与待收尾门禁

- **SD-01** 已冻结于 [autustry-game.md](../designs/autustry-game.md)，同步更新 [roadmap](../roadmaps/autustry.md)、[examples/terrain/README.md](../../examples/terrain/README.md)、[根 README](../../README.md) 与 [assets/ATTRIBUTION.md](../../assets/ATTRIBUTION.md)。
- 无 `specs.json` 写入，无 `supersedes_spec_components` / `new_spec_components` / `touched_goals` 变更。
- **待收尾门禁**：由主会话在 `docs/plans/022-mindustry-assets-terrain.md` §9 记录 `stage: review` 回执并置为 `status: reviewed`；`T-07`（合入 `main`、可选修正 `原原创` 叠字、更新路线图状态、归档与工作树清理）留待用户授权后执行。
