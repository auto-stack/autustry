# PLAN-033 独立终审报告 · Stage K：分类图标建造 HUD、造价卡、建筑检查/配置面板、射程圈与血条

- **Plan ID & Revision**: `PLAN-033`（`onset-hud-config-hp`），`plan_revision: 1`
- **Review Scope**: `review_scope: final`
- **Verdict**: **`pass`**（绑定 `reviewed_commit: 0c5678a3a5de44f1e106f07bbce26c4697edb9d8`）
- **Reviewer**: 独立终审子代理（`T-06`，与 `T-01`–`T-05` 实施会话隔离；独立完成 git 基线与代码 diff 审计、面板矩形零重叠检查、按钮 `min_size` 与图标图集注册核验、`py_compile` 与 `docs/` 链接检查、6 张高清截图逐张目视与像素核验、10 套 **60/60** 日常回归独立复跑及 `saves/` 残留核验；未修改任何代码、未改写主检出 `docs/plans/033-onset-hud-config-hp.md`、未合入、未推送、未写入 `specs.json`）
- **Reviewed At**: 2026-12-30

## 1. 冻结基线与范围核验

| 仓库 | 工作树 / 路径 | 分支 | 基线 commit | 精确 `reviewed_commit` | 工作树状态 | `git diff --check` | `specs.json` |
|---|---|---|---|---|---|---|---|
| `autustry`（共享计划） | `D:/autostack/autustry` | `main` | `b5f3da4894630bc4a02317ace25fe2b2e685d713` | 主检出 `docs/plans/033-onset-hud-config-hp.md`（`plan_revision: 1`, `status: execution_done`） | 未改写 | — | `0` |
| `autustry`（实施工作树） | `D:/autostack/.wt/autustry-033/autustry` | `plan-033-onset-hud-config-hp` | `16cf31bb02f5a3f8de4776ff02ca89f132f74f7b` | **`0c5678a3a5de44f1e106f07bbce26c4697edb9d8`**（12 文件，`+1014 / -43`） | clean（审后仅新增本文件独立 doc-only commit） | exit `0` | `0` |
| `auto-ui` / `auto-lang` | — | — | — | PLAN-033 零改动（直接复用 PLAN-028 预建 `--release` `age-2d-window.exe`） | 未纳入本次 diff（注：宿主机 `auto-ui` 存有其他并行任务的既有工作区未提交修改，本次未触碰且未重编译） | — | — |

- **复用 `--release` 播放器核验**：
  - 路径：`D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/bin/age-2d-window.exe`
  - SHA-256：`920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`（与 PLAN-032 复用基线完全一致）。
  - 已核对 `D:/autostack/auto-ui/crates/autographics-auto-driver/src/bin/age-2d-window.rs:640`：`KeyCode::KeyZ => Some("trade_use")` 为常开路由。
- **产物与时间戳溯源核验**：
  - `projects/main/project/project.json`：`2026-12-30 04:00:51Z`（181,727 B）
  - `projects/compact/project/project.json`：`2026-12-30 04:00:56Z`（181,727 B）
  - `projects/{main,compact}/metrics.json`：`2026-12-30 04:00:51Z` / `04:00:56Z`（各 32,608 B）
  - 6 张交付截图：`2026-12-30 04:00:58Z`–`2026-12-30 04:01:13Z`（**全部严格晚于 `projects/{main,compact}` 最终构建**）
  - 产物根含 `projects/`、`shots/`、`Open-Onset-HUD.cmd`（198 B）；
  - `projects/main/project/saves` 与 `projects/compact/project/saves` 在复审前及 60/60 回归后均为 `False`（无残留）。
- **审阅限制**：未重新编译 Rust、未修改 `projects/`；全部 60 项日常回归均基于 PLAN-028 预建播放器与 PLAN-033 预建工程顺序独立复跑，零隐式编译。

## 2. 验收标准（`AC-01`–`AC-05`）与代码证据映射

| AC | 结论 | 代码、契约与测试证据 |
|---|---|---|
| **AC-01** | **通过** | `main` 与 `compact` 的 `metrics.json` 均记录 `stage="K"`、`range_ring_enabled=True`、`hp_bars_max=14`、`icons_hud={"atlas": "icons_hud", "count": 11, "sha256": "0e9d48b8173861c4676ce23351ecd9f0028256dc6da3a19a55e96280d581b36d"}`、`categories` 7 项（`distrib`..`turret`）、`inspectable_blocks` 9 项、`dialogs` 6 项（新增 `cat_palette_modal`、`inspect_panel`）。`hud_config_manifest` 独立复跑通过（rep `0.072316s`, wall `0.104s`）。 |
| **AC-02** | **通过** | 独立复跑 `tests/inspection/test_onset_hud_config.py` **6/6 PASS**（无 `--shots`，rep `0.072316s`–`3.698359s`，wall `0.104s`–`3.740s`，全部严格 `<= 10.000s`）：覆盖 `hud_config_manifest`、分类面板与造价卡（`toolName="Breach Turret"`, `costItems="Cost: Be 25"`, `costOk="[color=#6ef0a4]Affordable (150 Be)[/color]"`）、`breach` 检查+射程圈（`inspType="breach"`, `rangeRing="true"`, `Range: 15.0 tiles`）、`tank-fabricator` 暂停与 `duct-bridge` 旋转（`fabPaused="1"`, `bridgeStat="Dir: North  /  Span: 0 tiles"`）、动态血条（`hpBarsShown="1"`, `malis1Hp="20"`, `enemyDef1Hp="0"`）与 Fallback 2048 对等性（`pack="fallback"`, `palCatName="Prod"`）。 |
| **AC-03** | **通过** | 全部 6 张 PNG（`01_category_palette_cost.png`..`06_hud_config_2048.png`）严格晚于 `projects/{main,compact}/project/project.json`，经 `MediaResolution: "high"` 逐张目视核验通过（详见第 5 节）。零重叠、零文字截断，`05_unit_malis_hp_bars.png` 品红血条位于 Malis 核心正上方且清晰无遮挡。 |
| **AC-04** | **通过** | 独立复跑 Stage J–B 全部 9 套既有回归（**54/54 PASS**，无 `--shots`），连同 Stage K 合计 **60/60 PASS**（首轮全过、0 失败、0 重试；rep `0.064055s`–`6.603602s`，wall `0.094s`–`6.642s`）。卫生检查：`py_compile` 11/11（`build.py` + 10 个 `test_onset_*.py`）exit `0`、`docs/` + `examples/onset_play/README.md` 共 115 份 Markdown 相对链接 `0` 失效、`git diff --check 16cf31b..0c5678a` exit `0`、`specs.json` 计数 `0`。 |
| **AC-05** | **通过** | 独立 `T-06` 终审结论为 **`pass`**，见第 6–7 节注记、冻结文档增量与待闭环门禁。 |

## 3. 代码 diff 关键不变量审计（`16cf31b..0c5678a3a5de44f1e106f07bbce26c4697edb9d8`）

- **Stage J 坐标保留与 `N-01`/`N-02`/`N-03` 收口**：
  - `settings_modal`（`x=310, y=116, w=660, h=488`，`build.py:277`）与 `objective_modal`（`x=330, y=150, w=620, h=400`，`build.py:305`）保留 Stage J 原坐标；
  - `sync_game_state_ui`（`onset_play.at:4800-4824`）在 `gs==0 || m==2 || m==3` 时隐藏小地图（收口 Stage J `N-02`），并在 `gs==0` 时隐藏 `hud_dock`、`cat_palette_modal`、`cost_card`、`inspect_panel`；
  - `paused_banner`（`build.py:248-250`）已更新为 `PAUSED · [P] RESUME · [ESC] MENU`（收口 Stage J `N-01`）；
  - `pending_load_slot` 在 `onset_play.at` 中检索命中 `0` 处（已干净移除，收口 Stage J `N-03`）。
- **快捷键路由与显式 `min_size=[w, h]`**：
  - `Build HUD [Z]` 同时响应 `tog_palette` 与 `trade_use`（`onset_play.at:5071`），对应 `age-2d-window.rs:640` 常开 `KeyCode::KeyZ => Some("trade_use")`；
  - 逐行审计 `build.py` 全部 Stage K 新增按钮（`b_hud`、`ip_rot`、`ip_tog`、`ip_del`、`ip_cls`、`cp_close`、`cp_tab_0..6`、`cp_sel_0..6_*`），全部显式声明 `min_size=[w, h]`；
  - 面板矩形重叠审计（`rail`、`hud_dock`、`res_bar`、`combat_bar`、`build_bar`、`status`、`mm_overlay`、`cost_card`、`inspect_panel`、`cat_palette_modal`）两两交集面积均为 `0`。
- **图集与 `white` 区域绑定**：
  - `icons_hud.png`（`704×64`，`11×64×64`，`sha256=0e9d48b81738...`）在 `main` 与 `compact` 的 `tileset_2048.json` 与 `tileset_4096.json` 共 4 份文件中完全一致注册；
  - `UNIT_REGIONS` 新增 `"white"`（`build.py:48`），`_rect_fn("reg_white", ...)`（`build.py:965`）供 `hp_bar_cmd` 渲染背景/前景血条。
- **检查/配置面板与战斗兼容性**：
  - `fire_at`（`onset_play.at:4221-4236`）在 `pal_open == 1` 时拦截世界点击；`tool == 0` 时先调用 `try_inspect_bldg`，命中已建玩家建筑返回检查面板命令，空地/敌人返回 `""` 后继续执行 `do_fire(me, true)`（不破坏 Stage B–J 射击与战斗测试）；
  - `breach` 检查调用 `spawn_range_ring`（`onset_play.at:4461-4466`）生成 `turret_range_ring`；
  - `step_combat`（`onset_play.at:3547-3550`）跳过 `paused == 1` 的 `tank-fabricator`；
  - `insp_rotate_action`（`onset_play.at:4613-4640`）在旋转 `duct-bridge`（`k == 5`）后调用 `recompute_bridges(me)` 与 `show_bridge_visual(me, s)`；
  - `sync_hp_bars` 管理 14 槽（`0..3` 友军 `stell`、`4..13` Malis 目标），`damage_friendly_unit` 阵亡时主动隐藏对应 `hp_bg_*`/`hp_fg_*`；
  - `restart_sector` 重置 `pal_open`/`insp_open`/`insp_kind`/`insp_slot`/`hpBarsShown` 并隐藏 `turret_range_ring` 与全部血条。
- **既有测试改动审计**：8 套既有测试（`audio_fx`、`build`、`combat`、`cte_mlog_save`、`fog_rts`、`logistics`、`menu_pause`、`weapons_ai`）仅放宽 `stage` 允许列表含 `"K"`（`menu_pause` 额外将 `dialogs` 精确断言改为包含检查），零核心断言弱化。

## 4. 本次独立复跑实测结果与耗时（无 `--shots`，`<= 10.000s`）

全部 **60/60** 项用例均通过各脚本 `--help` 解析精确 `--case` 列表，基于 PLAN-028 预建播放器与 PLAN-033 工程顺序独立复跑（**首轮 60/60 PASS，0 失败，0 重试**）：
- **全局耗时**：总墙钟 `144.649s`；reported min `0.064055s` / max `6.603602s`；wall min `0.094s` / max `6.642s`；Stage K reported min `0.072316s` / max `3.698359s`。

### 4.1 Stage K `tests/inspection/test_onset_hud_config.py`（6/6 PASS）

| Case ID | 内层 `seconds` | 外层 `wall` (s) | 关键输出 | Result |
|---|---:|---:|---|---|
| `hud_config_manifest` | `0.072316` | `0.104` | `stage=K, icons=11, hp_bars_max=14` | **PASS** |
| `category_palette_and_cost_card` | `3.698359` | `3.740` | `toolName="Breach Turret", costItems="Cost: Be 25", Affordable (150 Be)` | **PASS** |
| `inspect_breach_range_ring_and_ammo` | `1.841232` | `1.873` | `inspType="breach", rangeRing="true", Range: 15.0 tiles` | **PASS** |
| `inspect_fab_and_bridge_rotate_config` | `3.698249` | `3.736` | `fabPaused="1", bridgeStat="Dir: North  /  Span: 0 tiles"` | **PASS** |
| `unit_and_malis_hp_bars_dynamic` | `2.076624` | `2.111` | `hpBarsShown="1", malis1Hp="20", enemyDef1Hp="0"` | **PASS** |
| `fallback_2048_hud_config_parity` | `1.849975` | `1.880` | `pack="fallback", palCatName="Prod"` | **PASS** |

### 4.2 Stage J–B 既有回归汇总（54/54 PASS）

| 测试脚本 | Case 数 | reported min (s) | reported max (s) | wall max (s) | 结果 |
|---|---:|---:|---:|---:|---|
| `test_onset_menu_pause.py` | 6 | `0.064055` | `6.596571` | `6.635` | **6/6 PASS** |
| `test_onset_cte_mlog_save.py` | 6 | `0.068289` | `5.819060` | `5.855` | **6/6 PASS** |
| `test_onset_fog_rts.py` | 6 | `0.314899` | `6.603602` | `6.642` | **6/6 PASS** |
| `test_onset_weapons_ai.py` | 6 | `0.196387` | `4.989309` | `5.028` | **6/6 PASS** |
| `test_onset_audio_fx.py` | 6 | `0.087691` | `2.657913` | `2.689` | **6/6 PASS** |
| `test_onset_combat.py` | 6 | `0.101225` | `2.622813` | `2.654` | **6/6 PASS** |
| `test_onset_logistics.py` | 6 | `0.102915` | `2.369067` | `2.403` | **6/6 PASS** |
| `test_onset_build.py` | 6 | `0.107498` | `2.113103` | `2.144` | **6/6 PASS** |
| `test_onset_play.py` | 6 | `0.110341` | `3.511373` | `3.565` | **6/6 PASS** |

## 5. 全部 6 张截图高清目视核验结论（`AC-03` PASS）

全部 6 张 PNG 均以 `MediaResolution: "high"` 逐张核验（时间戳全部严格晚于 `projects/{main,compact}/project/project.json`）：

- `01_category_palette_cost.png`（04:00:58Z，392,659 B）：`cat_palette_modal` 居中显示 `BUILD PALETTE · Turret`，7 分类分页齐全，`Breach` 卡片含真实 AATLS 图标、`3x3 · 25 Be`、`85dmg · 15t · 2Be` 与 `Select Breach`；左下 `hud_dock`（`Build HUD [Z]` / `Click Bldg: Config`）独立清晰；右侧 `BUILD · STAGE K` 完整保留且无任何重叠。
- `02_inspect_breach_range_ring.png`（04:01:03Z，442,161 B）：`INSPECT · BREACH (3x3)` 显示 `Status: Ready / Range: 15.0 tiles`、`Ammo: Be (125 in core, 2/shot)`、`Damage: 85 (0.3x bldg, pierce 2)` 及 4 按钮；`turret_range_ring` 以暖色半透明圆形罩光实际渲染（像素对比证实圈内地面较 `04` 抬亮 `+18..+52` RGB，左下圈外仅 `+0.9..+1.2` RGB）。
- `03_inspect_fab_config.png`（04:01:05Z，481,926 B）：`INSPECT · TANK FAB (3x3)` 清晰呈现 `Power: Unpowered (PAUSED) / Progress: 0%`、`Recipe: 10 Be + 10 Si -> Stell (850 HP)` 及切换后的 `Resume Fab` 按钮，文字与边框零截断。
- `04_inspect_bridge_rotated.png`（04:01:07Z，466,586 B）：`INSPECT · DUCT BRIDGE (1x1)` 清晰显示 `Dir: North / Span: 0 tiles`、`Bridged total: 0`，场景与 HUD 干净无重叠。
- `05_unit_malis_hp_bars.png`（04:01:10Z，506,668 B）：深色血条底槽与品红填充段位于 Malis 核心正上方（`yoff=2.85`，尺寸 `2.80×0.34`），清晰对应 `malis1Hp=20`，与核心贴图及下方传送带零重叠、零遮挡；状态栏实时显示 `BGM:combat`。
- `06_hud_config_2048.png`（04:01:13Z，402,811 B）：底栏明确显示 `Fallback 2048`，`BUILD PALETTE · Prod` 双卡（`Plasma Bore`、`Cliff Crusher`）图标与排版同 `Main 4096` 完全对等。

## 6. 非阻塞注记（Non-blocking Notes）

- **`N-01`（计划 §0 文字与既有 Stage E 常量微差）**：`docs/plans/033-onset-hud-config-hp.md` §0 简述 `tank-fabricator` 配方为 `30 Be + 10 Si`、`breach` 射程为 `16.0 tiles`；实际代码与 Stage E 既有常量一致（`onset_play.at:3542,3564-3565` 配方 `10 Be + 10 Si`，`30 Be` 为建筑造价；`onset_play.at:3687` 射程 `15.0` tiles），`build.py` / `onset_play.at` / `README.md` 三者完全自洽。建议 `T-07` 归档文档按实际常量表述。
- **`N-02`（射程圈视觉形态）**：`spawn_range_ring`（`onset_play.at:4461-4466`）复用实心圆形精灵 `reg_select`（`circle`），在 `#FFBD6834` 与 `30.0×30.0` 尺寸下覆盖视口大部分区域，呈柔和暖色罩光而非细线描边圆环（像素对比已确认真实渲染）。后续 Stage L 若需更锐利的射程指示，可补充中空描边圆环精灵。
- **`N-03`（血条居中缩放与整数定位）**：`hp_bar_cmd`（`onset_play.at:4708-4716`）居中缩放前景段并对坐标 `f32_to_i32` 取整，辨识度清晰且无遮挡；后续如需贴合原版左对齐缩减效果可做小幅调整。
- **`N-04`（`cost_card` 截图覆盖面）**：`01_category_palette_cost.png` 展示的是打开 `cat_palette_modal` 的视图；`cost_card` 在选中 Breach 后的文本与可负担着色已由 `category_palette_and_cost_card` 断言校验通过，且坐标无重叠。

## 7. 冻结文档增量与待闭环门禁（`T-07 merge`）

- **本轮评审提交**：独立 doc-only commit 仅新增 `docs/reviews/033-onset-hud-config-hp.md`，保持 `reviewed_commit: 0c5678a3a5de44f1e106f07bbce26c4697edb9d8` 不变。
- **规范增量**：`SD-01`（`docs/designs/autustry-game.md` 扩至 Stage K；`SD-02` 底层引擎零增量）。`supersedes_spec_components: []`、`new_spec_components: []`、`touched_goals: []`；零 `specs.json` 写入。
- **T-07 merge 待办**：
  1. 在主检出 `D:/autostack/autustry` 更新 `docs/plans/033-onset-hud-config-hp.md` §9 `stage: review` 回执与状态（`pass` → `reviewed` → `merged`）；
  2. 同步 `docs/designs/autustry-game.md`、`docs/roadmaps/autustry.md`、`docs/roadmaps/autustry-game.md` 与交付报告 `docs/reports/033-onset-hud-config-hp.md`，归档计划至 `docs/plans/archive/`；
  3. 变基快进合入本地 `main`（不推送远端、不写 `specs.json`），受护清理工作树 `D:/autostack/.wt/autustry-033/autustry` 与分支 `plan-033-onset-hud-config-hp`。
