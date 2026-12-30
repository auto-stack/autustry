# PLAN-029 独立终审报告 · Stage G：源码级武器/实弹碰撞、护甲穿透与 `onset.msav` 预设敌方建筑/AI

- **Plan ID & Revision**: `PLAN-029`（`onset-weapons-buildings-ai`），`plan_revision: 1`
- **Review Scope**: `review_scope: final`
- **Verdict**: **`pass`**（绑定 `reviewed_commit: 392d4e748445af407f02c1e784099a84ea8e8b69`）
- **Reviewer**: 独立终审子代理（与 T-01–T-05 实施会话隔离；独立完成代码/契约审计、743 预设清单与图块集/锚点校验、6 张高清截图目视核验、6 套 36/36 日常回归独立复跑及卫生检查；未修改任何代码、未改写主检出 `docs/plans/029-onset-weapons-buildings-ai.md`、未合入、未推送）
- **Reviewed At**: 2026-12-30

## 1. 冻结基线与范围核验

| 仓库 | 工作树 / 路径 | 分支 | 基线 commit | 精确 `reviewed_commit` | 工作树状态 | `git diff --check` | `specs.json` |
|---|---|---|---|---|---|---|---|
| `autustry`（共享计划） | `D:/autostack/autustry` | `main` | `9de289c877aa51e60792b75d7504967ececaa12b` | 主检出 `docs/plans/029-onset-weapons-buildings-ai.md`（`plan_revision: 1`，§9 记录 `outcome: execution_done`；frontmatter `status: executing`，见注记 `N-04`） | 未改写 | — | — |
| `autustry`（实施工作树） | `D:/autostack/.wt/autustry-029/autustry` | `plan-029-onset-weapons-buildings-ai` | `9ae52af`（基于 `main` `9de289c`） | **`392d4e748445af407f02c1e784099a84ea8e8b69`**（8 文件，`+853 / -141`） | clean（审后仅新增本文件独立 doc-only commit） | exit `0` | `0` |
| `auto-ui` / `auto-lang` | — | — | — | 零改动（直接复用 PLAN-028 预建 `--release` `age-2d-window.exe`） | 未触碰 | — | — |

- **复用 `--release` 播放器核验**：
  - 路径：`D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/bin/age-2d-window.exe`
  - SHA-256：`920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`（与 PLAN-029 声明一致）。
- **产物与时间戳溯源核验（UTC）**：
  - `Open-Onset-WeaponsAI.cmd`：`2026-12-30T01:53:45.4444468Z`（指向 PLAN-028 `bin/age-2d-window.exe --window --staged-loading --project ...\plan-029\autustry-weapons-ai\projects\main\project`）。
  - `projects/main/metrics.json`：`2026-12-30T02:00:33.7340369Z`（`stage="G"`, `preset_buildings.total=743`, `team1=6`, `team3=737`, `tactical_malis=14`）。
  - `projects/compact/metrics.json`：`2026-12-30T02:00:37.2232790Z`（与 `main` `preset_buildings` 完全一致）。
  - 6 张交付截图：`2026-12-30T02:00:39.7191902Z`–`2026-12-30T02:00:52.4786405Z`，**全部严格晚于 `projects/{main,compact}` 构建时间**。
- **审阅限制**：未重新构建 Rust、未修改 `projects/`；全部 36 项日常回归均基于 PLAN-028 预建播放器与 PLAN-029 预建工程顺序独立复跑，零隐式编译。

## 2. 验收标准（`AC-01`–`AC-05`）与代码证据映射

| AC | 结论 | 代码、契约与测试证据 |
|---|---|---|
| **AC-01** | **通过** | `examples/onset_play/build.py` 导出 `stage="G"`、`preset_buildings`（`total=743`, `team1=6`, `team3=737`, `tactical_malis=14`：`core-bastion ×2`, `breach ×4`, `tank-fabricator ×2`, `beryllium-wall-large ×6`）及 `bldg_layers`（`bldg_base=20`, `bldg_top=21`, `bldg_team=22`）。独立核对 `map_4096.tilemap.json` / `map_2048.tilemap.json` 图层名与索引完全一致；逐格核验全部 14 座战术建筑锚点均命中真实瓦片；`tileset_4096.json` 与 `tileset_2048.json`（含 `main` 与 `compact`）均注册完全一致的透明 `"__empty"` 瓦片（`{"id": 2293, "name": "__empty", "atlas": "blank", "rect": [0, 0, 4, 4], "solid": false}`）。`test_onset_weapons_ai.py::preset_743_manifest_and_layers` 独立复跑通过（`0.233299s`）。 |
| **AC-02** | **通过** | 独立复跑 `tests/inspection/test_onset_weapons_ai.py` **6/6 PASS**（无 `--shots`，`0.233299s`–`4.071025s`，严格 `<= 10.000s`）：完整覆盖 12 槽位飞行实弹与 4 子步碰撞（`projHits=11, pierceHits=4, malisBldgsDestroyed=1`）、敌方 `breach` 还击与友军 `evoke` 修复光束（`enemyTurretShots=1, stell0Hp=680, repaired=6`）、敌方 `tank-fabricator` 动态产兵（`enemyUnitsSpawned=2`）、`breach` 缺弹负例（`turretNoAmmo=1`）、双核心连锁爆破与胜利（`chainDestroyed=12, malisBldgsDestroyed=14, victory=true`）、`Fallback 2048` 切包擦除保持（`pack=fallback, malisBldgsDestroyed=2`）。 |
| **AC-03** | **通过** | 全部 6 张截图（`01_pierce_wall_breach.png`..`06_weapons_ai_2048.png`）均晚于 `projects/{main,compact}` 并以 `MediaResolution: "high"` 逐张核验通过（详见第 5 节）。主包 4096 与备包 2048 的被毁 `beryllium-wall-large` 均真实从瓦片层擦除，被毁 Malis 核心均露出下方黑白斜纹 `core-zone`；`BUILD · STAGE G` 标题清晰、零 HUD 重叠。 |
| **AC-04** | **通过** | 独立复跑 Stage F/E/D/C/B 全部 5 套既有回归（**30/30 PASS**，无 `--shots`，单项 `0.083262s`–`2.455864s`），连同 Stage G 合计 **36/36 PASS** 且全部 `<= 10.000s`。卫生检查：`py_compile` 7/7 OK、Markdown 相对链接 `889/889`（0 失效）、`git diff --check` exit `0`、`specs.json` 数量为 `0`。 |
| **AC-05** | **通过** | 独立 `T-06` 终审结论为 **`pass`**，见第 6–7 节注记、冻结文档增量与合并门禁。 |

## 3. 代码质量与规范增量（`SD-01`）核验

- **`examples/onset_play/onset_play.at`**（`git grep` 调用点审计）：
  - `apply_armor(dmg, armor)`（`min_d = max(1, dmg / 10)`，`max(min_d, dmg - armor)`）与 `scale_bldg_dmg(dmg, bldg_pct)`（`max(1, (dmg * bldg_pct) / 100)`）准确对齐 Mindustry `Damage.applyArmor` 与 `buildingDamageMultiplier`（`breach` 铍弹 `30%`）。
  - `damage_enemy` 仅由 `step_projectiles`（line 2953）与玩家飞船 `evoke` `do_fire`（line 2732）调用；友军 `stell`（line 3103）、友军 `breach`（line 3143）、敌守卫/动态 `stell`（line 3181）与敌 `breach`（line 3213）**全部改为调用 `fire_proj`（零瞬时扣血）**。
  - `step_projectiles` 覆盖全部 12 槽位（`pr_0..pr_11`），每 tick **4 子步**（`while sub < 4 && alive == 1`, `vx * 0.25`, `vy * 0.25`）检测碰撞与穿透。
  - `ready` 初始化全部 16 座 Malis 战术实体（2 核心、2 守卫、4 `breach`、2 `tank-fabricator`、6 `beryllium-wall-large`）+ 4 动态敌 `stell` 槽位（`16..19`）。
  - `erase_bldg_tile(ax, ay)` 经 `set_tile` 将 `bldg_base`/`bldg_top`/`bldg_team` 三层 anchor 格写入透明 `"__empty"`（`2293`）；在 `destroy_single_enemy` 与 `spawn_active_cmds`（由 `zone_entered` 调用）两处均触发，确保切包不复活。
  - 核心摧毁（`kd == 1`）按 `base` 归属连锁销毁 `k = 4..15` 同基地建筑（Base 1: `7` 座、Base 2: `5` 座，合计 `chainDestroyed = 12`，连同 2 核心 `malisBldgsDestroyed = 14`）。
  - 友军 `stell` 出生 `850 HP` / `armor = 6`（阵亡隐藏节点并递增 `tanksLost`）；友军 `breach` 按 `2 Be/shot`、单批上限 `8` 装填，缺弹置位 `turretNoAmmo = 1`；`evoke` 在 `update` 中对 `10.0` 格内受损友军 `stell` 执行 `+15 HP`（上限 `850`）修复并产生火花粒子。
- **既有测试改动审计**：
  - `test_onset_build.py`、`test_onset_combat.py`、`test_onset_logistics.py`、`test_onset_audio_fx.py` 仅将 `stage` 允许列表扩展至包含 `"G"`；`test_onset_audio_fx.py::fabricate_stell_and_turret_fire_fx` 在开火后拆除炮塔退回 `25 Be` 以适配 Stage G 真实批量装填弹药机制（符合规则，未弱化断言）。
- **SD-01 与文档增量**：
  - `examples/onset_play/README.md` 已同步 Stage G 机制与回归命令；`supersedes_spec_components: []`、`new_spec_components: []`、`touched_goals: []`；`specs.json` 为 `0`。

## 4. 本次独立复跑实测结果与耗时（无 `--shots`，`<= 10.000s`）

全部 36 项用例均基于 PLAN-028 预建播放器与 PLAN-029 工程顺序独立复跑（未开启 `--shots`）：

### 4.1 Stage G `tests/inspection/test_onset_weapons_ai.py`（6/6 PASS）

| Case ID | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | 关键输出 | Result / `<=10s` |
|---|---:|---:|---:|---:|---|---|
| `preset_743_manifest_and_layers` | `0.232675` | `0.000010` | `0.000614` | `0.233299` | `total=743, tactical_malis=14` | **PASS** |
| `real_flying_projectile_armor_and_pierce` | `0.079209` | `1.867807` | `0.000541` | `1.947557` | `projHits=11, pierceHits=4, malisBldgsDestroyed=1` | **PASS** |
| `enemy_malis_breach_counterfire_and_repair` | `0.081059` | `2.388349` | `0.000490` | `2.469899` | `enemyTurretShots=1, stell0Hp=680, repaired=6` | **PASS** |
| `enemy_tank_fabricator_spawns_malis_stell` | `0.078396` | `2.117377` | `0.000533` | `2.196306` | `enemyUnitsSpawned=2` | **PASS** |
| `core_destruction_chain_explosion_and_ammo_guard` | `1.848644` | `2.221941` | `0.000440` | `4.071025` | `turretNoAmmo=1, chainDestroyed=12, malisBldgsDestroyed=14, victory=true` | **PASS** |
| `fallback_2048_destroyed_buildings_persist` | `0.064207` | `1.770392` | `0.000439` | `1.835037` | `pack=fallback, malisBldgsDestroyed=2` | **PASS** |

### 4.2 Stage F `tests/inspection/test_onset_audio_fx.py`（6/6 PASS）

| Case ID | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | 关键输出 | Result / `<=10s` |
|---|---:|---:|---:|---:|---|---|
| `audio_assets_and_manifest_parity` | `0.069442` | `0.013544` | `0.000276` | `0.083262` | 清单/SHA-256 一致 | **PASS** |
| `ambient_bgm_and_build_sfx_fx` | `0.070451` | `1.535973` | `0.000499` | `1.606923` | `ambient=1.0, spatial=2, particles=22, sfx_count=6` | **PASS** |
| `evoke_fire_and_mine_beam_fx` | `0.070991` | `1.505787` | `0.000428` | `1.577207` | `particles=14, has_shoot=true, has_mine=true` | **PASS** |
| `fabricate_stell_and_turret_fire_fx` | `0.068375` | `1.827890` | `0.000403` | `1.896669` | `combat=1.0, particles=70, tanks="1"` | **PASS** |
| `malis_core_explosion_and_victory_audio` | `0.067527` | `2.181866` | `0.000470` | `2.249864` | `victory="true", bgm="victory", particles=160` | **PASS** |
| `fallback_2048_audio_fx_parity` | `0.065158` | `1.522243` | `0.000451` | `1.587852` | `pack="fallback", ambient=1.0, particles=16` | **PASS** |

### 4.3 Stage E `tests/inspection/test_onset_combat.py`（6/6 PASS）

| Case ID | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | Result / `<=10s` |
|---|---:|---:|---:|---:|---|
| `manifest` | `0.077807` | `0.032902` | `0.000221` | `0.110929` | **PASS** |
| `fabricate_stell_tank` | `0.071282` | `2.384107` | `0.000476` | `2.455864` | **PASS** |
| `rts_command_and_move` | `0.069057` | `1.839975` | `0.000513` | `1.909544` | **PASS** |
| `breach_turret_and_damage` | `0.067497` | `1.638001` | `0.000431` | `1.705929` | **PASS** |
| `destroy_malis_cores_victory` | `0.065664` | `2.127706` | `0.000477` | `2.193847` | **PASS** |
| `pack_2048_combat` | `0.065548` | `1.791461` | `0.000420` | `1.857429` | **PASS** |

### 4.4 Stage D `tests/inspection/test_onset_logistics.py`（6/6 PASS）

| Case ID | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | Result / `<=10s` |
|---|---:|---:|---:|---:|---|
| `manifest` | `0.064375` | `0.033327` | `0.033824` | `0.131526` | **PASS** |
| `power_grid_and_beam_node` | `0.073149` | `1.713192` | `0.000392` | `1.786733` | **PASS** |
| `router_and_bridge_logistics` | `0.071947` | `1.914141` | `0.000395` | `1.986483` | **PASS** |
| `smelt_silicon_chain` | `0.068612` | `1.965688` | `0.000429` | `2.034729` | **PASS** |
| `evoke_mine_and_controls` | `0.070372` | `1.612874` | `0.000400` | `1.683645` | **PASS** |
| `pack_2048_logistics` | `0.064588` | `1.767373` | `0.000405` | `1.832366` | **PASS** |

### 4.5 Stage C `tests/inspection/test_onset_build.py`（6/6 PASS）

| Case ID | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | Result / `<=10s` |
|---|---:|---:|---:|---:|---|
| `manifest` | `0.064615` | `0.033749` | `0.000220` | `0.098584` | **PASS** |
| `build_ghost_and_rotate` | `0.065257` | `1.609595` | `0.000408` | `1.675261` | **PASS** |
| `mine_and_transport_to_core` | `0.073612` | `1.800304` | `0.000415` | `1.874332` | **PASS** |
| `turbine_power_on_vent` | `0.066517` | `1.579809` | `0.000390` | `1.646716` | **PASS** |
| `wall_and_deconstruct_refund` | `0.071109` | `1.543730` | `0.000381` | `1.615220` | **PASS** |
| `pack_2048_economy` | `0.073190` | `1.685533` | `0.000413` | `1.759136` | **PASS** |

### 4.6 Stage B `tests/inspection/test_onset_play.py`（6/6 PASS）

| Case ID | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | Result / `<=10s` |
|---|---:|---:|---:|---:|---|
| `manifest` | `0.067978` | `0.034227` | `0.000216` | `0.102420` | **PASS** |
| `spawn_and_fly` | `0.068041` | `1.892024` | `0.000819` | `1.960885` | **PASS** |
| `aim_and_fire` | `0.071424` | `1.936142` | `0.000801` | `2.008368` | **PASS** |
| `camera_modes` | `0.069963` | `1.922601` | `0.000721` | `1.993285` | **PASS** |
| `pack_2048` | `0.067089` | `1.872411` | `0.000557` | `1.940058` | **PASS** |
| `pack_switch_and_layers` | `0.067806` | `1.914976` | `0.000526` | `1.983308` | **PASS** |

*(注：首轮复跑误传旧 `--case` 名触发 argparse 错误的 24 项已立即改用真实 `--case` 名完整补跑，全部 36/36 PASS。)*

## 5. 全部 6 张截图高清目视核验结论（`AC-03` PASS）

全部 6 张 PNG 均以 `MediaResolution: "high"` 逐张核验（时间戳均晚于 `projects/{main,compact}`）：

- `01_pierce_wall_breach.png`（Main 4096）：右侧清晰显示 `BUILD · STAGE G`、`Placed Breach`；底部显示 `Main 4096`、`BGM: combat`、`Malis: 2/2`；友军 `breach` 炮塔向北发射，可见火花粒子与冲击波环，被击穿的 `beryllium-wall-large` 瓦片已真实擦除并露出弹坑；无 HUD 重叠。
- `02_malis_breach_counterfire.png`（Main 4096）：右侧 `BUILD · STAGE G`，`Mode: Siege Cam`，`BGM: victory`，`VICTORY — THE ONSET CAPTURED!`；被摧毁的 Malis 核心真实擦除并露出黑白斜纹 `core-zone`；无 HUD 重叠。（参见注记 `N-03`。）
- `03_malis_fab_spawns.png`（Main 4096）：`Mode: Scout Malis 2`、`BGM: combat`、`Stell:3 Malis:1/2`，清晰展示 Malis 核心 2 及其周围传送带与防御结构，无 HUD 重叠。（参见注记 `N-03`。）
- `04_core1_chain_boom.png`（Main 4096）：`Mode: Siege Cam`、`BGM: combat`、`Malis: 1/2`；Malis 核心 1 已真实擦除并露出黑白斜纹 `core-zone`，下方可见焦痕弹坑与爆炸火花粒子；无 HUD 重叠。
- `05_core2_victory_erased.png`（Main 4096）：`Mode: Siege Cam`、`State: VICTORY`、`Malis: 0/2`、`BGM: victory`；双核心均被擦除露出 `core-zone` 斜纹，底部胜利横幅清晰居中、无 HUD 重叠。
- `06_weapons_ai_2048.png`（Fallback 2048）：底部状态栏切换为 `Fallback 2048`（`Be: 101`, `BGM: combat`），左侧高亮 `Fallback 2048`；与主包同区域的被毁 `beryllium-wall-large` 瓦片在切包后仍保持真实擦除并露出焦痕（进一步击穿相邻大墙），无 HUD 重叠。

## 6. 非阻塞注记（Non-blocking Notes）

- **`N-01`（过期注释）**：`examples/onset_play/onset_play.at` line 3260 注释仍写 `(2 sub-steps/tick)`，实际代码已升级为 **4 子步**（`while sub < 4 && alive == 1`，`vx * 0.25`）。建议随下阶段顺手修正。
- **`N-02`（轻微坐标偏移）**：`examples/onset_play/onset_play.at` lines 3148–3149 更新动态敌方 `stell`（`e >= 16`）时先修改 `ex` 再用 `fx - ex` 计算 `ey`，会产生极小的单步方向偏移；不影响任何碰撞/战斗不变量或测试。
- **`N-03`（截图取景时机）**：`02_malis_breach_counterfire.png` 在 `evoke` 北飞 372 步后才截图，彼时友军 `stell` 已击破双核心（画面接近 `05_core2_victory_erased.png`）；`03_malis_fab_spawns.png` 镜头中心在 `Malis Core 2 (294, 223)`，未直接框入位于东北侧 `(303, 211)` / `(307, 211)` 的 `tank-fabricator`。对应自动化断言（`enemyTurretShots=1, stell0Hp=680, repaired=6, enemyUnitsSpawned=2`）均通过，仅作为后续视觉采样优化建议。
- **`N-04`（计划文档同步）**：主检出 `docs/plans/029-onset-weapons-buildings-ai.md` frontmatter 仍为 `status: executing`，且 §0/§2 仍保留 `2` 子步描述（§9 与代码已为 `4` 子步），待 T-07 合入归档时统一同步；按审阅边界本评审未修改主检出。

## 7. 冻结文档增量与待闭环门禁（`T-07 merge`）

- **本轮评审提交**：独立 doc-only commit 仅新增 `docs/reviews/029-onset-weapons-buildings-ai.md`，保持 `reviewed_commit: 392d4e748445af407f02c1e784099a84ea8e8b69` 不变。
- **T-07 merge 待办**：
  1. 在主检出 `D:/autostack/autustry` 更新 `docs/plans/029-onset-weapons-buildings-ai.md` §9 `stage: review` 回执与状态（`pass` → `reviewed` → `merged`），并同步 `N-04` 子步数描述；
  2. 同步 `docs/designs/autustry-game.md`、`docs/roadmaps/autustry.md` 与交付报告 `docs/reports/029-onset-weapons-buildings-ai.md`，归档计划至 `docs/plans/archive/`；
  3. 快进合入本地 `main`（不推送远端、不写 `specs.json`），受护清理工作树 `D:/autostack/.wt/autustry-029/autustry` 与分支 `plan-029-onset-weapons-buildings-ai`。
