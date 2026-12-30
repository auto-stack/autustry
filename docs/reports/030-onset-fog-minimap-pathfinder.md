# PLAN-030 · Stage H：战争迷雾、实时小地图、网格寻路避障与拉框 RTS 指挥交付

2026-12-30 · [归档计划](../plans/archived/030-onset-fog-minimap-pathfinder.md) · [独立终审](../reviews/030-onset-fog-minimap-pathfinder.md) · [实现与用例](../../examples/onset_play/README.md)

在 PLAN-029（Stage G · 源码级实弹与 `743` 预设建筑 AI）的基础上，交付 **Stage H**：**零改动 `auto-ui` / `auto-lang`**，直接复用 PLAN-028 独立构建的 `--release` `age-2d-window.exe`（SHA-256 `920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`），补齐第一关战场感知与 RTS 指挥四项核心能力：

- **战争迷雾（`FogRenderer` 对齐）**：新增 `4×4` 格 `fog` `TileLayerV2`（`layer_index = 23`, `pass: "canopy"`, `order: 95`）与 `"__fog_unseen"` 遮罩瓦片（`fog_shroud.png`, `id = 2294`, 初始遮蔽 `4958` 格，核心盆地预揭开 `116` 格），随 `evoke`、`stell` 移动、进攻与新建建筑通过 `set_tile`（`__empty`）动态揭雾，支持 `Fog` 开关及 `4096 ↔ 2048` 切包揭雾重放。
- **实时小地图（`MinimapRenderer` 对齐）**：启用 AGE `Minimap2dConfig`（`anchor_px: [196, 112, 148, 148]`）并叠加半透明烘焙 `minimap_onset.png`（`128×128`，墙体透明），提供 `Map` 开关同步控制 `set_minimap` 与地形叠加层。
- **网格寻路避障（`Pathfinder` 对齐 + 修复 PLAN-029 `N-02`）**：由 `onset.msav` 导出全峡谷通行图（`x=238..340, y=170..432`，南/中/北三段共 `319` 矩形）叠加动态建筑占用，支持视线快路径与受界 `32×32` 世代标记 Grid BFS；绘制青色绕障拐点 `path_dot_0..7`，不可达目标拒移并递增 `pathBlocked`；同步关闭 PLAN-029 `N-02`。
- **RTS 两角拉框多选**：右侧栏 `Box Sel [B]`（`tool = 15`）支持角点 1→角点 2 绿色选框（`box_e0..3`），仅选中框内友军 `stell` 子集并转入指挥模式，后续点击仅移动框选单位（`boxMovedCount = 1`）。

## 交付身份与等价映射

本次仅合入本地 `main`，**未推送远端**。

| 仓库 / 轨道 | 基线 | 审定提交 | 落地提交 | `range-diff` / 等价校验 |
| --- | --- | --- | --- | --- |
| Autustry `main`（计划） | `3d68ae5` | `ebffff7` / `266696a` | `266696a` | `execution_done` |
| Autustry `main`（实现） | `ebffff7` | `55d8db3` | `df44968` | `55d8db3 = df44968`（完全等价） |
| Autustry `main`（终审） | `55d8db3` | `3ddff06` | `962bfe2` | `3ddff06 = 962bfe2`（完全等价） |
| `auto-ui` / `auto-lang` | 未改动 | 未改动 | 未改动 | 直接复用 PLAN-028 `--release` 播放器 |

## 验证结果（无 `--shots`，严格 `<= 10.000s`）

- **独立终审全阶段 42/42 回归**（`docs/reviews/030-onset-fog-minimap-pathfinder.md`）：
  - Stage H `test_onset_fog_rts.py` **6/6 PASS**（`0.433s`–`6.301s`；`shrouded=4958, initial_revealed=116, fogRevealed=39, lumaShroud=35.33 -> lumaReveal=97.68, pathDetours=1, pathWaypoints=4, pathBlocked=1, tanks=3, boxSelections=1, selectedTanks=1, boxMovedCount=1, minimap_rendered=true`, 2048 保持 `fogRevealed=37`）
  - Stage G–B（36 项）：**36/36 PASS**（`0.080s`–`4.183s`）
- **合入后 `main` 冒烟（Stage H + G + F，18/18）**：**18/18 PASS**（`0.077s`–`7.070s`）。
- **截图与卫生**：`01_fog_shroud_malis1.png`..`06_fog_minimap_2048.png` 6/6 高清目视核验通过；`py_compile` 8/8 OK、Markdown 相对链接 `770/770`（0 失效）、`git diff --check` rc=0、`specs.json == False`。

## 演示入口与截图

- 一键启动：`D:/autostack/plan-artifacts/plan-030/autustry-fog-rts/Open-Onset-FogRTS.cmd`
- 截图目录：`D:/autostack/plan-artifacts/plan-030/autustry-fog-rts/shots/`

## 非阻断说明

- `N-01`（`auto-ui` 引擎边界）：`Minimap2dConfig` 非插画路径调用的 `find_occupied_bounds(&self.map)` 仅扫描 `[-64..128, -64..128]`，导致 `512×512` 地图上 AGE 实时黄色玩家点被钳位至小地图右下角 `(1.0, 1.0)`；`mm_overlay` 烘焙地形与基地标记准确显示。已登记至 `docs/designs/age-2d-runtime.md`。
- `N-02` / `N-03`：`b_fog` 宽度与点位视觉微调及若干陈旧注释将在 Stage I（PLAN-031）一并清理。
- 仅本地合入与归档，未推送远端。
