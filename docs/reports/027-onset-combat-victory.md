# PLAN-027 · Stage E：单位制造、RTS 指挥、炮塔攻防与第一关通关胜利交付

2026-12-30 · [归档计划](../plans/archived/027-onset-combat-victory.md) · [独立终审](../reviews/027-onset-combat-victory.md) · [实现与用例](../../examples/onset_play/README.md) · [素材归属](../../assets/ATTRIBUTION.md)

在 PLAN-026（Stage D · 物流、光束电网、硅冶炼生产链与飞船采矿光束）的基础上，**零改动 `auto-ui` / `auto-lang`**（直接复用 PLAN-024 预建 `age-2d-window.exe`），在 `examples/onset_play/` 上交付最终阶段 **Stage E**，至此完成 **The Onset 第一关 Stage A–E 全流程可玩闭环**。

- **上层 Autustry（`examples/onset_play/`）**：
  - 保留 Stage B 左侧 `rail` `(12, 12, 176, 608)`、顶部 `res_bar` `(240, 12, 800, 38)`、右侧 `build_bar` `(1084, 12, 184, 608)`（含全部 13 按钮与 `b_leg` `y=580`）及底部 `status` `(200, 628, 980, 80)` 字节级坐标一致；新增顶部第二条 **`combat_bar`** `(240, 54, 800, 50)` 与下居中 **`victory_bar`** `(320, 480, 640, 88)`（两座 Malis 核心摧毁后显示，不遮挡核心弹坑废墟）。
  - 主包 `4096` 与备包 `2048` 均完整绑定 **43 个原版 AATLS 区域**（保留 28 个 Stage B+C+D 区域 + 新增 15 个 Stage E 区域：`tank-fabricator`、`tank-fabricator-top`、`stell`、`stell-cell`、`stell-treads`、`stell-weapon`、`breach`、`breach-heat`、`reinforced-block-3`、`shell`、`missile`、`rubble-4-0`、`scorch-1-0`、`block-select`、`circle`）。
  - **单位制造**：3×3 `tank-fabricator`（`30 Be`，`pt=6` 接入既有 `recompute_power_grid`），未通电拒造（`fabBlocked=1` 负例）；通电后消耗 `10 Be + 10 Si` 生产复合贴图友军 **`stell`** 坦克（`stell-treads` + `stell` + `stell-weapon` + `circle` 圆形选框光环）。
  - **RTS 单位指挥**：`Select Stell [G]` 全选坦克并点击地图发布移动/集结指令（显示绿色 `circle` 目标点）；`Assault Malis` 一键集结进攻最近存活敌方基地（Malis Base 1 `(288,314)` → Malis Base 2 `(294,223)`），镜头切至 Siege Cam（单行 `State: Assaulting`）。
  - **炮塔攻防与伤害**：3×3 `breach` 重炮塔（`25 Be`，`reinforced-block-3` 底座 + `breach` + 发光 `breach-heat`），自动索敌射击 `shell` 弹丸（无敌目标时 `turretShots=0` 负例）；玩家 `evoke` 等离子炮可对敌造成真实伤害；两座 Malis 守卫坦克发射红色 `missile` 反击。
  - **摧毁敌方核心与通关胜利**：Malis Base 1 `(288,314)` 与 Base 2 `(294,223)` 核心（各 `100 HP`）摧毁后生成 `rubble-4-0` + `scorch-1-0` 弹坑废墟；两座核心全部摧毁后弹出 **`VICTORY — THE ONSET CAPTURED!`**（`victory=true`, `enemyCores=0`）。全部战斗实体、选框光环、废墟弹坑与胜利横幅支持 `4096 ↔ 2048` 切包完整重建。
  - **性能优化（`F-01` 闭环）**：`onset_play.at` 净减 `327` 行（含尾段 `3,874 -> 3,511` 行），删除死函数 `pwr_center_x`，收紧对象池上限与 `*_name` 分支，抽取共享辅助并增加 `update_ghost` / `recompute_power_grid` / `recompute_bridges` 三项脏检查快退缓存；`build.py` `_build_map_tile_kind` 升级贪心 2D 矩形压缩（经 `3,484` 格逐格等价核验 `mismatches = 0`，`if` 语句 `100 -> 64`）。
- **底层引擎（`auto-ui` / `auto-lang`）**：零改动，直接复用 PLAN-024 预建 `age-2d-window.exe`（SHA-256 `AF6DBC5E3B6727D6C284CF04834511C8D150E12D563F17A1123F24EE8A5326FE`）。

## 交付身份与等价映射

本次按用户授权仅合入本地主线，**未推送远端**。

| 仓库 / 轨道 | 基线 | 审定提交 | 落地提交 | `range-diff` / 等价校验 |
| --- | --- | --- | --- | --- |
| Autustry `main`（计划与状态） | `704e8993` | `af849a7e` | `af849a7e`（直连） | 语义基线与审定状态完整保留 |
| Autustry `main`（Stage E 实现） | `c3bd4953` | `26500b56` | `4f9bc82e` | `26500b5 = 4f9bc82`（完全等价） |
| Autustry `main`（首轮终审 `needs_fix`） | `26500b56` | `c6d027f5` | `eedbd6a7` | `c6d027f = eedbd6a`（完全等价） |
| Autustry `main`（`F-01` 性能修复） | `c6d027f5` | `ddf7e7d8` | `5a881487` | `ddf7e7d = 5a88148`（完全等价） |
| Autustry `main`（二轮聚焦复审 `pass`） | `ddf7e7d8` | `de3c90f3` | `5410dd99` | `de3c90f = 5410dd9`（完全等价） |
| `auto-ui`（只读依赖） | `f88589b2` | 未改动 | 未改动 | 并行 WIP 原样保留 |
| `auto-lang`（只读依赖） | `04a936b1` | 未改动 | 未改动 | 主检出并行 WIP 原样保留 |

## 验证结果与耗时

预建播放器：PLAN-024 `D:/autostack/plan-artifacts/plan-024/autustry-unit-control/bin/age-2d-window.exe`（`512 MiB` 栈储备，WindRest Haven 6/6 帧一致）。

### 变基后 `main` 复跑（`tests/inspection/test_onset_combat.py`，无 `--shots`）

| 用例 | 准备秒 | 检查秒 | 清理秒 | 内层合计秒 | 外层秒 | 关键结果 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `manifest` | 0.070930 | 0.038703 | 0.000272 | 0.109905 | 0.1446 | 512×512、stage E、无 `.msav`、图集 SHA-256 与 43/43 区域齐备 |
| `fabricate_stell_tank` | 0.066977 | 7.761561 | 0.000413 | 7.828951 | 7.8615 | `fabBlocked: "1"`, `fabPowered: "1"`, `tanks: "2"`, `si: "10"` |
| `rts_command_and_move` | 0.065052 | 8.022583 | 0.000434 | 8.088069 | 8.1189 | `tanks: "3"`, `selectedTanks: "2"`, `cmdOrders: "1"`, `tank0Moved: "1"` |
| `breach_turret_and_damage` | 0.063922 | 6.626318 | 0.000484 | 6.690723 | 6.7229 | `turrets: "2"`, `turretShots: "5"`, `malis1Hp: "0"`, `enemyDef1Hp: "0"` |
| `destroy_malis_cores_victory` | 0.066117 | 8.901832 | 0.000773 | 8.968722 | 9.0019 | `enemyCores: "0"`, `malis1Hp: "0"`, `malis2Hp: "0"`, `victory: "true"`, `enemyShots: "1"`（首跑出现 1 次瞬时 `9.489s` 超时，立即空载复跑 `9.0019s` 通过） |
| `pack_2048_combat` | 0.065555 | 7.883590 | 0.000425 | 7.949570 | 7.9810 | `pack: "fallback"`, `fabs: "1"`, `tanks: "3"`, `selectedTanks: "2"` |

全部 **6/6 通过**，单项外层 wall 严格 `<= 9.0019s`（`< 10.000s` 上限）。`py_compile` 5/5 rc=0。

### 独立终审二轮（`pass` @ `de3c90f3` / `5410dd99`）全量汇总

- **`router_and_bridge_logistics` 连续 3× 稳定性复测**：**3/3 PASS**（`8.596s` / `8.621s` / `8.569s`，含整套共 **4/4 PASS**）。
- **Stage E `test_onset_combat.py`**：**6/6 PASS**（outer `0.1495s`–`9.1013s <= 10.000s`）。
- **Stage D `test_onset_logistics.py`**：**6/6 PASS**（outer `0.1286s`–`8.9173s <= 10.000s`）。
- **Stage C `test_onset_build.py`**：**6/6 PASS**（outer `0.2243s`–`8.2158s <= 10.000s`）。
- **Stage B `test_onset_play.py`**：**6/6 PASS**（outer `0.1298s`–`8.4049s <= 10.000s`）。
- **卫生检查**：`py_compile` 5/5 rc=0、Markdown 相对链接 `856/856`（0 失效）、`git diff --check` rc=0、`specs.json == 0`。

## 演示入口与截图

- 一键启动：`D:/autostack/plan-artifacts/plan-027/autustry-combat-victory/Open-Onset-FullGame.cmd`（指向保留的 PLAN-024 `age-2d-window.exe`）。
- 截图目录：`D:/autostack/plan-artifacts/plan-027/autustry-combat-victory/screenshots/`（`01_fabricate_stell.png`..`06_combat_2048.png`，全部在 `ddf7e7d8` 重建后生成并经高清目视核验）。

## Stage A–E 总览（第一关 The Onset 全阶段交付）

- **Stage A · [PLAN-023](023-onset-full-map.md)**：512×512 全图静态复刻（15 地表、2 矿石、8 静态墙、2 水晶、16 类建筑 / 743 中心、双线性阴影与深层暗化）。
- **Stage B · [PLAN-024](024-onset-unit-control.md)**：玩家核心飞船 `evoke` 飞行、瞄准、双联等离子射击与镜头跟随/侦察。
- **Stage C · [PLAN-025](025-onset-build-economy.md)**：建造/拆除闭环、资源栏、虚影预览、`plasma-bore`、`duct` 入库、`turbine-condenser` 喷口发电。
- **Stage D · [PLAN-026](026-onset-logistics-power.md)**：`beam-node` 正交光束电网、`duct-router`、`duct-bridge`、`cliff-crusher`、`silicon-arc-furnace` 通电炼硅、`Q/E/R` 旋转、右键拆除与 `Mine Beam [M]`。
- **Stage E · PLAN-027（本报告）**：`tank-fabricator` 造 `stell` 坦克、RTS 指挥、`breach` 炮塔与子弹伤害、Malis 守卫反击、摧毁双 Malis 核心达成 **`VICTORY — THE ONSET CAPTURED!`**。
- **远端推送**：全部阶段均为本地主线合入与归档，未推送 `autustry` 到远端。
