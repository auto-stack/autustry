---
plan_id: PLAN-021
plan_revision: 1
review_scope: final
reviewer: Antigravity (independent final reviewer subagent)
reviewed_at: 2026-12-29
outcome: pass
approved_plan: ec8e7354517e68536df423d62c7d1b5026a94cb1
work_handoff: 899be7500f55e1297eee0e0f4d5bc44678cac05e
base_commit: 57b981a6d764ff0d183434285bea0c4833467076
reviewed_commit: 899be7500f55e1297eee0e0f4d5bc44678cac05e
age_base_commit: 96fa0d27b24f7e8576779241d3edcab74831af14
age_reviewed_commit: 4590185b4bc967b2d61d457e6b826530d90b2a54
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-021 r1 · 分层地形渲染与 4096/2048 整页图集独立终审

**通过。** 默认 2048 行为完全保留，显式 `max_atlas_edge: 4096` 的整页图集解码、GPU 上传、原点/远角裁切与透明边沿采样均独立复跑通过；`set_layer_visible` 按名/按索引开关与 `gpu_max_texture_dimension_2d` 上报通过；`test_terrain.py` 全部 6 项独立复跑通过且单项均 `<= 10.000s`；Python `ArcRand` 实现与 `terrain-oracle.txt` 逐格摘要一致；4 张关键截图视觉清晰、无重叠与渗色。未发现阻断缺陷或本轮引入的新回归。

## 基线与依赖

独立审查者未参与实现，按 `auto-plan-review`（技能文件 SHA-256 `190740984be43036d887bb2523db015300aa80517506b59ea3aa1d992fcf3489`）冻结基线并复核实际代码与测试。未修改任何实现代码，未合入、推送或触碰主检出 WIP 文件（`D:/autostack/auto-lang`、`D:/autostack/auto-ui`、`D:/autostack/age-examples`）。

- 共享计划：`D:/autostack/autustry/docs/plans/021-layered-terrain.md`。批准提交 `ec8e7354517e68536df423d62c7d1b5026a94cb1` 与当前共享计划将任务勾选还原为空后的 `§1` 至 `§9` 标题前 UTF-8 SHA-256 同为 `06152f1f73273623aed4502fd062d835ad273585b786e6056bd73e6a55dfd87a`。
- Autustry 工作树：`D:/autostack/.wt/autustry-021/autustry`，分支 `plan-021-layered-terrain`，基线 `57b981a6d764ff0d183434285bea0c4833467076` 为 `899be7500f55e1297eee0e0f4d5bc44678cac05e` 的祖先（13 文件，+1521/-1）。审查前工作树干净；本次仅新增并提交本评审文档。
- `auto-ui` 工作树：`D:/autostack/.wt/autustry-021/auto-ui`，分支 `plan-021-age-terrain`，基线 `96fa0d27b24f7e8576779241d3edcab74831af14` 为 `4590185b4bc967b2d61d457e6b826530d90b2a54` 的祖先（11 文件，+375/-20）。审查前工作树干净。
- `auto-lang` 只读分离工作树：`D:/autostack/.wt/autustry-021/auto-lang` @ `7e18869d7f76c880dc0a887d02f8265f8ee996ee`，工作树干净。
- 仓库洁净度：Autustry 工作树内 `0` 个 `.png` / `.msav` / `specs.json`；`auto-ui` 本轮改动 11 文件均为源码与测试，无 `.png` / `.msav` / `specs.json` 写入（仓内 159 个既有 PNG 与本轮无关）。
- 产物与预建二进制（`D:/autostack/plan-artifacts/plan-021/autustry-terrain/`）：
  - `age-2d-window.exe` SHA-256：`49BDD896281EEB726B31D1EE032B920DD31FC90B8A6050F50B723ABAE91E210F`（与交接一致）
  - `age-2d-studio.exe` SHA-256：`F1E63799D42DAF16ECAC2685A327838E07D0A0D1DE693B7BEEF077FC0DB02396`（与交接一致）
  - `plan021_atlas_4096-e314fb14a213c140.exe`：`D5E8755AD8D4A15D3C62152D2D2CD209C1B6F2169421B6153679F92B668F40E6`
  - `plan196_tilemap_v2-b00a7cb275c8c52f.exe`：`35352D17E5F38507542CB245ECFB08C5F1EB131B7864262D68CCA9A8F7E5BE79`
  - `autographics_auto_driver-c8d52499503a3aef.exe`：`787E0B13E413AC92F1F135413A072AE5B0DFD8DFB683C234B276D2B3D0746FB5`
  - `terrain-oracle.txt` 文件 SHA-256：`214DAFE03D5FCF0CF2E147BF6EE33A95176AAAA749FD4D34419420863D023F00`（正文 `sha256=` 为 `887f282b63a782e21b22f6e995d621a1f3ff7ebf18cdfa150a4fc0e8b1e842eb`）

## 验收与规范映射

**AC-01 · V01、V02（SD-02）通过。** 核对 `auto-ui` diff：`assets/png.rs` 保留 `MAX_SIDE = 2048` / `MAX_DECODED = 16 MiB` 及原错误文案不变，新增 `MAX_SIDE_HD = 4096`、`MAX_DECODED_HD = 64 MiB`、`preflight_with_max_side` 与 `decode_png_bytes_with_max_side`；`tileset.rs` 保留默认 2048，新增可选 `max_atlas_edge`（`1..=4096`，`skip_serializing_if = "Option::is_none"`）；`tilemap_v2.rs` 与 `window2d/mod.rs` 按 `tileset.max_atlas_edge()` 解码初始及分区图集；`renderer/sprite.rs` 在 `create_texture` 前校验 `device.limits().max_texture_dimension_2d`；`TileMapV2Renderer` 与 `Game2dReport` 独立上报 `gpu_max_texture_dimension_2d`（本机实测 `32768`，与注入 `--limit` 分离）。预建 `plan196_tilemap_v2` 4/4、`plan021_atlas_4096` 2/2 均通过。

**AC-02 · V01、V03 通过。** 独立执行 [rules.py](../../examples/terrain/rules.py) 的 `oracle_digest(259, 97, 294, 118)` 得 `887f282b63a782e21b22f6e995d621a1f3ff7ebf18cdfa150a4fc0e8b1e842eb`，与 `terrain-oracle.txt` 完全一致；三个样本行（`(290,105)`、`(276,107)`、`(289,116)`）逐字一致。`test_terrain.py` 的 `manifest`、`atlas_4096`、`atlas_2048`、`pack_switch` 均通过，核验零原版图集/MSAV 重叠、双页原点与远角裁切、透明边沿无渗色及切包后图层隐藏状态保留。

**AC-03 · V02、V03、V04（SD-01、SD-03）通过。** `window2d/script_cmd.rs` 新增 `HostScriptCmd::SetLayerVisible { layer, visible }`（`set_layer_visible|<layer_name_or_index>|<bool>`），按图层名优先、数字索引回退，未知层安全忽略；`terrain.at` 在 `ready` / `navigate` / `on_sig(zone_entered)` 中同步全部 7 组逻辑层。预建 `window2d::tests::set_layer_visible_toggles_named_and_indexed_layers_and_reports_gpu_limit` 与 `test_terrain.py --case layers`、`--case pack_switch` 均通过。

**AC-04 · V04 通过。** `test_terrain.py --case camera` 独立复跑通过：点选 `(290, 105)`（屏幕像素 `[1134, 451]`）更新底部状态栏，指针锚定缩放与中键平移均改变视口像素，复位返回 `[259.5, 394.15625, 35.0, 19.6875]` 与 `File (276, 107)   AGE (277, 404)`。产物目录存在 `Open-Terrain-Viewer.cmd`。核验 `live-loading.json` 报告 `outcome: "ready"`（`[1440, 900]`，`ready` 事件耗时 `3978918 us`）。

**AC-05 · V05、V06 通过。** 全部独立复跑单项严格 `<= 10.000s`，无隐式编译。`py_compile` 覆盖 4 个 Python 文件均通过；7 份改动 Markdown 共 195 条相对链接 `0` 断裂；Autustry 工作树 `git diff --check` 返回 `0`。既有证据与限制见下文。

## 独立复跑实测

均为预建 dev 二进制、无并发构建、顺序单进程执行，未传 `--shots` 以避免覆写既有 `screenshots/`。

### AGE 2D 原生测试（预建二进制）

| 用例 / 二进制 | 结果 | 内层耗时 | 外层耗时 | 10 秒门槛 |
| --- | --- | ---: | ---: | --- |
| `plan196_tilemap_v2-b00a7cb275c8c52f.exe` | 4/4 通过 | 0.30s | 0.384s | 通过 |
| `plan021_atlas_4096::tileset_max_atlas_edge_preserves_2048_default_and_allows_opt_in_4096` | 通过 | 0.00s | 0.069s | 通过 |
| `plan021_atlas_4096::png_4096_decode_and_gpu_render_origin_corner_and_alpha_edge` | 通过 | 1.83s | 1.917s | 通过 |
| `window2d::tests::set_layer_visible_toggles_named_and_indexed_layers_and_reports_gpu_limit` | 通过 | 0.23s | 0.323s | 通过 |

### [test_terrain.py](../../tests/inspection/test_terrain.py) 全 6 项

| 用例 | 准备秒 | 检查秒 | 清理秒 | 内层合计秒 | 外层合计秒 | 关键结果 | 10 秒门槛 |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| `manifest` | 0.083349 | 0.009968 | 0.000238 | 0.093555 | 0.1830 | 原创页与摘要核验通过 | 通过 |
| `atlas_4096` | 0.082481 | 4.678671 | 0.001000 | 4.762151 | 4.8053 | `gpu_max: 32768`, `limit: 4096` | 通过 |
| `atlas_2048` | 0.076774 | 4.388001 | 0.001210 | 4.465985 | 4.5092 | `gpu_max: 32768`, `limit: 2048` | 通过 |
| `pack_switch` | 0.086281 | 6.920823 | 0.001653 | 7.008757 | 7.0510 | `kept_layer_state_across_warp: true` | 通过 |
| `layers` | 0.078701 | 8.298761 | 0.002931 | 8.380392 | 8.4192 | `layer_checks: 7` | 通过 |
| `camera` | 0.142350 | 7.263522 | 0.002204 | 7.408076 | 7.4578 | `ore_click_px: [1134, 451]`, reset 一致 | 通过 |

### 回归产物核对（审阅留存 JSON，未在本轮全量重跑）

- `autustry-regress.json`：**27/27 通过**（累计 `57.211s`）。
- `windrest-parity/summary.json`（冻结 7 区 WindRest Haven 样本）：`captures_match: true`，`captures: 6`，`state_diffs: {}`，`new_seconds: 7.6012`，`base_seconds: 7.5378`，`gpu_max: 32768`。
- `windrest-regress.json`（在研 `windrest-haven` 隔离副本，共 19 项）：3 项无 `--runtime` 标志跳过（`verify_diagnostics.py`、`verify_impact.py`、`verify_combat_audio.py`）；14 项带 `--runtime` 验证脚本与 `staged:external-windrest` 均因在研项目 `project.json` 包含未提交的扩展字段（`equipment_catalog`、`loot_tables`、`affix_pool` 等）在**新播放器与 PLAN-020 基线播放器上触发完全相同的 schema 拒绝**（`rc=1`，输出尾段一致）；`verify_meadow_defense.py` 双方均缺 `--out`（`rc=2`）。`15/15` 含 baseline 对照的失败均逐字一致，未发现本轮 AGE 改动引入的新回归。
- `live-loading.json`：`outcome: "ready"`，`[1440, 900]`，`ready` 完成时间 `3.979s`。

### 视觉抽检

使用 `read_file` 直接核验 4 张运行截图：

- `01_all_4096.png`：左侧 7 组图层开关、操作按钮与 `ATLAS PACK` 清晰无遮挡；底部状态栏可读无重叠；中央 `core-bastion` 队标与双青色推进器均完整显示，东南投影清晰；右上 3×3 喷口与右侧岩墙（含 2×2 大墙）及铍矿覆盖层边缘干净、无红渗色。
- `03_switch_2048_no_bldg.png`：切至 `Fallback 2048` 后 `Buildings` 保持关闭（指示灯熄灭），核心本体隐藏并露出底层 4×4 投影，其余图层正常保留。
- `05_floor_edges.png`：仅开启 `Floor` 与 `Edges`，喷口/阴影/墙体/覆盖层/建筑全部隐藏，三种地面间半透明羽化边缘按 `blendId` 顺序叠加清晰。
- `09_picked_ore.png`：底部状态栏精确显示 `File (290, 105)   AGE (290, 406) / floor=yellow-stone1 / ore-wall-beryllium1`，高亮框准确落在 `(290, 105)` 墙铍矿格上下边沿。

## 非阻断发现与审查边界

1. **格式微瑕（`auto-ui`）**：`git diff --check 96fa0d27b..4590185b4` 返回 `2`，唯一提示为 `crates/autographics-auto-driver/src/window2d/tests.rs:5170: new blank line at EOF.`。不影响功能，建议后续合入或清理时顺手移除。
2. **计划措辞与交付子层数差异（非缺陷）**：批准计划 `§5 SD-01` 与 `§7 AC-03` 写为 `11 个有序 tilemap 子层`，实际交付（[build.py](../../examples/terrain/build.py)、[README](../../examples/terrain/README.md)、[autustry-game.md](../designs/autustry-game.md)、[java-terrain-rendering.md](../reports/java-terrain-rendering.md) 及 `§9`）将推进器拆为 `bldg_thruster1` / `bldg_thruster2` 两个独立子层，共 **12** 个有序 `TileLayerV2` 子层（逻辑开关仍为 7 组），已消除同格覆盖缺陷。
3. **审查边界**：未在终审轮重编/重跑 JDK 17 `TerrainOracle.java`（直接核验 `terrain-oracle.txt` 与 Python `ArcRand` 一致）；未在终审轮重跑 `window2d::` + `studio2d::` 全组（134/134）或 27 项 `run_regress.py`；未启动可见 GUI 窗口（依赖 `live-loading.json` 与截图）。`auto-ui` 的 `extra_atlases` 仍使用默认 2048 解码路径，仅 tileset 图集遵循 `max_atlas_edge`。

## 冻结文档增量与待收尾门禁

- **SD-01** 已冻结于 [autustry-game.md](../designs/autustry-game.md) 与 [java-terrain-rendering.md](../reports/java-terrain-rendering.md)。
- **SD-02 / SD-03** 已冻结于 [age-2d-runtime.md](../designs/age-2d-runtime.md) 与路线图 [age-2d-runtime.md](../roadmaps/age-2d-runtime.md)、[autustry.md](../roadmaps/autustry.md)、[根 README](../../README.md)。
- 无 `specs.json` 写入，无 `supersedes_spec_components` / `new_spec_components` / `touched_goals` 变更。
- **待收尾门禁**：由共享计划维护者在 `docs/plans/021-layered-terrain.md` §9 记录 `stage: review` 回执并置为 `reviewed`；T-07（合入 `main`/`master`、可选清理 `tests.rs` 末尾空行、清理工作树）留待后续授权执行。
