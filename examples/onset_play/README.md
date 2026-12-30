# The Onset · Stage B–M：第一关完整战役闭环（含 Erekir 科技树、前线核心与 Aegis 解锁）

基于 **Stage A（PLAN-023）** 完整 512×512 **The Onset** 地图与仓库内置 Mindustry `40da0047` GPL-3.0 原始编译素材（[assets/ATTRIBUTION.md](../../assets/ATTRIBUTION.md)），集成 Stage B–L 全部能力与 **Stage M** Erekir 12 节点科技树（含可选 `Tech Lock`）、`onset.msav` 4 处 `core-zone` 前线核心建造与 `Sector 88: Aegis` 战役解锁（零改动 `auto-ui` / `auto-lang`；复用 PLAN-028 `--release` 播放器）。

## Stage B · 飞船与操控

- **WASD / 方向键全向飞行**（`9.0` 格/秒），`circle-shadow` 与 `evoke-cell`（Sharded 金黄队伍徽章）跟随移动。
- **360° 瞄准与双联等离子射击**：鼠标实时旋转飞船；`[1] Fly / Fire` 模式下左键 / `X` 发射双联等离子弹（6 组循环弹道池）。
- **镜头跟随与侦察**：`Follow [F]` 切换跟随 / 自由侦察，一键跳转 `Malis Base 1` / `Malis Base 2`、`Esc` 返回核心。

## Stage C · 基础建造与采集

- **核心资源栏（顶部）**：实时显示 `Be`（初态 `150`）、`Gr`（初态 `50`）、`Si`、`Pwr`（`+0` / `+60` 及电网连线数 `L`）、`Mined` 与 `Smelt`。
- **`[1] Fly / Fire`、`[2] Duct (1)`、`[3] Bore (40)`、`[4] Turbine (60)`、`[5] Wall (6)`、`[6] Deconstruct`**，绿/红吸附虚影、`plasma-bore` 激光采墙矿、旋转 `duct` 运矿入 `core-bastion`、多格子格全额退款。

## Stage D · 物流、光束电网、炼硅与飞船采矿

- **`[7] Router (3)`**：`duct-router` 轮询分流至多个输出方向。
- **`[8] Bridge (5)`**：`duct-bridge` 自动跨 2–4 格直连同向对端桥（可跨越 `beryllium-wall` 等实心墙体）并渲染桥跨贴图。
- **`[9] BeamNode (8)`**：`beam-node` 四向正交 10 格射线扫描并执行不动点电网连通性传播，绘制 `laser` 金色能量连线；通电钻头 2× 加速，电弧炉必须通电才能冶炼。
- **`Crusher (10)`**：2×2 `cliff-crusher`，面朝任意墙体破碎产出 `item-sand`。
- **`ArcFurnace (20)`**：3×3 `silicon-arc-furnace`，接收 `item-graphite` 与 `item-sand` 且通电时冶炼产出 `item-silicon`（`1 Gr + 1 Sand -> 1 Silicon`）。
- **`Mine Beam [M]`**：飞船发射 `minelaser` 直采 8 格内的 `ore-wall-beryllium` / `graphitic-wall` 入核心。
- **操控增强**：`Q` 逆时针 / `E`/`R` 顺时针旋转，右键直接拆除或取消当前工具。
- **主备图集切换**：`Main 4096` / `Fallback 2048` 均完整保留并重建飞船、全部 9 类建筑、桥梁跨段、电网连线与 4 类在途物品。

## Stage E · 单位制造、RTS 指挥、炮塔攻防与第一关胜利

- **`TankFab (30)`**（顶部 `combat_bar`）：3×3 `tank-fabricator`，需接入 `beam-node` 电网供电（未通电拒造 `fabBlocked=1`），消耗 `10 Be + 10 Si` 生产复合贴图友军 **`stell`** 坦克（`stell-treads` + `stell` + `stell-weapon` + 圆形选框光环）。
- **`Select Stell [G]`**：全选 `stell` 编队，点击地图发布移动/集结指令（显示绿色 `circle` 目标点）。
- **`Assault Malis`**：编队集结进攻最近存活的 Malis 敌方基地（Malis Base 1 `(288,314)` → Malis Base 2 `(294,223)`），镜头自动切至 Siege Cam。
- **`Breach (25)`**：3×3 `breach` 重炮塔（`reinforced-block-3` 底座 + `breach` + `breach-heat` 发热），自动索敌射击 `shell` 弹丸（无目标不误射）；`evoke` 等离子炮亦可造成真实伤害，Malis 守卫发射红色 `missile` 反击。
- **第一关胜利**：两座 Malis 核心（各 `100 HP`）被摧毁后生成 `rubble-4-0` + `scorch-1-0` 弹坑废墟并弹出 **`VICTORY — THE ONSET CAPTURED!`** 胜利横幅（`victory=true`, `enemyCores=0`）。

## Stage F · 原版 GPL-3.0 音频、分层 BGM 与 Fx 粒子/爆炸特效

- **17 个原版 `.ogg` 音频资产**（来自 `E:/autustry-010-check/Mindustry/core/assets/`，SHA-256 登记于 `assets/ATTRIBUTION.md`）：
  - 音乐与分层 BGM：`game1.ogg`（`ambient` 层）、`boss1.ogg`（`combat` 层，开战/进攻自动切换）、`land.ogg`（开局着陆音效）。
  - 交互与战斗音效：`blockPlace1` / `blockBreak1`（空间 2D 衰减 `play_sfx_at`）、`blockRotate`、`unitCreate`、`shootMissilePlasmaShort`、`shootStell`、`shootBreach`、`explosionPlasmaSmall`、`unitExplode1`、`blockExplode1`、`explosionCore`、`loopMineBeam`、`uiButton`、`uiUnlock`（通关胜利）。
- **视觉特效**：3 个零速率突发粒子发射器（`fx_dust` / `fx_spark` / `fx_explode`，复用 `circle` 原版贴图）与 4 槽位膨胀冲击波环（`fx_ring_0..3`）；底部状态栏实时显示 `BGM: {kv.bgm}`。（注：预建播放器中 `fx2d.camera_shake` / `cam_shake` 会置位 `camera_fx_enabled = true` 并触发 `camera2d.follow(ppos)` 覆写 `browse_camera`，故 Stage F 不启用震屏以保持 Siege Cam 与自由侦察稳定。）
- **性能基线**：复用基于 `auto-ui` `f88589b27` / `auto-lang` `7e18869d7f` 零源码改动独立构建的 `--release` `age-2d-window.exe`（`512 MiB` 栈储备）。

## Stage G · 源码级实弹/护甲穿透、`onset.msav` 743 预设建筑与 AI

- **伤害/护甲/穿透公式**：按 Mindustry `Damage.java` / `Vars.java` / `BulletType.java` 实现 `apply_armor`（`minArmorDamage = 0.1`）、`scale_bldg_dmg`（`breach` 铍弹 `0.3`）、`pierceCap = 2` 穿透。
- **真实飞行实弹**：取消开火瞬间扣血，扩展弹丸池至 `12` 槽位（`pr_0..pr_11`），每 tick `4` 子步碰撞检测（零高速隧穿），命中后按 `pierce` 继续飞行或销毁。
- **预设敌方建筑与真实瓦片擦除**：导出全部 `743` 座 `onset.msav` 预设建筑统计（Team 1: `6` / Team 3: `737`），实体化 `16` 座 Malis 战术建筑（`2` 核心、`2` 守卫、`4` `breach` 炮塔、`2` `tank-fabricator`、`6` `beryllium-wall-large`）与 `4` 动态敌方 `stell` 槽位；在主备图块集注册透明 `"__empty"` 瓦片，建筑摧毁时经 `set_tile` 真实擦除（`4096 ↔ 2048` 切包保持擦除状态）并覆盖弹坑；核心摧毁触发同基地连锁爆破。
- **友军 HP/阵亡、弹药缓冲与 `evoke` 修复**：友军 `stell` 具 `850 HP` / `armor = 6`；友军 `breach` 按 `ammoPerShot = 2` 装填铍弹（每批 `<= 8`），缺弹拒射（`turretNoAmmo = 1`）；`evoke` 对 `10` 格内受损友军执行 `RepairBeamWeapon` 修复。

## Stage H · 战争迷雾、实时小地图、网格寻路避障与 RTS 拉框多选

- **战争迷雾（`FogRenderer` 对齐）**：新增 `4×4` 格 `fog` `TileLayerV2` 图层（`pass: "canopy"`, `order: 95`）与 `"__fog_unseen"` 遮罩瓦片（`fog_shroud.png`），开局仅揭开玩家核心盆地（半径 `24`）；`evoke`、`stell` 移动、进攻集结与新建建筑通过 `set_tile`（`__empty`）动态揭雾（记录 `fogRevealed`），支持 **`Fog`** 开关及 `4096 ↔ 2048` 切包揭雾重放。
- **实时小地图（`MinimapRenderer` 对齐）**：启用 AGE `Minimap2dConfig`（`anchor_px: [196, 112, 148, 148]`）并叠加半透明 `onset.msav` 烘焙地形层 `mm_overlay`（`minimap_onset.png` `128×128`，墙体透明露出实时视野框与单位标记），支持 **`Map`** 开关同步控制 `set_minimap` 与地形叠加层。
- **网格寻路避障（`Pathfinder` 对齐 + 修复 PLAN-029 `N-02`）**：由 `onset.msav` 导出全峡谷通行图（`x=238..340, y=170..432`，南/中/北三段拆分）叠加动态建筑占用，支持视线快路径与受界 `32×32` 世代标记 Grid BFS；拐点渲染青色路径点 `path_dot_0..7`，不可达目标拒绝移动并递增 `pathBlocked`（`buildMsg = "Path Blocked"`）；同时修复敌方动态 `stell` 归一化前提前修改 `ex` 的问题（`N-02`）。
- **RTS 两角拉框多选**：右侧栏 **`Box Sel [B]`**（`tool = 15`）支持角点 1→角点 2 实时绿色选框（`box_e0..3`），仅选中框内友军 `stell` 子集并转入指挥模式，后续点击仅移动框选单位（`boxMovedCount`）。

## Stage I · CTE 实体注册/分组调度、原版 MLog 目标、`evoke` 建造光束与 G7/E5 会话存读档

- **CTE 实体注册与分组调度**：对齐 `examples/cte/registry` 与 `examples/cte/scheduler`，全部玩家建筑与友军 `stell` 使用单调票号注册、槽位回收（`cteReused`）与过期票号守卫，并在 4 组确定性调度器（`economy` / `combat` / `mlog_world` / `fx`，累计 `cteVisits`）下推进。（多文件编译期生成仍保持在独立 `ac-av` 管线。）
- **原版 `onset.msav` `world-processor`（MLog）目标引擎**：`build.py` 提取 4 段真实 zlib 压缩 MLog 脚本（`breachAmmo` / `defStart` / `defDone` / `openMap`）；运行时驱动 5 步第一关任务链并在 `defStart` 时刷出 2 辆 Malis `stell` 突袭兵，底部状态栏实时显示 `Obj {kv.mlogStep}/5: {kv.mlogObj}`。
- **`evoke` 核心建造光束**：建造或拆除建筑时自 `evoke` 发射金色 Sharded 建造光束（`evoke_build_beam`，持续 `4` ticks，累计 `buildBeams`）。
- **G7/E5 会话存读档**：配置 `save_dir: "saves"`，顶部资源栏右端新增 **`Save`** / **`Load`**，基于 AGE `kv_save` / `kv_load` + `emit_signal:post_load` 支持无存档负例守卫（`No Save Found`）及跨进程冷启动完整恢复（建筑、坦克、迷雾、CTE 票号与 MLog 任务进度）。

## Stage J · 系统菜单、真暂停、多槽存读档、设置面板与完整快捷键

对照 [Mindustry `40da0047a1` 第一关 UX/系统层源码分析](../../docs/reports/java-onset-ux-systems.md)：
- **`GameState.State` 真暂停状态机**：`menu` / `playing` / `paused`；非 `playing` 时 `update()` 与 `fire_at()` 立即早退（零 `cteVisits` / 经济 / 战斗推进，零世界点击渗透）。
- **`PausedDialog` 暂停菜单（`Esc` / `Menu`）**：支持 `Resume`、`Sector Objective [J]`、`Settings [O]`、`Restart Sector`（全量清空建筑、占用、迷雾与 MLog 进度）、**3 槽独立存读档（Slot 1–3）**与 `Quit to Main Menu`。
- **`SettingsMenuDialog` 设置面板（`O`）**：真实调用 AGE `audio_bus_vol` 调节 Master / Music / SFX 总线音量（0%–100%，步进 25%）；画质开关（`Fog` / `Dark` / `Map` / `4096` / `2048`）及键位说明。
- **`MenuFragment` 桌面主菜单覆层**：左栏（`Continue`、`New Sector (Reset)`、`Load Slot 1–3`、`Settings`）+ 右侧 Erekir Sector 10 战役卡片与 `minimap_onset` 预览。
- **完整快捷键**：新增 `P`（真暂停）、`Esc`（菜单/返回）、`O`（设置）、`J`（目标）、`N`（小地图）、`B`（拉框）、`H`（TankFab）、`T`（Breach）、`V`（回核心）、`F5`/`F9`（活动槽快存/快读）；注：`Space` 在预建 AGE 2D 中与 `E` 共用 `interact` 回调。

## Stage K · 分类图标建造 HUD、造价卡、建筑检查/配置面板、射程圈与血条

- **分类图标建造面板（`Build HUD [Z]` / `trade_use`）**：按 Java `Category`（`Distrib` / `Prod` / `Power` / `Defense` / `Craft` / `Units` / `Turret`）展示 11 个原版 AATLS 图标卡片（`icons_hud.png` `11×64×64`），同时 100% 保留 Stage B–J 右侧建造栏。
- **选中建筑造价与属性卡（`cost_card`）**：选择任一可建方块时实时显示尺寸、分类、造价、核心属性及可负担颜色提示（绿/红）。
- **建筑检查/配置面板（`inspect_panel`）**：`[1] Fly / Fire` 模式下点击已建玩家建筑（空地与敌人仍正常射击）弹出专属面板：`breach`（弹药余量、`15.0` 格半透明射程圈 `turret_range_ring`）、`tank-fabricator`（配方/进度与 `Pause`/`Resume Fab`）、`silicon-arc-furnace`、`turbine-condenser`、`duct-bridge`（`Rotate` 自动重连）、`duct-router`、`plasma-bore`、`cliff-crusher`、`beam-node`。
- **动态单位与建筑血条**：基于原版 AATLS `white` 区域渲染世界空间血条（友军 `stell` 选中/移动/受损时显示绿色血条，Malis 目标受损时显示品红血条，阵亡自动隐藏）。
- **Stage J `N-01`/`N-02`/`N-03` 收口**：更新暂停横幅文案为 `[P] RESUME · [ESC] MENU`、打开 `settings_modal`/`objective_modal` 时自动隐藏小地图（保持既有按钮坐标不变），移除未读 `pending_load_slot`。

## Stage L · 核心空投演出、24 条原版启示引导、分阶段 `mapArea` 解锁与光效/环境音

- **核心轨道空投着陆演出（`CoreBlock.java`）**：绑入原版 `core-bastion-thruster1/2`、`launchpod` 与 `coreLand.ogg`；点击左下 `Intro` 或主菜单 `Replay Intro` 播放核心降落/推进器尾焰/着陆尘爆/冲击波环，支持 **`Skip Intro`** 或 `Esc` 一键跳过（默认冷启动直接可玩以保持 Stage B–K 回归高速）。
- **全部 24 条原版 `onset.*` 启示引导（`bundle.properties:2439-2462`）**：`Guide [L]`（`key_descend`）打开可翻页引导弹窗（`1/24`–`24/24`，支持 `< Prev` / `Next >` / `Current Step`），里程碑达成时自动弹出紧凑顶部提示条 `guide_toast`。
- **分阶段 `mapArea` 边界遮罩与解锁**：严格对齐 `onset.msav` 两段真实 `setrule mapArea`（Stage 1 `y=340` → `defDone` `y=300` → `openMap` `y=151`），在北侧峡谷绘制琥珀色边界幕帘 `map_area_bar`。
- **武器枪口焰与循环环境音**：新增 3 槽枪口焰 `fx_muz_0..2` 与 4 个原版循环环境音（`loopDrill.ogg`、`loopSmelter.ogg`、`loopHum.ogg`、`loopSteam.ogg`，节流触发并记录 `ambientLoopTicks`）。
- **诚实边界**：当前预建 AGE 2D 下持续左键拖拽框选暂以 **`Box Sel [B]` 两角框选** 实现；`Space` 与 `E` 共用 `interact`，真暂停使用 `P` / `Esc`。

## Stage M · Erekir 科技树、前线核心建造与 `Sector 88: Aegis` 解锁

- **Erekir 12 节点科技树（右下 `Tech`）**：对照 `ErekirTechTree.java` 展示 3 列研发树（`Duct`、`Router`、`Bridge`、`Plasma Bore` / `Turbine`、`Beam Node`、`Cliff Crusher`、`Arc Furnace` / `Tank Fab`、`Breach`、`Be Wall`、`Sector 88: Aegis`），严格校验前置 DAG 并扣减真实 Core `Be`/`Gr`/`Si`；默认 `Tech Lock: OFF`（保持 Stage B–L 回归直通），可随时切换 `Tech Lock: ON` 强制执行研究门槛。
- **前线核心建造（右下 `Core`，`100 Be`）**：从 `onset.msav` 导出全部 4 处 `4×4` `core-zone` 簇（`64` 格），拒绝普通地板与敌核存活区域；清除 Malis 核心后即可落位 Sharded 前线基地并揭开 `24` 格迷雾。
- **战役衔接**：达成 `victory == 1` 且研发 `duct-router` + `duct-bridge` 后解锁 **`Sector 88: Aegis`**。
- **Stage L `N-02`/`N-03` 收口**：`start_intro` 时自动隐藏 `cost_card`/`tech_modal`；`restart_sector` 同步重置 `map_area_bar`、科技树与前线核心。

## 回归

```powershell
$player = 'D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/bin/age-2d-window.exe'
$out = 'D:/autostack/plan-artifacts/plan-035/autustry-techtree-core/projects'
# Stage M（6 项）
foreach ($case in 'techtree_core_manifest','tech_tree_prerequisites_and_research_unlock','tech_lock_mode_blocks_and_unlocks_build','forward_core_zone_guards_and_placement','aegis_campaign_sector_unlock_on_victory','fallback_2048_techtree_core_parity') {
    python -B tests/inspection/test_onset_techtree_core.py --root $out --player $player --case $case
    if ($LASTEXITCODE) { throw $case }
}
# Stage L（6 项）
foreach ($case in 'intro_guide_manifest','core_orbital_drop_intro_and_skip','verbatim_24_onset_guide_browse_and_auto_advance','staged_map_area_unlock_sequence','muzzle_fx_and_ambient_sound_loop','fallback_2048_intro_guide_parity') {
    python -B tests/inspection/test_onset_intro_guide.py --root $out --player $player --case $case
    if ($LASTEXITCODE) { throw $case }
}
# Stage K（6 项）
foreach ($case in 'hud_config_manifest','category_palette_and_cost_card','inspect_breach_range_ring_and_ammo','inspect_fab_and_bridge_rotate_config','unit_and_malis_hp_bars_dynamic','fallback_2048_hud_config_parity') {
    python -B tests/inspection/test_onset_hud_config.py --root $out --player $player --case $case
    if ($LASTEXITCODE) { throw $case }
}
# Stage J（6 项）
foreach ($case in 'menu_pause_hotkeys_manifest','true_pause_freezes_simulation_and_resumes','esc_pause_dialog_objective_and_settings_audio','multi_slot_save_load_and_restart_sector','menu_fragment_roundtrip_and_hotkeys','fallback_2048_menu_settings_parity') {
    python -B tests/inspection/test_onset_menu_pause.py --root $out --player $player --case $case
    if ($LASTEXITCODE) { throw $case }
}
# Stage I（6 项）
foreach ($case in 'cte_mlog_save_manifest','cte_registry_tickets_reuse_and_scheduler','evoke_build_beam_on_place_and_decon','mlog_world_processor_objectives_and_raiders','session_save_load_cross_process_and_empty_guard','fallback_2048_cte_mlog_save_parity') {
    python -B tests/inspection/test_onset_cte_mlog_save.py --root $out --player $player --case $case
    if ($LASTEXITCODE) { throw $case }
}
# Stage H（6 项）
foreach ($case in 'fog_minimap_nav_manifest','fog_of_war_shroud_and_dynamic_reveal','realtime_minimap_render_and_toggle','pathfinder_obstacle_avoidance_and_blocked_guard','rts_box_selection_subset_and_move','fallback_2048_fog_minimap_persist') {
    python -B tests/inspection/test_onset_fog_rts.py --root $out --player $player --case $case
    if ($LASTEXITCODE) { throw $case }
}
# Stage G（6 项）
foreach ($case in 'preset_743_manifest_and_layers','real_flying_projectile_armor_and_pierce','enemy_malis_breach_counterfire_and_repair','enemy_tank_fabricator_spawns_malis_stell','core_destruction_chain_explosion_and_ammo_guard','fallback_2048_destroyed_buildings_persist') {
    python -B tests/inspection/test_onset_weapons_ai.py --root $out --player $player --case $case
    if ($LASTEXITCODE) { throw $case }
}
# Stage F（6 项）、Stage E（6 项）、Stage D（6 项）、Stage C（6 项）与 Stage B（6 项）
foreach ($case in 'audio_assets_and_manifest_parity','ambient_bgm_and_build_sfx_fx','evoke_fire_and_mine_beam_fx','fabricate_stell_and_turret_fire_fx','malis_core_explosion_and_victory_audio','fallback_2048_audio_fx_parity') {
    python -B tests/inspection/test_onset_audio_fx.py --root $out --player $player --case $case
    if ($LASTEXITCODE) { throw $case }
}
# Stage E（6 项）、Stage D（6 项）、Stage C（6 项）与 Stage B（6 项）
foreach ($case in 'manifest','fabricate_stell_tank','rts_command_and_move','breach_turret_and_damage','destroy_malis_cores_victory','pack_2048_combat') {
    python -B tests/inspection/test_onset_combat.py --root $out --player $player --case $case
    if ($LASTEXITCODE) { throw $case }
}
foreach ($case in 'manifest','power_grid_and_beam_node','router_and_bridge_logistics','smelt_silicon_chain','evoke_mine_and_controls','pack_2048_logistics') {
    python -B tests/inspection/test_onset_logistics.py --root $out --player $player --case $case
    if ($LASTEXITCODE) { throw $case }
}
foreach ($case in 'manifest','build_ghost_and_rotate','mine_and_transport_to_core','turbine_power_on_vent','wall_and_deconstruct_refund','pack_2048_economy') {
    python -B tests/inspection/test_onset_build.py --root $out --player $player --case $case
    if ($LASTEXITCODE) { throw $case }
}
foreach ($case in 'manifest','spawn_and_fly','aim_and_fire','camera_modes','pack_2048','pack_switch_and_layers') {
    python -B tests/inspection/test_onset_play.py --root $out --player $player --case $case
    if ($LASTEXITCODE) { throw $case }
}
```
