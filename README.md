# Autustry

Autustry 是使用 **Auto + AGE 2D** 的工厂自动化与即时战略项目。工程工作从统一模拟步进、回放与地图交互开始。现有游戏目录保留为兼容性测试样例，后续设计以以下文档为准。

| 文档 | 解决的问题 |
| --- | --- |
| [技术设计](docs/designs/age-2d-rts.md) | Auto 管理哪些规则，AGE 2D 的 13 项能力有哪些基础和缺口 |
| [阶段路线](docs/roadmaps/autustry.md) | 各阶段能交付什么、依赖什么、怎样判断完成 |
| [PLAN-001](docs/plans/archived/001-fixed-step-replay.md) | 如何让窗口和回放逐步执行相同的 Auto 命令 |
| [PLAN-002](docs/plans/archived/002-world-grid.md) | 世界坐标、地图查询与跨分块占地事务 |
| [PLAN-002 验证报告](docs/reports/002-world-grid.md) | 世界网格、施工事务及隔离 PCK 的交付依据 |
| [PLAN-003](docs/plans/archived/003-world-camera.md) · [地图交互演示](docs/designs/world-camera.md) | 平移、锚定缩放、拖建、取消和回放 |
| [PLAN-004](docs/plans/archived/004-builder-hud.md) · [建造与资源面板](docs/designs/builder-hud.md) | 切换工具、预览合法性、扣费和拆除退款 |
| [PLAN-005](docs/plans/005-production.md) · [铜矿生产线](docs/designs/production.md) | 开采、逐段运输、仓满停机、出货和断线恢复 |
| [固定步使用说明](docs/designs/fixed-step-replay.md) | 如何启用 `fixed_v1`、录制、回放和诊断错误 |
| [PLAN-001 验证报告](docs/reports/001-fixed-step-replay.md) | 固定步、回放与 WindRest Haven 兼容性证据及适用版本 |
| [基线调查](docs/architecture.md) | 当前样例实测了什么，哪些结论仍待验证 |

本仓自有代码、文档与资源采用 [GNU GPL 第 3 版](LICENSE)（`GPL-3.0-only`）。第三方组件及补丁涉及的上游代码保留其原有声明。独立的 Auto 和 AGE 工程保持原许可。当前仓库未包含 Mindustry 的代码或游戏素材。

## 生产线 · Breakwater

Windows 下运行 [launch-production.cmd](launch-production.cmd)。一台钻机、七格传送带和一个仓库已经接通。按 F 卖出仓内的铜矿，按 Q 旋转下一次放置的方向。要从空场搭建，运行 `launch-production.cmd --empty`。播放器需要包含 PLAN-005 的扩展，详见[运行、构建与验证](docs/designs/production.md)。

![AGE 实机画面，钻机将铜矿送往仓库，侧栏统计在途和库存](docs/production-line.png)

## 地图与施工演示 · Breakwater

在 Windows 上双击 [launch-builder.cmd](launch-builder.cmd) 进入建造场景。点击右侧工具或按 1 至 4，依次选择钻机、传送带、仓库和拆除。移动到地图上可查看占地与施工条件，左键单击或拖动，右键取消。需含 PLAN-004 的 AGE 播放器，见[准备与验证](docs/designs/builder-hud.md)。这个独立的建造样例只结算建造和拆除。

![AGE 实机画面，沿岩石铺设传送带，侧栏显示 7 格中有 5 格可建](docs/builder-mixed.png)

使用支持 PLAN-003 的 AGE 播放器运行 [launch-camera.cmd](launch-camera.cmd)。中键拖动平移，滚轮缩放，左键拖建，右键取消，R 重置。见[运行说明](docs/designs/world-camera.md)。

## 历史验证样例 · 潮汐矿站

一座离岸矿站，一条运输线，两种用途。把矿石送进码头能完成订单，送进炮塔能击落无人机。玩家要在三波来袭中保住矿站，并装船至少 12 箱。

这是用 **Auto + AGE 2D** 实现的单关原型。它从工厂自动化和即时防守玩法出发，使用独立设计的矿站、规则与像素图集。可操作的是传送带和分流器，钻机、码头和炮塔位置固定。当前没有可指挥部队、战役、联机或存档。

![AGE 2D 实机截图，矿石正在向码头输送，第一波无人机从右侧接近](docs/tidal-station.png)

### 试玩

Windows 环境已有 AGE 播放器时，双击 [launch.cmd](launch.cmd)。默认查找同级仓库 `auto-ui/crates/autographics-auto-driver/target/release/age-2d-window.exe`，也可设置环境变量 `AGE_2D_WINDOW` 指向可执行文件。运行时只需要播放器和 [game](game) 目录。

| 输入 | 效果 |
| --- | --- |
| 单击钢板 | 铺向右的带，再点依次向下、左、上、拆除。载货时跳过拆除 |
| 数字 1 | 启动、暂停或继续。暂停期间也可以施工 |
| 数字 2 或单击金框 | 在向东装船和向北供弹之间切换 |
| 数字 3 | 把初始缺口处的一格恢复为向右输送 |
| 数字 4 | 重置本关，清空本次进度 |

第一次试玩可以依次按 **3、2、1**，看到炮弹达到 **3 / 3** 后再按 **2**。每波耗弹一箱，漏防两次失败。还可以试着绕过红色标记，在下方铺一条支线。货箱挤满时矿机会停产，重新接通后自动恢复。

### 构建播放器

开发时将 `autustry`、[auto-ui](https://github.com/auto-stack/auto-ui) 和 [auto-lang](https://github.com/auto-stack/auto-lang) 放到同一父目录。AGE 驱动通过相对路径依赖 Auto 编译器和 VM。可在[技术设计](docs/designs/age-2d-rts.md)中查看接入边界。

地图拾取使用新加的可选脚本钩子 `on_tile_click`。已具备此接口时直接构建。旧版仅使用 HUD 和数字键也能通关。若要在缺少该接口的兼容源码上启用地图编辑，可以从本仓根目录在 PowerShell 运行以下命令。补丁仅含 AGE 通用能力及其测试。

```powershell
$patch = (Resolve-Path .\engine\age-2d-tile-click.patch).Path
git -C ..\auto-ui apply --check $patch
if ($LASTEXITCODE -eq 0) { git -C ..\auto-ui apply $patch }
```

从驱动自己的工作目录构建，以使用其 Cargo 配置。

```powershell
Push-Location ..\auto-ui\crates\autographics-auto-driver
cargo build --locked --release --bin age-2d-window --bin age-2d-studio
cargo test --locked --release --lib -- tile_click_routes test_w2d19_adaptive_ui test_w2d20_node_scripts
Pop-Location
.\launch.cmd
```

### 验证与打包

```powershell
python tools\verify.py --pack
```

验证器用真实 AGE 宿主执行输入脚本并离屏渲染，需要可用的图形适配器。它检查堵塞、恢复、满仓、失败、重置、胜利、鼠标操作、载货转向和绕行。加 `--pack` 会通过 AGE Studio 导出 `Autustry.pck`，校验六个条目，并由播放器重新跑出相同的终局。报告、截图和包在 `out/verify/`。使用旧版播放器时加 `--legacy` 跳过地图拾取。

- [game/project.json](game/project.json) 配置 AGE 入口、固定镜头和 Auto Script3 事件。
- [game/scripts/reef.at](game/scripts/reef.at) 管理运输、建造、波次及胜负。游戏包没有项目专属的 Rust 代码。
- [tools/level.py](tools/level.py) 生成静态地图、图块定义和中文 HUD。[tools/sprites.py](tools/sprites.py) 使用 Pillow 生成原创图集。生成物已入库，运行游戏和验证无需安装 Pillow。
