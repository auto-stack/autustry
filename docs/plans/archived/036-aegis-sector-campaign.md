---
plan_id: PLAN-036
status: archived
feature_name: aegis-sector-campaign
author: [antigravity]
created_at: 2026-12-30
updated_at: 2026-12-30
plan_revision: 1
current_step: 7
total_steps: 7
depends_on: [PLAN-035]
affects: [autustry]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-036 · Stage N：Erekir 第二关 `Sector 88: Aegis` 完整可玩接入

## 0. 变更摘要

按 Mindustry `40da0047a1` 的 `aegis.msav`、`Blocks.java`、`ErekirTechTree.java` 与 `SectorPresets.java`，在已推送主线（`cc6e806`）的 **Stage M · PLAN-035** 之上推进 **Stage N（PLAN-036）**：**零改动 `auto-ui` / `auto-lang` / Rust**，复用 PLAN-028 `--release` `age-2d-window.exe`（SHA-256 `920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`），同时保持 `examples/onset_play/` 零改动与 72/72 回归不动。新增独立精简包 **`examples/aegis_play/`**：
- **导入 `aegis.msav` 与通用化 Erekir 地图提取器**：将 `E:/github/Mindustry/core/assets/maps/erekir/aegis.msav`（`43,467` 字节，SHA-256 `6d22c625c5d5768e2dc221ecde75349799e293ce686940b345d65a9ae08ec623`）原样导入 `assets/maps/erekir/aegis.msav` 并追加登记至 `assets/ATTRIBUTION.md`；在 `examples/onset/rules.py` 与 `examples/onset/build.py` 中向后兼容提取 `extract_erekir_map()`，补齐 `reinforced-bridge-conduit` 与 `reinforced-payload-conveyor`。
- **完整 `400×400` Aegis 地图与 12 工具操作台**：导出完整分层地形（14 地表、2 矿石、576 建筑中心、2 核心：Sharded `(176,291)` 与 Malis `(103,162)`）、`4×4` 战争迷雾、烘焙小地图 `minimap_aegis.png`、`__empty` 透明擦除瓦片、3 处 `4×4` `core-zone` 簇（`0=(102..105,160..163)`、`1=(175..178,289..292)`、`2=(204..207,139..142)`）及玩家活动区 `aegis_tile_kind(tx, ty)`；所有按钮显式 `min_size=[w, h]`。
- **水-电-钨生产链、雷达与前线核心**：
  - `turbine-condenser`（`+60` 电）+ `beam-node`（10 格正交光束电网）驱动 `vent-condenser`（`3×3` 喷口校验，产 `30 water/s`）→ `reinforced-conduit` / `reinforced-liquid-router` / `reinforced-bridge-conduit`（2–4 格桥接）液体 BFS 传播；
  - `impact-drill`（`4×4` 钨矿校验 + **通电 & 通水双门控**）开采 `tungsten` 入库核心；
  - `tungsten-wall`（消耗 `6 Tu` 建造 / 拆除全额退还）；
  - `radar`（通电揭开 `34` 格战争迷雾）；
  - `core-zone` 前线核心（`100 Be`，空地与敌核存活双负例守卫）。
- **Malis 战斗、MLog 启示与 `Sector 41: Lake` 解锁**：实体化 1 座 Malis 核心、3 座 `breach` 与 2 座 `tank-fabricator`（`beginBuild` / timer 门控），支持 `tank-fabricator` 造 `stell`、`breach` 攻击、RTS 集结、真实擦除与核心连锁爆破 → 达成胜利并解锁 **`Sector 41: Lake`**；含真暂停、3 槽存读档（持久化钨/水/雷达/胜利/解锁）、音量控制与 `4096 ↔ 2048` 切包状态重放。

## 1. 目标

在零改动底层引擎且保持 `examples/onset_play/` 零改动的前提下，交付第二关 `Sector 88: Aegis` 完整可玩包，通过 **`test_aegis_play.py` 8/8 日常回归**（单项 `<= 10.000s`）、**6 张高清截图目视核验**、**Onset 提取与 12/12 非回归** 与 **独立终审 `pass`**。

## 2. 架构方案

- **复用底层（零改动 `auto-ui` / `auto-lang`）**：复用 PLAN-028 `--release` `age-2d-window.exe`。
- **通用地图提取**：`examples/onset/rules.py` 新增 `extract_erekir_map()`（`extract_onset()` 保留为薄包装）；`examples/onset/build.py` 补入 `reinforced-bridge-conduit` 与 `reinforced-payload-conveyor`。
- **独立精简包**：新增 `examples/aegis_play/{build.py, aegis_play.at, README.md}`，拆分 `nav_left` / `nav_build` / `nav_modal` / `nav_combat` 以保持在 16 MiB MIR 验证预算内。

## 3. 技术栈

Windows x64，Python 3.14 + Pillow，Auto（`typed_ffi` / `Script3`），PLAN-028 预建 `--release` AGE 2D 二进制。

## 4. 需求分析与背景调查

- **来源与设计**：`E:/github/Mindustry/core/assets/maps/erekir/aegis.msav`、`Blocks.java`、`ErekirTechTree.java`、`SectorPresets.java`、[上层设计 · Stage M–O 规划](../../designs/autustry-game.md#stage-mo-战役推进与引擎体验升级规划)、[总路线](../../roadmaps/autustry.md)。
- **主线基线**：`D:/autostack/autustry` `main`（已推送 `origin/main` `cc6e806`）。
- **授权范围**：仅在 `D:/autostack/.wt/autustry-036/autustry`（分支 `plan-036-aegis-sector-campaign`）实施；不修改 `examples/onset_play/`、`auto-ui`、`auto-lang`、`Mindustry` 源仓与 `plan-019..035` 产物，不推送 Stage N，不写 `specs.json`。

## 5. 详细设计

### 规范增量

- **SD-01 · `docs/designs/autustry-game.md`**：扩展 `examples/onset/rules.py` 支持通用 `extract_erekir_map()`（向后兼容 `The Onset`），新增 `examples/aegis_play/`（`Sector 88: Aegis` `400×400` 完整可玩包），涵盖水-电-钨生产链、钨墙、雷达、前线核心、Malis 战斗及 `Sector 41: Lake` 解锁。关联 `AC-01`–`AC-04`。
- **SD-02 · 底层引擎规范**：无增量（零改动 `auto-ui` / `auto-lang`）。

### 另行声明的文档更新

归档时同步更新 `docs/designs/autustry-game.md`、`docs/roadmaps/autustry.md`、`docs/roadmaps/autustry-game.md`、`examples/aegis_play/README.md` 与 `docs/reports/036-aegis-sector-campaign.md`。不写 `specs.json`。

## 6. 测试设计

全部日常无 `--shots` 用例单项严格 `<= 10.000s`（`limit_sec = 9.4`）。

- **V01 · 清单校验**：`test_aegis_play.py --case aegis_manifest`。
- **V02 · Stage N 功能闭环 (`tests/inspection/test_aegis_play.py`)**：8 项（`aegis_manifest`、`aegis_spawn_and_prebuilt_grid`、`vent_condenser_and_liquid_network`、`impact_drill_gates_and_tungsten_mining`、`tungsten_wall_and_radar_fog_reveal`、`aegis_forward_core_zone_guards`、`aegis_combat_victory_unlocks_lake`、`aegis_save_load_pause_and_2048_parity`）。
- **V03 · 截图高清目视核验**：`--shots` 导出 `01_aegis_spawn_base.png`..`06_aegis_2048_parity.png`。
- **V04 · 非回归与独立终审**：`extract_onset` 校验 `512×512 / 743` 建筑中心；`test_onset_techtree_core.py` (6/6) + `test_onset_play.py` (6/6) 串行通过且 `<= 10.000s`；`py_compile` / `git diff --check` / `saves/` 无残留 / `specs.json == 0`；`T-06` 出具 `pass`。

## 7. 验收标准

- **AC-01 · V01**：`metrics.json` `stage == "N"`、`sector == "aegis"`、`sector_id == 88`、`map_size == [400, 400]`、`building_centers == 576`、`core_zone_clusters == 3`、`next_sector == "lake"`。
- **AC-02 · V02**：`test_aegis_play.py` 8/8 全通过且单项 `<= 10.000s`，完整覆盖喷口校验、水网 BFS、`impact-drill` 电/水/矿三门控与产钨、钨墙造拆、雷达 34 格揭雾、前线核心双守卫、Malis 核心摧毁与 `Lake` 解锁、3 槽存读档与 `4096 ↔ 2048` 切包重放。
- **AC-03 · V03**：6 张高清截图晚于最终构建且目视无重叠/无截断。
- **AC-04 · V04**：`extract_onset` 与 `test_onset_techtree_core.py` + `test_onset_play.py`（12/12）全部通过且单项 `<= 10.000s`。
- **AC-05 · V04**：独立 `T-06` 终审出具 `pass`。

## 8. 执行步骤

工作树：`D:/autostack/.wt/autustry-036/autustry`（分支 `plan-036-aegis-sector-campaign`）。
产物根：`D:/autostack/plan-artifacts/plan-036/autustry-aegis-campaign/`。

- [x] T-01 work · 依赖无 · 导入 `assets/maps/erekir/aegis.msav` 并登记 `ATTRIBUTION.md`，通用化 `examples/onset/{rules,build}.py`。V04、AC-04。
- [x] T-02 work · 依赖 T-01 · 新增 `examples/aegis_play/build.py`（`400×400` 完整地图、AATLS 双包、HUD 显式 `min_size`、`aegis_tile_kind`、`core-zone`、`metrics.json`）。V01、AC-01。
- [x] T-03 work · 依赖 T-02 · 新增 `examples/aegis_play/aegis_play.at`（电网、水网、冲击钻双门控采钨、钨墙、雷达、前线核心、Malis 战斗与 `Lake` 解锁、暂停/存读档/切包）。AC-02。
- [x] T-04 work · 依赖 T-03 · 构建 `main`/`compact`、生成 `Open-Aegis-Play.cmd`、跑通 `test_aegis_play.py` 8/8、高清核验 6 张截图及 Onset 非回归 12/12。V02–V04、AC-02–AC-04。
- [x] T-05 work · 依赖 T-04 · 编写 `examples/aegis_play/README.md`，卫生检查、工作树提交并置 `execution_done`。V04、AC-04。
- [x] T-06 review · 依赖 T-05 · 独立终审 AC-01–AC-05 与 SD-01，提交 `docs/reviews/036-aegis-sector-campaign.md`。AC-05。
- [x] T-07 merge · 变基快进合入本地 `main`、发布 `docs/reports/036-aegis-sector-campaign.md`、归档并受护清理（不推送 Stage N）。

## 9. 复审记录

2026-12-30 · stage: new · PLAN-036 r1 · outcome: pass · next: work。Stage M（`cc6e806`）已推送至 `origin/main`，正式启动 Stage N（`Sector 88: Aegis` 完整可玩接入）。

2026-12-30 · stage: work · PLAN-036 r1 · commit: `1af6906` (`1af6906208887aa1b64b023737a283f6e00e7e8d`) · outcome: `execution_done` · next: `T-06` 独立终审。`test_aegis_play.py` `8/8 PASS`（`0.073s`–`4.494s`），Onset 非回归 `12/12 PASS`（`test_onset_techtree_core.py` + `test_onset_play.py`，`0.087s`–`3.212s`），`extract_onset` `512×512 / 743 / 3` 完整等价，`py_compile 16/16 OK`、`git diff --check` 洁净、`saves/` 无残留；`6/6` 高清截图目视核验通过（`D:/autostack/plan-artifacts/plan-036/autustry-aegis-campaign/shots/`）。

2026-12-30 · stage: review · PLAN-036 r1 · scope: `final` · reviewed_commit: `1af6906` (`1af6906208887aa1b64b023737a283f6e00e7e8d`) · outcome: `pass` · next: `T-07 merge`。详见 [独立终审报告](../../reviews/036-aegis-sector-campaign.md)：`test_aegis_play.py` `8/8 PASS`（`0.165s`–`4.894s`）与 Onset 非回归 `12/12 PASS`（`0.097s`–`2.796s`），合计 `20/20 PASS`（首轮零重试、全 `<= 10.000s`），`extract_onset` `512 512 743 3`、`py_compile 16/16 OK`、`git diff --check` exit `0`、`saves/` 无残留、`specs.json` 计数 `0`；`6/6` 高清截图目视通过（零 HUD 重叠/截断），`SD-01` 确认无偏差；附非阻塞注记 `N-01`–`N-05`。

2026-12-30 · stage: merge · PLAN-036 r1 · delivery_commit: `8e6e274` (`1af6906` 变基 `range-diff` 等价快进合入本地 `main`，未推送) · outcome: `archived` · report: [036-aegis-sector-campaign.md](../../reports/036-aegis-sector-campaign.md)。合入后冒烟 `14/14 PASS`（`0.076s`–`3.992s`）；已登记 `autustry-036` 至留存策略并执行工作树/分支受护清理。
