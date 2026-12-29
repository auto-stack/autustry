# MSAV 检查器

用已构建的 AGE 播放器查看两个真实文件的汇总。右上角切换 **The Onset** 和 **Aegis**，下方三个标签分别查看地面数量、文件分段和原图候选。切换样本时保留页签，Esc 回到当前样本的 Layers。这里展示存储统计。原版装载后发生的变化见[实际启动观察](../../docs/reports/onset-lifecycle.md)。

## 准备

从 Autustry 根目录运行，使用 Python 3.14、Pillow 和配套 [PLAN-009](../../docs/reports/009-browse-world.md) 的 Windows x64 播放器。示例使用本地 Mindustry 提交 `40da0047` 的 v11 文件。输入目录可以是同一提交的普通检出或已打包图集的独立工作树。工具只读输入，已有输出目录会报错。

```powershell
$repo = 'E:/github/Mindustry'
$bin = (Resolve-Path '../auto-ui/crates/autographics-auto-driver/target/debug').Path
$player = Join-Path $bin 'age-2d-window.exe'
$studio = Join-Path $bin 'age-2d-studio.exe'
$out = Join-Path $env:TEMP ("inspection-" + [guid]::NewGuid())
$map = Join-Path $repo 'core/assets/maps/erekir/onset.msav'
python -B tools/msav_inspect.py $map
python -B tools/sprite_audit.py --repo $repo --map $map
python -B examples/inspection/build.py --repo $repo --out $out
& $player --window --staged-loading --project "$out/project"
```

生成的 `metrics.json` 位于项目外。项目内只有 UI 配置、Auto 脚本和 AGE 入口需要的透明单格背景及其两个描述文件。包不需要输入仓库和 Python。图集 Present 只说明检查时文件存在。UI 不读取其区域，UV 仍标为 Unverified。原图系列、组件与后备候选的含义见[资源研究](../../docs/reports/java-sprite-binding.md)。支持的格式与错误边界见 [MSAV v11](../../docs/reports/msav-v11.md)。

## 独立导出与验证

以下命令使用上一步生成的新目录。导出后移动刚生成的项目目录，验证包能独立工作。保留已构建的播放器和 Studio，不触发引擎编译。

```powershell
$job = '[{"op":"export_pck","title":"Autustry Inspection","entry_point":"project.json","platform":"desktop_win64","out_pck":"Inspection.pck","out_manifest":"manifest.json"}]'
[IO.File]::WriteAllText("$out/job.json", $job)
& $studio --work-dir "$out/project" --script "$out/job.json" --out-dir "$out/demo" --report "$out/export.json"
if ($LASTEXITCODE) { throw "export failed" }
foreach ($case in 'project','onset','aegis','wrong-title','layer-total','sprite-total','unsafe-floor','unknown-key','unsafe-summary') {
  python -B tests/inspection/test_viewer.py --case $case --repo $repo --out $out
  if ($LASTEXITCODE) { throw $case }
}
Rename-Item -LiteralPath "$out/project" -NewName 'detached'
foreach ($kind in 'pck','project') {
  $source = if ($kind -eq 'pck') { "$out/demo/Inspection.pck" } else { "$out/detached" }
  foreach ($case in 'layers','regions','sprites','switch','escape','repeat') {
    python -B tests/inspection/probe.py --player $player "--$kind" $source --case $case
    if ($LASTEXITCODE) { throw $case }
  }
  python -B tests/inspection/live.py --player $player "--$kind" $source
  if ($LASTEXITCODE) { throw "$kind handoff" }
}
& $player --window --staged-loading --pck "$out/demo/Inspection.pck"
```

脚本回归以这两份固定文件的计数、动作、Auto 键值和实际帧联合判定。实窗检查要求 Windows 交互桌面，仅向自己的子窗口发消息。各用例单独计时，限 10 秒。检查器不影响默认 G3 客户端。
