# The Onset · 本机图集绑定检查器

这个独立入口直接读取本机原图目录、v11 地图和编译过的两套图集。它核对内容的字段、所在页和矩形，并验证 Auto 能否在 AGE 里选中对应区域。原始内容不会复制到发布目录。

## 启动

在 Autustry 根目录运行。依赖 Python 3.12 以上、Pillow 和已有的 AGE 2D dev 播放器。已验证的 auto-ui 提交为 `5cec99617`。地图与图集来自同一提交 `40da0047` 的两个检出。编译目录需要已打包的主备图集，不会触发编译。给每个项目指定新的输出目录。

```powershell
$repo = 'E:/github/Mindustry'
$compiled = 'E:/autustry-010-check/Mindustry'
$player = 'D:/autostack/auto-ui/crates/autographics-auto-driver/target/debug/age-2d-window.exe'
$out = Join-Path $env:TEMP ("autustry-atlas-" + [guid]::NewGuid())
python -B examples/atlas/build.py --repo $repo --compiled $compiled --out "$out/default"
& $player --window --staged-loading --project "$out/default/project"
```

- 左列选择内容，**Next field** 依次选择基础区域、变体、借用的边缘或附加部件。右列显示名称、页序号、实际裁切框、解码 RGBA 摘要前 16 位、文件坐标和样本数量。
- **Main 4096** 与 **Fallback 2048** 模拟设备最大纹理尺寸。初始值由 `--limit` 设定，4096 及以上选主包，2048 至 4095 选后备包。切换时保留字段。这里不访问设备能力查询。
- **Test missing** 模拟缺失，隐藏旧图并清除字段值。**Test fallback** 模拟缺少专用队标，走同包通用队标。Esc 返回当前包的核心基础字段。
- 中图是图页矩形分布，十字标示命中位置。使用 `--calibrate` 时中图改为四色角标和编码色块，验证实际坐标、裁切方向和页选择。两者均为独立诊断图。原图的解码和比较在本机准备阶段完成，AGE 没有加载原版画面。

## 结果怎样读

[Java 走读](../../docs/reports/java-atlas-loading.md)解释注册和字段来源。范围沿用[地图检查器](../survey/README.md)所选的玩家核心参考格 (276, 107)。取 X 259–294 和 Y 97–118 的完整 792 格。每层分别计数，建筑按占格计，三层不相加。

| 层 | 内容和占格 |
|---|---|
| 地面 | 流纹岩 411，黄石 367，黄石喷口 9，粗糙流纹岩 4，流纹岩坑 1 |
| 覆盖 | 墙铍 6，空位 786 |
| 方块 | 黄石墙 64，核心 16，流纹岩墙 1，空位 711 |

每套共检查 32 个字段。边缘有复用，另查通用队标和备用特效，候选去重也恰为 32 个。全部可绑定。核心基础区域在主包第 1 页 (637, 1443, 128, 128)，后备包第 3 页 (521, 1919, 128, 128)。队标、流纹岩边缘、粗糙流纹岩边缘和黄石边缘没有同名原始 PNG，打包后均能查到。

`metrics.json` 的 `page` 从 0 开始，界面页号从 1 开始。`rect` 是原页左上角与宽高，`offset` 保留左、下、原宽、原高。`chart` 是 AGE 诊断纹理及其采样框。校准模式下 `window` 加回采样框左上角就得到原页坐标。主备 5 个候选原始 RGBA 摘要不同，区别都在透明度为零的像素。清零这些像素的 RGB 后 32 项摘要一致。不能据此推断纹理过滤、边缘过渡和整帧一致。

## 源码映射与边界

| Java 类型与入口 | 本地对应 | 差异 |
|---|---|---|
| Arc TextureAtlasData(Fi, Fi, boolean) | [load_atlas](../../tools/aatls.py) | 预处理解析 AATLS v0，保留记录顺序、重名、可选字段，校验页和输入预算。严格拒绝其他版本、非法标志与越界 |
| ClientLauncher 的图集选择 | [client_atlas](binding.at) | 在 Auto 传入测试上限。默认与开关两条路径都进同一函数 |
| ContentLoader.load()、Block.load()、Floor.load()、ContentRegions.loadRegions | [area.py](area.py) 的声明及 [load_regions、floor_edge、backup](binding.at) | 静态选取九类内容。字段名和回退在 Auto 求值。保留声明数量与混合组。仅检查 1 队，未运行模组或 Java 处理器 |
| TextureAtlas.find(String)、find(String, TextureRegion) | [AtlasRegion、atlas_find、bind_region](binding.at) | 按末次登记导出受限查找表。缺失用显式未绑定状态替代占位纹理，查看备用字段和切包互相独立 |
| 诊断与宿主 | [build.py](build.py)、[calibration.py](calibration.py) | 构建器只导出白名单键与可信标量，运行时 Auto 控制选择和状态，AGE 执行控件裁切。尚未验证 4096 整页直接上传、动态地形或完整战役渲染 |

## 准备和测试

先用同一版本完成上文的默认项目及下面两个项目。日常测试不编译。每项单独发起，含准备和清理不超过 10 秒。

```powershell
python -B examples/atlas/build.py --repo $repo --compiled $compiled --out "$out/compact" --limit 4095
python -B examples/atlas/build.py --repo $repo --compiled $compiled --out "$out/calibration" --calibrate
$pages = "$compiled/core/assets/sprites"
python -B tests/inspection/test_aatls.py --sprites $pages
foreach ($case in 'manifest','main','fallback','switch','missing','recover','uv') {
    python -B tests/inspection/test_atlas.py --root $out --case $case --player $player
    if ($LASTEXITCODE) { throw $case }
}
```

如需独立重算冻结的逐记录摘要，在准备阶段指定与 `gradle.properties` 匹配的本机 arc-core JAR。JDK 17 直接调用 Arc 的数据读入器，不启动游戏，不读取图像。两套文件的摘要包括原序每行页名、尺寸、键、矩形、偏移和可选分割信息。

```powershell
$arc = ((Get-Content 'E:/autustry-010-check/classpath.txt' -Raw).Split(';') | Where-Object { $_ -match 'arc-core' } | Select-Object -First 1).Trim()
javac -proc:none -g -cp $arc -d $out tests/inspection/AtlasOracle.java
java -cp "$out;$arc" AtlasOracle "$pages/sprites.aatls" "$pages/fallback/sprites.aatls"
```
