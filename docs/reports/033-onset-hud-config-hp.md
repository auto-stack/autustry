# PLAN-033 交付报告 · Stage K：分类图标建造 HUD、造价卡、建筑检查/配置面板、射程圈与血条

2026-12-30 · 基线：`main` `16cf31b` → 实施 `96b8571` → 复审 `8e59708`（未推送远端）· 归档计划：[033-onset-hud-config-hp.md](../plans/archived/033-onset-hud-config-hp.md) · 独立终审：[033-onset-hud-config-hp.md](../reviews/033-onset-hud-config-hp.md)（`verdict: pass`）

## 一、交付范围

依据 [Mindustry `40da0047a1` 第一关 UX/系统层源码分析](java-onset-ux-systems.md#二stage-kplan-033-原版风格建造-hud建筑检查配置面板与血条)，在 **零改动 `auto-ui` / `auto-lang` / Rust**、复用 PLAN-028 `--release` `age-2d-window.exe`（SHA-256 `920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`）的前提下，交付 **Stage K**：

1. **分类图标建造面板（`cat_palette_modal` / `Build HUD [Z]`）**：基于 `age-2d-window.rs:640` 常开路由 `trade_use`，按 Java `Category`（`Distrib` / `Prod` / `Power` / `Defense` / `Craft` / `Units` / `Turret`）展示 11 个原版 AATLS 图标卡片（`icons_hud.png` `11×64×64`，主备 `4096`/`2048` 均一致注册），同时 100% 保留 Stage B–J 右侧 `build_bar` 与全部按钮坐标。
2. **选中建筑实时造价与属性卡（`cost_card`）**：选择任一可建方块时显示名称、尺寸、分类、造价、核心属性及可负担颜色提示（绿/红）。
3. **建筑检查/配置面板（`inspect_panel`）**：`[1] Fly / Fire` 模式下点击已建玩家建筑弹出面板（空地与敌人仍正常开火）：
   - `breach`（3×3）：弹药余量（`Be`，`2/shot`）、`15.0` 格半透明射程圈（`turret_range_ring`）。
   - `tank-fabricator`（3×3）：配方 `10 Be + 10 Si -> Stell (850 HP)`（建造费 `30 Be`）、进度及 **`Pause / Resume Fab`** 切换。
   - `silicon-arc-furnace` / `turbine-condenser` / `duct-bridge`（`Rotate` 自动重连）/ `duct-router` / `plasma-bore` / `cliff-crusher` / `beam-node`。
4. **动态单位与建筑血条**：基于原版 AATLS `white` 区域渲染世界空间血条（友军 `stell` 绿色、Malis 目标品红色，核心上方抬升至 `2.85` 格，尺寸 `2.80×0.34`，死亡自动隐藏）。
5. **Stage J 非阻塞项收口**：`N-01`（更新 `paused_banner` 文案 `[P] RESUME · [ESC] MENU`）、`N-02`（打开 `settings_modal`/`objective_modal` 时自动隐藏小地图，保持按钮坐标不变）、`N-03`（移除未读 `pending_load_slot`）。

## 二、验证结果

| 检查项 | 结果 | 耗时 / 说明 |
| --- | --- | --- |
| `tests/inspection/test_onset_hud_config.py` | **6/6 PASS** | `0.068s`–`3.746s`（独立终审复跑 `0.072s`–`3.698s`） |
| Stage B–K 全阶段日常回归（无 `--shots`） | **60/60 PASS** | 独立终审首轮 **60/60**（`0.064s`–`6.604s`，wall max `6.642s`） |
| `py_compile` / `git diff --check` / MD 链接 | **通过** | `11/11`、`0` 告警、`0` 断链、`specs.json == 0` |
| 6 张高清截图目视核验 | **6/6 通过** | `01_category_palette_cost.png`..`06_hud_config_2048.png`，无重叠/无截断 |
| `saves/` 残留清理 | **干净** | `projects/main/project/saves` 与 `projects/compact/project/saves` 均不存在 |

## 三、启动器与产物

- 启动器：`D:/autostack/plan-artifacts/plan-033/autustry-hud-config/Open-Onset-HUD.cmd`
- 截图目录：`D:/autostack/plan-artifacts/plan-033/autustry-hud-config/shots/`

## 四、非阻塞说明与后续阶段

1. 归档时已同步修正原计划 §0 笔误：`tank-fabricator` 制造配方为 `10 Be + 10 Si`（建造费 `30 Be`），`breach` 射程为 `15.0` 格（与实际代码及 Stage E 一致）。
2. `turret_range_ring` 使用填充 `circle` 贴图（柔和暖色范围盘面），非细描边圆环；血条前景以整数截断中心缩放。

下一步推进 **Stage L（PLAN-034）**：开场核心空投着陆演出（含跳过）、全部 24 条原版 `onset.*` 启示引导、分阶段 `mapArea` 解锁、武器枪口焰与循环环境音。
