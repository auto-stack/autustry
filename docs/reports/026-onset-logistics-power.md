# PLAN-026 · Stage D：物流、电网、硅冶炼生产链与飞船采矿光束交付

2026-12-30 · [归档计划](../plans/archived/026-onset-logistics-power.md) · [独立终审](../reviews/026-onset-logistics-power.md) · [实现与用例](../../examples/onset_play/README.md) · [素材归属](../../assets/ATTRIBUTION.md)

在 PLAN-025（Stage C · 建造、采矿、导管运输与喷口发电）的基础上，**零改动 `auto-ui` / `auto-lang`**（直接复用 PLAN-024 预建 `age-2d-window.exe`），在 `examples/onset_play/` 上交付完整的 Stage D 物流、光束电网、多资源硅冶炼生产链与飞船采矿操控闭环。

- **上层 Autustry（`examples/onset_play/`）**：
  - 保留 Stage B 左侧导航栏 `(12, 12, 176, 608)` 与 Stage C 右侧 7 个按钮坐标不变；将右侧建造栏 `build_bar` 与强调条 `b_acc` 高度扩至与左侧对称的 `608`，追加 `[7] Router (3)`、`[8] Bridge (5)`、`[9] BeamNode (8)`、`Crusher (10)`、`ArcFurnace (20)`、`Mine Beam [M]`，并将底部图例 `b_leg`（`Gr+Sa+Pwr -> Silicon`）置于 `y=580`（与 `b_mine` 高亮框留有 7 px 洁净间距，四边 HUD 零遮挡）。
  - 主包 `4096` 与备包 `2048` 均完整绑定 **28 个原版 AATLS 区域**（保留 14 个 Stage B+C 区域 + 新增 14 个 Stage D 区域：`beam-node`、`laser`、`duct-router`、`duct-router-top`、`duct-bridge`、`duct-bridge-bridge`、`cliff-crusher`、`cliff-crusher-rotator`、`cliff-crusher-top`、`silicon-arc-furnace`、`silicon-arc-furnace-bottom`、`item-graphite`、`item-sand`、`item-silicon`）。
  - 扩充自动扫描盆地 `BASIN_BOUNDS = (245, 305, 385, 430)`，新增 `5=graphitic-wall`，涵盖南侧喷口 `(272, 425)` 与石墨墙 `(249..250, 414..421)`。
  - **电网系统**：`beam-node` 四向正交 10 格光束连接与不动点连通性传播，按 AATLS 不透明核心缩放 `2.0x` 渲染金色 `laser` 连线；通电钻头 2× 加速，未通电 `silicon-arc-furnace` 拒炼（负例可观测 `furnaceBlocked=1`）。
  - **物流与生产链**：`duct-router` 轮询分流、`duct-bridge` 跨实心墙 2–4 格直连、`cliff-crusher` 产砂、`plasma-bore` 采石墨、通电 3×3 `silicon-arc-furnace` 炼硅（`1 Gr + 1 Sand -> 1 Silicon`）、4 类物品（`beryllium` / `graphite` / `sand` / `silicon`）统一流转。
  - **操控与恢复**：`Q` / `E` / `R` 双向旋转、右键拆除/取消工具、`evoke` 飞船 `Mine Beam [M]` 采集墙矿入核心、`4096 ↔ 2048` 切包完整恢复电网/节点/路由/桥与在途物品。
- **底层引擎（`auto-ui` / `auto-lang`）**：零改动，直接复用 PLAN-024 预建 `age-2d-window.exe`（SHA-256 `AF6DBC5E3B6727D6C284CF04834511C8D150E12D563F17A1123F24EE8A5326FE`）。

## 交付身份与等价映射

本次按用户授权仅合入本地主线，**未推送远端**。

| 仓库 / 轨道 | 基线 | 审定提交 | 落地提交 | `range-diff` / 等价校验 |
| --- | --- | --- | --- | --- |
| Autustry `main`（计划与状态） | `0e410281` | `c80308f1` | `c80308f1`（直连） | 语义基线与审定状态完整保留 |
| Autustry `main`（Stage D 实现） | `990686c3` | `6a2bd80d` | `32dec239` | `6a2bd80 = 32dec23`（完全等价） |
| Autustry `main`（首轮终审 `needs_fix`） | `6a2bd80d` | `1bfe1dfa` | `e92dda04` | `1bfe1df = e92dda0`（完全等价） |
| Autustry `main`（`AC-03` 修复） | `1bfe1dfa` | `301c4bf4` | `ecf672c2` | `301c4bf = ecf672c`（完全等价） |
| Autustry `main`（二轮聚焦复审 `pass`） | `301c4bf4` | `9d95409d` | `ec610245` | `9d95409 = ec61024`（完全等价） |
| `auto-ui`（只读依赖） | `f88589b2` | 未改动 | 未改动 | 并行 WIP 原样保留 |
| `auto-lang`（只读依赖） | `04a936b1` | 未改动 | 未改动 | 主检出并行 WIP 原样保留 |

## 验证结果与耗时

预建播放器：PLAN-024 `D:/autostack/plan-artifacts/plan-024/autustry-unit-control/bin/age-2d-window.exe`（`512 MiB` 栈储备，WindRest Haven 6/6 帧一致）。

### 变基后 `main` 复跑（`tests/inspection/test_onset_logistics.py`，无 `--shots`）

| 用例 | 准备秒 | 检查秒 | 清理秒 | 内层合计秒 | 外层秒 | 关键结果 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `manifest` | 0.065829 | 0.030748 | 0.125710 | 0.222287 | 0.2571 | 512×512、stage D、无 `.msav`、图集 SHA-256 与 28/28 区域齐备 |
| `power_grid_and_beam_node` | 0.190901 | 6.568104 | 0.000592 | 6.759597 | 6.7942 | `power: "60"`, `powerLinks: "3"`, `borePowered: "1"` |
| `router_and_bridge_logistics` | 0.067822 | 8.577746 | 0.000425 | 8.645992 | 8.6798 | `bridged: "5"`, `routed: "5"`, `mined: "1"`, `be: "86"` |
| `smelt_silicon_chain` | 0.062681 | 9.020217 | 0.000428 | 9.083325 | 9.1141 | `furnaceBlocked: "1"`, `furnacePowered: "1"`, `powerLinks: "3"`, `smelted: "3"`, `be: "1"` |
| `evoke_mine_and_controls` | 0.062902 | 6.129831 | 0.000476 | 6.193209 | 6.2313 | `dirName: "East"`, `walls: "0"`, `beryllium: "153"`, `mined: "3"` |
| `pack_2048_logistics` | 0.065129 | 6.802411 | 0.000428 | 6.867967 | 6.8987 | `pack: "fallback"`, `powerLinks: "1"`, `routers: "1"`, `bridges: "2"` |

全部 **6/6 通过**，单项外层 wall 严格 `<= 9.1141s`（严格低于 `10.000s` 上限）。`py_compile` 退出码 `0`。

### 独立终审与回归汇总

- **聚焦复审（二轮，`pass` @ `9d95409d` / `ec610245`）**：`F-02`（`b_mine` `screen y=533..574` vs `b_leg` `y=582..590`，7 px 净间距）与 `F-01`（5 张 PNG `02:30:51`–`02:32:52` 均晚于 `projects/{main,compact}` `02:30:36`/`02:30:39`，`05_logistics_2048.png` 金色光束完整，`02`/`05` 单行文案一致，`03` 显示 `Smelt: 3`）全部闭环；Stage D 6/6 复跑外层 `0.1284s`–`8.6903s <= 10.000s`。
- **Stage C `test_onset_build.py`（终审首轮 + 修复复跑）**：**6/6 PASS**（outer `0.1264s`–`7.7278s <= 10.000s`）。
- **Stage B `test_onset_play.py`（终审首轮独立复跑，PLAN-026 工程）**：**6/6 PASS**（outer `0.1305s`–`7.2715s <= 10.000s`）。
- **卫生检查**：`py_compile` 4/4 rc=0、Markdown 相对链接 `847/847`（0 失效）、`git diff --check` rc=0、`specs.json == 0`。

## 演示入口与截图

- 一键启动：`D:/autostack/plan-artifacts/plan-026/autustry-logistics-power/Open-Onset-Logistics.cmd`（指向保留的 PLAN-024 `age-2d-window.exe`）。
- 截图目录：`D:/autostack/plan-artifacts/plan-026/autustry-logistics-power/screenshots/`（`01_power_grid.png`..`05_logistics_2048.png`，全部在 `301c4bf4` 重建后生成并经高清目视核验）。

## 非阻断说明与后续

- **截图导出耗时豁免范围**：仅当显式传入 `--shots` 时使用 `limit_sec=18.0` 并豁免 `10.0s` 导出超时（因离屏 PNG 编码额外开销）；日常无 `--shots` 验证严格保持 `limit_sec=9.4` 与 `<= 10.000s`。
- **远端推送**：本次仅完成本地主线合入与归档，未推送 `autustry` 到远端。
- **下一步**：进入 **Stage E · PLAN-027**（`tank-fabricator` 造 `stell` 坦克、RTS 指挥、`breach` 炮塔与子弹伤害、摧毁两座 Malis 敌方核心达成第一关胜利）。
