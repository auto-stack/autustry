# Autustry · SourcePorting

主线使用 **Auto + AGE 2D**。先查清应用启动、资源调度和模块职责，再确定现有引擎接口能承接哪些行为。Autustry 管理游戏内容与规则，AGE 2D 管理通用运行机制。

[启动与操作](tests/client/README.md) · [菜单模块走读](docs/reports/java-menu-lifecycle.md) · [普通地图、战役和编辑器](docs/reports/java-world-lifecycle.md)

**[在 AGE 打开本机 The Onset](examples/survey/README.md)** · 读取 MSAV 文件位置，浏览全图和分区，核对矿物与建筑。独立入口，不启动战役。

[用 Auto 与 AGE 检查核心区图集绑定](examples/atlas/README.md) · [Java 加载与生成字段](docs/reports/java-atlas-loading.md)

[可浏览分层地形渲染（默认 Mindustry 原版贴图 + 4096/2048 整页图集）](examples/terrain/README.md) · [素材归属](assets/ATTRIBUTION.md) · [Java 分层地形走读](docs/reports/java-terrain-rendering.md)

**[The Onset · 512×512 全图完整静态复刻（Stage A）](examples/onset/README.md)** · 15 地表、2 矿石、8 静态墙、2 水晶、16 类建筑（743 中心）、3 基地跳转、双线性阴影与深层暗化。

**[The Onset · 完整第一关可玩复刻（Stage B+C+D+E）](examples/onset_play/README.md)** · WASD 飞行、`Mine Beam [M]`、`beam-node` 电网、`duct-router`/`duct-bridge` 物流、`silicon-arc-furnace` 炼硅、`tank-fabricator` 造 `stell` 坦克、RTS 指挥、`breach` 炮塔攻防与摧毁双 Malis 核心通关。

[The Onset 原版启动观察](docs/reports/onset-lifecycle.md) · [MSAV v11 读取](docs/reports/msav-v11.md) · [原图和运行时绑定](docs/reports/java-sprite-binding.md) · [运行独立数据检查器](examples/inspection/README.md)

[Java 注解处理与生成物核对](docs/reports/java-compile-time.md) · [Auto 字段查询](docs/reports/cte-evidence.md) · [字段枚举与多轮生成](docs/reports/cte-records.md) · [方法体与跨文件生成](docs/reports/cte-methods.md) · [Java 源码与图集产物](docs/reports/java-outputs.md) · [既有方法重写、组合与写入](docs/reports/cte-bodies.md) · [EntityProcess 方法选择](docs/reports/java-component-order.md) · [跨组件方法与提前返回](docs/reports/cte-components.md) · [实体生成流程](docs/reports/cte-entities.md) · [实体登记与调度](docs/reports/cte-registry.md) · [实体分组与批量调度](docs/reports/entity-scheduler.md) · [运行 Java 与 Auto 自有对照](examples/cte/README.md)

G3 浏览版需要配套的 [PLAN-009 播放器](docs/reports/009-browse-world.md)（auto-ui 上游 `5cec99617`）。选择 **Select map → Copper Mesa 或 Tidal Reach → Explore**。中键拖动、滚轮缩放、左键查看站点，Esc 返回首页。两张地图均可反复进入。当前仅支持浏览，建造、生产和战斗尚未接入。图像和界面由项目自有代码生成，未引入 Mindustry 的代码或素材。

```powershell
$player = '../auto-ui/crates/autographics-auto-driver/target/debug/age-2d-window.exe'
$out = Join-Path $env:TEMP ("autustry-" + [guid]::NewGuid())
python -B client/build.py --out $out
& $player --window --staged-loading --project "$out/project"
```

[PLAN-006](docs/reports/006-staged-startup.md) 仍提供独立的 Windows 启动演示和实窗回归。

| 文档 | 可以查到什么 |
| --- | --- |
| [桌面客户端启动与资源调度](docs/reports/java-client-lifecycle.md) | Java 客户端、Arc、内容注册及运行时图集如何分工 |
| Autustry 上层 · [设计](docs/designs/autustry-game.md) / [路线](docs/roadmaps/autustry-game.md) | Auto 的内容目录、页面流程、会话与游戏规则，何时能看见菜单、地图和生产线 |
| AGE 2D 底层 · [设计](docs/designs/age-2d-runtime.md) / [路线](docs/roadmaps/age-2d-runtime.md) | 宿主、资源、脚本、输入和绘制的现有能力、限制及跨层验收 |
| [Autustry 与 AGE 2D 技术边界](docs/designs/age-2d-rts.md) | 已有接口、参数和时间语义差异、待验证的引擎缺口 |
| [SourcePorting 路线](docs/roadmaps/autustry.md) | 两层进展、阶段依赖和模块验收记录 |
| [内容目录和 UI 状态实验](tests/catalog/README.md) | 用自制色块查看跨页选图、别名、缺项回退及固定步状态的可见性 |
| [AGE 2D 启动验证](tests/age_boot/README.md) | Windows 桌面启动、目录与 PCK 加载、Auto 首步、离屏截帧和错误对照 |

## 观察分阶段启动

在配套的 auto-ui 工作树中准备好含 PLAN-006 的播放器后，从 Autustry 运行以下命令。

```powershell
$player = '../auto-ui/crates/autographics-auto-driver/target/debug/age-2d-window.exe'
python -B tests/age_boot/demo.py --player $player
```

窗口先显示 AGE 2D 加载页。资源读取、纹理解码和设备上传完成后，同一窗口出现由项目地图绘出的 READY 字样。可用 `--pages 0` 或 `--pages 64` 改变纹理数量，用 `--loading-report out/boot-1.json` 写一份新的时间记录。每次指定未占用的文件名。准备步骤与参数见[实窗验证](tests/age_boot/README.md#分阶段窗口)。

## 运行最小验证

使用已构建且支持 `fixed_v1` 的 AGE 播放器。以下 PowerShell 命令假定同级 auto-ui 使用驱动默认的 debug 输出路径，可按本机实际位置调整。

```powershell
$bin = '../auto-ui/crates/autographics-auto-driver/target/debug'
python -B tests/age_boot/check.py --player "$bin/age-2d-window.exe"
```

测试临时生成自有色块与最小项目，在第一个固定步内检查命令和回调。打包、GPU 与窗口用例的依赖和测量结果见[测试说明](tests/age_boot/README.md)。

## 独立实现分支

Autustry 的 `independent` 保留 PLAN-001 至 PLAN-005、早期场景、测试和评审记录，汇总提交 `5b3c1651388a731b0408f321749ba403e55a5655`。配套 auto-ui 的 `independent` 指向 `e65f5b1d15d0f185a101b1b3e229226d15da9848`。共享引擎中已合入的通用能力继续保留。查看已有工作树可运行 `git worktree list`，也可在当前仓库用 `git show independent:README.md` 查看旧版入口。

本仓自有代码和文档采用 [GNU GPL 第 3 版](LICENSE)（`GPL-3.0-only`）。`assets/` 下收录的 Mindustry 编译图集与 `onset.msav` 同样遵循 `GNU GPL v3.0`，来源与 SHA-256 见 [assets/ATTRIBUTION.md](assets/ATTRIBUTION.md)。外部源码链接用于架构研究，各项目保留其原有声明。
