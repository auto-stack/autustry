# The Onset · 512×512 全图完整静态复刻（Stage A）

独立入口，使用仓库内置的 Mindustry GPL-3.0 原始编译素材（[assets/ATTRIBUTION.md](../../assets/ATTRIBUTION.md)），在 AGE 2D 可浏览窗口中完整渲染第一关 **The Onset** 全部 **512×512（262,144 格）**：

- **15 种地表**（含 `molten-slag`、`arkycite-floor`、`core-zone` 与 3 种 3×3 喷口）按 `Blocks.java` 精确注册顺序混合边缘。
- **2 种矿石覆盖层**（`ore-tungsten` 地面矿 549 格、`ore-wall-beryllium` 墙矿 125 格）。
- **8 种静态墙**（均含 `StaticWall.eq` 2×2 大墙拆分）+ **2 种高耸水晶**（本体与自定义阴影）。
- **16 类预设建筑（743 个中心）**：通过 `tools/msav_inspect.py` 的 `Grid.building_meta` 读取真实朝向（`rot90`）与队伍（`team`），包含 1 座玩家 Sharded 核心与 2 座敌方 Malis 基地。
- **双线性阴影与深层暗化**：`shadow_map.png`（2048×2048，`alpha = 0.71`）与 `dark_map.png`（2048×2048，`World.getWallDarkness` `darkRadius = 4`），按 `16×16` 分块切片（`64×64` px 子矩形）以适配 `TileMapV2` 分块裁剪，避免单张整图被离屏剔除。
- **AGE 2D 紧凑格式与懒分块**：`floor` 与稀疏层使用 `age.tilemap/2` 的紧凑 `rle` 编码，仅按视口懒构建可见分块。

## 生成与启动

```powershell
$player = 'D:/autostack/plan-artifacts/plan-023/autustry-onset512/bin/age-2d-window.exe'
$out = Join-Path $env:TEMP ("autustry-onset-" + [guid]::NewGuid())
python -B examples/onset/build.py --out "$out/main" --limit 4096
& $player --window --staged-loading --project "$out/main/project"
```

左侧按钮提供 8 组图层开关（`Floor`、`Edges`、`Vents`、`Shadows`、`Walls`、`Darkness`、`Overlays`、`Buildings`）、3 个基地快速跳转（`Player Core`、`Malis Base 1`、`Malis Base 2`）以及 `Main 4096` / `Fallback 2048` 切包。

## 回归

```powershell
python -B examples/onset/build.py --out "$out/compact" --limit 2048
foreach ($case in 'manifest','full_4096','full_2048','bases_jump','layers_ground','layers_top','pack_to_2048','pack_to_4096','camera') {
    python -B tests/inspection/test_onset.py --root $out --player $player --case $case
    if ($LASTEXITCODE) { throw $case }
}
```
