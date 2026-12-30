---
plan_id: PLAN-028
status: archived
feature_name: onset-audio-fx
author: [antigravity]
created_at: 2026-12-30
updated_at: 2026-12-30
plan_revision: 2
current_step: 7
total_steps: 7
depends_on: [PLAN-027]
affects: [autustry]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-028 · Stage F：原版 GPL-3.0 音频、分层 BGM 与 Fx 爆炸/粒子特效

## 0. 变更摘要

按 [Stage F–I 演进设计](../../designs/autustry-game.md#stage-be-垂直切片偏离登记与-stage-fi-演进设计)，在已合入归档的 **Stage E · PLAN-027** 之上启动 **Stage F（PLAN-028）**：**零改动 `auto-ui` / `auto-lang`**，直接复用 PLAN-024 预建 `age-2d-window.exe`（`kira 0.9` OGG Vorbis、`layered_bgm`、`play_sfx` / `play_sfx_at`、`ParticleEmitter2d` / `fx2d.spawn_burst`、`fx2d.camera_shake`），为 `examples/onset_play/` 接入完整原版音画与爆炸反馈闭环：
- **原版音频资产导入**：从 `E:/autustry-010-check/Mindustry/core/assets/` 原样导入 **17 个** Mindustry `40da0047` GPL-3.0 `.ogg` 文件（`3` 首音乐 + `14` 个 SFX）至 `assets/music/` 与 `assets/sounds/`，在 `assets/ATTRIBUTION.md` 登记完整 SHA-256。
- **分层 BGM 与音效**：`ambient`（`game1.ogg`）/`combat`（`boss1.ogg`）实时淡入淡出，开局播 `land.ogg`、通关播 `uiUnlock.ogg`；建造/拆除/旋转/造兵/采矿/开火/命中/单位与核心爆炸分别触发原版 `Sounds.java` 对应音效（近场用 `play_sfx_at`，全局战斗与 UI 用 `play_sfx`）。
- **`Fx` 粒子与冲击波环**：配置 3 个零速率突发粒子发射器（`fx_dust`、`fx_spark`、`fx_explode`）与 4 槽位 `circle` 膨胀冲击波环（`fx_ring_0..3`，直接整数桶 `999000+i`）；日间地图不开启压暗场景的 `light_spawn`，且因 `camera_fx_enabled` 会覆写 `browse_camera` 按 r2 暂缓 `camera_shake`。
- **早期性能门禁**：完成 `build.py` 音频挂载后立即实测 debug `kira` OGG 解码对既有 `<= 10.000s` 测试的启动耗时影响。

## 1. 目标

在不破坏 Stage B–E 任何 HUD 坐标、gameplay 行为与日常 `<= 10.000s` 验收门禁的前提下，交付 `The Onset` 原版 BGM/SFX、`Fx` 粒子、爆炸冲击波环与震屏闭环，并通过 6 项新增自动化测试、高清截图目视核验、全阶段回归与独立终审。

## 2. 架构方案

- **复用底层（零改动 `auto-ui` / `auto-lang`）**：基于 PLAN-024 确切未改动提交 `auto-ui` `f88589b27a85505290061980ccda3441a3965536` + `auto-lang` `7e18869d7f` 在隔离工作树独立构建 `--release` `age-2d-window.exe`（`512 MiB` 栈储备），安装至 `D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/bin/age-2d-window.exe`（SHA-256 `920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`）。实测较 debug 播放器在加载 17 个原版 `.ogg` 时提速约 6 倍（`14.92s -> 2.46s–3.37s`）。
- **震屏避让说明**：实测发现预建播放器中 `fx2d.camera_shake` / `cam_shake` 会置位 `camera_fx_enabled = true`，触发 `script.rs` 强制 `camera2d.follow(ppos)` 覆写 `browse_camera` / `Siege Cam`。为保持零 Rust 改动与自由/围城镜头稳定，Stage F r2 改用 `fx2d.spawn_burst` 粒子爆发 + 4 槽位膨胀冲击波环（`fx_ring_0..3`），暂不调用 `camera_shake`。
- **资产与归属**：`assets/music/{game1,boss1,land}.ogg` + `assets/sounds/*.ogg`（14 文件），登记于 `assets/ATTRIBUTION.md`。
- **上层 `examples/onset_play/build.py`**：
  - 定义 17 项 `SOUND_ASSETS` 映射并拷入 `<out>/audio/{music,sounds}/`。
  - 写入 `project.json` 的 `sound_assets`、`layered_bgm`（`ambient`=`bgm_ambient` 初值 `1.0`、`combat`=`bgm_combat` 初值 `0.0`）与 `particles`（`fx_dust`、`fx_spark`、`fx_explode`，零速率突发，复用主图集 `circle` 矩形）。
  - 在既有 `status` 面板 `(200, 628, 980, 80)` 文本中追加 `BGM: {kv.bgm}`，零改动任何面板/按钮坐标。
  - 保持 `UNIT_REGIONS` 为 43 项（复用已有 `circle`、`bullet`、`scorch-1-0`、`rubble-4-0`）。
- **上层 `examples/onset_play/onset_play.at`（`typed_ffi: true` / `Script3`）**：
  - 严格控制净增量精简（`<= ~140` 行，含生成尾段总行数 `<= 3,660` 行），保障编译耗时与 `<= 10.000s` 裕量。
  - 新增直接整数桶 `999000+i`（`i in 0..4`）管理 4 槽位冲击波环 `fx_ring_0..3`，惰性推进（仅 `fx_active > 0` 时执行）。
  - 所有真实发声统一通过返回命令字符串发射 `play_sfx|<id>` / `play_sfx_at|<id>|<tx>|<ty>` / `set_bgm|<layer>|<fade>`（注：`fx2d.play_sfx` 仅记日志不发声）；粒子与震屏通过 `fx2d.spawn_burst` 与 `fx2d.camera_shake` 触发。
  - `restore_all_visuals` / `zone_entered` 重置 `fx_ring` 生成标记，确保 `4096 ↔ 2048` 切包无残留并保留 `kv.bgm` 与 `layered_bgm`。

## 3. 技术栈

Windows x64，Python 3.14 + Pillow，Auto（`typed_ffi` / `Script3`），预建 AGE 2D dev 二进制（`kira 0.9` OGG Vorbis，无窗确定性 mock 音频后端）。

## 4. 需求分析与背景调查

- **来源与设计**：[上层设计 · Stage F–I 演进](../../designs/autustry-game.md#stage-be-垂直切片偏离登记与-stage-fi-演进设计)、[总路线](../../roadmaps/autustry.md)、[底层设计 · 音频粒子盘点](../../designs/age-2d-runtime.md#既有音频粒子与导航能力盘点供-stage-fh-复用)。
- **主线基线**：`D:/autostack/autustry` `main` `f430e54`（已完成 Stage B–E 偏离登记与 Stage F–I 路线同步）；`auto-ui` 与 `auto-lang` 保持未改动。
- **授权范围**：仅在 `D:/autostack/.wt/autustry-028/autustry`（分支 `plan-028-onset-audio-fx`）开发实施；不修改 `auto-ui` / `auto-lang`、不修改既有 `plan-019..027` 产物、不推送远端、不写 `specs.json`。

## 5. 详细设计

### 规范增量

- **SD-01 · `docs/designs/autustry-game.md`**：扩展 `examples/onset_play/` 至 Stage F，导入并绑定 17 个 Mindustry `40da0047` GPL-3.0 `.ogg` 音频（`3` 音乐 + `14` SFX）、`layered_bgm`（`ambient`/`combat`）、3 个突发粒子发射器（`fx_dust`/`fx_spark`/`fx_explode`）与 4 槽位 `circle` 膨胀冲击波环（`fx_ring_0..3`），支持 `4096 ↔ 2048` 切包恢复（震屏因 `camera_fx_enabled` 覆写 `browse_camera` 暂缓）。关联 `AC-01`–`AC-04`。
- **底层引擎规范**：无增量（零改动 `auto-ui` / `auto-lang`）。

### 另行声明的文档更新

归档时同步更新 `docs/designs/autustry-game.md`、`docs/roadmaps/autustry.md`、`examples/onset_play/README.md` 与 `docs/reports/028-onset-audio-fx.md`。不写 `specs.json`。

## 6. 测试设计

以下初始均为**未执行**；work 执行并记录，review 独立复跑与核验。全部日常无 `--shots` 用例使用预建项目与预建 `age-2d-window.exe`，禁止隐式编译，单项严格 `<= 10.000s`（`limit_sec = 9.4`）。

- **V01 · 资产与清单校验**：`test_onset_audio_fx.py --case audio_assets_and_manifest_parity`，校验 17 个 `.ogg` 文件存在于 `assets/` 与 `project/audio/`、SHA-256 与 `assets/ATTRIBUTION.md` 一致、`project.json` 含 17 项 `sound_assets`、2 层 `layered_bgm` 与 3 个 `particles`。
- **V02 · 音画特效闭环 (`tests/inspection/test_onset_audio_fx.py`)**：6 项（`audio_assets_and_manifest_parity`、`ambient_bgm_and_build_sfx_fx`、`evoke_fire_and_mine_beam_fx`、`fabricate_stell_and_turret_fire_fx`、`malis_core_explosion_and_victory_audio`、`fallback_2048_audio_fx_parity`），校验 `bgm_layer_weights`、`node_script_sfx_played`、`spatial_sfx_played`、`active_particles > 0` 与 2048 切包一致性。
- **V03 · 截图高清目视核验**：`--shots` 导出 `01_build_dust_fx.png`..`06_audio_fx_2048.png` 至 `D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/shots/`，逐张高清确认粒子与冲击波环可见、位置准确、日间亮度正常、`status` 无遮挡截断。
- **V04 · 全阶段回归、文档卫生与独立终审**：复跑 Stage F/E/D/C/B 全部用例（单项 `<= 10.000s`），检查 `py_compile`、Markdown 相对链接、`git diff --check` 与 `specs.json == 0`；`T-06` 独立终审出具 `pass`。

## 7. 验收标准

- **AC-01 · V01**：17 个原版 GPL-3.0 `.ogg` 音频 SHA-256 与 `ATTRIBUTION.md` 一致，主备包清单完整。
- **AC-02 · V02**：`test_onset_audio_fx.py` 6/6 全部通过且单项 `<= 10.000s`，完整覆盖 BGM 切换、SFX/空间音效、粒子与冲击波环、胜利音效及 2048 切包。
- **AC-03 · V03**：6 张截图均晚于最终构建并经高清目视核验通过，无 HUD 重叠或画面异常压暗。
- **AC-04 · V04**：Stage E/D/C/B 既有回归全部通过且单项 `<= 10.000s`；语法/链接/`git diff --check`/`specs.json` 检查通过。
- **AC-05 · V04**：独立 `T-06` 终审出具 `pass`。

## 8. 执行步骤

共享计划单写：`D:/autostack/autustry/docs/plans/028-onset-audio-fx.md`。
工作树：`D:/autostack/.wt/autustry-028/autustry`（分支 `plan-028-onset-audio-fx`）。
产物根：`D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/`。

- [x] T-01 work · 依赖无 · 导入 17 个 Mindustry GPL-3.0 `.ogg` 文件至 `assets/{music,sounds}/`，更新 `assets/ATTRIBUTION.md` SHA-256 表。AC-01。
- [x] T-02 work · 依赖 T-01 · 扩展 `examples/onset_play/build.py`（打包 `audio/`、`sound_assets`、`layered_bgm`、3 个 `particles`、`BGM: {kv.bgm}`），完成音频挂载后立即实测既有测试启动耗时。V01、AC-01。
- [x] T-03 work · 依赖 T-02 · 扩展 `examples/onset_play/onset_play.at`（精简增量，接入 BGM/SFX/空间音效、`fx2d.spawn_burst`、4 槽位 `fx_ring_0..3` 冲击波环及切包恢复；因 `camera_fx_enabled` 会覆写 `browse_camera`，按 r2 避让 `camera_shake`）。AC-02。
- [x] T-04 work · 依赖 T-03 · 新增并跑通 `tests/inspection/test_onset_audio_fx.py` 6/6，导出并高清目视核验 6 张截图，更新 `examples/onset_play/README.md`。V02、V03、AC-02、AC-03。
- [x] T-05 work · 依赖 T-04 · 全阶段回归（Stage F/E/D/C/B 全部 `<= 10.000s`）与卫生检查，工作树提交并置 `execution_done`。V04、AC-04。
- [x] T-06 review · 依赖 T-05 · 独立终审 AC-01–AC-05 与 SD-01，提交 `docs/reviews/028-onset-audio-fx.md` 并置 `reviewed`。AC-05。
- [x] T-07 merge · 变基快进合入本地 `main`、发布 `docs/reports/028-onset-audio-fx.md`、归档并执行受护清理（未推送远端）。

## 9. 复审记录

2026-12-30 · stage: new · PLAN-028 r1 · outcome: pass · next: work。已同步 Stage B–E 偏离登记与 Stage F–I 路线（`f430e54`），正式启动 Stage F（音频、分层 BGM 与 Fx 爆炸/粒子特效），零改动 `auto-ui` / `auto-lang`。语义基线为本计划首次提交的 §1 至 §8。

2026-12-30 · stage: work · PLAN-028 r2 · outcome: execution_done · next: review (T-06)。
- **工作树与提交**：`D:/autostack/.wt/autustry-028/autustry`（分支 `plan-028-onset-audio-fx`），实现提交 `25c7f46022f308a7d1ffa1aadbc7cc07f3523a03`（26 文件，`+607 / -50`，含 17 个原版 GPL-3.0 `.ogg` 音频资产与 `tests/inspection/test_onset_audio_fx.py`）。
- **底层零源码改动 `--release` 播放器**：基于 `auto-ui` `f88589b27a85505290061980ccda3441a3965536` + `auto-lang` `7e18869d7f` 独立构建，安装至 `D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/bin/age-2d-window.exe`（`47,625,728` 字节，PE `SizeOfStackReserve = 536870912` / `512 MiB`，SHA-256 `920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`）；临时工作树与 `target-rel` 已清理。
- **关键实测发现与处理**：(1) debug `kira` 解码 17 个原版 `.ogg` 达 `14.924s`，切换 `--release` 后降至 `2.43s–3.56s`；(2) `fx2d.camera_shake` / `cam_shake` 会置位 `camera_fx_enabled = true` 触发 `script.rs` 强制 `camera2d.follow(ppos)` 覆写 `browse_camera`，已移除震屏调用并记录至 `docs/designs/age-2d-runtime.md`，保留粒子爆发与 4 槽位膨胀冲击波环（`fx_ring_0..3`）；(3) 修复 `assets/ATTRIBUTION.md` 音频表格反引号格式。
- **全阶段 30/30 日常回归（无 `--shots`，严格 `<= 10.000s`，总耗时 `66s`）**：
  - Stage F `test_onset_audio_fx.py`：**6/6 PASS**（`0.130s`–`3.363s`）
  - Stage E `test_onset_combat.py`：**6/6 PASS**（`0.293s`–`3.556s`）
  - Stage D `test_onset_logistics.py`：**6/6 PASS**（`0.232s`–`2.750s`）
  - Stage C `test_onset_build.py`：**6/6 PASS**（`0.116s`–`1.893s`）
  - Stage B `test_onset_play.py`：**6/6 PASS**（`0.101s`–`2.664s`）
- **截图与卫生**：`01_build_dust_fx.png`..`06_audio_fx_2048.png` 6/6 高清目视核验通过（`Siege Cam` 准确锁定 Malis Base 1/2，爆炸冲击波环、粒子火花、弹坑与 `BGM: ambient/combat/victory` 清晰无遮挡），提供 `Open-Onset-AudioFX.cmd`；`py_compile` 6/6 rc=0、Markdown 相对链接 `744/744`（0 失效）、`git diff --check` rc=0、`specs.json == 0`。

2026-12-30 · stage: review · PLAN-028 r2 · outcome: pass · next: merge (T-07)。
- **终审身份**：`reviewed_commit: 25c7f46022f308a7d1ffa1aadbc7cc07f3523a03`；独立终审报告 `docs/reviews/028-onset-audio-fx.md`（提交 `7e27dd146290863639548e16d588715696d7a771`）。
- **结论**：`verdict: pass`，0 阻断缺陷；17/17 `.ogg` SHA-256 一致、30/30 日常回归（`0.081s`–`3.072s`）全过、6/6 高清截图通过、`py_compile` 6/6 与 Markdown 链接 `876/876` 全过。非阻断说明 `N-01`–`N-04` 已于归档时同步收敛。

2026-12-30 · stage: merge (archived & cleaned) · PLAN-028 r2 · outcome: archived · next: Stage G planning。
- **合入身份**：变基至 `main`（`e057deb`）并 `--ff-only` 快进合入至 `3936d4e`（`range-diff`: `25c7f46 = 7cec5db`, `7e27dd1 = 3936d4e`）；未推送远端。
- **变基后 `main` 复跑**：Stage F **6/6 PASS**（`0.232s`–`2.589s`）、Stage E **6/6 PASS**（`0.140s`–`3.098s`）。
- **报告与归档**：发布 [交付报告](../../reports/028-onset-audio-fx.md)，更新 [上层设计](../../designs/autustry-game.md) 与 [总路线](../../roadmaps/autustry.md)，移入 `docs/plans/archived/028-onset-audio-fx.md`，清理工作树/分支并登记 `autustry-028` 至 `policy.json`。

## 10. 待澄清事项

若 debug `kira` 在启动时解码 17 个 `.ogg` 文件（尤其 `game1.ogg` + `boss1.ogg`）导致既有 Stage B–E 任一日常测试超过 `9.4s` / `10.000s`，立即暂停并上报实测耗时（SFX-only vs SFX+Music）。
