# Autustry 基线调查与历史样例

本页保留提交 `326674a` 的参考仓调查和《潮汐矿站》实测。该样例只用于验证 Auto 脚本、AGE 2D 交互与 PCK 运行链路，不再作为后续内容方向。工程决策见[技术设计](designs/age-2d-rts.md)，阶段安排见[当前路线](roadmaps/autustry.md)。

## 一、参考材料

本地只读调研使用 [Mindustry 40da0047a1](https://github.com/Anuken/Mindustry/tree/40da0047a1b78bd11d384ca5ea82e5722b84e0b5)。以下数量以该提交的 Git 跟踪文件为准，不能推算独立内容数量或授权范围。

| 位置 | 本地记录 | 对我们的意义 |
| --- | --- | --- |
| 全仓 `*.java` | 871 份，其中 823 份在 `core/src` | Java 框架、平台入口和构建期生成代码无需逐类迁移 |
| `core/assets-raw/sprites` | 2,208 张 PNG | 原始图块在主仓。上游另有构建期生成、处理和打包流程 |
| `core/assets` | 114 份 .msav、210 份 .msch、205 份音效、16 份音乐 | 地图、蓝图类数据与音频都已有本地记录，没有发现另取主美术仓的必要 |
| `settings.gradle` 与 `gradle.properties` | 本地引用 Arc 版本 2f367c8906 | [Arc](https://github.com/Anuken/Arc) 是独立 Java 框架，本项目不依赖其运行时 |

上游 [README](https://github.com/Anuken/Mindustry#building) 和 [tools/build.gradle](https://github.com/Anuken/Mindustry/blob/master/tools/build.gradle) 说明图集由工具生成。[设置文件](https://github.com/Anuken/Mindustry/blob/master/settings.gradle) 说明相邻 Arc 源码的接入方式。GitHub 主分支会变化，本地清点以固定提交为准。

上游根目录使用 [GPLv3](https://github.com/Anuken/Mindustry/blob/master/LICENSE)。作者曾在[素材许可讨论](https://github.com/Anuken/Mindustry/issues/137)中说明当时的资源沿用 GPL，并单独提及字体来源。当前版本的第三方内容仍需分别核验。历史样例的图块由本仓脚本生成。

本地两个资源目录合计 2,977 个 Git 跟踪文件，前次逐个与该提交比较均相符。此结论只涉及文件完整性。

### 值得借鉴的通用设计

以下路径相对参考仓 `core/src/mindustry/`。右列是我们自己的设计取舍。

| 观察位置 | Autustry 的取舍 |
| --- | --- |
| `world/Tile.java`、`graphics/FloorRenderer.java` | 地表、矿脉、占地和移动对象分层。静态地形按块缓存，让矿箱移动只影响动态绘制 |
| `core/Logic.java` | 参考实现按帧差累计时间。拟为 Autustry 引入整数逻辑步、带执行步号的动作和渲染插值 |
| `world/blocks/power/PowerGraph.java` | 输送带使用有方向、有容量的邻接关系。电力按连通网络核算供需，拆掉连接要能分裂网络。两者分开验证 |
| `ai/Pathfinder.java`、`ai/ControlPathfinder.java` | 玩家点选目的地先用 A*。大量同目标敌军可以共享距离场。局部避让与全局规划分开测量 |
| `io/SaveVersion.java` | 存档应包含版本与稳定内容 ID。只持久化模拟数据，读档后重建缓存、寻路索引和显示对象 |

## 二、AGE 的样例实现与 WindRest Haven 接入方式

本次 Windows 工作区的基线为 `auto-ui c1de06bdd`、`auto-lang 65a33ebc6a`、`age-examples db40e27`。实际构建使用本地工作区，包含各仓原先的开发中改动。独立[引擎补丁](../engine/age-2d-tile-click.patch)在上述 auto-ui HEAD 通过应用检查，完整运行验证用的是本地工作区。

沿用 [WindRest Haven](https://github.com/auto-stack/age-examples/tree/HEAD/games/windrest-haven) 的 `project.json`、Auto 脚本、中文 HUD、无窗口动作序列和 PCK 发布路径。它的强项是角色、区域、互动和内容工具。这里要解决的是玩家同时改变大量格子的连通关系，以及镜头之外的机器继续生产。把每台机器当成一个角色会让脚本调用、变换传播和存档成本跟随机器数增长。

| 能力 | 已有基础或本次结果 | 还要解决 |
| --- | --- | --- |
| 地图 | `autographics-prototype/src/render2d/tilemap_v2.rs` 有 16×16 稀疏分块、脏块和世界坐标转格子 | 预览占地、拖建、旋转、撤销。建筑跨块时同步更新占地和寻路 |
| 显示 | `render2d/canvas_batch.rs` 已支持视锥裁剪与批处理。M0 用图集、瓦片和少量动态节点 | 测量大量移动货物的脚本到渲染提交开销，增加可复用的实例缓冲接口 |
| 输入 | 本地补丁增加 `on_tile_click`，离屏 HUD 点击与地图命令跑出相同终局 | 镜头平移缩放、框选、悬停和拖动。HUD 应能显式拦截世界输入 |
| 时钟 | `autographics-auto-driver/src/window2d/mod.rs` 中桌面 `step_fixed` 以 60 Hz 驱动。M0 用重装计时器 | 增加桌面与无窗共用的可选固定步脚本钩子，暴露步号、暂停和单步。当前 `script_step` 在整批结束才派发一次 `on_update` |
| 导航 | `gameplay2d/astar.rs` 有动态阻挡，`navmesh2d.rs` 有 RVO 群体避让 | `set_tile` 目前只更新地图，不能据此假定物理和预烘焙的导航网格会同步变化 |
| 状态 | Script3 支持节点的类型化状态。当前 `kv_save` 保存 KV、金币与脚本状态 | 一套可版本化的模拟快照，包含占地、在途物、剩余计时、波次、随机种子与未执行指令 |

### 样例使用的引擎补丁

在 `auto_scripts.node_scripts[]` 中设置 `"on_tile_click": "on_action"`。宿主将未被控件处理的左键点击经相机与地图投影转换为 `event=tile_click:X,Y;`。未声明该钩子的场景保持原路径。活动模态框、黑边、视口外、所有可见图层均为空的格子会被忽略。当前按地面高度 0 拾取，无地形高度反投影。桌面左键与无窗 `ui_click` 共用入口，背包释放时的重试只走控件。

引擎仅报告格子。哪一格能建、占用中能否拆除、物流如何分配都在 [reef.at](../game/scripts/reef.at) 中决定。现有引擎测试覆盖格子坐标、UI 优先、空格、黑边与模态框，同时复跑原有自适应 UI 和节点脚本测试，共 3 项通过。

## 三、原型的运行证据

世界由 9×5 个可编辑格、固定采矿机、码头和炮塔组成。每个逻辑步先读取载货快照，按格子序号申请步初为空的目的格，再一次性提交移动、入库和补货。每格最多一箱，每箱一步最多移动一格。目标已满时货物留在原处。满载带可旋转，不能直接拆掉。对同一位置的争用优先取较小格号，后续引入多入口时应改为轮转仲裁以防饥饿。

矿机每 4 步尝试出一箱，弹仓上限 3 箱。第 32、64、96 步结算防御，先收货再开火。漏防两次立即失败，守过三波且装船不少于 12 箱则成功。现有 0.32 秒计时器在 60 Hz 下每 20 个物理步触发一次。暂停会停止新的逻辑步，已启动的短补间可以完成。恢复时重新开始一个间隔。

以下是 `python tools/verify.py --pack` 的实测。各场景检查脚本错误和物料守恒，报告输出在 `out/verify/*-report.json`。验证使用离屏 GPU 渲染与输入回放。

| 场景 | 结果 |
| --- | --- |
| 断线、暂停与补线 | 第 20 步堵住 3 箱，码头 0 箱。另一条回放在第 14 步暂停，等待并补线，到第 25 步已有 3 箱入港 |
| 满仓 | 第 30 步共开采 8 箱，炮塔 3 箱，在途 5 箱 |
| 缺弹、重置 | 无补弹时第 64 步失守。重置回放结束时步数、开采和在途数均归零 |
| 载货转向、绕行 | 载货格旋转后仍能出货。仅用鼠标在下方绕过初始断点，第 20 步装船 3 箱，在途 2 箱 |
| HUD、地图、PCK 通关 | 三条回放得到相同 HUD 状态，第 96 步开采 24 箱，装船 19 箱，消耗 3 箱拦截，仍有 2 箱在途，耐久 2 |

**规模风险已经可见。** 同一条 HUD 通关回放中，最初把预留格写进 Script3 状态，累计调用宿主 32,906 次。改用 Auto 局部 `List<int>` 存放本步货物和预留表后变为 9,362 次，约减少 72%。这一计数来自 `script3_calls_executed`，包含初始化、输入和战斗。它不代表帧率、运行时间或大地图容量。当前每步仍遍历整块平台，且 `script_cmd.rs` 每次会准备脚本上下文。扩大规模前应先做批量读写、活跃集合与只更新变化对象的对照实验。
