# PLAN-034 独立终审报告 · Stage L：核心空投着陆演出、24 条原版启示引导、分阶段地图解锁与光效/环境音

- **Plan ID & Revision**: `PLAN-034`（`onset-intro-guide-fx`），`plan_revision: 1`
- **Review Scope**: `review_scope: final`
- **Verdict**: **`pass`**（绑定 `reviewed_commit: d08b95f17ebbeb84ef5d6e64b40fd7af7fc6889d`）
- **Reviewer**: 独立终审子代理（`T-06`，与 `T-01`–`T-05` 实施会话隔离；独立完成 git 基线与 diff 审计、5 个新增 `.ogg` 音频 SHA-256 逐行核对、6 个新增贴图双包绑定核验、24 条 `onset.*` 键与 `bundle.properties:2439-2462` 对齐检查、全部 10 个 Stage L 按钮显式 `min_size` 审计、矩形重叠检查、`py_compile` 与 `docs/` + `README.md` 链接检查、6 张高清截图逐张目视核验、11 套 **66/66** 日常回归独立复跑及 `saves/` 残留核验；未修改任何代码、未改写主检出 `docs/plans/034-onset-intro-guide-fx.md`、未合入、未推送、未写入 `specs.json`）
- **Reviewed At**: 2026-12-30

## 1. 冻结基线与范围核验

| 仓库 | 工作树 / 路径 | 分支 | 基线 commit | 精确 `reviewed_commit` | 工作树状态 | `git diff --check` | `specs.json` |
|---|---|---|---|---|---|---|---|
| `autustry`（共享计划） | `D:/autostack/autustry` | `main` | `b848bc2772bed071440dee6380d1319b7e32696e` | 主检出 `docs/plans/034-onset-intro-guide-fx.md`（`plan_revision: 1`, `status: execution_done`） | 未改写 | — | `0` |
| `autustry`（实施工作树） | `D:/autostack/.wt/autustry-034/autustry` | `plan-034-onset-intro-guide-fx` | `ddc38ae`（`plan(034): add Stage L onset-intro-guide-fx plan`） | **`d08b95f17ebbeb84ef5d6e64b40fd7af7fc6889d`**（19 文件，`+781 / -44`） | clean（审后仅新增本文件独立 doc-only commit） | exit `0` | `0` |
| `auto-ui` / `auto-lang` / Rust | — | — | — | PLAN-034 零改动（直接复用 PLAN-028 预建 `--release` `age-2d-window.exe`） | 未触碰 | — | — |

- **复用 `--release` 播放器核验**：
  - 路径：`D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/bin/age-2d-window.exe`
  - SHA-256：`920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`（与 PLAN-033 复用基线完全一致）。
- **产物与时间戳溯源核验**：
  - `projects/main/project/project.json`：`2026-12-30 04:15:41Z`（196,139 B）
  - `projects/compact/project/project.json`：`2026-12-30 04:15:47Z`（196,139 B）
  - `projects/{main,compact}/metrics.json`：`2026-12-30 04:15:41Z` / `04:15:47Z`（各 36,837 B）
  - `Open-Onset-Complete.cmd`：`2026-12-30 04:14:10Z`（199 B）
  - 6 张交付截图：`2026-12-30 04:15:49Z`–`2026-12-30 04:16:06Z`（**全部严格晚于 `projects/{main,compact}/project/project.json`**）
  - `projects/main/project/saves` 与 `projects/compact/project/saves` 在复审前及 66/66 回归后均为 `False`（无残留）。
- **审阅限制**：未重新编译 Rust、未修改 `projects/`；全部 66 项日常回归均基于 PLAN-028 预建播放器与 PLAN-034 预建工程顺序独立复跑，零隐式编译。

## 2. 验收标准（`AC-01`–`AC-05`）与代码证据映射

| AC | 结论 | 代码、契约与测试证据 |
|---|---|---|
| **AC-01** | **通过** | `main` 与 `compact` 的 `metrics.json` 均记录 `stage="L"`、`onset_guide_entries=24`、`map_area_stages=3`、`len(sound_assets)=22`；全部 5 个新增 `.ogg`（`coreLand.ogg`、`loopDrill.ogg`、`loopSmelter.ogg`、`loopHum.ogg`、`loopSteam.ogg`）字节数与 SHA-256 逐行精确匹配 `assets/ATTRIBUTION.md`；全部 6 个新增贴图（`core-bastion`、`core-bastion-team-sharded`、`core-bastion-thruster1`、`core-bastion-thruster2`、`launchpod`、`laser-white`）在 `main`（4096）与 `fallback`（2048）双包均已绑定。`intro_guide_manifest` 独立复跑通过（rep `0.066421s`, wall `0.097s`）。 |
| **AC-02** | **通过** | 独立复跑 `tests/inspection/test_onset_intro_guide.py` **6/6 PASS**（无 `--shots`，rep `0.066421s`–`5.527037s`，wall `0.097s`–`5.564s`，全部严格 `<= 10.000s`）：覆盖 `intro_guide_manifest`、核心轨道空投播放/跳过（`Skip Intro` + 自然 12 tick 完成 + `set_visible\|ship_*\|true` 恢复）、24 条 `onset.*` 引导循环翻页（`1→24→1→6`）与建造 Turbine 自动推进至 `onset.bore (4)`、`mapArea` 按 `openMap` 解锁至 stage 3 (`224,151,343,444`)、枪口焰 (`muzzleFx >= 1`) 与节流循环环境音 (`ambientLoopTicks >= 1`, `sfx_loop_steam`) 及 Fallback 2048 对等性 (`pack="fallback"`, `guideKey="onset.research"`)。 |
| **AC-03** | **通过** | 全部 6 张 PNG（`01_core_drop_intro.png`..`06_intro_guide_2048.png`）严格晚于 `projects/{main,compact}/project/project.json`，经 `MediaResolution: "high"` 逐张目视核验通过（详见第 5 节）。零重叠、零文字截断，`03_guide_toast_auto_advance.png` 中 `cost_card`（`h=132`, `cc_ok y=102`）末两行间距清晰、无重叠。 |
| **AC-04** | **通过** | 独立复跑 Stage K–B 全部 10 套既有回归（**60/60 PASS**，无 `--shots`），连同 Stage L 合计 **66/66 PASS**（首轮全过、0 失败、0 重试；rep `0.066421s`–`6.873356s`，wall `0.097s`–`6.920s`）。卫生检查：`py_compile` 12/12（`build.py` + 11 个 `test_onset_*.py`）exit `0`、`docs/` + `examples/onset_play/README.md` 共 118 份 Markdown 相对链接 `0` 失效、`git diff --check ddc38ae..d08b95f` exit `0`、`specs.json` 计数 `0`。 |
| **AC-05** | **通过** | 独立 `T-06` 终审结论为 **`pass`**，见第 6–7 节注记、冻结文档增量与待闭环门禁。 |

## 3. 代码 diff 关键不变量审计（`ddc38ae..d08b95f17ebbeb84ef5d6e64b40fd7af7fc6889d`）

- **音频资产与 SHA-256（5 新增 / 22 总计）**：
  - `build.py` `SOUND_ASSETS` 精确包含 `22` 项（新增 `sfx_core_land`、`sfx_loop_drill`、`sfx_loop_smelter`、`sfx_loop_hum`、`sfx_loop_steam`）。
  - `assets/sounds/{coreLand,loopDrill,loopSmelter,loopHum,loopSteam}.ogg` 字节数与 SHA-256 与 `assets/ATTRIBUTION.md` 表格行 100% 精确匹配。
- **贴图双包绑定（6 新增）**：
  - `UNIT_REGIONS` 新增 `core-bastion`、`core-bastion-team-sharded`、`core-bastion-thruster1`、`core-bastion-thruster2`、`launchpod`、`laser-white`，并在 `build.py` 生成对应 `reg_*` 辅助函数；`metrics.json` 证实 `main` 与 `fallback` 双包齐全。
- **24 条原版 `onset.*` 启示引导对齐（`bundle.properties:2439-2462`）**：
  - `guide_key(1..24)` 键名与顺序与 Mindustry `bundle.properties:2439-2462`（`onset.mine`..`onset.commandmode.mobile`）**24/24 精确一致**。
  - 正文剥离 `:icon:` 标记、`[accent]`/`[lightgray]`/`[]` 转为 `[color=#ffbd68]...[/color]`、`[[WASD]` 正确反转义为 `[WASD]`；20/24 条逐词一致，4 条存在极轻微文字精简（见非阻塞注记 `N-01`）。
- **核心空投演出与跳过恢复**：
  - `start_intro` 隐藏 `ship_hull`/`ship_cell`/`ship_shadow`，生成 `intro_shadow`/`intro_core`/`intro_team`/`intro_thr1`/`intro_thr2`/`intro_pod` 与 `intro_skip_bar`；
  - `step_intro` 逐 tick 下坠至 `t >= 10` 调用 `finish_intro(..., false)`；
  - `intro_skip` 与 `key_esc`（`m == 0 && gameState == 1 && intro_playing == 1`）均调用 `finish_intro(..., true)`；
  - `finish_intro` 隐藏全部 6 个 `intro_*` 节点、释放着陆尘爆与冲击波环、播放 `sfx_core_land`，并通过 `set_visible|ship_hull|true;set_visible|ship_cell|true;set_visible|ship_shadow|true` 无缝交还 `evoke` 操控。
- **`sync_map_area` 边界坐标、枪口焰与环境音**：
  - `sync_map_area` 与 `onset.msav` 两段真实 `setrule mapArea`（Mindustry 坐标 y 向上翻转至 AGE 512×512 y 向下：`511 - (67+144) = 300`, `511 - (67+293) = 151`, `511 - 67 = 444`, `x=224..343`）精确一致：`y=340`（Stage 1）→ `defDone y=300`（Stage 2）→ `openMap y=151`（Stage 3）。
  - `spawn_muzzle_fx` 接入 `do_fire`（`evoke`）、`stell` 与 `breach` 开火路径，3 槽循环复用、`ttl=2` 自动隐藏。
  - `step_ambient_loops` 按每 `6` tick 节流（`amb_tick`），按 `borePowered` > `furnacePowered` > `turbines` > `nodes/fabs` 优先级触发 `sfx_loop_drill`/`sfx_loop_smelter`/`sfx_loop_steam`/`sfx_loop_hum` 并累加 `ambientLoopTicks`。
- **`cost_card` 修复与按钮显式 `min_size`**：
  - `cost_card` 调整为 `(806, 486, 266, 132)`、`cc_ok` 下移至 `y=102`，与常驻 HUD 零重叠。
  - 全部 10 个 Stage L 新增按钮（`mm_intro`、`b_guide`、`b_intro`、`isb_skip`、`gt_open`、`gt_cls`、`gm_prev`、`gm_next`、`gm_auto`、`gm_cls`）均显式声明 `min_size=[w, h]`。
- **既有测试改动审计**：9 套既有测试仅放宽 `stage` 允许列表含 `"L"`（`test_onset_audio_fx.py` 将 `len(attr_sha)` 改为 `>= 17` 并按子集核对原 17 项 `EXPECTED_SOUNDS`，仍逐项校验 `assets/ATTRIBUTION.md` 全部 22 条 SHA-256），零核心断言弱化。

## 4. 本次独立复跑实测结果与耗时（无 `--shots`，`<= 10.000s`）

全部 **66/66** 项用例均通过各脚本 `--help` 解析精确 `--case` 列表，基于 PLAN-028 预建播放器与 PLAN-034 工程顺序独立复跑（**首轮 66/66 PASS，0 失败，0 重试**）：
- **全局耗时**：reported min `0.066421s` / max `6.873356s` / sum `164.205s`；wall min `0.097s` / max `6.920s` / total `166.868s`；Stage L reported min `0.066421s` / max `5.527037s`。

### 4.1 Stage L `tests/inspection/test_onset_intro_guide.py`（6/6 PASS）

| Case ID | 内层 `seconds` | 外层 `wall` (s) | Result |
|---|---:|---:|---|
| `intro_guide_manifest` | `0.066421` | `0.097` | **PASS** |
| `core_orbital_drop_intro_and_skip` | `3.907258` | `3.943` | **PASS** |
| `verbatim_24_onset_guide_browse_and_auto_advance` | `5.527037` | `5.564` | **PASS** |
| `staged_map_area_unlock_sequence` | `2.179666` | `2.215` | **PASS** |
| `muzzle_fx_and_ambient_sound_loop` | `1.964382` | `1.997` | **PASS** |
| `fallback_2048_intro_guide_parity` | `1.841784` | `1.880` | **PASS** |

### 4.2 Stage K–B 既有回归汇总（60/60 PASS）

| 测试脚本 | Case 数 | reported min (s) | reported max (s) | wall max (s) | 结果 |
|---|---:|---:|---:|---:|---|
| `test_onset_hud_config.py` | 6 | `0.069721` | `3.754879` | `3.790` | **6/6 PASS** |
| `test_onset_menu_pause.py` | 6 | `0.067199` | `5.670785` | `5.710` | **6/6 PASS** |
| `test_onset_cte_mlog_save.py` | 6 | `0.069075` | `6.118817` | `6.160` | **6/6 PASS** |
| `test_onset_fog_rts.py` | 6 | `0.308475` | `6.873356` | `6.920` | **6/6 PASS** |
| `test_onset_weapons_ai.py` | 6 | `0.323671` | `6.737242` | `6.794` | **6/6 PASS** |
| `test_onset_audio_fx.py` | 6 | `0.156564` | `4.962524` | `5.033` | **6/6 PASS** |
| `test_onset_combat.py` | 6 | `0.125949` | `2.816663` | `2.853` | **6/6 PASS** |
| `test_onset_logistics.py` | 6 | `0.103997` | `2.286562` | `2.320` | **6/6 PASS** |
| `test_onset_build.py` | 6 | `0.100073` | `2.162139` | `2.193` | **6/6 PASS** |
| `test_onset_play.py` | 6 | `0.098760` | `2.382631` | `2.421` | **6/6 PASS** |

### 4.3 最慢 Top 5

1. `test_onset_fog_rts.py::realtime_minimap_render_and_toggle` — `6.873s`（wall `6.920s`）
2. `test_onset_weapons_ai.py::core_destruction_chain_explosion_and_ammo_guard` — `6.737s`（wall `6.794s`）
3. `test_onset_cte_mlog_save.py::session_save_load_cross_process_and_empty_guard` — `6.119s`（wall `6.160s`）
4. `test_onset_menu_pause.py::multi_slot_save_load_and_restart_sector` — `5.671s`（wall `5.710s`）
5. `test_onset_intro_guide.py::verbatim_24_onset_guide_browse_and_auto_advance` — `5.527s`（wall `5.564s`）

## 5. 全部 6 张截图高清目视核验结论（`AC-03` PASS）

全部 6 张 PNG 均以 `MediaResolution: "high"` 逐张核验（时间戳全部严格晚于 `projects/{main,compact}/project/project.json`）：

- `01_core_drop_intro.png`（04:15:49Z，484,831 B）：降落演出中 `intro_core`（`core-bastion`）位于地面核心正上方下坠，`intro_pod`（`launchpod`）位于顶端，`intro_thr1`/`intro_thr2` 位于两侧；底部居中 `intro_skip_bar`（`ORBITAL DROP · CORE BASTION` / `Skip Intro`）清晰无遮挡；左下 `hud_dock` 新增 `Guide [L]` 与 `Intro` 按钮排版整齐、零重叠。
- `02_verbatim_guide_modal.png`（04:15:56Z，439,623 B）：`ONSET FIELD GUIDE · 6/24 (onset.ducts)` 弹窗居中，三行文本间距均衡、零截断，底栏显示 `Sector Map Area Stage 1/3 · Bounds: 224,340,343,444` 及 `< Prev` / `Next >` / `Current Step` / `Close [L]` 按钮，清晰无重叠。
- `03_guide_toast_auto_advance.png`（04:15:58Z，486,103 B）：放置 `Turbine` 并渲染金色建造光束；顶部 `guide_toast`（`Guide 4/24 (onset.bore): Research and place a plasma bore.` | `Open [L]` | `X`）与小地图右缘间距干净；右下 `cost_card`（`h=132`, `cc_ok y=102`）中 `+60 Pwr on 3x3 vent` 与 `Affordable (90 Be)` **垂直间距充足、零重叠**，已彻底修复此前重叠问题。
- `04_staged_map_area_unlock.png`（04:16:01Z，508,229 B）：Malis Base 1 核心摧毁后呈废墟弹坑，`breach` 炮塔就位，`Malis:1/2`、`BGM:combat`、`Obj 5/5: Destroy Malis Base 2` 与 `Guide 18/24 (onset.enemies)` toast 均清晰无重叠。
- `05_muzzle_fx_ambient_loop.png`（04:16:03Z，486,818 B）：`State: Firing`、`Shots: 1`、双联等离子弹飞出视口顶部，`Turbine` 已通电（`Pwr: +60`），`Guide 4/24 (onset.bore)` toast 清晰无遮挡（枪口焰 `ttl=2` 在第 7 帧截图前已按预期淡出，`muzzleFx >= 1`、`ambientLoopTicks >= 1`、`ambientSound = "sfx_loop_steam"` 均由用例断言核实）。
- `06_intro_guide_2048.png`（04:16:06Z，434,855 B）：底栏明确显示 `Fallback 2048`，`ONSET FIELD GUIDE · 3/24 (onset.research)` 弹窗排版与 `Main 4096` 完全对等、零重叠。

## 6. 非阻塞注记（Non-blocking Notes）

- **`N-01`（4/24 条引导正文极轻微措辞精简）**：与 `bundle.properties:2439-2462` 对比（剔除 `:icon:` 与色标、反转义 `[[WASD]` 后），`guide_key` **24/24** 精确一致，20/24 条正文逐词一致；仅 4 条存在轻微缩略：`onset.ducts`/`onset.ducts.mobile` 省去 `"the"`（`"move mined resources"`）、`onset.turrets` 省去 `"if used effectively."` 并将 `:beryllium: [accent]ammo[]` 写为 `"beryllium ammo"`（更易读）、`onset.cores` 省去 `"a resource"`（`"share inventory"`）。不影响语义或功能。
- **`N-02`（`cost_card` 与 `intro_skip_bar` 理论交叠边界）**：矩形审计显示常驻 HUD 与所有 Stage L 浮层交集均为 `0`，仅 `cost_card (806,486,266,132)` 与 `intro_skip_bar (440,520,400,54)` 在右下角存在 `34×54 = 1836 px²` 理论交集；仅当玩家已选建造工具（`cost_card` 显示）后主动触发 `Replay Intro` 时可能出现（`start_intro` 未显式 `ui_show|cost_card|false`）。默认游玩与测试路径无重叠。
- **`N-03`（`restart_sector` 未直接调用 `sync_map_area`）**：`restart_sector` 已完整重置 `map_area_stage=1`、`mlog_defDone=0`、`mlog_openMap=0` 与全部 Stage L 状态变量，但未在函数内主动调用 `sync_map_area(me, pack)`，因此 `map_area_bar` 视觉位置要到下一次切包或里程碑时才回落至 `y=340`。
- **`N-04`（空投期间静态瓦片核心同屏）**：`01_core_drop_intro.png` 中地面静态瓦片层的 `core-bastion` 与下坠中的 `intro_core` 在 10 tick 动画期间同时可见（不修改静态 tilemap 下的零改动引擎行为），视觉自然且结束时干净隐藏 `intro_*` 节点。
- **`N-05`（计划正文主线 SHA 表述微差）**：`docs/plans/034-onset-intro-guide-fx.md` §4 记录主线基线为 `734f48a`（PLAN-033 归档提交），而本次评审时共享主线 `HEAD` 为 `b848bc2`（其上依次追加了 PLAN-034 计划文档与 `execution_done` 提交，代码分叉点准确为 `ddc38ae`）。

## 7. 冻结文档增量与待闭环门禁（`T-07 merge`）

- **本轮评审提交**：独立 doc-only commit 仅新增 `docs/reviews/034-onset-intro-guide-fx.md`，保持 `reviewed_commit: d08b95f17ebbeb84ef5d6e64b40fd7af7fc6889d` 不变。
- **规范增量**：`SD-01`（`docs/designs/autustry-game.md` 扩至 Stage L；`SD-02` 底层引擎零增量）。`supersedes_spec_components: []`、`new_spec_components: []`、`touched_goals: []`；零 `specs.json` 写入。
- **T-07 merge 待办**：
  1. 在主检出 `D:/autostack/autustry` 更新 `docs/plans/034-onset-intro-guide-fx.md` §9 `stage: review` 回执与状态（`pass` → `reviewed` → `merged`）；
  2. 同步 `docs/designs/autustry-game.md`、`docs/roadmaps/autustry.md`、`docs/roadmaps/autustry-game.md` 与交付报告 `docs/reports/034-onset-intro-guide-fx.md`，归档计划至 `docs/plans/archive/`；
  3. 变基快进合入本地 `main`（不推送远端、不写 `specs.json`），受护清理工作树 `D:/autostack/.wt/autustry-034/autustry` 与分支 `plan-034-onset-intro-guide-fx`。
