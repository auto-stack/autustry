# 用 AGE 浏览本机 The Onset

这个独立工具把原始 MSAV 中的格子位置画成一张可缩放的专题地图。适合核对地形、建筑和资源的空间关系。默认客户端和原始文件保持不变。

## 打开地图

在 Autustry 仓库根目录运行。需要 Python 3、Pillow 和已有的 Windows AGE 2D 播放器。按本机位置设置前两个路径。给 `--out` 一个尚不存在的目录。

```powershell
$maps = 'E:/github/Mindustry/core/assets/maps/erekir'
$player = 'D:/autostack/auto-ui/crates/autographics-auto-driver/target/debug/age-2d-window.exe'
$out = Join-Path $env:TEMP ("survey-" + [guid]::NewGuid())
python -B examples/survey/build.py --map "$maps/onset.msav" --out $out
& $player --window --staged-loading --project "$out/project"
```

- 滚轮以指针为中心缩放，中键拖动平移。左键点选一个 64 × 64 格分区，黄色方框和读数显示选择结果。Esc 清除选区。
- 点 **Overview** 查看全图和图例。点 **Return to map** 或按 Esc 回到同一视角。
- 橙黄、青灰和紫灰色面区分地面，深色带表示岩体与开阔地的距离。细十字的间距为 8 格。金色菱形标核心，青色标管线，米白色标其他建筑中心。绿色菱形标墙铍，紫色标其他覆盖物。连线只表示同类格相邻。
- 左上分区为 A1，列向右、行向下。读数 X、Y 保持文件坐标，Y 向上。The Onset 默认查看 E7 的玩家核心，文件参考格 (276, 107)。画面和菱形标记对准其 4 × 4 占地中心，AGE 坐标为 (277, 404)。Aegis 的参考格为 (176, 108)，对应 AGE (177, 291)。
- 默认横向显示 40 格。构建时加 `--wide` 可沿用原先的 160 格宽视野。两种视野均按指定队号选点。默认 `--team 1` 是上述两张图的玩家队。可用 `--team 3` 核对另一方。若有多个同队核心，选文件中第一个，未找到则显示地图中心。

## 数据与边界

[解析器](../../tools/msav_inspect.py)读取 v11 的格序。[制图器](chart.py)用独立配色和几何符号生成本机图层。[构建器](build.py)输出绑定数据和目录项目。[Auto 脚本](survey.at)处理全图切换和分区选择。AGE 负责窗口、分阶段加载、地图绘制、相机、命中和 UI。运行时无需访问原文件。

仅支持每轴至多 512 格、能解析出 air 的 v11 数据。本机重点验证 The Onset 和 Aegis。只读取核心建筑中心头部的队号，短记录不推断。不解析地图规则中的队伍覆盖，不计算新局散布、朝向、物流、单位或战争迷雾，未调用游戏脚本或原版图片。静态分布与战役新局的差异见[原版启动记录](../../docs/reports/onset-lifecycle.md)。

输出目录内的 `metrics.json` 含原文件 SHA-256、目标队号、核心参考格（无匹配时为空）、初始视点和各分区计数。生成的图层与计数仅供本地核对，不随代码提交。

## 回归

以下命令使用上面的变量。每一项单独运行，包含准备和清理的上限为 10 秒。build 用独立临时目录，view 和 camera 复用上面已生成的 The Onset 项目。

```powershell
python -B tests/inspection/test_grid.py --maps $maps
python -B tests/inspection/test_survey.py --case build --maps $maps
python -B tests/inspection/test_survey.py --case view --player $player --project "$out/project"
python -B tests/inspection/test_survey.py --case camera --player $player --project "$out/project"
python -B examples/survey/build.py --map "$maps/onset.msav" --wide --out "$out-wide"
python -B tests/inspection/test_survey.py --case wide --player $player --project "$out-wide/project"
```

The Onset 的 262,144 格共 743 个建筑中心、674 个非空覆盖格。E4 对应文件 X 256–319、Y 256–319，共 294 个中心、4 个覆盖格。近景核对 E7 玩家核心和右侧矿点，宽视野从 E7 平移到 E4 检查跨四页的世界像素，保留三个核心的位置、全图遮挡、选择恢复和缩放后平移检查。验收用已有的 dev 播放器，auto-ui 版本 `5cec99617`。
