# Autustry 桌面菜单与地图浏览

[Java 模块走读](../../docs/reports/java-menu-lifecycle.md) · [Auto 页面控制](../../client/menu.at) · [目录导出](../../client/build.py) · [AGE 接口](../../docs/designs/age-2d-runtime.md)

## 启动

在 Autustry 根目录执行。Python 3 和 Pillow 只用于生成自有图像、校验目录和导出项目。播放器、Studio 必须事先用匹配的 auto-ui 构建，[本轮交付](../../docs/reports/009-browse-world.md)的上游 `5cec99617` 和本地 `42a3350c3` 支持 `browse_camera`、可选地图和 `try_warp_zone`。旧播放器缺少这些能力。以下路径假定并排检出，显式设置了 `CARGO_TARGET_DIR` 时改用实际的 debug 目录。

```powershell
$bin = '../auto-ui/crates/autographics-auto-driver/target/debug'
$player = "$bin/age-2d-window.exe"
$studio = "$bin/age-2d-studio.exe"
$root = Join-Path $env:TEMP ("autustry-" + [guid]::NewGuid())
python -B client/build.py --out $root
& $player --window --staged-loading --project "$root/project"
```

- **Select map** 可以点击整张卡片预览 Copper Mesa 或 Tidal Reach。Back to maps 清空当前选择。点击 **Explore** 进入地图。地图卡是地形示意图，不显示真实站点位置。
- **地图** 用中键拖动，滚轮以指针为中心缩放（0.5 至 4 倍，受地图边缘限制）。左键点击任一站点显示名称、用途和中心格。点空地或 Clear 清空选择。Back 或 Esc 返回首页，重进后相机和选框复位。
- **Settings** 点击 Menu lighting 在 Dawn 与 Night 间切换，返回和重新进入时保留选择。重新启动恢复 Dawn。
- 鼠标、Tab 聚焦、Enter 确认均由 AGE 处理。Esc 逐层返回。在首页关闭窗口退出。
- 界面示例使用英文标签。[art.py](../../client/art.py) 生成菜单，[landscape.py](../../client/landscape.py) 提供地表和设施，[world.py](../../client/world.py) 定义地形、道路和两组站点。世界使用 AGE 方格地图与静态对象。占位玩家不可见，无经济脚本、音乐和存档。

## 构建独立包

导出到新位置后再移开输入目录，防止误用外部文件。下面的脚本只重命名本次生成的测试目录。若还需执行目录测试，可先执行下一节的目录命令。

```powershell
$out = Join-Path $root 'package'
New-Item -ItemType Directory -Path $out
'[{"op":"export_pck","title":"Autustry","entry_point":"project.json","platform":"desktop_win64","out_pck":"Autustry.pck","out_manifest":"manifest.json"}]' |
    Set-Content -LiteralPath "$root/export.json" -Encoding ascii
& $studio --work-dir "$root/project" --script "$root/export.json" --out-dir $out --report "$root/exported.json"
if ($LASTEXITCODE -ne 0) { throw 'PCK export failed' }
Rename-Item -LiteralPath "$root/project" -NewName 'detached'
& $player --window --staged-loading --pck "$out/Autustry.pck"
```

独立包应含 17 项文件。核对 `manifest.json` 中的 11 个 PNG、`menu.at`、`project.json`、`tileset.json` 以及 `map`、`mesa`、`delta` 的三份 `.tilemap.json`。Auto 脚本在导出时附加 G1 的只读访问器和站点索引，运行时无需 Python、原始清单或生成器。

## 分项验证

目录测试在重命名前运行，或将命令中的 `project` 改为本次 `detached`。在有 `--case` 的示例中替换用例名，保留每次退出状态与计时。检查开发构建时使用相同程序和输入。实窗需要 Windows 交互桌面。

```powershell
python -B tests/client/world_probe.py --player $player --project "$root/project" --case anchor
python -B tests/client/world_probe.py --player $player --pck "$out/Autustry.pck" --case anchor
python -B tests/client/window_probe.py --player $player --project "$root/project"
python -B tests/client/window_probe.py --player $player --pck "$out/Autustry.pck"
python -B tests/client/menu_probe.py --player $player --project "$root/project" --case roundtrip
python -B tests/client/menu_probe.py --player $player --pck "$out/Autustry.pck" --case roundtrip
python -B tests/client/texture_probe.py --player $player --case contain
python -B tests/client/state_probe.py --player $player --case commit
```

| 入口 | 用例 | 验证点 |
| --- | --- | --- |
| [world_probe.py](world_probe.py) | mesa、delta、keyboard、sites-mesa、sites-delta | 两张地图各 8 处地标。对照地图、相机、格子、独立的选框坐标、名称像素、不同标题及状态 |
| world_probe.py | anchor、pan、edge、blocked、scaled、stretch | 偏心缩放、拖动、边缘、遮挡、离开窗口、调整尺寸和拉伸 |
| world_probe.py | clear、reenter、switch、leave、broken、recover | 清空图像复现、保留菜单设置、换图复位、退出、坏图隔离、进入好图 |
| [window_probe.py](window_probe.py) | 目录和独立包各一次 | Windows 实窗从 Loading 到首页、预览、进入、点选、拖动、滚轮、返回、正常关闭。仅对本次进程的窗口发鼠标消息，用 PrintWindow 采样。保持窗口可见、不移动系统指针 |
| [menu_probe.py](menu_probe.py) | roundtrip、cancel、settings、keyboard、scaled、idle | 逐一比对目录和独立包的状态及 14 对帧摘要。地图两次往返，关闭详情后在列表页直接核对候选为空、相同焦点下设置整帧复现、键盘对应的聚焦和确认动作、800×600 等比视口、120 次背景更新 |
| menu_probe.py，目录专用 | modal、uncovered | 仅向临时副本注入地块点击计数。点击同一有地块位置，遮挡时必须无事件，无遮挡必须命中。另测隐藏控件和过期动作 |
| [texture_probe.py](texture_probe.py) | legacy、contain、stretch、clip、missing、outside、hidden、dynamic-error | 旧版方形、等比和拉伸边界、换图、裁剪、严格报错及隐藏条件。失败必须验证诊断 |
| texture_probe.py，实窗 | window-error、staged-error | 仅向自己进程的窗口发送确认。要求动态换图错误可见且非零退出 |
| [state_probe.py](state_probe.py) | commit、kv-control、paused-reset | 点击投递、文字像素、提交与 KV 区分、暂停、单步、重置和 CLI 回放 |

G3 每项独立运行并保留 JSON。相同用例的目录和包应有一致的 `state`、`camera` 和 `frames`。实窗需要支持窗口内容捕获的桌面，实测客户区 1200×750。外部鼠标移动、遮挡和焦点变化可能中断拖动。像素检查与进程退出都要成功。

**损坏样本**　`broken` 和 `recover` 的目录入口会在临时副本把 `mesa.tilemap.json` 首个地块改成不存在的 ID。包测试须从同样的坏副本单独导出。原包继续用于其余用例。可按以下方式制备输入，再重用上面的导出命令，使用新目录作为 `--out-dir`，`--work-dir` 指向 `$bad`。

```powershell
$bad = Join-Path $root 'broken'
Copy-Item -Recurse -LiteralPath "$root/detached" -Destination $bad
python -B -c "import json,pathlib,sys; p=pathlib.Path(sys.argv[1]); d=json.loads(p.read_bytes()); d['layers'][0]['cells'][0]['tile_id']=999999; p.write_text(json.dumps(d),encoding='utf8')" "$bad/mesa.tilemap.json"
```

原始 [PLAN-007 实验](../catalog/README.md) 保持原断言。普通节点仍通过 KV 驱动。固定模式的整数只读实验使用独立入口。两个程序不能互换。键盘脚本验证的是桌面映射的对应动作，未跨操作系统合成全局键盘输入。
