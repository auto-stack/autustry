# The Onset · Stage B+C+D+E+F+G：第一关可玩切片（飞船、建造、电网炼硅、RTS 战斗、原版音频特效与源码级实弹/743 建筑 AI）

基于 **Stage A（PLAN-023）** 完整 512×512 **The Onset** 地图与仓库内置 Mindustry `40da0047` GPL-3.0 原始编译素材（[assets/ATTRIBUTION.md](../../assets/ATTRIBUTION.md)），集成 Stage B–F 全部能力与 **Stage G** 源码级实弹/护甲穿透、`onset.msav` 预设敌方建筑实体化与 AI 交互（零改动 `auto-ui` / `auto-lang`；复用 PLAN-028 `--release` 播放器）。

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

## 回归

```powershell
$player = 'D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/bin/age-2d-window.exe'
$out = 'D:/autostack/plan-artifacts/plan-029/autustry-weapons-ai/projects'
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
