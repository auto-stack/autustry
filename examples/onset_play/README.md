# The Onset · Stage B+C：玩家飞船 `evoke`、建造、采集、导管运输与发电

基于 **Stage A（PLAN-023）** 完整 512×512 **The Onset** 地图与仓库内置 Mindustry GPL-3.0 原始编译素材（[assets/ATTRIBUTION.md](../../assets/ATTRIBUTION.md)），集成 Stage B 玩家核心飞船 **`evoke`** 与 Stage C 起始核心经济闭环（零改动 `auto-ui`，直接复用 PLAN-024 播放器）：

## Stage B · 飞船与操控

- **WASD / 方向键全向飞行**（`9.0` 格/秒），`circle-shadow` 投影与 `evoke-cell`（Sharded 金色队伍徽章）跟随移动。
- **360° 瞄准与航向旋转**：鼠标移动通过 AGE 2D 只读虚拟 `"Cursor"` 节点实时旋转飞船；未移动鼠标时自动朝向飞行速度方向。
- **双联等离子射击**：`[1] Fly / Fire` 模式下左键点击地图或按 `X` / 点击 `Fire Salvo`，从左右翼尖发射双发 Sharded 金色等离子弹（`bullet`，带微震屏 `cam_shake` 与 6 组循环弹道池）。
- **镜头跟随与侦察模式**：`Follow [F]` 切换锁定跟随或自由侦察（可一键跳转 `Malis Base 1` / `Malis Base 2`、`Esc` 返回核心并恢复跟随），支持滚轮缩放与中键平移。

## Stage C · 建造、采集、运输与发电

- **核心资源栏（顶部居中）**：实时显示 `Be`（初态 `150`）、`Gr`（初态 `50`）、`Pwr`（`+0` / `+60`）、`Mined`、`Bores` 与 `Ducts`。
- **建造工具栏（右侧，`1–6` 快捷键 + `R` 旋转）**：
  - `[1] Fly / Fire`（`C` / `1`）：飞行与双联等离子射击。
  - `[2] Duct (1)`：在空地放置旋转导管（`duct-top-0`），沿朝向输送 `item-beryllium` 至 `core-bastion` 实时增加核心铍存量。
  - `[3] Bore (40)`：2×2 `plasma-bore`，必须面朝 `ore-wall-beryllium` 墙矿放置，发射 `minelaser` 开采并自动输出至相邻导管或核心。
  - `[4] Turbine (60)`：3×3 `turbine-condenser`，必须置于完整 `3×3` 地热喷口之上，提供 `+60` 电力、旋转转子并使钻头采矿速度翻倍（2×）。
  - `[5] Wall (6)`：放置 1×1 `beryllium-wall` 防御墙。
  - `[6] Deconstruct`：拆除已建导管、钻头、涡轮或墙体（支持 2×2 / 3×3 任意子格命中）并全额退还铍耗材。
- **网格吸附预览虚影**：绿色表示合法可建，红色表示地形阻挡或条件不满足（地形规则由 `build.py` 直接从 `onset.msav` 导出为 `map_tile_kind(tx, ty)`）。
- **主备图集切换**：`Main 4096` / `Fallback 2048` 均绑定全部 14 个原版 AATLS 区域，切包后自动保留图层开关状态、飞船与全部已建建筑/物品。

## 生成与启动

```powershell
$player = 'D:/autostack/plan-artifacts/plan-024/autustry-unit-control/bin/age-2d-window.exe'
$out = Join-Path $env:TEMP ("autustry-onset-play-" + [guid]::NewGuid())
python -B examples/onset_play/build.py --out "$out/main" --limit 4096
python -B examples/onset_play/build.py --out "$out/compact" --limit 2048
& $player --window --staged-loading --project "$out/main/project"
```

## 回归

```powershell
# Stage C 建造与经济（6 项）
foreach ($case in 'manifest','build_ghost_and_rotate','mine_and_transport_to_core','turbine_power_on_vent','wall_and_deconstruct_refund','pack_2048_economy') {
    python -B tests/inspection/test_onset_build.py --root $out --player $player --case $case
    if ($LASTEXITCODE) { throw $case }
}

# Stage B 飞船与镜头兼容性（6 项）
foreach ($case in 'manifest','spawn_and_fly','aim_and_fire','camera_modes','pack_2048','pack_switch_and_layers') {
    python -B tests/inspection/test_onset_play.py --root $out --player $player --case $case
    if ($LASTEXITCODE) { throw $case }
}
```
