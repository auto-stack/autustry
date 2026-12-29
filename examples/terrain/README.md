# The Onset · 可浏览分层地形渲染

这个独立入口沿用 [PLAN-019](../survey/README.md) 的 The Onset 玩家核心坐标窗口（文件 X 259–294、Y 97–118；参考格 `(276, 107)` ↔ AGE 视觉中心 `(277, 404)`），默认直接读取仓库内置的 Mindustry GPL-3.0 原始编译素材（见 [assets/ATTRIBUTION.md](../../assets/ATTRIBUTION.md)），同时保留 `--mode synthetic` 原创测试纹理诊断模式。

- **默认原版贴图模式（`--mode mindustry`）**：
  - 主包 4096（`tileset_4096.json`，`max_atlas_edge: 4096`）：原样引用 `sprites.png`（4096×4096）与 `sprites2.png`（2048×2048），经 `tools/aatls.py` 绑定 `sprites.aatls`（5,200 区域）；
  - 备包 2048（`tileset_2048.json`，默认 2048）：原样引用 `fallback/sprites3.png` 与 `fallback/sprites5.png`（均 2048×2048），绑定 `fallback/sprites.aatls`（5,200 区域）；
  - 精确子矩形切分：`*-edge`（96×96）→ 3×3 方向子图，`*-large`（64×64）→ 2×2 象限子图，`yellow-stone-vent1/2` → 96×96（3×3），`core-bastion` / `core-bastion-team-sharded` → 128×128（4×4，静止核心不绘落地推进器）；
  - 双线性阴影贴图：`shadow_map.png`（1152×704），按 `BlockRenderer.drawShadows` 对含 1 格边界的占位掩码以 `alpha = 0.71` 双线性过滤裁剪。
- **诊断测试纹理模式（`--mode synthetic`）**：保留 PLAN-021 的 100% 程序生成 4096/2048 双页测试纹理，验证原点 `(0, 0)`、远角与透明边沿采样。
- **7 组可独立开关的逻辑层（12 个有序子层）**：`floor`、`edges`（`edge_0..2`）、`vents`、`shadows`、`walls`、`overlays`、`buildings`（`bldg_base`、`bldg_team`、`bldg_thruster1/2`）。
- **实时主备切包与浏览相机**：通过 `Main 4096` / `Fallback 2048` 切换 `terrain_4096` / `terrain_2048`，切包后保留图层开关状态；中键拖动平移、指针锚定滚轮缩放、左键点格检查、`Reset Core` 或 Esc 复位。

## 生成与启动

默认直接读取仓库 `assets/`，无须传入 `--repo`：

```powershell
$player = 'D:/autostack/plan-artifacts/plan-021/autustry-terrain/bin/age-2d-window.exe'
$out = Join-Path $env:TEMP ("autustry-terrain-" + [guid]::NewGuid())
python -B examples/terrain/build.py --out "$out/main" --limit 4096
& $player --window --staged-loading --project "$out/main/project"
```

可另加 `--limit 2048` 生成默认启动至备包的项目，或加 `--mode synthetic` 生成原创测试纹理项目，也可通过 `--assets <dir>` 或 `--repo <mindustry-root>` 指定外部资产源。

## 回归

```powershell
python -B examples/terrain/build.py --out "$out/compact" --limit 2048
foreach ($case in 'manifest','atlas_4096','atlas_2048','pack_switch','layers','camera') {
    python -B tests/inspection/test_terrain.py --root $out --player $player --mode mindustry --case $case
    if ($LASTEXITCODE) { throw $case }
}
```

将 `--mode mindustry` 替换为 `--mode synthetic` 并指向 `--mode synthetic` 生成的项目目录即可复跑诊断测试纹理校验。每项检查使用预备项目与预建 dev 播放器，禁止测试内编译，单项不超过 10 秒。

## 参考

- [Java 分层地形走读](../../docs/reports/java-terrain-rendering.md)
- [Mindustry 素材来源与归属](../../assets/ATTRIBUTION.md)
