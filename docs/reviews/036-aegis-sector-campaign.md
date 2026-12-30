# PLAN-036 独立终审报告 · Stage N：Erekir 第二关 `Sector 88: Aegis` 完整可玩接入

- **Plan ID & Revision**: `PLAN-036`（`aegis-sector-campaign`），`plan_revision: 1`
- **Review Scope**: `review_scope: final`
- **Verdict**: **`pass`**（绑定 `reviewed_commit: 1af6906208887aa1b64b023737a283f6e00e7e8d`）
- **Reviewer**: 独立终审子代理（`T-06`，与 `T-01`–`T-05` 实施会话隔离；独立完成 git 基线与 diff 审计、复用 `--release` 播放器与 `aegis.msav` SHA-256 核验、`metrics.json` 校验、全部新增/改动代码审阅、`py_compile` 16/16 与 `git diff --check`、`extract_onset` 校验、全部 6 张高清截图逐张目视核验、`test_aegis_play.py` **8/8** 与 Onset 非回归 **12/12**（合计 **20/20**）串行复跑及 `saves/` 无残留核验；未修改任何实现代码、未合入工作树、未推送远端、未写入 `specs.json`）
- **Reviewed At**: 2026-12-30

## 1. 冻结基线与范围核验

| 仓库 / 资产 | 工作树 / 路径 | 分支 | 基线 commit | 精确 `reviewed_commit` / 身份 | 工作树状态 | `git diff --check` | `specs.json` |
|---|---|---|---|---|---|---|---|
| `autustry`（共享计划） | `D:/autostack/autustry` | `main` | `cfa9ff3e4a3a9c29ef604b26a4736d99f23cd2a4`（`origin/main` `cc6e806` ahead 2） | 主检出 `docs/plans/036-aegis-sector-campaign.md`（`plan_revision: 1`, 审前 `status: execution_done`） | 审后仅提交本评审与 Plan §9 doc-only commit | — | `0` |
| `autustry`（实施工作树） | `D:/autostack/.wt/autustry-036/autustry` | `plan-036-aegis-sector-campaign` | `7cf94dc08048a34f6223770880b1d6f61c311d20`（merge-base 精确一致） | **`1af6906208887aa1b64b023737a283f6e00e7e8d`**（8 文件，`+2686 / -3`） | clean（未改动、未合入） | exit `0` | `0` |
| `examples/onset_play/` | 工作树内 | — | — | `git diff 7cf94dc..1af6906 -- examples/onset_play/` 为空 | 未触碰 | — | — |
| `auto-ui` / `auto-lang` / Rust | — | — | — | PLAN-036 零改动（直接复用 PLAN-028 预建 `--release` `age-2d-window.exe`） | 未触碰 | — | — |

- **变更文件清单（`git diff --name-status 7cf94dc..1af6906`）**：
  - `M assets/ATTRIBUTION.md`（+8 行，登记 `maps/erekir/aegis.msav` 字节数与 SHA-256）
  - `A assets/maps/erekir/aegis.msav`（`43467` B，SHA-256 `6d22c625c5d5768e2dc221ecde75349799e293ce686940b345d65a9ae08ec623`，精确匹配冻结基线）
  - `M examples/onset/build.py`（+3 行，补入 `reinforced-bridge-conduit` 与 `reinforced-payload-conveyor`）
  - `M examples/onset/rules.py`（+20 / -3，通用化 `extract_erekir_map()`，`extract_onset()` 保留为 512×512 薄包装）
  - `A examples/aegis_play/README.md`（26 行）
  - `A examples/aegis_play/build.py`（743 行）
  - `A examples/aegis_play/aegis_play.at`（1456 行）
  - `A tests/inspection/test_aegis_play.py`（433 行）
- **复用 `--release` 播放器核验**：
  - 路径：`D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/bin/age-2d-window.exe`
  - SHA-256：`920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`（精确匹配冻结基线）。
- **产物与时间戳溯源核验**：
  - `projects/main/project/{project.json, aegis_play.at}`：`2026-12-30 05:26:04Z`
  - `projects/compact/project/project.json`：`2026-12-30 05:26:06Z`
  - 6 张交付截图：`2026-12-30 05:26:09Z`–`05:28:14Z`（**全部严格晚于最终 `main`/`compact` 构建**）
  - `projects/main/project/saves` 与 `projects/compact/project/saves` 在复审前及 20/20 回归后均不存在（`NO_SAVES_DIRS`）。
- **审阅限制**：未重新编译 Rust、未修改 `projects/`、未进行桌面双击 `Open-Aegis-Play.cmd` 交互式启动；全部 20 项日常回归均基于预建播放器与预建工程串行（1 worker）复跑，零隐式编译。

## 2. 验收标准（`AC-01`–`AC-05`）与代码证据映射

| AC | 结论 | 代码、契约与测试证据 |
|---|---|---|
| **AC-01** | **通过** | `main/metrics.json` 与 `compact/metrics.json` 均记录 `stage=="N"`、`sector=="aegis"`、`sector_id==88`、`map_size==[400, 400]`、`building_centers==576`、`len(core_zone_clusters)==3`（`0=(102..105,160..163)`、`1=(175..178,289..292)`、`2=(204..207,139..142)`，每簇 `16` 格）、`next_sector=="lake"`、`source_sha256=="6d22c625c5d5768e2dc221ecde75349799e293ce686940b345d65a9ae08ec623"`。`aegis_manifest` 独立复跑通过（`0.165469s`）。 |
| **AC-02** | **通过** | 独立复跑 `tests/inspection/test_aegis_play.py` **8/8 PASS**（无 `--shots`，`0.165469s`–`4.894452s`，零重试、全部严格 `<= 10.000s`），完整覆盖预建 Sharded 电网（`+180` 电 / `6` 链路）、`vent-condenser` `3×3` 喷口拒建与落位、`reinforced-conduit`/`liquid-router`/`bridge-conduit`（3–4 格桥接）液体 BFS、`impact-drill` 矿/电/水三门控（`drillOreBlocked=1`, `impactNoPower>=1`, `impactNoWater>=1`）与产钨（`tungstenMined=8`）、`tungsten-wall` 建扣 `6 Tu`/拆退 `+6 Tu`、雷达通电揭雾（`radarActive=1`, `fogRadius=34`, `fogRevealed=222 > 112`）、前线核心 `core-zone`/敌核存活双负例守卫与落位（`coreZoneBlocked=2`, `playerCores=2`）、Malis 核心摧毁与 `Sector 41: Lake` 解锁（`victory=true`, `lakeUnlocked=1`, `lakeStatus="UNLOCKED!"`）、暂停/调音/Slot 1 存读档与 Fallback 2048 冷启对等（`pack="fallback"`, `power="180"`）。 |
| **AC-03** | **通过** | 全部 6 张高清 PNG（`01_aegis_spawn_base.png`..`06_aegis_2048_parity.png`）严格晚于最终构建，经 `MediaResolution: "high"` 逐张目视核验通过（详见第 5 节），HUD 零重叠、零裁剪、零文本截断。 |
| **AC-04** | **通过** | `extract_onset(assets/maps/erekir/onset.msav)` 返回 `512 512 743 3`；独立复跑 `test_onset_techtree_core.py`（6/6）+ `test_onset_play.py`（6/6）= **12/12 PASS**（`0.097160s`–`2.795668s`，零重试）；`py_compile` **16/16 OK**；`git diff --check 7cf94dc..1af6906` exit `0`；`examples/onset_play/` 零改动；`saves/` 无残留；`specs.json` 计数 `0`。 |
| **AC-05** | **通过** | 独立 `T-06` 终审结论为 **`pass`**（附非阻塞注记 `N-01`–`N-05`，见第 6 节）。 |

## 3. 代码 diff 关键不变量审计（`7cf94dc..1af6906`）

- **显式 `min_size`**：`examples/aegis_play/build.py::btn()` 为全部新建按钮统一设置 `min_size=[w, h]`。
- **真实 `aegis.msav` 双门控与校验**：
  - `try_place_vent_cond` 遍历 `3×3`（`dx, dy ∈ -1..1`）校验 `aegis_tile_kind == 2`（喷口），不满足则递增 `ventBlocked` 并拒建；
  - `try_place_impact_drill` 遍历 `4×4`（`dx, dy ∈ -1..2`）校验 `aegis_tile_kind == 3`（钨矿），不满足则递增 `drillOreBlocked` 并拒建；`update()` 执行电（`pw`）与水（`hw`）双门控，缺电记 `impactNoPower`，缺水记 `impactNoWater`，二者俱全每 3 tick 产 `+4 Tu`；
  - `try_place_tuwall` 校验并扣除 `6 Tu`，`try_decon` 移除并全额退还 `+6 Tu`；
  - `spawn_radar_reveal` 在通电 `radar`（造价 `10B/50G/60S`）激活时调用 `reveal_fog_circle(..., 34.0)` 并更新 `fogRadius=34`；
  - `try_place_fcore` 依次执行非 `core-zone`、Malis 主核（`2110000`）存活、`cl==1` 已建及 `100 Be` 校验。
- **`Sector 41: Lake` 解锁**：`damage_malis` 在 `e == 0` 击破时擦除核心瓦片、播放爆炸/胜利音效，置 `enemyCores=0`、`victory=1`、`lakeUnlocked=1` 并显示 `victory_bar`。
- **`> 10.000s` 日常守卫**：`tests/inspection/test_aegis_play.py` 末尾含严格 `if not args.shots and t_end - START > 10.0: raise TimeoutError(...)`。

## 4. 本次独立复跑实测结果与耗时（无 `--shots`，串行 1 worker）

全部 **20/20** 用例首轮通过、零重试、零超过 `10.000s`（总 min `0.097160s` / max `4.894452s`）。

### 4.1 Stage N `tests/inspection/test_aegis_play.py`（8/8 PASS）

| Case ID | `prep` (s) | `checks` (s) | `seconds` | 关键返回值 | Result |
|---|---:|---:|---:|---|---|
| `aegis_manifest` | `0.165310` | `0.000158` | `0.165469` | `sector_id=88, building_centers=576, clusters=3` | **PASS** |
| `aegis_spawn_and_prebuilt_grid` | `0.079499` | `1.513909` | `1.593408` | `power=180, powerLinks=6, fogRevealed=112` | **PASS** |
| `vent_condenser_and_liquid_network` | `0.095924` | `1.707570` | `1.803494` | `ventBlocked=1, ventConds=1, liquidNodes=5, waterFlow=0` | **PASS** |
| `impact_drill_gates_and_tungsten_mining` | `0.071872` | `4.103277` | `4.175149` | `tungstenMined=8, waterFlow=30, impactNoPower=1, impactNoWater=1, liquidWatered=10, tungstenAfterBuild=2` | **PASS** |
| `tungsten_wall_and_radar_fog_reveal` | `0.067491` | `1.573074` | `1.640565` | `radarActive=1, fogRadius=34, fogRevealed=222` | **PASS** |
| `aegis_forward_core_zone_guards` | `0.091127` | `1.602957` | `1.694085` | `coreZoneBlocked=2, playerCores=2` | **PASS** |
| `aegis_combat_victory_unlocks_lake` | `0.100487` | `1.718014` | `1.818501` | `tanks=4, victory=true, lakeUnlocked=1, lakeStatus="UNLOCKED!"` | **PASS** |
| `aegis_save_load_pause_and_2048_parity` | `3.339096` | `1.555356` | `4.894452` | `pack="fallback", power=180, volMusic=75` | **PASS** |

### 4.2 Onset 非回归（12/12 PASS，基线 `plan-035/autustry-techtree-core/projects`）

| 测试脚本 | Case ID | `seconds` | Result |
|---|---|---:|---|
| `test_onset_techtree_core.py` | `techtree_core_manifest` | `0.097160` | **PASS** |
| `test_onset_techtree_core.py` | `tech_tree_prerequisites_and_research_unlock` | `2.074458` | **PASS** |
| `test_onset_techtree_core.py` | `tech_lock_mode_blocks_and_unlocks_build` | `1.983178` | **PASS** |
| `test_onset_techtree_core.py` | `forward_core_zone_guards_and_placement` | `2.346845` | **PASS** |
| `test_onset_techtree_core.py` | `aegis_campaign_sector_unlock_on_victory` | `2.795668` | **PASS** |
| `test_onset_techtree_core.py` | `fallback_2048_techtree_core_parity` | `1.948896` | **PASS** |
| `test_onset_play.py` | `manifest` | `0.117509` | **PASS** |
| `test_onset_play.py` | `spawn_and_fly` | `2.387400` | **PASS** |
| `test_onset_play.py` | `aim_and_fire` | `2.586472` | **PASS** |
| `test_onset_play.py` | `camera_modes` | `2.570438` | **PASS** |
| `test_onset_play.py` | `pack_2048` | `2.571616` | **PASS** |
| `test_onset_play.py` | `pack_switch_and_layers` | `2.410689` | **PASS** |

- `extract_onset(assets/maps/erekir/onset.msav)`：`512 512 743 3`（精确不变）。

## 5. 全部 6 张截图高清目视核验结论（`AC-03` PASS）

全部 6 张 PNG 均以 `MediaResolution: "high"` 逐张核验（时间戳 `05:26:09Z`–`05:28:14Z`，严格晚于 `main` `05:26:04Z` 与 `compact` `05:26:06Z` 构建）：

- `01_aegis_spawn_base.png`（475,162 B）：左栏、顶栏资源（`Be:450 Gr:220 Si:220 Tu:0 Pwr:+180 H2O:0/s Stell:0 Malis:1/1`）、操作条、小地图、`aegis.tungsten` 指南 toast、右侧 12 工具建造栏与底栏全部清晰无重叠、无裁剪。
- `02_aegis_water_tungsten_drill.png`（480,204 B）：显示 `Be:228 Gr:140 Si:150 Tu:2 Pwr:+180 H2O:30/s`、`Vents: 1 Liq: 10`、`Drills: 1 Tu: 8`、`TuW: 1`、`Fog:158`、`Placed Tungsten Wall`；HUD 零重叠无截断。（世界内垂直光束/桥管跨度贴图方向见 `N-01`。）
- `03_aegis_radar_fog_reveal.png`（472,540 B）：雷达落位于核心左侧，状态显示 `Radar: 1 Rad: 34`、`Fog:222`（较出生 `112` 显著扩雾）；HUD 清晰无重叠。
- `04_aegis_forward_core.png`（395,378 B）：摧毁 Malis 核心后前线 Sharded 核心落位于 `core-zone`（`Cores: 2`, `Malis:0/1`, `Lake: UNLOCKED!`），下方 `VICTORY — SECTOR 88 AEGIS CAPTURED!` 横幅清晰无遮挡。（核心东侧擦除后显露的暗底矩形见 `N-04`。）
- `05_aegis_victory_campaign_lake.png`（382,254 B）：`EREKIR CAMPAIGN · SECTOR TREE` 弹窗居中完整，三张卡片（`SECTOR 10 The Onset CAPTURED`、`SECTOR 88 Aegis (Active) Malis Core: 0/1`、`SECTOR 41 Lake UNLOCKED!`）、检查表与 `Back to Aegis [C]` 按钮零重叠、零截断。
- `06_aegis_2048_parity.png`（470,556 B）：底栏明确显示 `Fallback 2048`，与 `01_aegis_spawn_base.png` 布局、资源、电网（`Pwr:+180`）与迷雾（`Fog:112`）完全对等，零重叠、零截断。

## 6. 非阻塞注记（Non-blocking Notes）

- **`N-01`（垂直光束与桥管跨度贴图未按 90° 旋转）**：`examples/aegis_play/aegis_play.at` 中 `recompute_power`（L333, L368）与 `recompute_liquid`（L490）生成 `pb_*` 与 `ls_*` 时仅传 `(blen, 0.25)` / `(sl, 0.7)` 水平尺寸且未带旋转角，导致 `02_aegis_water_tungsten_drill.png` 中垂直方向的桥管跨度与电网光束以水平贴图绘制。BFS 连通性与双门控断言无误，建议后续 Stage O/打磨阶段补齐垂直旋转或交换宽高。
- **`N-02`（`post_load` 未回写 script 整数 `state`、2048 对等用例为冷启）**：`on_sig`（L1429）的 `post_load` 分支仅复位 `gameState`/`modal` 并刷新 UI，未将 `kv_load` 恢复的资源/解锁 KV 同步回 `state` 整数桶；`aegis_save_load_pause_and_2048_parity` 对 `Fallback 2048` 采用冷启动校验而非在已有建造后点击 `pack_2048` 触发 `zone_entered`（尽管脚本已实现 `replay_built` 与 `replay_fog_revealed`）。建议后续补充热切包与状态回写断言。
- **`N-03`（Malis `tank-fabricator` 未主动定时出兵）**：`init_prebuilt_aegis` 将 2 座 Malis `tank-fabricator` 注册为可摧毁目标（`hp=140, sz=3`），`update()`（L1139–L1140）仅在玩家接近 `y < 230` 时置 `mlogBeginBuild=true` 并在战役弹窗展示，未实现敌方坦克定时出兵循环。当前 `AC-01..AC-04` 未要求敌方主动出兵。
- **`N-04`（`try_place_fab` 默认置 `pw=1` 及 `04` 截图暗底块）**：`try_place_fab`（L1060）直接置 `pw=1` 而未校验是否接入光束电网；`04_aegis_forward_core.png` 中 Malis 核心东侧擦除后显露暗色矩形底块（无 HUD 遮挡）。建议后续打磨阶段收敛。
- **`N-05`（未实机双击 `Open-Aegis-Play.cmd`）**：本轮按预建播放器无头脚本方式完成 20/20 与 6/6 高清截图核验，未做桌面交互式窗口验证。

## 7. 冻结文档增量与待闭环门禁（`T-07 merge`）

- **规范增量**：`SD-01`（扩展 `examples/onset/rules.py` 提供通用 `extract_erekir_map()` 并保持 `extract_onset()` 兼容；新增 `examples/aegis_play/` 实现 `Sector 88: Aegis` `400×400` 完整可玩包、水-电-钨生产链、钨墙、雷达、前线核心、Malis 战斗与 `Sector 41: Lake` 解锁；`SD-02` 底层引擎零增量）。`supersedes_spec_components: []`、`new_spec_components: []`、`touched_goals: []`；零 `specs.json` 写入。
- **本轮评审提交**：在 `D:/autostack/autustry` `main` 提交 doc-only commit，包含 `docs/reviews/036-aegis-sector-campaign.md` 与 `docs/plans/036-aegis-sector-campaign.md`（`status: reviewed`, `current_step: 6`, `T-06` 勾选及 §9 `stage: review` 回执）；不改写工作树与 `reviewed_commit: 1af6906208887aa1b64b023737a283f6e00e7e8d`，不推送远端。
- **T-07 merge 待办**：
  1. 变基快进合入本地 `main`（不推送 Stage N、不写 `specs.json`）；
  2. 发布 `docs/reports/036-aegis-sector-campaign.md`，同步 `docs/designs/autustry-game.md`、`docs/roadmaps/autustry.md`、`docs/roadmaps/autustry-game.md`；
  3. 归档 `docs/plans/036-aegis-sector-campaign.md` 至 `docs/plans/archive/` 并受护清理工作树 `D:/autostack/.wt/autustry-036/autustry` 与分支 `plan-036-aegis-sector-campaign`。
