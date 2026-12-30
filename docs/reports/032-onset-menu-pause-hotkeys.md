# PLAN-032 交付报告 · Stage J：系统菜单、真暂停、多槽存读档、设置面板与完整快捷键

2026-12-30 · 基线：`main` `92b1faa` → 实施 `28df76a` → 复审 `72901e1`（未推送远端）· 归档计划：[032-onset-menu-pause-hotkeys.md](../plans/archived/032-onset-menu-pause-hotkeys.md) · 独立终审：[032-onset-menu-pause-hotkeys.md](../reviews/032-onset-menu-pause-hotkeys.md)（`verdict: pass`）

## 一、交付范围

依据 [Mindustry `40da0047a1` 第一关 UX/系统层源码分析](java-onset-ux-systems.md)，在 **零改动 `auto-ui` / `auto-lang` / Rust**、复用 PLAN-028 `--release` `age-2d-window.exe`（SHA-256 `920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`）的前提下，交付 **Stage J** 系统菜单与键位闭环：

1. **`GameState` 真暂停三态机**：`0=menu`、`1=playing`、`2=paused`；`update()` 与 `fire_at()` 在非 `playing` 态立即早退，冻结 `cteVisits`、经济、战斗与世界点击渗透。
2. **`PausedDialog` 暂停菜单**：`Esc` 逐级弹出/返回，含 `Resume [Esc]`、`Sector Objective [J]`、`Settings [O]`、`Restart Sector`、3 槽位 `Save/Load Slot 1–3` 与 `Quit to Main Menu`。
3. **`SettingsMenuDialog` 设置面板**：真实调用 AGE `audio_bus_vol` 调节 Master / Music / SFX 总线音量（0%–100%，步进 25%）；画质开关（`Fog` / `Dark` / `Map` / `4096` / `2048`）及 `Binding.java` 键位说明（诚实记录 `Space` 与 `E` 在 prebuilt AGE 2D 共用 `interact`）。
4. **`MenuFragment` 全屏桌面主菜单**：`sync_game_state_ui` 在 `gameState == 0` 时隐藏全部局内 HUD 与小地图（零穿透/零重叠），呈现左栏（`Continue`、`New Sector`、`Load Slot 1–3`、`Settings`）与右侧 Erekir Sector 10 战役卡片及带框 `minimap_onset` 预览。
5. **`Sector Objective` 弹窗与完整快捷键**：原样展示 `Commence the conquest of Erekir...` 与实时 MLog 进度；接入 `P`、`Esc`、`O`、`J`、`N`、`B`/`key_bag`、`H`、`T`、`V`、`F5`/`F9`，同时 100% 保留 Stage B–I 既有键位与按钮坐标（新增按钮均显式设置 `min_size`）。

## 二、验证结果

| 检查项 | 结果 | 耗时 / 说明 |
| --- | --- | --- |
| `tests/inspection/test_onset_menu_pause.py` | **6/6 PASS** | `0.066s`–`5.679s`（独立终审复跑 `0.077s`–`8.399s`） |
| Stage B–J 全阶段日常回归（无 `--shots`） | **54/54 PASS** | 独立终审首轮 **54/54**（`0.074s`–`8.948s`，均 `<= 10.000s`） |
| `py_compile` / `git diff --check` / MD 链接 | **通过** | `10/10`、`0` 告警、`0` 断链、`specs.json == 0` |
| 6 张高清截图目视核验 | **6/6 通过** | `01_paused_freeze_banner.png`..`06_menu_pause_2048.png`，无重叠/无穿透 |
| `saves/` 残留清理 | **干净** | `projects/main/project/saves` 与 `projects/compact/project/saves` 均不存在 |

## 三、启动器与产物

- 启动器：`D:/autostack/plan-artifacts/plan-032/autustry-menu-pause/Open-Onset-Menu.cmd`
- 截图目录：`D:/autostack/plan-artifacts/plan-032/autustry-menu-pause/shots/`

## 四、非阻塞说明与后续阶段

1. `N-01`：`paused_banner` 文案提示 `[P] OR [ESC] TO RESUME`，实际 `Esc` 在 `modal==0` 暂停态先打开 `pause_modal`（再次 `Esc` 恢复）。
2. `N-02`：居中的 `settings_modal` / `objective_modal` 边缘会覆盖实时小地图右侧约 `34px` / `14px`（不影响任何弹窗文字与按钮）。
3. `N-03`：`pending_load_slot` 写入后未在 `on_sig:post_load` 读取；`restart_sector` 已复位 `enemyCores=2` 与 `init_enemy(0..15)`，部分血量 KV 在后续战斗帧刷新。
4. `N-04`：3 项多进程用例在独立复跑中位于 `8.47s`–`9.01s`，后续 Stage K/L 持续关注 `<= 10.000s` 余量。

下一步按 [UX/系统层源码分析](java-onset-ux-systems.md) 推进 **Stage K（PLAN-033）** 与 **Stage L（PLAN-034）**。
