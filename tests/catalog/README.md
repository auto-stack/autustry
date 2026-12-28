# 内容目录与 AGE 状态交换验证

[上层职责](../../docs/designs/autustry-game.md) · [底层行为](../../docs/designs/age-2d-runtime.md) · [Auto 回调](../../examples/catalog/selection.at) · [导出工具](../../tools/catalog.py)

这个小工程使用两个自制非对称色块。左上是同一地图里的两格，左下是预览精灵。右上是普通 UI 图标，下面两行依次显示选中内容、请求与选择路径。点 Flux 后三处跟随选择的显示应该一起变化，地图不变。Shortcut 通过两级别名选择 Flux。Bonus 的图标缺失时选回 Ore。

## 运行示例

在 Autustry 仓库根目录使用安装了 Pillow 的 Python 及已构建的 Windows AGE 播放器和 Studio。确认 `$bin` 指向包含普通节点和 `fixed_v1` 的配套程序。脚本不会构建引擎。

```powershell
$bin = '../auto-ui/crates/autographics-auto-driver/target/debug'
$player = "$bin/age-2d-window.exe"
$studio = "$bin/age-2d-studio.exe"
$out = Join-Path $env:TEMP ("autustry-catalog-" + [guid]::NewGuid())
python -B examples/catalog/build.py --out $out
& $player --window --project "$out/project"
```

输出目录必须是新路径，避免改写已有工程。`source.json`、两页图片与 `catalog.json` 是导出输入和结果。只有 `project` 目录交给 AGE。单独校验目录可运行 `python -B tools/catalog.py "$out/source.json" "$out/validated.json"`。所有页面路径相对于声明所在目录，导出后相对主清单目录。额外页面清单通过 `page_files` 指定，内容为只含 `pages` 的对象。

- `pages` 每项有 `id`、相对 `path`、`width`、`height` 和 PNG 字节的 `sha256`。使用 RGB8 或 RGBA8 静态非隔行 PNG，边长最多 2048，最多 4097 个块。导出时逐块核对 CRC、关键块顺序和连续 IDAT 的完整压缩流。允许可跳过的辅助块与连续分段。错误会指出声明位置和图片路径，旧索引不变。
- `regions` 使用 `id`、`page`、`rect`。矩形为从左上角开始的像素 x、y、宽、高。
- `items` 使用 `id`、`icon`、布尔 `required` 和可选的 `fallback`。回退目标必须是另一内容。不可用的必需图标在导出阶段失败。
- `aliases` 使用 `id` 和 `target`。允许指向另一别名或内容。引用不得成环。
- 表内标识符按点分段，段首为 ASCII 字母、数字或下划线，其余还可含短横线。图标名和业务名各有作用域。目录拒绝未知字段，避免丢失尚未支持的变换。

## 运行检查

```powershell
python -B -m unittest discover -s tests/catalog -v
python -B tests/catalog/probe.py --player $player --studio $studio --case normal
python -B tests/catalog/fixed_probe.py --player $player --case commit
```

按下表替换 `--case`。每个命令生成全新输入并自行清理。目录和 PCK 对照先核验六个运行时文件，再移开原始目录。每次通过实际 UI 坐标点击，分别检查命令数量、回调状态、离屏像素、PNG 摘要和文字。探针用静态参考标签取代示例第二行说明，在同一帧同一字体下比较第一行。固定步另用两行参考文字。

| 入口 | 参数 | 能区分的行为 |
| --- | --- | --- |
| probe.py | `normal`、`reordered`、`repacked` | 页序互换和换页重排后，点击、选图、回退与像素保持一致 |
| probe.py | `vertical`、`flip-x`、`flip-y` | 横纵源区域和单格翻转。另一地图格、UI 与精灵不受该格翻转影响 |
| probe.py | `alias`、`available` | 两级别名解析，或可选图标存在时保留原内容 ID |
| probe.py | `no-signal`、`ui-missing`、`ui-outside` | 移除信号接收器时逻辑值仍更新，但显示不跟随。单独将初始 UI 页或矩形改错时会看到背景 |
| fixed_probe.py | `queued`、`commit`、`kv-control` | 点击两次并排队，下一步才提交。只改界面初值，验证文字究竟来自哪份状态 |
| fixed_probe.py | `legacy-click`、`legacy-hook`、`ui-write` | 拒绝旧动作、旧回调和直接返回 UI 命令，检查失败阶段与回滚 |

无效 UI 引用和未绑定状态的测试刻意记录当前限制。宿主将来若改为显式拒绝或增加绑定能力，应评估行为变更后调整对照，不能忽略异常。
