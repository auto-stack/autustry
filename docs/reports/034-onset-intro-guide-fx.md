# PLAN-034 交付报告 · Stage L：核心空投着陆演出、24 条原版启示引导、分阶段地图解锁与光效/环境音

2026-12-30 · 基线：`main` `ddc38ae` → 实施 `14cb3e1` → 复审 `f68eb4f`（未推送远端）· 归档计划：[034-onset-intro-guide-fx.md](../plans/archived/034-onset-intro-guide-fx.md) · 独立终审：[034-onset-intro-guide-fx.md](../reviews/034-onset-intro-guide-fx.md)（`verdict: pass`）

## 一、交付范围

依据 [Mindustry `40da0047a1` 第一关 UX/系统层源码分析](java-onset-ux-systems.md#三stage-lplan-034-开场空投演出启示-guide-与光效环境音)，在 **零改动 `auto-ui` / `auto-lang` / Rust**、复用 PLAN-028 `--release` `age-2d-window.exe`（SHA-256 `920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`）的前提下，交付 **Stage L**（至此 Stage J–L 全部本地交付）：

1. **核心轨道空投着陆演出（`CoreBlock.java`）**：新增原版 `core-bastion-thruster1/2`、`launchpod`、`laser-white` 绑定及 `sounds/coreLand.ogg`（共 **22** 个原版 `.ogg` 音频，SHA-256 全数登记于 [assets/ATTRIBUTION.md](../../assets/ATTRIBUTION.md)）；左下 **`Intro`** 与主菜单 **`Replay Intro`** 播放核心降落、双推进器尾焰、着陆尘爆与冲击波环，支持 **`Skip Intro`** / `Esc` 一键跳过并无缝交还 `evoke` 操控（默认冷启动直接可玩以保持 Stage B–K 回归高速）。
2. **24 条原版 `onset.*` 启示引导（`bundle.properties:2439-2462`）**：`Guide [L]`（绑定常开路由 `key_descend`）打开可翻页 **`guide_modal`**（`onset.mine`..`onset.commandmode.mobile`，支持 `< Prev` / `Next >` / `Current Step` / `Close [L]`）；里程碑达成时自动弹出紧凑顶部 **`guide_toast`**。
3. **分阶段 `mapArea` 边界遮罩与解锁（`LExecutor.SetRuleI`）**：严格对齐 `onset.msav` 两段真实 zlib MLog 规则（Stage 1 初始 `AGE y=340` → `defDone` `AGE y=300` → `openMap` `AGE y=151`），在北侧峡谷渲染琥珀边界幕帘 `map_area_bar`。
4. **增强武器枪口焰与循环环境音**：新增 3 槽枪口焰池 `fx_muz_0..2` 与 4 个原版循环环境音（`loopDrill.ogg`、`loopSmelter.ogg`、`loopHum.ogg`、`loopSteam.ogg`，节流触发并记录 `ambientLoopTicks`）。
5. **Layout 收口**：修复 `cost_card`（`h=132`、`cc_ok y=102`），消除 `cc_stat` 与 `cc_ok` 垂直重叠。

## 二、验证结果

| 检查项 | 结果 | 耗时 / 说明 |
| --- | --- | --- |
| `tests/inspection/test_onset_intro_guide.py` | **6/6 PASS** | `0.068s`–`6.633s`（独立终审复跑 `0.066s`–`5.527s`） |
| Stage B–L 全阶段日常回归（无 `--shots`） | **66/66 PASS** | 独立终审首轮 **66/66**（`0.066s`–`6.873s`，wall max `6.920s`） |
| `py_compile` / `git diff --check` / MD 链接 | **通过** | `12/12`、`0` 告警、`0` 断链、`specs.json == 0` |
| 6 张高清截图目视核验 | **6/6 通过** | `01_core_drop_intro.png`..`06_intro_guide_2048.png`，无重叠/无截断 |
| `saves/` 残留清理 | **干净** | `projects/main/project/saves` 与 `projects/compact/project/saves` 均不存在 |

## 三、启动器与产物

- 完整版启动器：`D:/autostack/plan-artifacts/plan-034/autustry-intro-guide/Open-Onset-Complete.cmd`
- 截图目录：`D:/autostack/plan-artifacts/plan-034/autustry-intro-guide/shots/`

## 四、诚实边界与非阻塞说明

- **AGE 2D 零改动边界**：持续左键拖拽框选暂以 **`Box Sel [B]` 两角框选** 实现；`Space` 与 `E` 在预建 AGE 2D 中共用 `interact`（真暂停使用 `P`/`Esc`）；`fx2d.camera_shake` 因覆写 `browse_camera` 仍未启用；`Minimap2dConfig` 内部 `find_occupied_bounds` 仅扫描 `[-64..128]`，由烘焙 `minimap_onset.png` 精准叠加呈现全图。
- **非阻塞说明（`N-01`–`N-04`）**：4/24 条引导正文做了极小字面精简（不影响核心语义）；若持建造工具直接点击 `Replay Intro`，`cost_card` 与 `intro_skip_bar` 有轻微理论交叠；`restart_sector` 复位 `map_area_stage=1` 但未直接重绘 `map_area_bar`；空投期间静态瓦片核心仍留在下方作为着陆目标垫。
