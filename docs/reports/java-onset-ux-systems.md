# Mindustry `40da0047a1` 第一关完整 UX / 系统层源码分析（Stage J–L 对照）

2026-12-30 · 源仓基线：`E:/autustry-010-check/Mindustry`（`git HEAD = 40da0047a1`）· 目标工程：[examples/onset_play](../../examples/onset_play/README.md)

本报告记录 Stage B–I（PLAN-024～031）完成后，针对 Mindustry 原版第一关**开场动画、UI 界面、建造/物品/建筑控制面板、战斗反馈、音效音乐、启示 Guide、系统菜单与快捷键**的源码走读结果，以及后续 **Stage J–L（PLAN-032～034）** 的分阶段迁移方案与 AGE 2D 零改动边界。

---

## 一、Stage J（PLAN-032）· 系统菜单、真暂停与完整快捷键

### 1.1 Java 源码结构

| Java 类（`core/src/mindustry/`） | 关键字段 / 行为 | Autustry 迁移映射 |
| --- | --- | --- |
| `core/GameState.java` | `State { paused, playing, menu }`；`isPaused()`、`isPlaying()`、`isMenu()` 驱动模拟是否推进 | `gameState` 状态机（`0=menu`, `1=playing`, `2=paused`）：非 `playing` 时 `update()` 与 `fire_at()` 立即早退，**零** `cte_sched_tick` / `step_economy` / `step_combat` / `cteVisits` 增量 |
| `ui/fragments/MenuFragment.java` | 桌面主菜单（左栏 `Play/Campaign`、`Load`、`Settings`、`Quit` + 背景预览） | `menu_modal` 全屏覆层：左栏（`Continue`、`New Sector (Reset)`、`Load Slot 1–3`、`Settings`）+ 右侧 Erekir Sector 10 战役卡片与 `minimap_onset` 预览 |
| `ui/dialogs/PausedDialog.java` | `shouldPause = true`；`@objective`、`@abandon`、`@back`、`@settings`、`@savegame`、`@loadgame`、`@quit` | `pause_modal` 模态框：`Resume [Esc]`、`Sector Objective [J]`、`Settings [O]`、`Restart Sector`、3 槽位 `Save/Load Slot 1–3`、`Quit to Main Menu` |
| `ui/dialogs/SettingsMenuDialog.java` | `sound`（`musicvol`/`sfxvol`/`ambientvol` 0–100%）、`graphics`（迷雾/暗化/小地图/画质）、`controls`（键位一览） | `settings_modal` 模态框：真实调用 AGE `audio_bus_vol|<master\|bgm\|sfx>|<0.00..1.00>` 调节总线音量；迷雾/暗化/小地图/4096↔2048 实时切换；完整 `Binding` 键位说明 |
| `content/SectorPresets.java` + `assets/bundles/bundle.properties` | `onset = new SectorPreset("onset", erekir, 10)`；`sector.onset.description` | `objective_modal` 模态框原样展示 `Commence the conquest of Erekir...` 与实时 `Obj {mlogStep}/5`、MLog 标志及突袭兵状态 |

### 1.2 `Binding.java` 键位与 AGE 2D 物理按键实测映射

经核查 `D:/autostack/auto-ui/crates/autographics-auto-driver/src/bin/age-2d-window.rs:609-667`（零改动复用 PLAN-028 `--release` 播放器），AGE 宿主已将以下物理按键分发为 `ui_action` 事件：

| 物理键 | AGE 分发事件 | Stage J 映射（对照 `Binding.java`） | 备注 |
| --- | --- | --- | --- |
| `Escape` | `key_esc` | `Binding.menu`：子弹窗返回 / 暂停菜单开合 / 恢复游玩 | 替代原 Stage B 的回核心功能（回核心迁至 `V`） |
| `P` | `key_shop` | 局内真暂停 / 继续切换（显示 `paused_banner`） | 补齐 `Space` 被 `interact` 占用的约束 |
| `O` | `key_settings` | 打开 `Settings` 面板 | `SettingsMenuDialog` |
| `J` / `Y` | `key_j` | 打开 / 关闭 `Sector Objective` 面板 | 对照 `Binding.research` / 目标查看 |
| `N` | `key_n` | 开关小地图（`tog_minimap`） | 对照 `Binding.planetMap` |
| `B` / `I` | `key_bag` | 进入两角拉框选择（`Box Select`） | 原有 `cmd_box` 按钮继续可用 |
| `H` | `key_h` | 选择 `TankFab`（`tool = 12`） | 对照 `Binding.selectAllUnitFactories` |
| `T` | `key_t` | 选择 `Breach`（`tool = 13`） | 快捷建造重炮塔 |
| `V` | `key_v` | 镜头回到玩家核心（`go_core`） | 对照 `Binding.respawn` |
| `F5` / `F9` | `save_game` / `load_game` | 快速保存 / 读取当前活动槽位（`activeSlot`，默认 Slot 1） | 复用 AGE `kv_save` / `kv_load` |
| `WASD` / `1–9` / `Q` / `E` / `R` / `M` / `G` / `F` / `X` / `C` / `U` | 既有事件 | 保持 Stage B–I 全部快捷键 100% 兼容 | `test_onset_play..cte_mlog_save` 零回归 |

> **诚实边界（AGE 2D 既有分发）**：`age-2d-window.rs:627` 当前将 `KeyCode::Space` 与 `KeyCode::KeyE` 一并路由到 `trigger_node_interact("e")`，因此局内真暂停在零改动引擎前提下绑定到 `P`（`key_shop`）与 `Esc`（`key_esc`），并在设置界面的键位说明中如实标注。

---

## 二、Stage K（PLAN-033）· 原版风格建造 HUD、建筑检查/配置面板与血条

源码锚点：
- `ui/fragments/PlacementFragment.java`：右下角按 `Category`（turret / production / distribution / power / defense / crafting / units）分类的图标化建造栏与悬停造价/属性卡。
- `ui/fragments/HudFragment.java`：顶部核心物品库存图标条与左上角简化状态指示。
- `world/blocks/Block.java::buildConfiguration`、`Turret.java`（弹药条、射程圈、状态）、`UnitFactory.java`（造兵进度条、配方需求）、`DuctBridge.java`（目标桥连线与手动重连）、`InputHandler.java`（连续拖铺导管与自动转角）。
- 计划范围：引入图标化分类建造页签、建筑悬停造价卡、点击已建建筑打开检查/配置面板（`breach` 弹药与射程圈、`tank-fabricator` 进度与配方、`silicon-arc-furnace` 原料库存、`turbine-condenser` 发电状态、`duct-router`/`duct-bridge` 方向与连接）、友军/敌方单位与建筑血条。

---

## 三、Stage L（PLAN-034）· 开场空投演出、启示 Guide 与光效/环境音

源码锚点：
- `world/blocks/storage/CoreBlock.java`：轨道空投着陆动画、核心推进器尾焰（`core-bastion` `thruster1/2`）与着陆尘爆。
- `assets/bundles/bundle.properties:2439-2462`：全部 24 条原版 `onset.*` 分步引导文本（`onset.mine`、`onset.research`、`onset.bore`、`onset.power`、`onset.ducts`、`onset.graphite`、`onset.arcfurnace`、`onset.crusher`、`onset.fabricator`、`onset.turrets`、`onset.turretammo`、`onset.walls`、`onset.enemies`、`onset.attack`、`onset.commandmode` 等）。
- `logic/LExecutor.java::SetRuleI`：`onset.msav` 中 `wp_defDone`（`setrule mapArea 10 224 67 119 144`）与 `wp_openMap`（`setrule mapArea 10 224 67 119 293`）的真实地图区域分阶段解锁。
- `content/Fx.java` + `audio/SoundLoop.java`：专属枪口焰/尾迹粒子、建筑持续循环音（钻头/涡轮/电弧炉）。
- 计划范围：开场核心空投演出（含跳过按钮以保持自动化用例快速）、`onset.*` 原版引导弹窗与高亮提示、真实分阶段 `mapArea` 边界遮罩与解锁、武器光效细化与循环环境音。

---

## 四、实施顺序

1. **Stage J · PLAN-032**（系统菜单、`GameState` 真暂停、多槽存读档、音量设置、`Objective` 面板与完整快捷键）。
2. **Stage K · PLAN-033**（图标化分类建造栏、悬停造价卡、建筑检查/配置面板、射程圈与单位/建筑血条）。
3. **Stage L · PLAN-034**（开场空投着陆演出、24 条原版 `onset.*` 启示引导、分阶段 `mapArea` 解锁与武器光效/循环环境音）。
