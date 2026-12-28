# 进入世界、观察和退出

2026-12-28 · [上一阶段](java-menu-lifecycle.md) · [游戏层](../designs/autustry-game.md) · [引擎层](../designs/age-2d-runtime.md)

走读本机 `E:/github/Mindustry` [40da0047](https://github.com/Anuken/Mindustry/tree/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry)。表中 Java 路径相对 `core/src/mindustry/`。研究方法是静态追踪入口、回调和失败后的状态，不以原端截图为判据。Autustry 的地图、地形、建筑和页面均为本项目自有实现。

## 为什么先让菜单进入一张图

一次完整的进入和退出就能验证资源引用、业务状态和相机坐标是否一致。再用第二张地图验证同一套流程，特别是同坐标的不同对象。先实现全套编辑工具会提前确定地图写入格式、历史记录与撤销规则。先做一个官方战役关卡又会同时引入存档与关卡进度。普通地图路径对前两项都是有用的基础。

| 观察位置 | 调用及其后果 | 本轮处理 |
| --- | --- | --- |
| `ui/dialogs/MapPlayDialog.java:26–39,85–94` | 预览保留候选。确认后调用游戏控制器，关闭对话框 | 原有选图和取消仍有效。Auto 只允许在详情页提交该页候选 |
| [Control.java:396–426](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/core/Control.java#L396-L426) | 普通图入口重置逻辑、交给世界装载器、合并规则、启动逻辑。创建存档还取决于配置、合法性和试玩状态 | 用普通入口验证浏览会话。AGE 返回切换结果后 Auto 才关闭预览，失败保留退出路径。尚无持久化与对局 |
| `core/Control.java:428–587` | 战役入口还会处理旧存档、存档损坏、重新生成与建筑继承。新区域走 loadSector | 暂不链接战役或为两张图建立进度依赖 |
| [World.java:208–258,345–396](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/core/World.java#L345-L396) | 加载过程把格子构造同邻接关系和装载事件分开。图的可玩性还受规则、阵营和核心影响。无效地图可返回菜单 | AGE 预读分区。可选图解析失败不能污染可用分区。Autustry 负责对象和格子数据的一致性，未定义核心胜负规则 |
| `core/Logic.java:269–321` | 开始逻辑和重置各自负责会话状态与通知 | G3 不运行经济或战斗。退出清掉浏览态，菜单灯光仍属本次客户端 |
| `core/Renderer.java:122,152–227,304,522`，`graphics/BlockRenderer.java:94,522,667` | 世界变化触发绘制侧更新，缩放影响摄像机范围。地形与方块有独立处理入口 | AGE 使用原生方格地图、道具、相机和图集。地图预览不参与世界绘制 |
| `input/DesktopInput.java:238–300,481`，`ui/fragments/PlacementFragment.java:118–146,347–355` | 输入层区分移动相机与其他操作，世界坐标用于寻找可显示对象 | AGE 对可见范围和 UI 命中做坐标换算。Auto 按当前图和格子解释对象。改用点击保持选中，未实现原端悬停和建造 |
| `editor/MapEditor.java:41–63,308`，`editor/MapEditorDialog.java:374–395` | 编辑器用独立上下文打开地图，调整尺寸，试玩先保存。通常进入确认页，按住 Shift 时直接调用普通地图入口并标记试玩 | 当前同一数据源生成地图和对象目录。稳定后可加读写、校验、撤销与试玩往返测试 |

## 加载事件和界面确认的区别

| 时刻 | Java 入口与观察 | 对本轮接口的影响 |
| --- | --- | --- |
| 决定读取方式 | [World.java](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/core/World.java#L349-L396) 有自定义装载器的提前返回。普通文件交给带地图上下文的 SaveIO | 地图 ID、读取路径和业务路由分开。选图只传候选 ID，目录或包由 AGE 在启动时解析 |
| 解析与生成 | [SaveIO.java:147–185](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/io/SaveIO.java#L147-L185) 处理文件、备份、头和版本。[SaveVersion.java:295–398](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/io/SaveVersion.java#L295-L398) 在上下文中建立格子和物件，区分是否已经处于生成中 | 用现有 AGE 的 tilemap、tileset 和静态道具字段表达地图。未引入外部存档解析、备份恢复或新的地图序列化系统 |
| 装载事件 | World.java:208–237、613–674 中 FilterContext 收尾后交回通用流程。WorldLoadEndEvent 发出时邻接整理仍在后面。WorldLoadEvent 触发时本轮生成已结束，Control.java:140–159 和 Renderer.java:122–128 各自响应 | 内容可读、世界切换就绪、第一帧呈现分开验收。启动报告的 ready 只代表菜单已呈现，地图确认还需成功切换和实际画面 |
| 规则与失败 | Control.java:400–426 继续处理规则、试玩标识和开局。普通图可能因读取失败或规则检查被判无效并排队回菜单，创建存档也有额外条件 | 浏览阶段在请求结果返回后再更新页面。坏图停在详情页，保留撤销和换图。无阵营有效性判定、存档和规则运行期。时序存在明确差异 |

## G3 客户端调用和可观察状态

```mermaid
sequenceDiagram
    participant U as 选图页
    participant A as Auto 客户端
    participant E as AGE 分区与相机
    U->>A: Explore
    A->>E: 请求当前候选分区
    alt 地图未能装载或切换失败
        E-->>A: zone_failed
        A-->>U: 保留详情并显示原因
    else 已切换
        E-->>A: zone_entered 和当前分区
        A-->>U: 隐藏预览，显示世界信息栏
        U->>E: 移动、滚轮或点击
        E-->>A: 仅在世界命中时传回格坐标
        A->>E: 更新选框、名称和中心格
        U->>A: Back 或 Esc
        A->>E: 清理选择并请求主分区
        E-->>A: zone_entered
        A-->>U: 首页
    end
```

[入口测试](../../tests/client/world_probe.py)用同一中心格 (32,20) 验证不同地图的对象，缩放后核对全部 16 处地标。两次进入同图需像素相同。损坏对照只改一张图的一个 ID，另一张图必须还能进入。[实窗测试](../../tests/client/window_probe.py)以子窗口画面验证从启动到返回的全过程。

## 对照边界

G3 测试要分别证明地图已经进入、所选对象真实位于点击格、相机改变后仍能命中、失败仍能回到可用地图。不能仅凭菜单上出现地图名称判定成功。地图是 AGE 原生格式，未实现 Java 客户端、Arc 场景树或外部存档格式读取。
