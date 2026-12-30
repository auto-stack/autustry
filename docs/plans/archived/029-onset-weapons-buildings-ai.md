---
plan_id: PLAN-029
status: archived
feature_name: onset-weapons-buildings-ai
author: [antigravity]
created_at: 2026-12-30
updated_at: 2026-12-30
plan_revision: 1
current_step: 7
total_steps: 7
depends_on: [PLAN-028]
affects: [autustry]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-029 · Stage G：源码级武器/实弹碰撞、护甲穿透与 `onset.msav` 预设敌方建筑/AI

## 0. 变更摘要

按 [Stage F–I 演进设计](../../designs/autustry-game.md#stage-be-垂直切片偏离登记与-stage-fi-演进设计)，在已合入归档的 **Stage F · PLAN-028** 之上启动 **Stage G（PLAN-029）**：**零改动 `auto-ui` / `auto-lang`**，直接复用 PLAN-028 独立构建的 `--release` `age-2d-window.exe`（`512 MiB` 栈储备），将 `examples/onset_play/` 战斗与敌方建筑系统升级为对照 Mindustry Java `40da0047` 的真实机制：
- **源码级伤害/护甲/穿透公式**：按 `Damage.java:663`、`Vars.java:133` 与 `BulletType.java` 实现 `apply_armor`（`minArmorDamage = 0.1`）、`scale_bldg_dmg`（`breach` 铍弹 `0.3`）、`pierceCap = 2` 穿透。
- **真实飞行实弹与子步碰撞**：取消开火瞬间扣血，扩展弹丸池至 `12` 槽位（`pr_0..pr_11`），每 tick `4` 子步推进与圆形命中检测，命中后按 `pierce` 继续飞行或销毁。
- **真实 `onset.msav` 预设敌方建筑与 AI 实体化**：导出全部 `743` 预设建筑统计（Team 1: `6` / Team 3: `737`）与 `bldg_base`/`bldg_top`/`bldg_team` 图层索引，实体化 16 座 Malis 战术建筑（`2` 核心、`4` `breach` 炮塔、`2` `tank-fabricator`、`6` `beryllium-wall-large`）+ 动态增援 `stell` 槽位；被摧毁建筑通过 `set_tile` 真实从瓦片层擦除（`4096 ↔ 2048` 切包保持擦除状态）并覆盖弹坑，核心被摧毁触发同基地连锁爆破。
- **友军 HP/死亡、炮塔弹药与 `evoke` 修复光束**：友军 `stell` 遵循 `850 HP` / `armor = 6` 与阵亡爆炸；友军 `breach` 跟踪 `ammo`（`ammoPerShot = 2`，缺弹拒射负例 `turretNoAmmo=1`）；`evoke` 对 `10` 格内受损友军执行 `RepairBeamWeapon` 修复。

## 1. 目标

在零改动底层引擎且 100% 兼容 Stage B–F 全部 30 项回归的前提下，交付源码级实弹碰撞、护甲穿透、`onset.msav` 真实预设敌方建筑擦除/还击/造兵/连锁爆破与 `evoke` 修复光束闭环，通过 36/36 日常回归（单项 `<= 10.000s`）、6 张高清截图目视核验与独立终审。

## 2. 架构方案

- **复用底层（零改动 `auto-ui` / `auto-lang`）**：复用 `D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/bin/age-2d-window.exe`（SHA-256 `920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`，`512 MiB` 栈）。
- **`examples/onset_play/build.py`**：导出 `stage = "G"`、743 预设建筑统计（`preset_buildings`）及生成 Auto 辅助 `layer_bldg_base` / `layer_bldg_top` / `layer_bldg_team` / `preset_bldg_count`；`BUILD · STAGE F` → `BUILD · STAGE G`，四边 HUD 坐标不变。
- **`examples/onset_play/onset_play.at`**：
  - 弹丸池 `996000+p`（`0..12`），`4` 子步/tick 碰撞检测，零瞬时扣血。
  - 敌方实体与建筑池 `998000+e`（`0..19`）：2 核心、2 初始守卫、4 预设 `breach`、2 预设 `tank-fabricator`、6 预设 `beryllium-wall-large`、4 动态敌方 `stell` 槽位。
  - `set_tile` 擦除被摧毁建筑所属格，在 `zone_entered` 重发已摧毁建筑的 `set_tile ... 0` 确保切包不复活。

## 3. 技术栈

Windows x64，Python 3.14 + Pillow，Auto（`typed_ffi` / `Script3`），PLAN-028 预建 `--release` AGE 2D 二进制。

## 4. 需求分析与背景调查

- **来源与设计**：[上层设计 · Stage F–I 演进](../../designs/autustry-game.md#stage-be-垂直切片偏离登记与-stage-fi-演进设计)、[总路线](../../roadmaps/autustry.md)、Mindustry `40da0047` `Damage.java` / `Vars.java` / `BulletType.java` / `Blocks.java` / `UnitTypes.java` / `CoreBlock.java`。
- **主线基线**：`D:/autostack/autustry` `main` `9de289c877aa51e60792b75d7504967ececaa12b`（PLAN-028 已合入归档清理）。
- **授权范围**：仅在 `D:/autostack/.wt/autustry-029/autustry`（分支 `plan-029-onset-weapons-buildings-ai`）开发实施；不改动 `auto-ui` / `auto-lang`、不修改既有 `plan-019..028` 产物、不推送远端、不写 `specs.json`。

## 5. 详细设计

### 规范增量

- **SD-01 · `docs/designs/autustry-game.md`**：扩展 `examples/onset_play/` 至 Stage G，实现 Mindustry Java `applyArmor`/`minArmorDamage`/`buildingDamageMultiplier`/`pierceCap`、12 槽位真实飞行实弹 2 子步碰撞、16 座 `onset.msav` 预设 Malis 战术建筑实例化（含 `set_tile` 真实瓦片擦除、敌炮塔还击、敌工厂造兵、核心连锁爆破与切包擦除保持）、友军 `stell` `850 HP` 受伤阵亡、`breach` 弹药缓冲与 `evoke` `RepairBeamWeapon` 修复。关联 `AC-01`–`AC-04`。
- **底层引擎规范**：无增量（零改动 `auto-ui` / `auto-lang`）。

### 另行声明的文档更新

归档时同步更新 `docs/designs/autustry-game.md`、`docs/roadmaps/autustry.md`、`examples/onset_play/README.md` 与 `docs/reports/029-onset-weapons-buildings-ai.md`。不写 `specs.json`。

## 6. 测试设计

以下初始均为**未执行**；work 执行并记录，review 独立复跑与核验。全部日常无 `--shots` 用例单项严格 `<= 10.000s`（`limit_sec = 9.4`）。

- **V01 · 清单与图层索引校验**：`test_onset_weapons_ai.py --case preset_743_manifest_and_layers`，核对 `stage="G"`、`743`（`6`/`737`）、14 座战术建筑锚点及 4096/2048 图层索引一致。
- **V02 · Stage G 实弹/AI/建筑擦除 (`tests/inspection/test_onset_weapons_ai.py`)**：6 项（`preset_743_manifest_and_layers`、`real_flying_projectile_armor_and_pierce`、`enemy_malis_breach_counterfire_and_repair`、`enemy_tank_fabricator_spawns_malis_stell`、`core_destruction_chain_explosion_and_ammo_guard`、`fallback_2048_destroyed_buildings_persist`）。
- **V03 · 截图高清目视核验**：`--shots` 导出 `01_pierce_wall_breach.png`..`06_weapons_ai_2048.png` 至 `D:/autostack/plan-artifacts/plan-029/autustry-weapons-ai/shots/`，确认摧毁建筑从瓦片层真实消失并覆盖弹坑、无 HUD 重叠。
- **V04 · 全阶段 36/36 回归、卫生检查与独立终审**：复跑 Stage G/F/E/D/C/B 全部 36 项用例（单项 `<= 10.000s`），检查 `py_compile`、Markdown 相对链接、`git diff --check`、`specs.json == 0`；`T-06` 出具 `pass`。

## 7. 验收标准

- **AC-01 · V01**：`metrics.json` `stage == "G"`，743 预设建筑统计与 14 座战术坐标及主备图层索引一致。
- **AC-02 · V02**：`test_onset_weapons_ai.py` 6/6 全通过且单项 `<= 10.000s`，完整覆盖飞行实弹碰撞/穿透/护甲、敌炮塔还击、`evoke` 修复、敌工厂产兵、缺弹负例、核心连锁爆破与 2048 擦除保持。
- **AC-03 · V03**：6 张截图晚于最终构建并经高清目视核验通过，确认 `set_tile` 擦除视觉真实生效、零 HUD 重叠。
- **AC-04 · V04**：Stage F/E/D/C/B 30/30 既有回归全通过且单项 `<= 10.000s`；语法/链接/`git diff --check`/`specs.json` 检查通过。
- **AC-05 · V04**：独立 `T-06` 终审出具 `pass`。

## 8. 执行步骤

共享计划单写：`D:/autostack/autustry/docs/plans/029-onset-weapons-buildings-ai.md`。
工作树：`D:/autostack/.wt/autustry-029/autustry`（分支 `plan-029-onset-weapons-buildings-ai`）。
产物根：`D:/autostack/plan-artifacts/plan-029/autustry-weapons-ai/`。

- [x] T-01 work · 依赖无 · 扩展 `examples/onset_play/build.py`（743 预设清单、`bldg_*` 图层索引 helper、透明 `__empty` 瓦片、`BUILD · STAGE G`、`stage="G"`）与 Stage B–F 阶段允许列表。V01、AC-01。
- [x] T-02 work · 依赖 T-01 · 扩展 `examples/onset_play/onset_play.at`（护甲/穿透/建筑倍率、12 槽位飞行实弹 4 子步碰撞、16 座预设 Malis 建筑实体化与 `__empty` `set_tile` 擦除、核心连锁爆破、友军 HP/阵亡、炮塔弹药、`evoke` 修复、切包擦除保持）。AC-02。
- [x] T-03 work · 依赖 T-02 · 重建 `projects/{main,compact}`、生成 `Open-Onset-WeaponsAI.cmd`、新增并跑通 `tests/inspection/test_onset_weapons_ai.py` 6/6、导出并高清目视核验 6 张截图。V02、V03、AC-02、AC-03。
- [x] T-04 work · 依赖 T-03 · 全阶段 36/36 日常回归（Stage G/F/E/D/C/B 均 `<= 10.000s`）。V04、AC-04。
- [x] T-05 work · 依赖 T-04 · 更新 `examples/onset_play/README.md`，通过语法/链接/`git diff --check`，工作树提交并置 `execution_done`。V04、AC-04。
- [x] T-06 review · 依赖 T-05 · 独立终审 AC-01–AC-05 与 SD-01，提交 `docs/reviews/029-onset-weapons-buildings-ai.md` 并置 `reviewed`。AC-05。
- [x] T-07 merge · 变基快进合入本地 `main`、发布 `docs/reports/029-onset-weapons-buildings-ai.md`、归档并执行受护清理（未推送远端）。

## 9. 复审记录

2026-12-30 · stage: new · PLAN-029 r1 · outcome: pass · next: work。PLAN-028（Stage F）已合入归档清理（`9de289c`），正式启动 Stage G（源码级武器/实弹/护甲穿透与 `onset.msav` 预设敌方建筑/AI），零改动 `auto-ui` / `auto-lang`。语义基线为本计划首次提交的 §1 至 §8。

2026-12-30 · stage: work · PLAN-029 r1 · outcome: execution_done · next: review (T-06)。
- **工作树与提交**：`D:/autostack/.wt/autustry-029/autustry`（分支 `plan-029-onset-weapons-buildings-ai`），提交 `392d4e748445af407f02c1e784099a84ea8e8b69`（8 文件，`+853 / -141`，含新增 `tests/inspection/test_onset_weapons_ai.py`）。零改动 `auto-ui` / `auto-lang`；复用 PLAN-028 `--release` `age-2d-window.exe`。
- **关键工程发现与解决**：(1) `TileMapV2::set_tile` 校验并拒绝 `tile_id=0`，已在主备图块集注册透明 `"__empty"` 瓦片（`atlas="blank"`）并导出 `tile_empty_id()`，实测被摧毁的 `beryllium-wall-large` 与 `core-bastion` 均真实从瓦片层擦除且 `4096 ↔ 2048` 切包不复活；(2) 将高速实弹子步数由 `2` 升至 `4`（`vx * 0.25`）彻底消除隧穿；(3) 友军 `breach` 单批装填上限设为 `8`（`2 Be/shot`，4 发/批），Stage F `fabricate_stell_and_turret_fire_fx` 在开火后拆除炮塔退回 `25 Be` 避免飞行途中持续耗尽铍矿。
- **全阶段 36/36 日常回归（无 `--shots`，严格 `<= 10.000s`）**：
  - Stage G `test_onset_weapons_ai.py`：**6/6 PASS**（`0.184s`–`3.964s`；`projHits=11, pierceHits=4, enemyTurretShots=1, stell0Hp=680, repaired=6, enemyUnitsSpawned=2, turretNoAmmo=1, chainDestroyed=12, malisBldgsDestroyed=14, victory=true`）
  - Stage F `test_onset_audio_fx.py`：**6/6 PASS**（`0.082s`–`2.236s`，其中 `fabricate_stell_and_turret_fire_fx` 修复后复跑 `1.996s` PASS）
  - Stage E `test_onset_combat.py`：**6/6 PASS**（`0.099s`–`2.235s`）
  - Stage D `test_onset_logistics.py`：**6/6 PASS**（`0.130s`–`2.547s`）
  - Stage C `test_onset_build.py`：**6/6 PASS**（`0.102s`–`1.936s`）
  - Stage B `test_onset_play.py`：**6/6 PASS**（`0.108s`–`2.867s`）
- **截图与卫生**：`01_pierce_wall_breach.png`..`06_weapons_ai_2048.png` 6/6 高清目视核验通过；`py_compile` 7/7 OK、Markdown 相对链接 `757/757`（0 失效）、`git diff --check` rc=0、`specs.json == 0`。

2026-12-30 · stage: review · PLAN-029 r1 · outcome: pass · next: merge (T-07)。
- **终审身份**：`reviewed_commit: 392d4e748445af407f02c1e784099a84ea8e8b69`；独立终审报告 `docs/reviews/029-onset-weapons-buildings-ai.md`（提交 `91be77760fce93293a608c651d96dabab3bff6b4`）。
- **结论**：`verdict: pass`，0 阻断缺陷；独立复跑 **36/36 PASS**（`0.083s`–`4.071s`），6/6 高清截图通过（主备 `4096 / 2048` 均真实擦除摧毁建筑），`py_compile` 7/7 与 Markdown 链接 `889/889` 全过。

2026-12-30 · stage: merge (archived & cleaned) · PLAN-029 r1 · outcome: archived · next: Stage H planning。
- **合入身份**：变基至 `main`（`25f4a86`）并 `--ff-only` 快进合入至 `0388a94`（`range-diff`: `392d4e7 = 1430a90`, `91be777 = 0388a94`）；未推送远端。
- **报告与归档**：发布 [交付报告](../../reports/029-onset-weapons-buildings-ai.md)，更新 [上层设计](../../designs/autustry-game.md) 与 [总路线](../../roadmaps/autustry.md)，移入 `docs/plans/archived/029-onset-weapons-buildings-ai.md`，清理工作树/分支并登记 `autustry-029` 至 `policy.json`。

## 10. 待澄清事项

若 `set_tile|<layer>|<tx>|<ty>|0` 在 `TileMapV2` 渲染中未能视觉擦除旧建筑瓦片，立即暂停并上报观测现象。
