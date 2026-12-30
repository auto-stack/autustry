# PLAN-035 交付报告 · Stage M：Erekir 科技树、前线核心建造与 Sector 88 `aegis` 解锁

2026-12-30 · 基线：`main` `e814f82` → 实施 `345c2cb` → 评审 `e36c01b` → 变基快进合入 `c28ffae`（未推送远端，`origin/main` 保持 `276721c`）· 归档计划：[035-onset-techtree-forward-core.md](../plans/archived/035-onset-techtree-forward-core.md) · 独立终审：[035-onset-techtree-forward-core.md](../reviews/035-onset-techtree-forward-core.md)（`verdict: pass`）

## 一、交付范围

依据 Mindustry `40da0047a1` 的 `ErekirTechTree.java`、`SectorPresets.java` 与 `CoreBlock.canPlaceOn`，在 **零改动 `auto-ui` / `auto-lang` / Rust**、复用 PLAN-028 `--release` `age-2d-window.exe`（SHA-256 `920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`）的前提下，交付 **Stage M**：

1. **Erekir 12 节点科技树（`tech_modal`）**：右下对称补入 `tech_dock (1186, 628, 82, 80)`（`Tech` / `Core` 按钮，零遮挡既有 Stage B–L 按钮），新建 3 列 12 节点 `tech_modal (356, 116, 712, 496)`（全部 16 个新按钮显式 `min_size`），覆盖 `Duct`、`Router`、`Bridge`、`Plasma Bore` / `Turbine`、`Beam Node`、`Cliff Crusher`、`Arc Furnace` / `Tank Fab`、`Breach`、`Be Wall`、`Sector 88: Aegis`；严格执行前置 DAG 依赖与真实 Core `Be`/`Gr`/`Si` 研发扣费；默认 `tech_lock=0` 保持既有 66 项回归高速直通，可切换 `Tech Lock: ON` 实测研究门控阻断与解锁放行。
2. **前线核心建造（`tool=16`, `onset.cores` + `CoreBlock.canPlaceOn`）**：从 `onset.msav` 自动导出全部 **4 处 `4×4` `core-zone` 簇**（共 `64` 格：`0=(286..289,312..315)`、`1=(371..374,252..255)`、`2=(87..90,223..226)`、`3=(292..295,221..224)`）生成 `is_core_zone` / `core_zone_cluster`；建造费 `100 Be`，严格执行空地拒建与敌方核心存活拒建双守卫，清除 Malis 核心后生成 Sharded `core-bastion` + `core-bastion-team-sharded`（`Z=15/16`）、揭开 `24` 格迷雾并播放 `coreLand.ogg` / 尘爆 / 冲击波环。
3. **Erekir 战役解锁（`Sector 10: Onset -> Sector 88: Aegis`）**：严格对齐 `ErekirTechTree.java:377`，当 `victory == 1` 且已研发 `duct-router` 与 `duct-bridge` 时自动解锁 **`Sector 88: Aegis`**；`sync_tech_ui` 在科技树弹窗打开期间自动隐藏 `victory_bar` 与 `guide_toast` 以免遮挡。
4. **Stage L 收口与编译约束优化**：`start_intro` 隐藏 `cost_card` 与 `tech_modal`；`restart_sector` 调用 `sync_map_area` 并复位科技树与前线核心；将 `navigate()` 拆分为 `nav_tech` / `nav_guide` / `nav_palette` 以保持在 Auto 16 MiB MIR 验证预算内；`test_onset_techtree_core.py` 补齐严格 `> 10.000s` 超时守卫。

## 二、验证结果

| 检查项 | 结果 | 耗时 / 说明 |
| --- | --- | --- |
| `tests/inspection/test_onset_techtree_core.py`（补守卫后） | **6/6 PASS** | `0.096s`–`4.842s`（严格 `<= 10.000s`） |
| Stage B–M 全阶段串行日常回归（执行期，无 `--shots`） | **72/72 PASS** | `0.073s`–`7.324s`（0 断言/脚本错误） |
| Stage B–M 全阶段串行日常回归（独立终审，无 `--shots`） | **72/72 PASS** | `0.075s`–`8.649s`（首轮 66/72，6 项受宿主并发 cargo/rustc 抖动超时后单项重试 6/6 全过 `2.957s`–`8.605s`） |
| 合入后冒烟回归（Stage M + L + K，无 `--shots`） | **18/18 PASS** | `0.065s`–`5.592s`（max：`verbatim_24_onset_guide_browse_and_auto_advance`） |
| `py_compile` / `git diff --check` / `range-diff` | **通过** | `13/13`、`0` 告警、`345c2cb = c28ffae`、`specs.json == 0` |
| 6 张高清截图目视核验 | **6/6 通过** | `01_tech_tree_modal.png`..`06_techtree_core_2048.png`，无重叠/无截断 |
| `saves/` 残留清理 | **干净** | `projects/main/project/saves` 与 `projects/compact/project/saves` 均不存在 |

## 三、启动器与产物

- 战役版启动器：`D:/autostack/plan-artifacts/plan-035/autustry-techtree-core/Open-Onset-Campaign.cmd`
- 截图目录：`D:/autostack/plan-artifacts/plan-035/autustry-techtree-core/shots/`
- 产物统计：`95` 个文件 / `55,101,197` 字节（`52.549 MiB`），已登记至 `D:/autostack/plan-artifacts/.retention/policy.json`（`autustry-035`）。

## 四、非阻塞说明（`N-01`–`N-03`）

- **`N-01`**：`start_intro` 在视觉上隐藏 `tech_modal`（`ui_show|tech_modal|false`），但未将 `tech_open` i32 状态重置为 `0`。
- **`N-02`**：Stage M 新增状态（科技节点解锁 `1950000..1950011`、`tech_lock`、`player_cores`、前线核心 `1960000..1960001`、`aegis_unlocked`）支持 `restart_sector` 复位及 `4096 ↔ 2048` 切包重放，尚未序列化写入 `kv_save`/`kv_load` 存档槽位（不在 PLAN-035 `AC-01`–`AC-05` 范围内，后续 Stage N 跨扇区持久化时一并接入）。
- **`N-03`**：科技树节点按钮文案在解锁后保持静态（`Research Router` / `Check Unlock`），状态文本明确切为绿色 `UNLOCKED`。
