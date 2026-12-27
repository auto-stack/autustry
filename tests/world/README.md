# PLAN-002 世界网格验证

[地图和命令约定](../../docs/designs/age-2d-rts.md#世界网格与施工命令) · [固定步依赖](../../docs/designs/fixed-step-replay.md) · [测试输入](map.json)

从 Autustry 实施工作树根目录运行。先准备支持 `fixed_v1` 的 AGE 开发版播放器、Studio 和同一次构建生成的 AGP 库。以下示例使用 Windows x64 的 PowerShell 7，按本机情况调整仓库和计划暂存路径。临时项目、回放和报告都写入新目录。

## 准备

```powershell
$driver = 'D:/autostack/auto-ui/crates/autographics-auto-driver'
$out = Join-Path 'D:/autostack/plan-artifacts/plan-002/autustry-world' ([guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $out | Out-Null
Push-Location $driver
try {
    $build = cargo build --locked --bin age-2d-window --bin age-2d-studio --message-format=json
    if ($LASTEXITCODE) { throw 'AGE build failed' }
    $items = $build | ForEach-Object { $_ | ConvertFrom-Json }
} finally {
    Pop-Location
}
$player = ($items | Where-Object { $_.target.name -eq 'age-2d-window' -and $_.executable }).executable
$studio = ($items | Where-Object { $_.target.name -eq 'age-2d-studio' -and $_.executable }).executable
$lib = ($items | Where-Object { $_.target.name -eq 'agp' }).filenames | Where-Object { $_ -like '*.rlib' }
if (!$player -or !$studio -or @($lib).Count -ne 1) { throw 'check AGE artifacts' }
$native = $items | Where-Object { $_.reason -eq 'build-script-executed' } |
    ForEach-Object { $_.linked_paths } | Sort-Object -Unique |
    ForEach-Object { if ($_) { "-L$_" } }
rustc --edition 2021 -L "dependency=$(Split-Path $lib)" --extern "agp=$lib" @native tests/world/map_probe.rs -o "$out/map_probe.exe"
if ($LASTEXITCODE) { throw 'map probe build failed' }
python -B tools/prepare_world.py --out "$out/project"
if ($LASTEXITCODE) { throw 'world preparation failed' }
```

已有对应工具时只需准备新项目，记录播放器、Studio、地图探针及其依赖来源。修改脚本或地图后重新准备，不要把输出目录指向源文件。

## 执行与复盘

```powershell
python -B tools/verify_world.py --player $player --studio $studio --project "$out/project" --map-probe "$out/map_probe.exe" --out "$out/run"
if ($LASTEXITCODE) { throw 'see the run directory' }
```

- `map.log` 记录 TileMapV2 对地图及外圈的 484 格检查。两个层都须匹配，负坐标格心和格线两侧须正确反投影。
- `queries/report.json`、`limits/report.json`、`build/report.json` 分别记录查询、整行宽度边界和施工。查看 `fixed.trace` 内的命令及状态。第 4 步同时放置两座相交设施，第一座成功，第二座被拒，余额为 5，设施数和版本均为 1。
- `residue` 故意执行含部分写入的脚本副本。只有断言精确指出第 1 步的多余占地才算通过。`changed-replay` 使用增加空洞的地图，必须在第 0 步拒绝旧录制。
- `pack/manifest.json`、`replay/report.json`、`pck/report.json` 供对照。验证器检查包内每个文件的字节，临时目录仅放播放器和 PCK。运行身份和分项时间见 `inputs.json`、`timings.json`。

单独回放施工轨迹时，复用上面生成的录制文件和播放器。

```powershell
New-Item -ItemType Directory -Path "$out/replay" | Out-Null
& $player --pck "$out/run/pack/world.pck" --replay "$out/run/build/recording.json" --out-dir "$out/replay" --report "$out/replay/report.json"
```
