# The Onset · 可浏览分层地形渲染验证

这个独立入口沿用 [PLAN-019](../survey/README.md) 的 The Onset 玩家核心坐标窗口（文件 X 259–294、Y 97–118；参考格 `(276, 107)` ↔ AGE 视觉中心 `(277, 404)`），使用 **100% 原创程序生成 RGBA8 测试纹理**，在同一个可浏览 AGE 2D 窗口中验证：

- **整页图集上传**：4096×4096 双页主包（`tileset_4096.json` 显式声明 `max_atlas_edge: 4096`）与 2048×2048 双页备包（`tileset_2048.json` 保持默认 2048 上限）。
- **边界与采样**：每套主/备包均把 `rhyolite1` 置于 `p0` 原点 `(0, 0)`，把 `yellow-stone-wall1` 置于 `p1` 远角 `(4096-128, 4096-128)` / `(2048-64, 2048-64)`，跨页采样与透明缓冲边沿均在真实绘制中被命中。
- **7 组可独立开关的逻辑层（12 个有序子层）**：
  1. `floor`（`Ground`, `order: 0`）：5 类地表与 Arc `RandomXS128` 确定性变体；
  2. `edges`（`edge_0`, `edge_1`, `edge_2`，`Ground`, `order: 10..12`）：按 `blendId` 升序叠加的 8 邻域半透明羽化边缘（`rhyolite-crater` 借用 `rhyolite-edge`，`yellow-stone-vent` 借用 `yellow-stone-edge`）；
  3. `vents`（`Ground`, `order: 20`）：3×3 `yellow-stone-vent` 喷口；
  4. `shadows`（`Overlay`, `order: 30`）：半透明投影（alpha ≈ 0.71）位于地面/边缘之上、墙体与建筑之下；
  5. `walls`（`Overlay`, `order: 40`）：`yellow-stone-wall`（64 格）与 `rhyolite-wall`（1 格），含 `StaticWall.eq` 2×2 大墙拆分；
  6. `overlays`（`Overlay`, `order: 50`）：6 格 `ore-wall-beryllium` 墙矿覆盖层；
  7. `buildings`（`bldg_base`, `bldg_team`, `bldg_thruster1`, `bldg_thruster2`，`Canopy`, `order: 60..63`）：4×4 `core-bastion` 本体、阵营 1 队标与双推进器。
- **实时主备切包**：通过 `Main 4096` / `Fallback 2048` 切换 `terrain_4096` / `terrain_2048` 分区，切换后 `on_signal` 自动按 Auto KV 恢复图层开关状态。
- **可浏览相机与检查器**：中键拖动平移、指针锚定滚轮缩放、左键点格显示文件坐标 / AGE 坐标 / 图层元数据、`Reset Core` 或 Esc 复位。

## 生成与启动

```powershell
$repo = 'E:/github/Mindustry'
$player = 'D:/autostack/plan-artifacts/plan-021/autustry-terrain/target/debug/age-2d-window.exe'
$out = Join-Path $env:TEMP ("autustry-terrain-" + [guid]::NewGuid())
python -B examples/terrain/build.py --repo $repo --out "$out/main" --limit 4096
& $player --window --staged-loading --project "$out/main/project"
```

可另加 `--limit 2048` 生成默认启动至备包的项目。`metrics.json` 写到项目目录外，包含原地图 SHA-256、`TerrainOracle` 校验摘要、原创纹理摘要、逐格层元数据及关键坐标样本。

## 回归

```powershell
python -B examples/terrain/build.py --repo $repo --out "$out/compact" --limit 2048
foreach ($case in 'manifest','atlas_4096','atlas_2048','pack_switch','layers','camera') {
    python -B tests/inspection/test_terrain.py --root $out --player $player --case $case
    if ($LASTEXITCODE) { throw $case }
}
```

每项检查使用预备项目与预建 dev 播放器，禁止测试内编译，单项含准备与清理不超过 10 秒。

## 边界

- 全部测试纹理均由 `textures.py` 程序生成，不包含任何原版图片字节。
- `gpu_max_texture_dimension_2d`（实测设备上限）与 `--limit`（注入测试上限）在 `metrics.json` 与报告中分开记录。
- Java 源码对照详见 [java-terrain-rendering.md](../../docs/reports/java-terrain-rendering.md)。
