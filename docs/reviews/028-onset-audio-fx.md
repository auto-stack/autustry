# PLAN-028 独立终审报告 · Stage F：原版 GPL-3.0 音频、分层 BGM 与 Fx 爆炸/粒子特效

- **Plan ID & Revision**: `PLAN-028`（`onset-audio-fx`），`plan_revision: 2`
- **Review Scope**: `review_scope: final`
- **Verdict**: **`pass`**（绑定 `reviewed_commit: 25c7f46022f308a7d1ffa1aadbc7cc07f3523a03`）
- **Reviewer**: 独立终审子代理（与 T-01–T-05 实施会话隔离，独立执行代码与契约审计、17 个 `.ogg` SHA-256 与播放器 PE 校验、全 6 张交付截图高清目视核验、Stage F/E/D/C/B 共 30/30 日常回归独立复跑与卫生核验；未修改任何代码、未改写主检出 `docs/plans/028-onset-audio-fx.md`、未合入、未推送）
- **Reviewed At**: 2026-12-30

## 1. 冻结基线与范围核验

| 仓库 | 工作树 / 路径 | 分支 | 基线 commit | 精确 `reviewed_commit` | 工作树状态 | `git diff --check` | `specs.json` |
|---|---|---|---|---|---|---|---|
| `autustry`（共享计划） | `D:/autostack/autustry` | `main` | `f430e54` | 主检出 `docs/plans/028-onset-audio-fx.md`（`plan_revision: 2`，§9 记录 `outcome: execution_done`；frontmatter `status: executing`，见注记 `N-01`） | 未改写 | — | — |
| `autustry`（实施工作树） | `D:/autostack/.wt/autustry-028/autustry` | `plan-028-onset-audio-fx` | `9b71424b220f69c990e3243224b64a6ffb82ed27`（相对 `main` `f430e54`） | **`25c7f46022f308a7d1ffa1aadbc7cc07f3523a03`**（26 文件，`+607 / -50`） | clean（审后仅新增本文件独立 doc-only commit） | exit `0` | `0` |
| `auto-ui` | `D:/autostack/auto-ui` | `master` | `f88589b27a85505290061980ccda3441a3965536` | 无 PLAN-028 提交（零改动，仅存既有并行 WIP） | 未触碰 | — | — |
| `auto-lang` | `D:/autostack/auto-lang` | `master` | `9d6a9f68a3e7d3250e003e3a3d159d13ab7ee883` | 无 PLAN-028 提交（播放器基于 `7e18869d7f` 构建，本轮零改动） | 未触碰 | — | — |

- **预建 `--release` 播放器核验**：
  - 路径：`D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/bin/age-2d-window.exe`
  - 字节数：`47,625,728`（`mtime`: `2026-12-30T01:39:03.4065547Z`）
  - SHA-256：`920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`（与计划声明完全一致）
  - PE 头：`sig=b'PE\x00\x00'`, `magic=0x20b`（PE32+）, **`SizeOfStackReserve=536870912`**（`512 MiB`）
- **产物与时间戳溯源核验**：
  - `Open-Onset-AudioFX.cmd` 存在，指向本产物根的 `bin/age-2d-window.exe --window --staged-loading --project ...\projects\main\project`。
  - `projects/main/metrics.json`：`2026-12-30T01:42:13.4083960Z`（`stage="F"`, `sound_assets=17`, `layered_bgm=['ambient', 'combat']`, `particles=['fx_dust', 'fx_spark', 'fx_explode']`）。
  - `projects/compact/metrics.json`：`2026-12-30T01:42:20.4708086Z`（`stage="F"`, `sound_assets=17`, `layered_bgm=['ambient', 'combat']`, `particles=['fx_dust', 'fx_spark', 'fx_explode']`）。
  - 6 张截图时间戳：`2026-12-30T01:42:24.6317863Z`–`2026-12-30T01:42:37.2175328Z`，**全部严格晚于 `projects/{main,compact}` 构建时间**。
- **审阅限制**：按零 Rust 源码改动契约，未重新构建 Rust，也未改动 `projects/`；全部 30 项日常自动化测试均在独立进程中基于上述预建播放器与预建工程执行，零隐式编译。

## 2. 验收标准（`AC-01`–`AC-05`）与代码证据映射

| AC | 结论 | 代码、契约与测试证据 |
|---|---|---|
| **AC-01** | **通过** | `assets/ATTRIBUTION.md` 含 17 行格式有效的反引号 Markdown 表格记录（3 首音乐 + 14 个 SFX，Mindustry `40da0047a1b78bd11d384ca5ea82e5722b84e0b5` GPL-3.0）。独立逐文件比对 `assets/{music,sounds}/*.ogg`、`projects/main/project/audio/{music,sounds}/*.ogg` 与 `projects/compact/project/audio/{music,sounds}/*.ogg` 的字节数与 SHA-256：**17/17 完全一致，0 错误**；磁盘 `.ogg` 总数为 17 且与清单精确一一对应。`projects/{main,compact}/project/project.json` 均含 17 项 `sound_assets`、2 层 `layered_bgm`（`ambient`, `combat`）与 3 个零速率 `particles`（`fx_dust`, `fx_spark`, `fx_explode`）。`test_onset_audio_fx.py::audio_assets_and_manifest_parity` 独立复跑通过（`0.080924s`）。 |
| **AC-02** | **通过** | 独立复跑 `tests/inspection/test_onset_audio_fx.py` **6/6 PASS**（无 `--shots`，`0.080924s`–`2.090741s`，远低于 `9.4s` / `10.000s` 门禁）：覆盖清单/SHA-256 校验、开局 `ambient` 分层 BGM + UI/旋转/建造/拆除 SFX（含空间 `spatial_sfx_played >= 2`）与尘埃粒子、`evoke` 开火与采矿光束 SFX/火花粒子、建造 `Breach` 与造兵 `Stell` 触发 `combat` BGM + 炮击/命中 SFX + 粒子、摧毁两座 Malis 核心触发爆炸/胜利音效与 `bgm == "victory"` + 回到 `ambient` 层、`Fallback 2048` 切包音画一致性。 |
| **AC-03** | **通过** | 全部 6 张截图（`01_build_dust_fx.png`、`02_evoke_fire_mine_fx.png`、`03_turret_combat_fx.png`、`04_core_explosion_fx.png`、`05_victory_audio_fx.png`、`06_audio_fx_2048.png`）均晚于 `projects/{main,compact}` 构建，并逐张以高分辨率目视核验通过（详见第 5 节）。注：任务说明中 `02_evoke_mine_fx.png` 的实际落盘文件名为 `02_evoke_fire_mine_fx.png`（与 `test_onset_audio_fx.py` 一致）。 |
| **AC-04** | **通过** | 独立复跑全部 4 套既有回归测试（Stage E/D/C/B 共 24/24，无 `--shots`，使用 PLAN-028 预建播放器与工程）：**24/24 全部 PASS**，单项耗时 `0.105596s`–`3.072219s`（连同 Stage F 合计 **30/30 PASS**，距 `10.000s` 仍有约 `6.9s+` 裕量）。卫生检查：`py_compile` 6/6 OK、Markdown 相对链接 `876/876` OK（0 断链）、`git diff --check` exit `0`、`specs.json` 数量为 `0`。 |
| **AC-05** | **通过** | 独立 `T-06` 终审结论为 **`pass`**，见第 7 节冻结文档增量与合并门禁。 |

## 3. 代码质量与规范增量（`SD-01`）核验

- **`examples/onset_play/onset_play.at`（`3,394` 行；打包含生成尾段 `3,664` 行）**：
  - 确认零残留 `camera_shake` / `cam_shake` 调用，零 `TODO` / `FIXME` / `HACK`。
  - 全部真实发声统一经命令字符串触发 `play_sfx|<id>` / `play_sfx_at|<id>|<tx>|<ty>` / `set_bgm|<layer>|<fade>`，与 `docs/designs/age-2d-runtime.md` 中“避免 `fx2d.play_sfx` 仅记日志”及“避让 `camera_fx_enabled` 覆写 `browse_camera`”的已知引擎边界完全一致。
  - 4 槽位冲击波环（`fx_ring_0..3`，直接整数桶 `999000+i`）复用 `reg_select(pack)`（`main_sprites|560|3571|201|201` / `fallback_sprites|1577|1846|201|201`），采用惰性推进（仅 `fx_active == 1` 时步进）；`on_sig` 切包事件正确重置 `fx_active` 与 4 个环槽位的 `a`/`g` 标记，并恢复 `bgm` 层权重与 `kv.bgm`。
- **`examples/onset_play/build.py`**：
  - 精简新增 17 项 `SOUND_ASSETS` 拷贝及 SHA-256 记录、2 层 `layered_bgm`、3 个零速率突发 `particles` 发射器（复用主图集 `circle` 矩形），`stage="F"`。
  - HUD 仅更新右侧标题 `BUILD · STAGE F` 并在既有底部 `status` 面板追加 `BGM: {kv.bgm}`，未改动任何面板或按钮坐标。
- **既有测试改动最小化**：`test_onset_build.py`、`test_onset_combat.py`、`test_onset_logistics.py` 仅将 `stage` 断言集合扩展为包含 `"F"`（各 4 行改动），未弱化任何行为断言或时间门限。
- **SD-01 · `docs/designs/autustry-game.md` 与 `docs/designs/age-2d-runtime.md`**：
  - `docs/designs/age-2d-runtime.md` 已准确补记 `fx2d.camera_shake` / `cam_shake` 置位 `camera_fx_enabled = true` 覆写 `browse_camera` / `Siege Cam` 的行为限制。
  - `examples/onset_play/README.md` 已完整同步 Stage F 音频清单、特效说明、`camera_shake` 避让与 `--release` 播放器基线。
  - `supersedes_spec_components: []`、`new_spec_components: []`、`touched_goals: []`；`specs.json` 为 `0`。

## 4. 本次独立复跑实测结果与耗时（无 `--shots`，`<= 10.000s`）

全部 30 项用例均在本机顺序独立复跑（未开启 `--shots`，未执行隐式编译）：

### 4.1 Stage F `tests/inspection/test_onset_audio_fx.py`（6/6 PASS）

| Case ID | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | 关键输出 | Result / `<=10s` |
|---|---:|---:|---:|---:|---|---|
| `audio_assets_and_manifest_parity` | `0.067085` | `0.013601` | `0.000237` | `0.080924` | 17 `.ogg` SHA-256 与主备清单一致 | **PASS** |
| `ambient_bgm_and_build_sfx_fx` | `0.068336` | `1.699566` | `0.000780` | `1.768682` | `ambient=1.0, combat=0.0, spatial=2, particles=22, sfx_count=6` | **PASS** |
| `evoke_fire_and_mine_beam_fx` | `0.069259` | `1.640417` | `0.000448` | `1.710125` | `particles=14, has_shoot=true, has_mine=true` | **PASS** |
| `fabricate_stell_and_turret_fire_fx` | `0.075944` | `1.970902` | `0.000942` | `2.047788` | `ambient=0.0, combat=1.0, particles=152, tanks="1"` | **PASS** |
| `malis_core_explosion_and_victory_audio` | `0.089946` | `1.999958` | `0.000837` | `2.090741` | `victory="true", bgm="victory", particles=160` | **PASS** |
| `fallback_2048_audio_fx_parity` | `0.069839` | `1.480312` | `0.000401` | `1.550551` | `pack="fallback", ambient=1.0, particles=16` | **PASS** |

### 4.2 Stage E `tests/inspection/test_onset_combat.py`（6/6 PASS）

| Case ID | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | Result / `<=10s` |
|---|---:|---:|---:|---:|---|
| `manifest` | `0.066664` | `0.039772` | `0.000239` | `0.106675` | **PASS** |
| `fabricate_stell_tank` | `0.067116` | `1.811132` | `0.000435` | `1.878683` | **PASS** |
| `rts_command_and_move` | `0.069163` | `1.837261` | `0.000392` | `1.906816` | **PASS** |
| `breach_turret_and_damage` | `0.066398` | `1.780161` | `0.000408` | `1.846967` | **PASS** |
| `destroy_malis_cores_victory` | `0.071571` | `2.393632` | `0.000368` | `2.465570` | **PASS** |
| `pack_2048_combat` | `0.066662` | `1.844255` | `0.000399` | `1.911315` | **PASS** |

### 4.3 Stage D `tests/inspection/test_onset_logistics.py`（6/6 PASS）

| Case ID | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | Result / `<=10s` |
|---|---:|---:|---:|---:|---|
| `manifest` | `0.069076` | `0.036227` | `0.000293` | `0.105596` | **PASS** |
| `power_grid_and_beam_node` | `0.070720` | `1.714437` | `0.000719` | `1.785877` | **PASS** |
| `router_and_bridge_logistics` | `0.065931` | `2.008529` | `0.000380` | `2.074840` | **PASS** |
| `smelt_silicon_chain` | `0.078086` | `2.267567` | `0.000747` | `2.346400` | **PASS** |
| `evoke_mine_and_controls` | `0.119733` | `1.962151` | `0.000687` | `2.082571` | **PASS** |
| `pack_2048_logistics` | `0.116928` | `2.165624` | `0.000754` | `2.283306` | **PASS** |

### 4.4 Stage C `tests/inspection/test_onset_build.py`（6/6 PASS）

| Case ID | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | Result / `<=10s` |
|---|---:|---:|---:|---:|---|
| `manifest` | `0.140432` | `0.038101` | `0.000262` | `0.178795` | **PASS** |
| `build_ghost_and_rotate` | `0.095407` | `1.874308` | `0.000788` | `1.970503` | **PASS** |
| `mine_and_transport_to_core` | `0.107628` | `2.216009` | `0.000821` | `2.324457` | **PASS** |
| `turbine_power_on_vent` | `0.108634` | `1.922824` | `0.000465` | `2.031924` | **PASS** |
| `wall_and_deconstruct_refund` | `0.091845` | `2.034317` | `0.000685` | `2.126847` | **PASS** |
| `pack_2048_economy` | `0.119994` | `2.200815` | `0.000574` | `2.321382` | **PASS** |

### 4.5 Stage B `tests/inspection/test_onset_play.py`（6/6 PASS）

| Case ID | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | Result / `<=10s` |
|---|---:|---:|---:|---:|---|
| `manifest` | `0.128968` | `0.048761` | `0.000391` | `0.178120` | **PASS** |
| `spawn_and_fly` | `0.117274` | `2.953480` | `0.001465` | `3.072219` | **PASS** |
| `aim_and_fire` | `0.111387` | `2.674235` | `0.001168` | `2.786790` | **PASS** |
| `camera_modes` | `0.122804` | `2.820403` | `0.001079` | `2.944286` | **PASS** |
| `pack_2048` | `0.113557` | `2.439006` | `0.000858` | `2.553420` | **PASS** |
| `pack_switch_and_layers` | `0.111694` | `2.688209` | `0.001205` | `2.801109` | **PASS** |

*(注：Stage F/E/D 与 Stage C/B 分别在两批命令中顺序运行，其中首轮调用误传旧 `--case` 名导致 `test_onset_build.py` 与 `test_onset_play.py` 参数报错，已立即改用真实 `--case` 名完整重跑并 12/12 PASS，总耗时 `25.89s`。)*

## 5. 全部 6 张截图高清目视核验结论（`AC-03` PASS）

全部 6 张 PNG 均以 `MediaResolution: "high"` 逐张核验（时间戳均晚于 `projects/{main,compact}`）：

- `01_build_dust_fx.png`：右侧清晰显示 `BUILD · STAGE F`、`Tool: Deconstruct`、`Removed Duct`；核心右侧拆除点可见尘埃颗粒爆发；底部状态栏完整显示 `BGM: ambient`，无截断无重叠；日间亮度正常。
- `02_evoke_fire_mine_fx.png`：`evoke` 飞船位于核心东侧，`Tool: Mine Beam`、`Mining Beryllium`、`Shots: 1`、`Mined: 1`、`BGM: ambient`；采矿激光与火花粒子对齐矿体与飞船；四边 HUD 清晰无重叠。
- `03_turret_combat_fx.png`：`Mode: Scout Malis 1`、`Placed Breach`、`BGM: combat`；Malis Base 1 核心上叠加亮橙黄冲击波闪环，右侧放置 `Breach` 重炮塔，南侧边界可见守卫命中闪环边缘；日间亮度正常，底部 `BGM: combat` 完整无裁切。
- `04_core_explosion_fx.png`：`Mode: Siege Cam` 锁定 **Malis Base 1**（`State: Assaulting`、`Stell:3 Malis:2/2`、`BGM: combat`）；核心中心显示亮橙黄冲击环，`stell` 坦克位于核心南侧，东南侧可见密集白黄色火花粒子爆发；四边 HUD 与顶部按钮栏零遮挡。
- `05_victory_audio_fx.png`：`Mode: Siege Cam` 锁定 **Malis Base 2**（`State: VICTORY`、`Stell:3 Malis:0/2`、`BGM: victory`）；上方核心位置露出废墟弹坑及大半径膨胀橙黄冲击波环（`fx_ring`），下方居中弹出 `VICTORY — THE ONSET CAPTURED!` 胜利横幅；底部 `BGM: victory` 完整无裁切，四边零遮挡。
- `06_audio_fx_2048.png`：底部明确显示 `Fallback 2048`、`Shots: 1`、`BGM: ambient`，右侧 `Placed Duct`；核心右侧新建输送带节点上清晰呈现尘埃粒子爆发；日间亮度与 HUD 布局与主包完全一致。

## 6. 非阻断注记（Non-Blocking Notes）

无阻断缺陷。以下 4 项轻微文档/注释注记供 `T-07 merge` 归档与后续 Stage 顺手同步：

- **N-01（Plan frontmatter 状态同步）**：主检出 `docs/plans/028-onset-audio-fx.md` 的 frontmatter `status` 仍为 `executing`（而 §9 已记 `outcome: execution_done`）；审后请由主协调会话更新为 `reviewed`。
- **N-02（Plan §0 / §5 `SD-01` 措辞一致性）**：`docs/plans/028-onset-audio-fx.md` §0 与 §5 仍提及 `fx2d.camera_shake`，而 §2 与实际实现已按 r2 避让该调用；`T-07 merge` 同步 `docs/designs/autustry-game.md` 时请以实际行为为准（不启用 `camera_shake`，仅粒子爆发与 4 槽位 `fx_ring_0..3`）。
- **N-03（测试注释微瑕）**：`tests/inspection/test_onset_audio_fx.py:183` 注释写为 `# Build & power tank-fabricator FIRST`，实际步骤是先在 Malis Base 1 放置 `Breach` 再回基地建造 `tank-fabricator`（不影响断言与执行）。
- **N-04（截图 04 时刻说明）**：`04_core_explosion_fx.png` 捕获于 Malis Base 1 核心受击交火瞬间（`Malis:2/2`，核心冲击环与火花粒子均清晰对齐），`05_victory_audio_fx.png` 捕获于 Malis Base 2 核心摧毁后的废墟弹坑与大半径膨胀冲击波环（`Malis:0/2`, `VICTORY`）。

## 7. 冻结文档增量与待闭环门禁

- **冻结实施提交**：`25c7f46022f308a7d1ffa1aadbc7cc07f3523a03`（`autustry` 分支 `plan-028-onset-audio-fx`）。本报告作为独立 documentation-only commit 提交于该分支，`reviewed_commit` 保持不变。
- **验收总结**：`AC-01` **PASS** · `AC-02` **PASS** · `AC-03` **PASS** · `AC-04` **PASS** · `AC-05` **PASS** · `SD-01` **PASS** → **Final Verdict: `pass`**。
- **待闭环门禁（`T-07 merge`）**：由主协调会话更新共享计划 `D:/autostack/autustry/docs/plans/028-onset-audio-fx.md` §9 简短 `stage: review`（`pass`）回执并置 `status: reviewed`；随后由 `T-07 merge` 执行本地 `main` 变基快进合入、同步 `docs/designs/autustry-game.md` 与 `docs/roadmaps/autustry.md`、发布 `docs/reports/028-onset-audio-fx.md`、归档计划并执行受护工作树清理（不推送远端，不写 `specs.json`）。
