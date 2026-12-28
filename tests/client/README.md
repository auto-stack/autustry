# Autustry 桌面菜单的运行与验证

[Java 模块走读](../../docs/reports/java-menu-lifecycle.md) · [Auto 页面控制](../../client/menu.at) · [目录导出](../../client/build.py) · [AGE 接口](../../docs/designs/age-2d-runtime.md)

## 启动

在 Autustry 根目录执行。Python 3 和 Pillow 只用于生成自有图像、校验目录和导出项目。播放器、Studio 必须事先用匹配的 auto-ui 构建，包含 `TextureRect.fit`、`strict_textures` 和只读固定步模板。以下路径假定并排检出，显式设置了 `CARGO_TARGET_DIR` 时改用实际的 debug 目录。

```powershell
$bin = '../auto-ui/crates/autographics-auto-driver/target/debug'
$player = "$bin/age-2d-window.exe"
$studio = "$bin/age-2d-studio.exe"
$root = Join-Path $env:TEMP ("autustry-" + [guid]::NewGuid())
python -B client/build.py --out $root
& $player --window --staged-loading --project "$root/project"
```

- **Select map** 可以点击整张卡片预览 Copper Mesa 或 Tidal Reach。Back to maps 清空当前选择。此版本没有开局动作。
- **Settings** 点击 Menu lighting 在 Dawn 与 Night 间切换，返回和重新进入时保留选择。重新启动恢复 Dawn。
- 鼠标、Tab 聚焦、Enter 确认均由 AGE 处理。Esc 逐层返回。在首页关闭窗口退出。
- 界面示例使用英文标签。地图是自制地形示意图，背景和图标均由 [art.py](../../client/art.py) 生成。项目含一个背景地块和不可移动的占位玩家，无经济脚本、音乐和存档。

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

独立包应含 11 项文件。核对 `manifest.json` 中的 7 个 PNG、`menu.at`、`project.json`、`tileset.json`、`map.tilemap.json`。Auto 脚本在导出时附加 G1 的只读访问器，运行时无需 Python、原始清单或生成器。

## 分项验证

在每个示例中替换 `--case` 运行单例，保留每次退出状态与计时。检查开发构建时使用相同程序和输入。实窗需要 Windows 交互桌面。

```powershell
python -B tests/client/menu_probe.py --player $player --project "$root/project" --case roundtrip
python -B tests/client/menu_probe.py --player $player --pck "$out/Autustry.pck" --case roundtrip
python -B tests/client/texture_probe.py --player $player --case contain
python -B tests/client/state_probe.py --player $player --case commit
```

| 入口 | 用例 | 验证点 |
| --- | --- | --- |
| [menu_probe.py](menu_probe.py) | roundtrip、cancel、settings、keyboard、scaled、idle | 逐一比对目录和独立包的状态及 14 对帧摘要。地图两次往返，关闭详情后在列表页直接核对候选为空、相同焦点下设置整帧复现、键盘对应的聚焦和确认动作、800×600 等比视口、120 次背景更新 |
| menu_probe.py，目录专用 | modal、uncovered | 仅向临时副本注入地块点击计数。点击同一有地块位置，遮挡时必须无事件，无遮挡必须命中。另测隐藏控件和过期动作 |
| [texture_probe.py](texture_probe.py) | legacy、contain、stretch、clip、missing、outside、hidden、dynamic-error | 旧版方形、等比和拉伸边界、换图、裁剪、严格报错及隐藏条件。失败必须验证诊断 |
| texture_probe.py，实窗 | window-error、staged-error | 仅向自己进程的窗口发送确认。要求动态换图错误可见且非零退出 |
| [state_probe.py](state_probe.py) | commit、kv-control、paused-reset | 点击投递、文字像素、提交与 KV 区分、暂停、单步、重置和 CLI 回放 |

原始 [PLAN-007 实验](../catalog/README.md) 保持原断言。普通节点仍通过 KV 驱动。固定模式的整数只读实验使用独立入口。两个程序不能互换。键盘脚本验证的是桌面映射的对应动作，未跨操作系统合成全局键盘输入。
