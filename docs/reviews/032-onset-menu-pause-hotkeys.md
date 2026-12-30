# PLAN-032 独立终审报告 · Stage J：系统菜单、真暂停、多槽存读档、设置面板与完整快捷键

- **Plan ID & Revision**: `PLAN-032`（`onset-menu-pause-hotkeys`），`plan_revision: 1`
- **Review Scope**: `review_scope: final`
- **Verdict**: **`pass`**（绑定 `reviewed_commit: 6fc6f5346094baffae0835104e2e0d9515d57964`）
- **Reviewer**: 独立终审子代理（`T-06`，与 `T-01`–`T-05` 实施会话隔离；独立完成 git 基线与代码 diff 审计、按钮 `min_size` 与冻结状态机逐行核查、`py_compile` 与 `docs/` 链接检查、6 张高清截图逐张目视核验、9 套 **54/54** 日常回归独立复跑与 `saves/` 残留核验；未修改任何代码、未改写主检出 `docs/plans/032-onset-menu-pause-hotkeys.md`、未合入、未推送、未写入 `specs.json`）
- **Reviewed At**: 2026-12-30

## 1. 冻结基线与范围核验

| 仓库 | 工作树 / 路径 | 分支 | 基线 commit | 精确 `reviewed_commit` | 工作树状态 | `git diff --check` | `specs.json` |
|---|---|---|---|---|---|---|---|
| `autustry`（共享计划） | `D:/autostack/autustry` | `main` | `ce06cce4c5de6baa6fe1f84875a71a419e727e04` | 主检出 `docs/plans/032-onset-menu-pause-hotkeys.md`（`plan_revision: 1`, `status: execution_done`） | 未改写 | — | `0` |
| `autustry`（实施工作树） | `D:/autostack/.wt/autustry-032/autustry` | `plan-032-onset-menu-pause-hotkeys` | `92b1faa7ae142e10b18a8305459e2e85efb7fbcd` | **`6fc6f5346094baffae0835104e2e0d9515d57964`**（11 文件，`+840 / -32`） | clean（审后仅新增本文件独立 doc-only commit） | exit `0` | `0` |
| `auto-ui` / `auto-lang` | — | — | — | 零改动（直接复用 PLAN-028 预建 `--release` `age-2d-window.exe`） | 未触碰 | — | — |

- **复用 `--release` 播放器核验**：
  - 路径：`D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/bin/age-2d-window.exe`
  - SHA-256：`920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`（与 PLAN-032 声明完全一致）。
  - 实测二进制包含全部引用动作与命令字面量：`save_game`、`load_game`、`key_settings`、`key_shop`、`key_bag`、`key_fish`、`key_j`、`key_n`、`key_h`、`key_t`、`key_v`、`key_esc`、`audio_bus_vol`。
- **产物与时间戳溯源核验**：
  - `projects/main/project/project.json`：`2026-12-30 11:41:54`
  - `projects/compact/project/project.json`：`2026-12-30 11:41:59`
  - 6 张交付截图：`2026-12-30 11:42:01`–`2026-12-30 11:48:03`（**全部严格晚于 `projects/{main,compact}` 最终构建**）
  - 产物根含 `projects/`、`shots/`、`Open-Onset-Menu.cmd`；
  - `projects/main/project/saves` 与 `projects/compact/project/saves` 在复审前及 54/54 回归后均为 `False`（无残留）。
- **审阅限制**：未重新编译 Rust、未修改 `projects/`；全部 54 项日常回归均基于 PLAN-028 预建播放器与 PLAN-032 预建工程顺序独立复跑，零隐式编译。

## 2. 验收标准（`AC-01`–`AC-05`）与代码证据映射

| AC | 结论 | 代码、契约与测试证据 |
|---|---|---|
| **AC-01** | **通过** | `main`（`injected_limit=4096`）与 `compact`（`injected_limit=2048`）的 `metrics.json` 均记录 `stage="J"`、`java_source_ref="40da0047a1"`、`save_slots=3`、`dialogs=["pause_modal", "settings_modal", "objective_modal", "menu_modal"]`、及全部 22 项 `hotkeys`（含 `P`/`O`/`J`/`N`/`H`/`T`/`V`/`F5`/`F9`/`Esc`）。`menu_pause_hotkeys_manifest` 独立复跑通过（reported `0.076580s`, wall `0.113s`）。 |
| **AC-02** | **通过** | 独立复跑 `tests/inspection/test_onset_menu_pause.py` **6/6 PASS**（无 `--shots`，reported `0.076580s`–`8.399063s`，wall `0.113s`–`8.469s`，全部严格 `<= 10.000s`）：证明非 `playing` 时 `cteVisits` 严格冻结于 `4`、世界点击被拦截（`walls=0, beryllium=150`）、恢复后推进至 `8`；`Esc` 弹出 `pause_modal`、目标与设置面板正常往返，`audio_bus_vol` 真实下发（`volMusic=50 / busBgm=0.50`, `volSfx=75 / busSfx=0.75`）；3 槽存读档彼此独立（Slot 1 `Be=144, power=0`，Slot 2 `Be=84, power=60`），`restart_sector` 彻底清零（`Be=150, power=0, walls=0, cteLive=0`）；`menu_modal` 往返与 `H`/`T`/`B`/`N`/`V` 快捷键及 Fallback 2048 对等性全部通过。 |
| **AC-03** | **通过** | 全部 6 张 PNG（`01_paused_freeze_banner.png`..`06_menu_pause_2048.png`）均严格晚于 `projects/{main,compact}/project/project.json`，经 `MediaResolution: "high"` 逐张目视核验通过（详见第 5 节）。主菜单覆层零 HUD 穿透，全部新增按钮零重叠、零裁切、文字清晰可读。 |
| **AC-04** | **通过** | 独立复跑 Stage I–B 全部 8 套既有回归（**48/48 PASS**，无 `--shots`），连同 Stage J 合计 **54/54 PASS**（首轮全过、0 重试；reported `0.073687s`–`8.948413s`，wall `0.108s`–`9.005s`）。卫生检查：`py_compile` 10/10（`build.py` + 9 个 `test_onset_*.py`）exit `0`、`docs/` Markdown 相对链接 `0` 失效、`git diff --check 92b1faa..6fc6f53` exit `0`、`specs.json` 计数 `0`。 |
| **AC-05** | **通过** | 独立 `T-06` 终审结论为 **`pass`**，见第 6–7 节注记、冻结文档增量与待闭环门禁。 |

## 3. 代码 diff 关键不变量审计（`92b1faa..6fc6f5346094baffae0835104e2e0d9515d57964`）

- **`sync_game_state_ui` 显隐与状态隔离（`examples/onset_play/onset_play.at:4316-4339`）**：
  - `gameState == 0`（`menu`）时将 `show_hud="false"`、`show_mm="false"`、`show_vic="false"`，同步隐藏 `rail`、`res_bar`、`combat_bar`、`build_bar`、`status`、`mm_overlay`、`set_minimap` 与 `victory_bar`；
  - 非 `0`（`playing` / `paused`）时恢复 HUD，并严格尊重 `state.get_i32(me, "minimap", 1) == 1` 与 `state.get_i32(me, "victory", 0) == 1` 标志；
  - `paused_banner` 仅在 `gs == 2 && m == 0` 时显示。
- **真暂停早退冻结（`onset_play.at:4086, 4205`）**：
  - `update()` 入口首行：`if state.get_i32(me, "gameState", 1) != 1 { return "" }`，彻底阻断 `cte_sched_tick`、经济、战斗、迷雾与单位推进；
  - `fire_at()` 入口首行：`if state.get_i32(me, "gameState", 1) != 1 { return "" }`，彻底阻断开火与建造/点击渗透。
- **显式 `min_size=[w, h]` 审计（`examples/onset_play/build.py`）**：
  - 逐行核对 Stage J 全部新增 `Button`（`b_pause`/`b_menu`、`pause_modal` 11 个、`settings_modal` 12 个、`objective_modal` 1 个、`menu_modal` 6 个，及既有 `b_save`/`b_load`/`b_mm`/`b_fog`/`b_box`）共 **37 处** 均显式指定匹配尺寸的 `min_size=[w, h]`；左栏/顶部/右侧既有按钮坐标未改动。
- **总线音量、3 槽存读档、全量重置与键位诚实说明**：
  - `adjust_vol`（`onset_play.at:4355-4361`）将 `volMaster`/`volMusic`/`volSfx` 钳制在 `0..100`（步进 `25`）并下发 `audio_bus_vol|<master|bgm|sfx>|<0.00..1.00>`；
  - `slot_key`（`onset_play.at:4363-4367`）映射 `onset_s1` / `onset_s2` / `onset_s3`；`save_game` / `load_game`（`F5`/`F9`）复用 `activeSlot`；`on_sig(post_load)` 保留 `saved_valid == 0` 无存档负例守卫，并在有效加载后强制恢复 `gameState=1, modal=0` 并调用 `sync_game_state_ui`；
  - `restart_sector`（`onset_play.at:4432-4569`）清空 11 类建筑占用池、道具池、敌方追加槽、128 槽 CTE 表、已揭开迷雾及所有经济/战斗/MLog 计数器，重初始化 16 处真实 Malis 预设建筑（保留 `activeSlot`、`saves`/`loads`、音量与 `pack`）；
  - `settings_modal` 与 `examples/onset_play/README.md` 均诚实标注 `Space` 在预建 AGE 2D 中与 `E` 共用 `interact` 回调，暂停使用 `P` 或 `Esc`。
- **既有测试改动审计**：7 套既有测试（`audio_fx`、`build`、`combat`、`cte_mlog_save`、`fog_rts`、`logistics`、`weapons_ai`）仅在 `stage` 允许列表追加 `"J"`，零断言弱化。

## 4. 本次独立复跑实测结果与耗时（无 `--shots`，`<= 10.000s`）

全部 **54/54** 项用例均通过各脚本 `--help` 解析精确 `--case` 列表，基于 PLAN-028 预建播放器与 PLAN-032 工程顺序独立复跑（**首轮 54/54 PASS，0 失败，0 重试**）：
- **全局耗时**：reported min `0.073687s` / max `8.948413s`；wall min `0.108s` / max `9.005s`。

### 4.1 Stage J `tests/inspection/test_onset_menu_pause.py`（6/6 PASS）

| Case ID | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | 外层 `wall` (s) | 关键输出 | Result |
|---|---:|---:|---:|---:|---:|---|---|
| `menu_pause_hotkeys_manifest` | `0.076400` | `0.000010` | `0.000171` | `0.076580` | `0.113` | `java_source_ref=40da0047a1, save_slots=3` | **PASS** |
| `true_pause_freezes_simulation_and_resumes` | `2.443603` | `4.344331` | `0.000663` | `6.788597` | `6.832` | `visitsFrozenAt=4, visitsAfterResume="8"` | **PASS** |
| `esc_pause_dialog_objective_and_settings_audio` | `4.152927` | `2.204798` | `0.000783` | `6.358507` | `6.411` | `volMusic=50, volSfx=75, busBgm=0.50, busSfx=0.75` | **PASS** |
| `multi_slot_save_load_and_restart_sector` | `5.534664` | `2.863691` | `0.000709` | `8.399063` | `8.469` | `resetOk=true, slot1Be=144, slot2Be=84, slot2Pwr=60` | **PASS** |
| `menu_fragment_roundtrip_and_hotkeys` | `2.943955` | `2.388205` | `0.000875` | `5.333035` | `5.411` | `gameState=playing, minimapAfterN=false, toolAfterV="Fly / Fire"` | **PASS** |
| `fallback_2048_menu_settings_parity` | `0.129117` | `2.284250` | `0.000816` | `2.414182` | `2.470` | `pack=fallback, modal=settings` | **PASS** |

### 4.2 Stage I–B 既有回归汇总（48/48 PASS）

| 测试脚本 | Case 数 | reported min (s) | reported max (s) | wall max (s) | 结果 |
|---|---:|---:|---:|---:|---|
| `test_onset_cte_mlog_save.py` | 6 | `0.073687` | `8.733192` | `8.791` | **6/6 PASS** |
| `test_onset_fog_rts.py` | 6 | `0.575754` | `8.948413` | `9.005` | **6/6 PASS** |
| `test_onset_weapons_ai.py` | 6 | `0.333190` | `5.864380` | `5.921` | **6/6 PASS** |
| `test_onset_audio_fx.py` | 6 | `0.169858` | `3.577113` | `3.643` | **6/6 PASS** |
| `test_onset_combat.py` | 6 | `0.170215` | `3.062019` | `3.116` | **6/6 PASS** |
| `test_onset_logistics.py` | 6 | `0.116348` | `3.263281` | `3.334` | **6/6 PASS** |
| `test_onset_build.py` | 6 | `0.119673` | `2.225987` | `2.289` | **6/6 PASS** |
| `test_onset_play.py` | 6 | `0.146405` | `4.302949` | `4.360` | **6/6 PASS** |

## 5. 全部 6 张截图高清目视核验结论（`AC-03` PASS）

全部 6 张 PNG 均以 `MediaResolution: "high"` 逐张核验（时间戳全部严格晚于 `projects/{main,compact}/project/project.json`）：

- `01_paused_freeze_banner.png`（11:47:58，465,990 B）：顶部中央 `paused_banner` 位于 `combat_bar` 下方居中清晰无遮挡；左栏底部 `Pause [P]` / `Menu` 紧跟 `Fallback 2048` 下方，字迹清晰零重叠；右侧 `BUILD · STAGE J` 显示 `Be Wall` 而地图无墙、资源 `Be:150`，证实暂停期间点击被阻断；底部快捷键提示条完整可读。
- `02_paused_dialog.png`（11:42:07，425,795 B）：`pause_modal` 居中显示，`Resume [Esc]`、`Sector Objective [J]`、`Settings [O]`、`Restart Sector`、3 组 `Save/Load Slot 1–3`、实时资源与目标、`Quit to Main Menu` 全部排版工整，零按钮重叠或文字裁切；与小地图（右缘 `x=344`）无接触。
- `03_sector_objective_dialog.png`（11:42:09，449,556 B）：`objective_modal` 清晰展示原版 `SECTOR 10 · THE ONSET (EREKIR)` 描述、实时 `Obj 1/5`、`MLog Flags`、4 条步骤与 `Close [Esc]`，全部文字高对比易读。
- `04_settings_audio_graphics.png`（11:42:11，443,952 B）：`settings_modal` 准确反映 `Master 100% / Music 50% / SFX 75%`、全部画质/图集切换按钮、键位说明与关于 `Space`/`E` 共享的绿色诚实说明、`Back [Esc]`，按钮边界与字形锐利。
- `05_main_menu_fragment.png`（11:42:01，193,399 B）：`menu_modal` 全屏覆层完全隐藏 `rail`、`res_bar`、`combat_bar`、`build_bar`、`status`、`mm_overlay`（**零 HUD 穿透**）；左栏 `AUTUSTRY` + 6 按钮与右侧 Sector 10 战役卡片及 `minimap_onset` 预览布局均衡美观。
- `06_menu_pause_2048.png`（11:48:03，444,628 B）：底栏明确显示 `Fallback 2048`，`settings_modal` 与 Main 4096 完全对等，Master/Music/SFX 均为 100%，零排版畸变。

## 6. 非阻塞注记（Non-blocking Notes）

- **`N-01`（`paused_banner` 文案微差）**：`examples/onset_play/build.py:207` 文案为 `PAUSED · [P] OR [ESC] TO RESUME`，但 `onset_play.at:4579-4589` 在 `gameState == 2, modal == 0` 下按 `Esc` 会先打开 `pause_modal`，需再按一次 `Esc` 才恢复游玩（按 `P` 直接恢复）。建议后续 Stage K/L 顺手改为 `PAUSED · [P] RESUME · [ESC] MENU`。
- **`N-02`（居中模态框轻微覆盖实时小地图右缘）**：`settings_modal`（`x=310..970`）与 `objective_modal`（`x=330..950`）在暂停态保留 `mm_overlay`（`[196, 112, 148, 148]`，右缘 `x=344`）时分别覆盖小地图右缘约 `34px` / `14px`（见 `03`/`04`/`06` 截图，包括右下角黄色标记）。模态框本身无按钮/文字受遮挡，属居中弹窗覆盖游戏 HUD 的正常视觉表现；若希望小地图完整可见可收窄模态或上移/暂隐小地图。
- **`N-03`（死状态写入与 `restart_sector` KV 刷新时机）**：`pending_load_slot`（`onset_play.at:4379`）在 `do_load_slot` 写入但 `on_sig(post_load)` 未读取（当前因快照自身携带 `activeSlot` 而正常工作）；`restart_sector` 重置了 `init_enemy(0..15, ...)` 与 `enemyCores=2`，而 `malis1Hp`/`malis2Hp`/`enemyDef1Hp`/`enemyDef2Hp` KV 字符串依赖后续战斗 tick 刷新。
- **`N-04`（多进程用例耗时余量）**：本次复跑全部 54/54 首轮通过且均 `<= 10.000s`，其中 3 项多进程用例接近上限（`realtime_minimap_render_and_toggle` wall `9.005s`、`session_save_load_cross_process_and_empty_guard` wall `8.791s`、`multi_slot_save_load_and_restart_sector` wall `8.469s`），后续 Stage K/L 扩功能时需持续关注 `<= 10.000s` 预算。
- **继承边界**：PLAN-030 `N-01`（`auto-ui` 小地图标记夹紧）及 `Space` 与 `E` 共用 `interact`（`age-2d-window.rs:627`）均属零改动引擎的既有上游边界，已在文档与设置面板如实记录。

## 7. 冻结文档增量与待闭环门禁（`T-07 merge`）

- **本轮评审提交**：独立 doc-only commit 仅新增 `docs/reviews/032-onset-menu-pause-hotkeys.md`，保持 `reviewed_commit: 6fc6f5346094baffae0835104e2e0d9515d57964` 不变。
- **规范增量**：`SD-01`（`docs/designs/autustry-game.md` 扩至 Stage J；`SD-02` 底层引擎零增量）。`supersedes_spec_components: []`、`new_spec_components: []`、`touched_goals: []`；零 `specs.json` 写入。
- **T-07 merge 待办**：
  1. 在主检出 `D:/autostack/autustry` 更新 `docs/plans/032-onset-menu-pause-hotkeys.md` §9 `stage: review` 回执与状态（`pass` → `reviewed` → `merged`）；
  2. 同步 `docs/designs/autustry-game.md`、`docs/roadmaps/autustry.md`、`docs/roadmaps/autustry-game.md` 与交付报告 `docs/reports/032-onset-menu-pause-hotkeys.md`，归档计划至 `docs/plans/archive/`；
  3. 变基快进合入本地 `main`（不推送远端、不写 `specs.json`），受护清理工作树 `D:/autostack/.wt/autustry-032/autustry` 与分支 `plan-032-onset-menu-pause-hotkeys`。
