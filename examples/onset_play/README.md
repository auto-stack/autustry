# The Onset · Stage B+C+D+E：完整第一关可玩复刻（飞船、建造、物流电网、炼硅、RTS 战斗与通关）

基于 **Stage A（PLAN-023）** 完整 512×512 **The Onset** 地图与仓库内置 Mindustry GPL-3.0 原始编译素材（[assets/ATTRIBUTION.md](../../assets/ATTRIBUTION.md)），集成 Stage B 玩家核心飞船 **`evoke`**、Stage C 基础建造经济、Stage D 物流电网炼硅生产链与 Stage E 单位制造/RTS 指挥/炮塔攻防/摧毁双核心胜利通关（零改动 `auto-ui` / `auto-lang`，直接复用 PLAN-024 播放器，主备 `4096 / 2048` 共绑定 **43 个原版 AATLS 区域**）。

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

## 回归

```powershell
$player = 'D:/autostack/plan-artifacts/plan-024/autustry-unit-control/bin/age-2d-window.exe'
$out = 'D:/autostack/plan-artifacts/plan-027/autustry-combat-victory/projects'
# Stage E（6 项）
foreach ($case in 'manifest','fabricate_stell_tank','rts_command_and_move','breach_turret_and_damage','destroy_malis_cores_victory','pack_2048_combat') {
    python -B tests/inspection/test_onset_combat.py --root $out --player $player --case $case
    if ($LASTEXITCODE) { throw $case }
}
# Stage D（6 项）、Stage C（6 项）与 Stage B（6 项）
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
