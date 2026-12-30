# PLAN-029 · Stage G：源码级武器/实弹碰撞、护甲穿透与 `onset.msav` 预设敌方建筑/AI 交付

2026-12-30 · [归档计划](../plans/archived/029-onset-weapons-buildings-ai.md) · [独立终审](../reviews/029-onset-weapons-buildings-ai.md) · [实现与用例](../../examples/onset_play/README.md)

在 PLAN-028（Stage F · 原版音频与爆炸粒子特效）的基础上，交付 **Stage G**：**零改动 `auto-ui` / `auto-lang`**，直接复用 PLAN-028 独立构建的 `--release` `age-2d-window.exe`（SHA-256 `920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`），将 `examples/onset_play/` 战斗与敌方建筑系统升级为对照 Mindustry `40da0047` Java 源码的真实机制：

- **源码级伤害/护甲/穿透**：按 `Damage.java:663`、`Vars.java:133` 与 `BulletType.java` 实现 `apply_armor`（`minArmorDamage = 0.1`）、`scale_bldg_dmg`（`breach` 铍弹 `0.3`）、`pierceCap = 2`。
- **真实飞行实弹**：取消 `stell`/`breach`/敌方炮塔开火瞬间扣血，扩展至 `12` 槽位（`pr_0..pr_11`）并执行每 tick `4` 子步碰撞检测（彻底消除高速隧穿）。
- **`onset.msav` 743 预设建筑统计与 16 座战术建筑实体化**：导出 `743` 预设建筑清单（Team 1: `6` / Team 3: `737`），激活 `2` 核心、`2` 守卫、`4` `breach` 炮塔、`2` `tank-fabricator`、`6` `beryllium-wall-large` 与 `4` 动态敌方 `stell` 槽位；在主备图块集注册透明 `"__empty"` 瓦片（`id=2293`），使 `TileMapV2::set_tile` 真实擦除被摧毁建筑并在 `4096 ↔ 2048` 切包保持擦除状态；核心摧毁触发同基地连锁爆破（`chainDestroyed = 12`, `malisBldgsDestroyed = 14`）。
- **友军 HP/阵亡、弹药缓冲与 `evoke` 修复**：友军 `stell` 具 `850 HP` / `armor = 6`；友军 `breach` 按 `ammoPerShot = 2` 装填铍弹（每批 `<= 8`，缺弹拒射负例 `turretNoAmmo=1`）；`evoke` 对 `10` 格内受损友军执行 `RepairBeamWeapon` 修复。

## 交付身份与等价映射

本次仅合入本地 `main`，**未推送远端**。

| 仓库 / 轨道 | 基线 | 审定提交 | 落地提交 | `range-diff` / 等价校验 |
| --- | --- | --- | --- | --- |
| Autustry `main`（计划） | `9de289c` | `9ae52af` / `25f4a86` | `25f4a86` | `execution_done` |
| Autustry `main`（实现） | `9ae52af` | `392d4e7` | `1430a90` | `392d4e7 = 1430a90`（完全等价） |
| Autustry `main`（终审） | `392d4e7` | `91be777` | `0388a94` | `91be777 = 0388a94`（完全等价） |
| `auto-ui` / `auto-lang` | 未改动 | 未改动 | 未改动 | 直接复用 PLAN-028 `--release` 播放器 |

## 验证结果（无 `--shots`，严格 `<= 10.000s`）

- **独立终审全阶段 36/36 回归**（`docs/reviews/029-onset-weapons-buildings-ai.md`）：
  - Stage G `test_onset_weapons_ai.py` **6/6 PASS**（`0.233s`–`4.071s`；`projHits=11, pierceHits=4, enemyTurretShots=1, stell0Hp=680, repaired=6, enemyUnitsSpawned=2, turretNoAmmo=1, chainDestroyed=12, malisBldgsDestroyed=14, victory=true`）
  - Stage F `test_onset_audio_fx.py` **6/6 PASS**（`0.083s`–`2.250s`）
  - Stage E `test_onset_combat.py` **6/6 PASS**（`0.111s`–`2.456s`）
  - Stage D `test_onset_logistics.py` **6/6 PASS**（`0.132s`–`2.035s`）
  - Stage C `test_onset_build.py` **6/6 PASS**（`0.099s`–`1.874s`）
  - Stage B `test_onset_play.py` **6/6 PASS**（`0.102s`–`2.008s`）
- **截图与卫生**：`01_pierce_wall_breach.png`..`06_weapons_ai_2048.png` 6/6 高清目视核验通过（确认主备 `4096 / 2048` 瓦片层均真实擦除被摧毁墙体与核心露出底部 `core-zone`）；`py_compile` 7/7 OK、Markdown 相对链接 `889/889`（0 失效）、`git diff --check` rc=0、`specs.json == 0`。

## 演示入口与截图

- 一键启动：`D:/autostack/plan-artifacts/plan-029/autustry-weapons-ai/Open-Onset-WeaponsAI.cmd`
- 截图目录：`D:/autostack/plan-artifacts/plan-029/autustry-weapons-ai/shots/`

## 非阻断说明

- `onset_play.at` 动态敌方 `stell` 移动计算 `ey` 前原地更新了 `ex`（微小航向偏移，见 `N-02`），可在 Stage H 接入真寻路时一并重构。
- `02_malis_breach_counterfire.png` 与 `03_malis_fab_spawns.png` 的取景偏向 Malis Core 2，所有功能断言均已严格通过（见 `N-03`）。
- 仅本地合入与归档，未推送远端。
