---
plan_id: PLAN-034
status: archived
feature_name: onset-intro-guide-fx
author: [antigravity]
created_at: 2026-12-30
updated_at: 2026-12-30
plan_revision: 1
current_step: 7
total_steps: 7
depends_on: [PLAN-033]
affects: [autustry]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-034 · Stage L：核心空投着陆演出、24 条原版启示引导、分阶段地图解锁与光效/环境音

## 0. 变更摘要

按 [Mindustry `40da0047a1` 第一关 UX/系统层源码分析](../../reports/java-onset-ux-systems.md#三stage-lplan-034-开场空投演出启示-guide-与光效环境音)，在已合入归档的 **Stage K · PLAN-033** 之上推进 **Stage L（PLAN-034）**：**零改动 `auto-ui` / `auto-lang`**，复用 PLAN-028 `--release` `age-2d-window.exe`（`512 MiB` 栈），完成第一关完整体验收官：
- **核心轨道空投着陆演出（`CoreBlock.java`）**：绑入原版 `core-bastion-thruster1/2`、`launchpod` 与 `sounds/block/coreLand.ogg`；提供 `Replay Intro` 按钮（位于主菜单与暂停菜单，及 `intro_play` 动作；默认冷启动直接可玩以保持 Stage B–K 全部 60 项回归高速零回归）。播放期间展示降落舱影、`core-bastion` 下坠、双推进器尾焰、着陆尘爆 + 冲击波环 + `coreLand.ogg` / `music/land.ogg`，支持 **`Skip Intro`** 一键跳过并无缝交还 `evoke` 操控。
- **全部 24 条原版 `onset.*` 启示引导（`bundle.properties:2439-2462`）**：将 Mindustry 原版 `onset.mine` 至 `onset.commandmode.mobile` 全部 24 条文本（`[accent]`/`[]` 转换为 AGE `[color=#ffbd68]...[/color]`）内置于可翻页 **`guide_modal`（`Guide [L]`，绑定常开路由 `key_descend`）**，支持 `Prev`/`Next` 浏览 `1/24`–`24/24`；同时在建造/战斗里程碑推进时自动切换紧凑顶部提示条 **`guide_toast`**（可随时关闭）。
- **分阶段 `mapArea` 边界遮罩与解锁（`LExecutor.SetRuleI`）**：严格对照 `onset.msav` 中两段真实 zlib MLog 坐标：
  - Stage 1（初始）：北侧峡谷封锁线 `AGE y=340`
  - Stage 2（`defDone`：`setrule mapArea 10 224 67 119 144`）：北扩至 `AGE y=300`（覆盖 Malis Base 1 `(288, 314)`）
  - Stage 3（`openMap`：`setrule mapArea 10 224 67 119 293`）：北扩至 `AGE y=151`（解锁 Malis Base 2 `(294, 223)`）
  绘制半透明琥珀边界线/幕帘（`map_area_bar`）并实时同步 `kv.mapAreaStage` / `kv.mapAreaRect`。
- **增强武器枪口焰 `Fx.java` 与循环环境音 `SoundLoop.java`**：导入原版 `loopDrill.ogg`、`loopSmelter.ogg`、`loopHum.ogg`、`loopSteam.ogg`（SHA-256 登记于 `assets/ATTRIBUTION.md`）；为 `breach`/`stell`/`evoke` 增加专属枪口焰闪光（`fx_muzzle_*`），为通电运行的 `plasma-bore`/`silicon-arc-furnace`/`turbine-condenser` 提供节流循环环境音触发（`ambientLoopTicks`）。
- **诚实记录拖拽框选边界**：基于预建 AGE 2D `world_pointer` 机制说明两角 `Box Select [B]` 为当前零改动引擎下的稳定框选方式。

## 1. 目标

在零改动底层引擎、100% 兼容 Stage B–K 全部 60 项回归的前提下，交付核心空投着陆演出、全部 24 条原版 `onset.*` 启示引导、分阶段 `mapArea` 解锁、武器枪口焰与循环环境音，通过 **66/66** 日常回归（单项 `<= 10.000s`）、6 张高清截图目视核验与独立终审。

## 2. 架构方案

- **复用底层（零改动 `auto-ui` / `auto-lang`）**：复用 `D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/bin/age-2d-window.exe`。
- **新增原版 GPL-3.0 音频资产（`assets/sounds/`）**：仅拷贝 5 个 `.ogg`（`coreLand.ogg`、`loopDrill.ogg`、`loopSmelter.ogg`、`loopHum.ogg`、`loopSteam.ogg`）并登记 SHA-256 于 `assets/ATTRIBUTION.md`。
- **`examples/onset_play/build.py`**：扩充 `UNIT_REGIONS`（`core-bastion`, `core-bastion-team-sharded`, `core-bastion-thruster1`, `core-bastion-thruster2`, `launchpod`, `laser-white`）与 `SOUND_ASSETS`（22 项音频）；新增 `guide_modal`、`guide_toast`、`intro_skip_bar`、`b_guide`（`Guide [L]`）、`Replay Intro` 按钮（均显式 `min_size`）；`metrics.json` `stage="L"`、`onset_guide_entries=24`、`map_area_stages=3`。
- **`examples/onset_play/onset_play.at`**：新增 `intro_playing` 状态与动画步进、`guide_text(idx)` 24 条原版字典与翻页/自动推进、`sync_map_area(me, pack)` 分阶段边界渲染、`spawn_muzzle_fx` 与节流 `step_ambient_loops`。

## 3. 技术栈

Windows x64，Python 3.14 + Pillow，Auto（`typed_ffi` / `Script3`），PLAN-028 预建 `--release` AGE 2D 二进制。

## 4. 需求分析与背景调查

- **来源与设计**：[Java UX/系统层源码分析](../../reports/java-onset-ux-systems.md)、[上层设计](../../designs/autustry-game.md#stage-jl-原版-ux-与系统层演进规划)、[总路线](../../roadmaps/autustry.md)。
- **主线基线**：`D:/autostack/autustry` `main` `734f48a9534c6b955f5b64d12505930b41bebae1`。
- **授权范围**：仅在 `D:/autostack/.wt/autustry-034/autustry`（分支 `plan-034-onset-intro-guide-fx`）开发实施；不改动 `auto-ui` / `auto-lang` / Mindustry 源仓、不修改 `plan-019..033` 产物、不推送远端、不写 `specs.json`。

## 5. 详细设计

### 规范增量

- **SD-01 · `docs/designs/autustry-game.md`**：扩展 `examples/onset_play/` 至 Stage L，完成第一关 UX/系统层三阶段（J–L）闭环：核心轨道空投演出（含跳过）、全部 24 条原版 `onset.*` 引导、严格对齐 `onset.msav` 的三段 `mapArea` 解锁、枪口焰与循环环境音。关联 `AC-01`–`AC-04`。
- **SD-02 · 底层引擎规范**：无增量（零改动 `auto-ui` / `auto-lang`）。

### 另行声明的文档更新

归档时同步更新 `docs/designs/autustry-game.md`、`docs/roadmaps/autustry.md`、`docs/roadmaps/autustry-game.md`、`examples/onset_play/README.md`、`assets/ATTRIBUTION.md` 与 `docs/reports/034-onset-intro-guide-fx.md`。不写 `specs.json`。

## 6. 测试设计

全部日常无 `--shots` 用例单项严格 `<= 10.000s`（`limit_sec = 9.4`）。

- **V01 · 清单校验**：`test_onset_intro_guide.py --case intro_guide_manifest`。
- **V02 · Stage L 空投演出/24 条引导/地图解锁/枪口焰/环境音 (`tests/inspection/test_onset_intro_guide.py`)**：6 项（`intro_guide_manifest`、`core_orbital_drop_intro_and_skip`、`verbatim_24_onset_guide_browse_and_auto_advance`、`staged_map_area_unlock_sequence`、`muzzle_fx_and_ambient_sound_loop`、`fallback_2048_intro_guide_parity`）。
- **V03 · 截图高清目视核验**：`--shots` 导出 `01_core_drop_intro.png`..`06_intro_guide_2048.png`。
- **V04 · 全阶段 66/66 回归、卫生检查与独立终审**：复跑 Stage L–B 全部 66 项用例（单项 `<= 10.000s`），`py_compile` / Markdown 链接 / `git diff --check` / `specs.json == False`；`T-06` 出具 `pass`。

## 7. 验收标准

- **AC-01 · V01**：`metrics.json` `stage == "L"`、`onset_guide_entries == 24`、`map_area_stages == 3`、`len(sound_assets) == 22`，6 个新增空投/光效贴图在主备 4096/2048 齐备。
- **AC-02 · V02**：`test_onset_intro_guide.py` 6/6 全通过且单项 `<= 10.000s`，证明空投动画可播放并可跳过/完成、24 条原版引导可翻页且随里程碑自动推进、`mapArea` 按 `1→2→3` 解锁、枪口焰与循环环境音真实触发。
- **AC-03 · V03**：6 张高清截图晚于最终构建且目视无重叠/无截断。
- **AC-04 · V04**：Stage K–B 60/60 既有回归全通过且单项 `<= 10.000s`。
- **AC-05 · V04**：独立 `T-06` 终审出具 `pass`。

## 8. 执行步骤

工作树：`D:/autostack/.wt/autustry-034/autustry`（分支 `plan-034-onset-intro-guide-fx`）。
产物根：`D:/autostack/plan-artifacts/plan-034/autustry-intro-guide/`。

- [x] T-01 work · 依赖无 · 拷贝 5 个 Mindustry GPL-3.0 音频至 `assets/sounds/` 并登记 `assets/ATTRIBUTION.md`；扩展 `examples/onset_play/build.py`（贴图/音频、`guide_modal`、`guide_toast`、`intro_skip_bar`、`b_guide`、`Replay Intro`、`stage="L"`）。V01、AC-01。
- [x] T-02 work · 依赖 T-01 · 扩展 `examples/onset_play/onset_play.at`（核心空投着陆动画/跳过、24 条原版 `onset.*` 文本字典/翻页/自动推进、三段 `mapArea` 边界线解锁、枪口焰 `fx_muzzle_*` 与节流 `step_ambient_loops`）。AC-02。
- [x] T-03 work · 依赖 T-02 · 构建 `main`/`compact`、生成 `Open-Onset-Complete.cmd`、新增并跑通 `tests/inspection/test_onset_intro_guide.py` 6/6、高清核验 6 张截图。V02、V03、AC-02、AC-03。
- [x] T-04 work · 依赖 T-03 · 全阶段 66/66 日常回归（Stage L–B 均 `<= 10.000s`）。V04、AC-04。
- [x] T-05 work · 依赖 T-04 · 更新 `examples/onset_play/README.md`，卫生检查、工作树提交并置 `execution_done`。V04、AC-04。
- [x] T-06 review · 依赖 T-05 · 独立终审 AC-01–AC-05 与 SD-01，提交 `docs/reviews/034-onset-intro-guide-fx.md`。AC-05。
- [x] T-07 merge · 变基快进合入本地 `main`、发布 `docs/reports/034-onset-intro-guide-fx.md`、归档并受护清理（未推送远端）。

## 9. 复审记录

2026-12-30 · stage: new · PLAN-034 r1 · outcome: pass · next: work。Stage K（PLAN-033）已本地归档（`734f48a`），正式启动 Stage L（核心空投着陆演出、24 条原版启示引导、分阶段 `mapArea` 解锁与光效/环境音）。
2026-12-30 · stage: work · PLAN-034 r1 · outcome: execution_done · next: review。已交付 Stage L 全部功能并修复 `03_guide_toast_auto_advance.png` 中 `cost_card` 末两行轻微重叠（`h=132`、`cc_ok y=102`）及 `test_onset_audio_fx.py` 音频清单计数（`>= 17`，共 22 条 SHA-256 全验）；`py_compile` 12/12、`git diff --check` 零告警、**66/66** 日常回归全通过（`0.066s`–`6.684s`，Stage L `0.068s`–`6.633s`），6 张高清 PNG 晚于最终构建且无重叠，`saves/` 无残留。
2026-12-30 · stage: review · PLAN-034 r1 · outcome: pass · reviewed_commit: `d08b95f`（review commit `20c96c4`）· 独立终审首轮 **66/66** 全通过（`0.066s`–`6.873s`），6 张 PNG 复核通过。详见 [审查记录](../../reviews/034-onset-intro-guide-fx.md)。
2026-12-30 · stage: merge · PLAN-034 r1 · outcome: archived · delivery: `14cb3e1` / `f68eb4f`（`range-diff` 等价）· 交付报告见 [034-onset-intro-guide-fx.md](../../reports/034-onset-intro-guide-fx.md)。至此 Stage J–L 全部本地交付，未推送远端。
