# The Onset · Stage B：玩家飞船 `evoke`、操控与射击

基于 **Stage A（PLAN-023）** 完整 512×512 **The Onset** 地图与仓库内置 Mindustry GPL-3.0 原始编译素材（[assets/ATTRIBUTION.md](../../assets/ATTRIBUTION.md)），接入玩家起始核心飞船 **`evoke`**（`UnitTypes.evoke`）：

- **WASD / 方向键全向飞行**（`9.0` 格/秒），`circle-shadow` 投影与 `evoke-cell`（Sharded 金色队伍徽章）跟随移动。
- **360° 瞄准与航向旋转**：鼠标移动通过 AGE 2D 只读虚拟 `"Cursor"` 节点实时旋转飞船；未移动鼠标时自动朝向飞行速度方向。
- **双联等离子射击**：左键点击地图或按 `X` / 点击 `Fire Salvo`，从左右翼尖发射双发 Sharded 金色等离子弹（`bullet`，带微震屏 `cam_shake` 与 6 组循环弹道池）。
- **镜头跟随与侦察模式**：`Follow [F]` 切换锁定跟随或自由侦察（可一键跳转 `Malis Base 1` / `Malis Base 2`、`Esc` 返回核心并恢复跟随），支持滚轮缩放与中键平移。
- **主备图集切换**：支持 `Main 4096` / `Fallback 2048` 运行期切换，切包后自动保留图层开关状态并重建飞船精灵。

## 生成与启动

```powershell
$player = 'D:/autostack/plan-artifacts/plan-024/autustry-unit-control/bin/age-2d-window.exe'
$out = Join-Path $env:TEMP ("autustry-onset-play-" + [guid]::NewGuid())
python -B examples/onset_play/build.py --out "$out/main" --limit 4096
& $player --window --staged-loading --project "$out/main/project"
```

## 回归

```powershell
python -B examples/onset_play/build.py --out "$out/compact" --limit 2048
foreach ($case in 'manifest','spawn_and_fly','aim_and_fire','camera_modes','pack_2048','pack_switch_and_layers') {
    python -B tests/inspection/test_onset_play.py --root $out --player $player --case $case
    if ($LASTEXITCODE) { throw $case }
}
```
