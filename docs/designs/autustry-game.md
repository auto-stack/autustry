# Autustry 上层设计 · Auto 游戏代码

[双层总路线](../roadmaps/autustry.md) · [上层路线](../roadmaps/autustry-game.md) · [AGE 2D 设计](age-2d-runtime.md) · [接口清单](age-2d-rts.md)

**应用层决定游戏里发生什么。** 内容、规则、会话、玩家意图和界面状态归 Autustry。AGE 提供窗口、资源、脚本执行、输入、时间和绘制。两层通过 AGE 项目描述、脚本回调和可验证的数据交换协作。

下文的业务模块、数据示例和状态转换为设计提案。[boot.at](../../tests/age_boot/boot.at) 验证命令和整数状态，PLAN-006 的 READY 画面是测试地图。[目录样例](../../tests/catalog/README.md)验证内容选择与显示。[G2 菜单](../../tests/client/README.md)在 [PLAN-008](../reports/008-client-menu.md) 交付，已能完成显示设置与选图往返。[PLAN-009](../reports/009-browse-world.md) 支持浏览静态世界。生产系统和战斗仍在后续路线中。

## 如何读源码并划分责任

### 首版对应与后续重构

首版对可迁移的业务代码尽量保持模块、类型和函数一一对应。对照单位是一个有明确输入和可观察结果的函数。保留声明归属、参数顺序、返回值、状态读写、失败分支和调用顺序。名称可沿用时优先沿用。原有 G0–G3 和数据检查器仍按各自的验收范围标记，不将它们追认为源代码的等价实现。

每一批可迁移源码都要在模块报告中保留下列对照。仅有参考资料的模块可以先记录观察结论，待获得实际源材料和验证条件后再进入实现。

| 对照项 | 提交时记录 | 可接受的差异 |
| --- | --- | --- |
| 源和目标 | 源版本、模块、类型、含参数的函数签名及目标 Auto 路径与符号 | 重载或关键字冲突时记录确定的改名规则 |
| 状态和时序 | 初始状态、调用前后值、事件顺序、失败后的可见状态 | 对象身份、别名、生命周期和数值精度变化必须有可区分的测试 |
| 生成结果 | 声明来源、编译期读入的信息、生成或选中的符号、调用方 | 分开记录编译期求值、选择已有声明和新声明生成 |
| 引擎边界 | AGE 的实际入口、参数和单位、可见副作用 | 已有接口优先直接调用。需要适配时保留最小转换并实测 |
| 偏离与验收 | 一对多、多对一、未支持、仅观察的原因，各自的样本和复验命令 | 没有证据时保持未验证。统计覆盖率时将未迁移项保留在总数中 |

首版只处理正确性、语言差异和真实宿主边界所需的调整。首版行为对照通过后再单独立项做 Auto 风格的命名、拆分、合并和数据布局优化，沿用同一套可观察结果。每次重构后重复对照，保留原符号到新位置的索引。

### 代码生成的归属

**[PLAN-011 交付证据](../reports/011-cte-boundaries.md)** [自有记录对照](../reports/cte-evidence.md)保留 Reading、signature、offset、code 和入口的数值行为。首版可以显式声明返回标量的函数，以编译期表达式消费受限字段事实。条件分支选择已写出的名字。诊断验收包括类型不可见、同名冲突、缺少权限及错误结果类型。冷、热执行和普通调用分别核对，先有缓存也要重新验证能力。该轮保留动态命名及任意字段枚举问题。

**[PLAN-012 记录生成](../reports/cte-records.md)** 在普通 Auto 单文件入口，编译器从具体记录中依次读取所有字段，按模板形成标识符，每轮新建独立记录。后一轮可读取前一轮的实际产物。该步骤归 auto-lang，早于标量 CTE。Autustry 持有输入记录、命名规则和调用点，沿用首版的类型和函数名。中间类型与末轮类型都应通过构造、成员读写规则和结果对照。跨文件声明与合成方法在下一轮单独验证。

**[PLAN-013 的方法与跨文件生成](../reports/cte-methods.md)** 编译器可用具体字段生成只读实例方法，并按显式类型导入依赖继续生成记录。应用定义输入记录、输出名和调用语义。auto-lang 负责声明、符号绑定、源位置、类型检查和预算，AGE 2D 不承担代码生成。对比[注解处理器的三阶段](../reports/java-method-rounds.md)时须分别记录生成声明、生成访问方法和组合既有方法体的证据。013 的范围为前两项。

**[PLAN-014 的方法体重写与写入](../reports/cte-bodies.md)** 应用可以指定需要投影的实例方法，在可写字段上声明 setter，并为多条直接写入指定先后顺序。auto-lang 负责权限、字段与参数重绑定、重名和预算检查。只读方法限单条整数返回表达式。跨组件优先级、局部变量、提前退出和多种后端须另验。[Java 生成物核对](../reports/java-outputs.md)区分类型与查找代码、持久化元数据、图集图片及索引。资源构建工具负责打包，AGE 负责运行时资源和绘制。仅完成编译器验证不能证明宿主已经接入。

**[PLAN-015 的跨组件方法](../reports/cte-components.md)** 应用按[原处理器的选择规则](../reports/java-component-order.md)记录方法对应关系、共享布局、优先级、替换标记和直接依赖。auto-lang 根据真实导入身份检查候选、计算去重依赖、合并或选取实现，并隔离局部变量。无值提前退出保留已写入的状态并继续下一组件。有返回值时只保留唯一胜者。AGE 不参与编译期选择。本次验证只涵盖显式组件与受限控制流。接口发现、字段归属和生命周期插入须另行验证。

**[PLAN-016 的自动实体生成](../reports/cte-entities.md)** 应用给出根、组件声明、作为链接的类型字段、借用的字段名和方法优先级。auto-lang 在包绑定时沿真实类型符号发现可达组件，自动加入同包基础组件，核查每个字段的唯一所有者。合成类型只存放拥有的数据字段。所有原名方法组共用同一布局和 015 的裁决规则。生成结果可以直接实例化，也可以继续参与跨文件投影。[与 Java 的差异](../reports/java-entity-generation.md)包括类型链接的表示和扁平字段布局。AGE 不参与依赖发现，该阶段仅生成单个类型。

**[PLAN-017 的实体注册与调度](../reports/cte-registry.md)** 应用以稳定主键维护编号，保留退役项，每批新增项按 ASCII 顺序从历史最大值后连续追加。锁文件与注册声明同步维护，用离线工具相对上版校验。auto-lang 在实体生成后按导入身份绑定注册项，生成按名称或编号查询、按值创建、入组、更新和移除方法。应用管理器分配单调递增的实例票号，另行管理可复用位置。类型 ID、实例票号与位置互相独立。样例以三位置容器验证[处理器和运行时边界](../reports/java-entity-registry.md)。AGE 不参与生成。该阶段尚未验证多组与回收。

**[PLAN-018 的分组、池和帧调度](../reports/entity-scheduler.md)** 从 017 提供的静态类型 ID 显式分组。World 用总表和两个互斥子组保存位置，尾项补位分别修正反向索引。票号随位置复用递增，代际耗尽时永久退役。begin 回收上一轮的待归还位置。advance 按组和批次推进，tick 运行整轮。帧中排队的移除在帧末统一提交，清空经过移除钩子。与[原有即时变更](../reports/java-entity-scheduler.md)的差异在于遍历时成员固定。应用负责存储、组策略与阶段顺序。语言和 AGE 接口沿用既有行为。仅测量宿主显式设置较大预算。宿主帧循环、空间索引和序列化仍待验证。

编译期优先用 Auto 自身能力。先以自有的小型类型验证元数据、条件声明、实例化和诊断。字段计数正确无法证明能够任意遍历字段或构造标识符。需要新的通用语法、元数据查询或编译服务时，在 auto-lang 给出最小失败和正例。窗口、资源、绘制、声音、输入、时间调度等通用运行能力由 [AGE 管理](age-2d-runtime.md)。Autustry 定义业务约束和调用关系。构建期工具产生的数据和编译器产生的声明分别验收。

静态调研版本为 Mindustry `40da0047a1b78bd11d384ca5ea82e5722b84e0b5`。以下路径相对 `core/src/mindustry/`。先追踪一次调用会改变谁的状态，再决定哪些行为属于 Auto。原端执行结果、原版 UI 对照和资源授权清单仍需分别取证。已有观察见[桌面客户端走读](../reports/java-client-lifecycle.md)。

| 观察位置与问题 | Autustry 的决策 | 交由 AGE 的机制 |
| --- | --- | --- |
| `ClientLauncher.setup/update`，模块何时可以工作 | 确认必需内容、选择客户端首个可交互状态 | 载入项目、设备准备、首帧、退出 |
| `core/ContentLoader.init/load`，内容定义与图像何时就绪 | 内容标识、依赖检查、图标选择、缺失策略 | 文件源、解码、纹理页与像素区域 |
| `core/GameState`、`core/UI.init`，菜单与世界何时可见 | 当前页面、弹窗、是否允许世界操作 | 布局、焦点、文本输入、命中与绘制 |
| `core/Control.playMap`、`core/World.loadMap`、`core/Logic.play`，什么算开局 | 关卡选择、规则校验、创建和提交会话 | 地图解析、场景实例、坐标、资源生命周期 |
| `input/InputHandler`、`world/Build`，指针意图与规则谁裁决 | 工具、朝向、建造或拆除的请求与最终裁决 | 指针捕获、拖动、相机、屏幕到格子转换 |
| `core/Logic.update`、`core/Renderer.draw`，谁推进时间 | 权威状态变化与可见结果 | 时钟、批绘、裁剪、插值 |

同一源文件可能横跨两列。记录行为时保留源版本、入口、调用条件、输入、输出、时间单位和失败路径。名称相近的 API 先做对照实验。仅签名不同就在调用边界转换一次，只有通用能力的实测缺口才提交给引擎层。

## 运行流程与状态

```text
正常流程    AGE 加载与首帧 → 客户端检查内容 → 菜单 → 准备关卡 → 游玩 ⇄ 暂停
内容错误    必需项检查失败 → 报告缺失项并阻止启用
关卡取消    取消或校验失败 → 丢弃候选会话 → 返回菜单
结束一局    游玩或暂停 → 结束会话 → 清理输入和选择 → 返回菜单
```

| 生命周期 | 上层可写状态 | 进入与离开的条件 |
| --- | --- | --- |
| 宿主启动 | 尚无可操作的游戏世界 | 启动报告的 `ready` 只表示项目帧已成功呈现。脚本初始化可能更早发生，不在初始化回调开局 |
| 客户端准备 | 语言、设置、只读内容目录 | 先验证内容引用，再允许进入业务菜单。项目解析失败时由宿主退出，不能假设 Auto 一定有机会显示错误页 |
| 菜单 | 当前页面、焦点归属、待选地图、规则草稿 | 允许切换页面和取消。没有活跃局，不接受世界命令，不累积经济时间 |
| 准备关卡 | 临时地图和候选会话 | 验证通过后一次发布。失败或取消丢弃候选，恢复原页面，避免重复提交 |
| 游玩 | 当前会话的权威模型 | 只有这里接受改变世界的意图。每次处理命令后发布同一版本的资源、设施和单位状态 |
| 暂停与退出 | 暂停原因、弹窗、返回目标 | 暂停期间可操作菜单。单机恢复不补算暂停时间。返回菜单时废弃旧会话的输入、选择和待显示事件 |

这里的“没有活跃局”是业务约束。当前 AGE 项目仍需要地图、相机和玩家。可先用最小背景场景验证菜单，不得让占位场景产生库存、任务或存档。G3 已验证在同一窗口切换预载分区。省去背景世界仍待验证。诊断 JSON 仅用于观测，应用运行时不轮询该文件。

## G2 桌面客户端

[源码对照](../reports/java-menu-lifecycle.md)记录菜单分派、对话框、地图选择和正式开局的职责。[生成器](../../client/build.py)写入 AGE 声明、七页自有图像和 G1 访问器。[Auto 页面控制](../../client/menu.at)在 ready 设置会话默认值，在 UI 回调中执行动作。界面只保留一个客户端节点，构建时图像、标题及控件位置取自静态声明。

| 当前页 | 动作 | 可见结果和状态 |
| --- | --- | --- |
| home | browse / settings | 打开 maps 或 settings，原页失去焦点和点击权 |
| settings | cycle | `lighting` 在 Dawn、Night 间切换。同步更新各页背景和设置文字。返回不丢失偏好，重新启动恢复默认 |
| maps | select.mesa / select.delta | 通过 G1 数据确定预览。非地图项和未绑定预览不能进入详情 |
| detail | back 或 key_esc | 清除临时 `candidate`，回到地图列表。键鼠命中只作用于最上层，未确认任何世界切换 |
| maps、settings | back 或 key_esc | 返回 home。在首页按 Esc 不改变会话 |

普通节点以 `kv.page` 分派事件。即使手动投递隐藏页的动作，当前页不接受也不会执行。地图预览与名称都能点击。界面坐标以 960×540 为基准，按比例缩放。800×600 实测保留上下边距，点击按同一逻辑视口换算。

背景项目含一个用于 AGE 的地块和屏外静止玩家。常规会话执行 120 次宿主更新，背景时钟从 06:00 到 06:02。G2 没有创建对局或注册经济回调，库存、交易、模拟天数和固定步不变。G3 使用单独的浏览状态，尚无模拟时钟。视口测试、遮挡反例及诊断说明见[验收方法](../../tests/client/README.md)。

## 内容与图集的交接

先用自有数据验证以下四类记录。名称是说明用的逻辑字段，可在导出时生成 AGE 已支持的声明。不要预设固定步脚本能够直接读 JSON。

| 记录 | 示例 | 检查时机 |
| --- | --- | --- |
| 内容定义 | `item.ore`、显示文本键、图标键、是否必需 | 注册时拒绝同类型重名，绑定时报告不存在的引用 |
| 区域 | `icon.ore` → 页 `second`，矩形 `[1,1,2,1]` | 矩形为源页像素，宽高为正且不越界。裁边偏移、原尺寸、旋转另记，未知信息不静默丢弃 |
| 页面 | `second` → `page.png`，4×2，文件摘要 | 导出前合并地图、额外图集及分区声明。一个 ID 只能对应一个确定的来源、尺寸和摘要 |
| 业务选择 | 必需图标缺失阻止对应内容启用，可选图标可指向明确的占位区域 | 给出原键、尝试过的回退及最终选择。拒绝循环与无效占位项 |

**冲突规则提案**　同一来源的重复声明在导出前合并为唯一条目。一个 ID 指向不同路径、尺寸或摘要时，报出两处声明位置并终止此次导出。游戏层不依赖加载顺序。引擎当前对图块集内部和额外图集重名的处理不同，见[双页实测](../reports/age-atlas-probe.md)。

同一个资源可被多个内容引用。业务持有稳定的内容 ID，视图读取区域键，设备资源由 AGE 管理。页面重新打包只能改变绑定，不应改变存档中的内容引用。PCK 是交付文件集合，区域索引由内容构建过程产生。运行时目录单独列出，创作原图和调试产物不能随目录递归进入发布包。

### G1 样例中已验证的约定

[导出入口](../../tools/catalog.py)读取主清单以及 `page_files` 指定的页面清单。检查文件路径、声明和 PNG 字节、尺寸、标识符、矩形与引用图。PNG 限静态非隔行 RGB8 或 RGBA8。导出前还会验证关键块、各块 CRC 与压缩数据的结束位置和像素行长度，防止只读出首帧或部分像素就发布索引。页面同名时只接受来源、尺寸和摘要一致的声明。冲突包含两个声明位置。别名与内容共用名称空间，回退仅指向内容。必需图标缺失、回退成环、矩形越界及未支持的元数据均拒绝。写入临时文件并替换同目录的目标 JSON，失败时旧目录文件可读。原子边界仅为这一份索引，未承诺热替换项目或图像。

[数据投影](../../tools/catalog_auto.py)生成 Auto 可查询的符号表，保留别名边、缺失的可选图标键与回退目标。[选择控制器](../../examples/catalog/selection.at)在 ready 或按钮事件里决定实际选择，遍历次数受目录大小约束。`request` 记录原请求，`selected` 是最终内容 ID，`route` 记录直接命中、别名或回退。发出 refresh 后，另一个回调重新读取已提交 ID 并更新 `shown`、控件纹理和场景精灵。去掉这个回调仍可改变选择，画面不再跟随。

[可复现实验](../../tests/catalog/README.md)覆盖两个稳定内容、一个可选内容与两级别名。调换页面、把区域搬到另一页和另一处像素都不改变选择。仅给可选图标补上区域时，同一点击改为直接命中原内容。本例将小目录编成线性查询函数。大规模内容、语言包、运行中重载和通用交互菜单未验证。

## 游戏模块及读写边界

下列模块是职责划分，具体 Auto 文件布局待脚本宿主实验确定。每个可变事实仅有一个写入方。

| 模块 | 拥有的事实 | 输入与可观察结果 | 必须保持的条件 |
| --- | --- | --- | --- |
| 客户端与页面 | 语言、设置、页面栈、退出目标 | 导航动作 → 可见视图与焦点 | 确认或取消一次只生效一次 |
| 内容与关卡 | 稳定 ID、可用条件、规则版本、初始布局 | 内容定义与选项 → 可用目录、开局参数或具体错误 | 显示名、页号不能充当存档 ID |
| 世界与建造 | 地块占用、设施实例、朝向、设施所属队伍、建造任务 | 工具意图 → 预览、拒绝原因、已提交变化 | 预览不扣费。提交时重查占用和库存，失败不留下局部修改 |
| 仓储与生产 | 物料数量、容量、在途货物、生产进度 | 采集、转移、消耗 → 库存变化和阻塞原因 | 容量非负，物料可对账，同一货物只有一个归属 |
| 单位与战斗 | 单位所属队伍、命令、目标、生命值和结算结果 | 选择和指令 → 行动结果、伤害与移除事件 | 目标失效要有确定结果，纯视觉效果不裁决伤害 |
| HUD 与表现 | 选择、提示、筛选和局部动画状态 | 只读会话数据 → 文本、图标和高亮 | 可见数字来自已提交状态。关闭界面不改世界 |
| 持久化 | 业务版本、地图标识、规则、持久对象和随机状态 | 已提交的会话 → 存档 → 新会话 | 校验成功后才替换当前局。设备句柄、焦点和缓存不入档 |

### 一次建造请求如何跨层

1. AGE 将输入交给有焦点的控件。界面消费的点击不可再次进入世界操作。世界输入得到的是地图格坐标。
2. Autustry 按当前工具生成预览。格子占用、资源不足或目标不可用由业务给出原因，提示文字由界面本地化。
3. 确认后把意图交给会话。若两条请求争用同一格或最后一份库存，以权威处理顺序重新裁决，不能依赖预览时的结果。
4. 成功时一并发布地块和库存变化。HUD、地图和提示读取相同版本。拒绝时保持世界不变，并能从记录定位原请求。

这是拟验证的数据流。AGE 的 `fixed_v1` 目前只有受限的整数状态接口，尚未验证将完整世界模型、列表和界面读模型接入该模式的成本。先比较常规节点和固定步可表达的行为，再选择单一的规则执行路径。不得让两个宿主同时写同一份业务数据。

## G3 浏览会话

从[普通地图的调用链](../reports/java-world-lifecycle.md)抽出四个职责。Auto 持有页面和选择，AGE 持有已生效的分区及其投影。静态目录只在构建时生成，运行时从包内取图和执行 Auto。完整操作见[验收方法](../../tests/client/README.md)。

| 职责 | 实现 | 保持的约束 |
| --- | --- | --- |
| 候选与进入 | [menu.at](../../client/menu.at) 的 route 只从 detail 请求当前候选。每次只发出一次 try_warp_zone | 预览不换图。成功信号到达后从当前 zone 确定名称并显示 HUD。失败保留候选和取消入口，返回可另选好图 |
| 世界展开 | [world.py](../../client/world.py) 的 SITES 和 terrain_grid 生成 64×40 格的两份地图及静态对象。每格 0.5 世界单位 | 每图 8 处对象。首站中心在格 (32,20)，换算到世界为 (16.25,10.25)。同一主题、地表、边缘组合和装饰变体共享图块。道路和矿点仅展示 |
| 选择与显示 | [Auto](../../client/menu.at) 的 inspect 读取当前区和 tile_click，调用由同一份站点表生成的查找函数，返回名称、用途和中心格 | 每个对象覆盖 3×3 格，导出时拒绝越界、重叠和非法名称。选框是世界内道具，信息栏在屏幕空间。点击空格或 Clear 同时移除两者。按站点拆分函数以控制 Auto 编译成本 |
| 退出与重入 | 退出时清理标记并请求 main，收到确认后显示首页。下次进入使用地图出生点和基准镜头 | 菜单光照保留。地形、镜头、候选、选择和拖动均有复位验证。照明只影响菜单，预览为示意图 |

G4 将在一张地图上验证格子占用、资源扣减、建造与拆除。换另一张图使用相同的规则和输入。站点表为静态浏览服务，后续动态设施需要由唯一的会话模型管理，避免运行中维护两套占用索引。

## PLAN-010 源数据检查

[PLAN-010 交付证据](../reports/010-msav-inspection.md)

以 [The Onset 的战役入口](../reports/onset-lifecycle.md)为主线，用 Aegis 排除把单个文件的尺寸、段长或内容编号写死的实现。两份输入都来自 Mindustry `40da0047`。检查器独立于 G3，不向菜单注册地图，也不启动对局。

### SD-01 文件、对象与画面的边界

| 核查对象 | 可回答的问题 | 结论止于何处 |
| --- | --- | --- |
| [MSAV v11 文件](../reports/msav-v11.md) | 单个 zlib 流能否完整解压，文件头、版本、段长、宽高和内容引用是否一致 | 按 meta、content、patches、map、entities、markers、custom 顺序读取。最后三段只核对边界，补丁不执行 |
| 存储统计 | 按文件内的 block 名称表解出地表、覆盖层与方块的计数。每层含 air 的总数都应等于宽乘高 | 分开累计建筑占格与中心标记。The Onset 的 1,044 格与 743 个中心分别反映两种标记，不能据此推算存活建筑 |
| 运行期对象 | Java 如何解析旧名、创建建筑、应用生成器与规则 | 由源端调用链和运行观测另证。检查器跳过建筑正文，不推断最终队伍、状态或位置 |
| 原版画面 | 哪些图集区域在特定帧实际可见 | [资源候选](../reports/java-sprite-binding.md)与原版运行观察分别记录。名称命中率不能推导画面一致性 |

[检查工具](../../tools/msav_inspect.py)限定压缩输入 2 MiB、解压数据 8 MiB、单轴 8,192、总格数 1,048,576。元数据和地图段的宽高必须相同。按连续记录累计次数，不保留格序。版本不符、超预算、段截断、引用越界、覆盖不全或多余数据均停止读取。命令失败时返回 2，标准输出不发布部分统计，也不改读其他文件。成功结果不含坐标、布局、建筑载荷或图像。

### SD-03 独立统计视图

[构建器](../../examples/inspection/build.py)只接收两个已知样本。先比对元数据名称、三层总数和素材分类之和，再生成视图。地表榜单最多五项，名称只允许长度 1–24 的英文字母、数字、下划线和连字符。进入脚本的摘要另做字符和长度检查，任意元数据不能拼入 Auto 命令。任一输入失败就停止生成。

[Auto 脚本](../../examples/inspection/viewer.at)在 `on_ready` 选择 The Onset 的 Layers 页。`on_ui_action` 根据已提交的样本和页签更新选择，切换样本保留页签，切换 Layers、Regions、Sprites 保留样本，Esc 回到当前样本的 Layers。重复选择保持原状态。通过 `kv_set` 和 `ui_show` 同步摘要、选中标记和唯一可见的详情面板。

[独立运行验收](../../examples/inspection/README.md)要求目录和 PCK 在没有原仓库的环境下都能切换六种组合，显示相同的统计。项目只带界面、脚本及宿主所需的透明占位场景，不含源地图或原素材。核查用的 `metrics.json` 放在项目目录外，运行期无须读取。

## SD-01 · 本机 MSAV 空间检查

[首图浏览器](../../examples/survey/README.md)沿用 PLAN-010 的读取限制和失败判据。`inspect_map` 仍只返回统计，`load_grid` 额外保留按 `y × width + x` 排列的三层编号、建筑占位与中心标志。文件摘要与格序来自同一份有界输入。输入名称不进入脚本。

制图时用 `height - 1 - y` 转换到 AGE 行号，世界单位为一个源格。每 64 × 64 格对应一个 AGE 方格，图块 512 × 512 像素，每 4 × 4 块共用一页，尾块补齐。相机边界、点击读数和统计只计原始范围。初始相机按文件格序选指定队的首个核心。The Onset 和 Aegis 的默认玩家队号为 1。只对具有足够头部字节的核心中心读取队号，缺失时不猜测，找不到匹配核心则取图心。若 core-bastion 的 16 个占位完整，主视图的标记和相机对准占地中心，全图保持源格定位。否则按参考格中心标记。

窗口、分阶段加载和指针相机复用 AGE。Auto 接收分区点击并显示原文件坐标和计数，全图为模态页。选框用四条窄边，适应既有动态对象的固定 16 × 16 采样区域。此入口只作文件检查，独立于 G3 默认菜单和运行时实体管理。

### 后续资源与图层验证建议

**SD-01 · 资源入口。** 019 空间检查保留自定义符号和分区图。020 增加[独立绑定检查](../../examples/atlas/README.md)，从文件名候选推进到主备 AATLS 的页、矩形和像素摘要。固定样本取玩家核心周围 36 × 22 个完整格子。每个非空内容保留所在层、样例坐标和占格数。以 [Java 字段表](../reports/java-atlas-loading.md)确定变体数量、共享边缘和附加角色。原图命中和打包区域命中分开记录。整套切换与同包字段回退分开处理。场景分层合成尚未实施。

AATLS 读取保留原序和重复计数，查找取末项。同名原图保留命中数，不擅自确定来源。非法页、坏矩形和未知内容阻止导出。可选区域缺失时保留样例坐标，Auto 返回未绑定状态或采用明确的备用字段。文件检查不执行地图规则。

1. **内容绑定。** 由 Autustry 将格子中的内容名称映射到一个或多个区域，保留图集页、裁切矩形、原点、占地和用途。对缺图、矩形越界和同名歧义分别计数，给出对应的格子位置。检查模式保留现有符号作为对照。
2. **图层绘制。** 从小片样本开始，先测地面与矿物覆盖，再叠加岩壁、阴影和独立建筑。Autustry 决定每格使用哪个区域、朝向和层次。复用 AGE 的方格图层、精灵、透明混合和相机。需要顺序的透明对象分层，避免同层纹理排序改变遮挡。
3. **验收。** 在相同视点分别显示各层与合成画面，逐格检查锚点、接缝、遮挡、空格和缺图。只有样本能稳定显示现有接口无法表达的效果，才单独评估 AGE 扩展。独立记录文件层与运行时变化。

**SD-01 · PLAN-021 分层地形渲染验证入口。** [terrain 验证工程](../../examples/terrain/README.md)沿用 The Onset 玩家核心 36×22 格坐标窗口（文件 X 259–294、Y 97–118；参考格 `(276, 107)` ↔ AGE 视觉中心 `(277, 404)`），使用 **100% 原创程序生成 RGBA8 测试纹理**打包为 4096×4096 双页主包和 2048×2048 双页备包，零原版图像字节入库或进入项目。`rules.py` 按经 `TerrainOracle.java`（Arc `2f367c89`）逐格核对的 `RandomXS128` 确定性规则生成 7 组逻辑渲染层（`floor`、`edges`、`vents`、`shadows`、`walls`、`overlays`、`buildings`，共 12 个有序 `TileLayerV2` 子层，避免同格覆盖与同层按图集重排破坏透明叠放顺序）。`terrain.at` 持有包选择（`client_atlas(limit)`）、7 组图层布尔状态与点格查询，通过 `set_layer_visible` 和 `try_warp_zone` 驱动 AGE 宿主；切包后在 `on_signal:zone_entered` 中同步恢复图层开关状态。对照详见 [Java 分层地形走读](../reports/java-terrain-rendering.md)。

**SD-01 · PLAN-022 原版 GPL-3.0 素材导入与默认渲染契约。** 按本仓继承自 Mindustry 的 `GPL-3.0` 授权，将 Mindustry `40da0047` 已编译主 4096 / 备 2048 图集与 `onset.msav` 原样导入 `assets/` 并于 [assets/ATTRIBUTION.md](../../assets/ATTRIBUTION.md) 登记完整 SHA-256。`examples/terrain/build.py` 默认以 `--mode mindustry` 读取仓内 `assets/`，直接通过 `tools/aatls.py` 绑定真实 `AATLS` 区域（`tile_px: 32`）：`*-edge`（96×96）按 3×3 切分（`col = 1 - dx`、`row = 1 + dy`），`*-large`（64×64）按 2×2 切分（`qx = x % 2`、`qy = 1 - y % 2`），`yellow-stone-vent1/2` 按 96×96、`core-bastion` 与 `core-bastion-team-sharded` 按 128×128（静止核心不发射落地推进器，`bldg_thruster1/2` 置空），阴影层使用与 `BlockRenderer.drawShadows` 一致的 1152×704 双线性滤波 `shadow_map.png`（含 1 格边界填充、`alpha = 0.71`）。主包仅拷入实际引用的 `sprites.png`（4096×4096）+ `sprites2.png`（2048×2048）并开启 `max_atlas_edge: 4096`；备包仅拷入 `fallback/sprites3.png` + `fallback/sprites5.png` 并保持默认 2048。原创测试纹理路径保留为 `--mode synthetic` 供诊断对照。

**SD-01 · PLAN-023 Stage A · The Onset 512×512 全图完整静态渲染。** [onset 验证工程](../../examples/onset/README.md)复用 `tools/msav_inspect.py` 新增的 `Grid.building_meta`（`index -> (rot & 0x7F, team)`，保留既有 `core_teams`）与 `assets/` 中 Mindustry `40da0047` GPL-3.0 原始图集，完整绘制第一关全部 **512×512（262,144 格）**：**15 种地表**（按 `Blocks.java` 注册顺序 `blendId = 0..10` 混合边缘，共 `75,041` 处边缘叠加、`68` 座 3×3 喷口）、**2 种矿石覆盖层**（`ore-tungsten` `549` 格、`ore-wall-beryllium` `125` 格）、**8 种静态墙**（`247,532` 格，含 `115,316` 格 2×2 `-large` 拆分）、**2 种高耸水晶**（`14` 处本体与阴影）、**16 类预设建筑 / 743 个建筑中心**（含 3 座 `core-bastion`：玩家 Sharded `(276, 107)` ↔ AGE `(277, 404)` 与 2 座敌方 Malis `(287, 197)` ↔ `(288, 314)`、`(293, 288)` ↔ `(294, 223)`；两座 Malis 核心位于 `core-zone` 地表之上）。阴影与暗化层生成 2048×2048 双线性 `shadow_map.png`（`alpha = 0.71`）与 `dark_map.png`（`World.getWallDarkness`、`darkRadius = 4`），并按 `TileMapV2` 的 `16×16` 分块切分为 `64×64` px 子矩形瓦片（仅输出非空分块），避免单张整图放在 `(0, 0)` 被分块裁剪跳过。`onset.at` 提供 8 组图层开关、3 个基地书签（`camera_focus`）与 `Main 4096` / `Fallback 2048` 切包状态保留。

**SD-01 · PLAN-024 Stage B · 玩家飞船 `evoke`、操控与双联等离子射击。** [onset_play 验证工程](../../examples/onset_play/README.md)在完整 512×512 The Onset 地图上绑定原版 `evoke`、`evoke-cell`（Sharded 金黄）、`circle-shadow` 与 `bullet` / `bullet-back` 区域（主包 4096 与备包 2048 均齐备），通过 `typed_ffi` `Script3` 控制器 `onset_play.at` 实现 WASD/方向键全向飞行（`9.0` 格/秒）、360° 光标/速度向量平滑旋转（`atan2(dy, dx) + pi/2`）、12 发预生成对象池双联翼尖等离子射击（左键点击 / `X`，纯 `f32` `node2d.set_pos` / `set_rot` / `set_vel` / `set_visible` 复用槽位）、`Follow Ship [F]` / 自由侦察模式（`Malis Base 1/2`、`Esc` 回核心并恢复跟随）与主备切包重建飞船。

**SD-01 · PLAN-025 Stage C · 建造、采集、导管运输与发电入库。** 在不改动底层 `auto-ui` / `auto-lang`、直接复用 PLAN-024 预建 `age-2d-window.exe` 的前提下，扩展 [onset_play 验证工程](../../examples/onset_play/README.md)：保留左侧导航栏全部坐标不变以兼容 Stage B，新增顶部核心资源栏（`Be` / `Gr` / `Pwr` / `Mined` / `Bores` / `Ducts`，初态 `Beryllium 150`、`Graphite 50`）与右侧建造工具栏（`[1] Fly / Fire`、`[2] Duct (1)`、`[3] Bore (40)`、`[4] Turbine (60)`、`[5] Wall (6)`、`[6] Deconstruct`、`Rotate [R]`）。主备 4096/2048 包共绑定 14 个原版 AATLS 区域（保留 Stage B 5 项 + 新增 9 项 Stage C 区域）；`build.py` 从 `onset.msav` 自动压缩生成起始盆地（`x=255..305, y=385..420`）的 `map_tile_kind(tx, ty)`。`onset_play.at` 采用直接整数 ID `state.*` 桶（`900000+s` 钻头、`910000+s` 涡轮、`920000+s` 导管、`930000+s` 物品、`940000+s` 墙、`950000+t` 虚影、`1000000+tx*1024+ty` O(1) 格→导管索引）、`zone_gen` 懒生成对象池与单精灵不透明 `duct-top-0` 渲染，实现绿/红网格吸附虚影预览、墙矿激光开采（`plasma-bore` 面向 `ore-wall-beryllium`）、旋转导管链平滑运送 `item-beryllium` 入库 `core-bastion` 实时增数、`turbine-condenser` 地热 `3×3` 喷口发电（`+60`、旋转转子并使钻头 2× 加速）、含多格建筑子格命中的全额拆除退款及主备 `4096 ↔ 2048` 切包状态保留。

**SD-01 · PLAN-026 Stage D · 物流、光束电网、硅冶炼生产链与飞船采矿。** 在零改动 `auto-ui` / `auto-lang` 的前提下，扩展 [onset_play 验证工程](../../examples/onset_play/README.md) 至 **28 个原版 AATLS 区域**并扩大 `onset.msav` 生成盆地至 `(245..305, 385..430)`（新增 `5=graphitic-wall` 编码）；新增 `beam-node` 四向正交 10 格光束电网（不动点连通性传播，绘制 `laser` 连线，驱动 `plasma-bore` 2× 加速与 `silicon-arc-furnace` 通电门控）、`duct-router` 轮询分流器、`duct-bridge` 跨墙传送桥（2–4 格直连与桥跨贴图）、`cliff-crusher` 碎岩机产砂（`10 Be`）、`plasma-bore` 采石墨与 `silicon-arc-furnace` 电弧炉炼硅（`20 Be`，`1 Gr + 1 Sand -> 1 Silicon`，未通电拒炼）；同步接入 `Q/E/R` 双向旋转、右键拆除/取消工具与 `evoke` `Mine Beam [M]` 采矿激光（直采 `ore-wall-beryllium` / `graphitic-wall` 入核心）。全部 5 类新增建筑、桥梁跨段、电网连线与 4 类物品（`beryllium`/`graphite`/`sand`/`silicon`）均支持 `4096 ↔ 2048` 切包完整重建。

**SD-01 · PLAN-027 Stage E · 单位制造、RTS 指挥、炮塔攻防与第一关通关胜利。** 在零改动 `auto-ui` / `auto-lang` 的前提下，扩展 [onset_play 验证工程](../../examples/onset_play/README.md) 至 **43 个原版 AATLS 区域**（新增 `tank-fabricator`/`tank-fabricator-top`、`stell`/`stell-cell`/`stell-treads`/`stell-weapon`、`breach`/`breach-heat`/`reinforced-block-3`、`shell`/`missile`、`rubble-4-0`/`scorch-1-0`、`block-select`/`circle`），保留 Stage B/C/D 全部四边 HUD 坐标不变并在顶部追加 `combat_bar` `(240, 54, 800, 50)` 与下居中 `victory_bar` `(320, 480, 640, 88)`。`onset_play.at` 新增 3×3 `tank-fabricator`（`30 Be`，`pt=6` 接入既有电网，未通电拒造 `fabBlocked=1`；通电后消耗 `10 Be + 10 Si` 生产复合贴图友军 `stell` 坦克）、RTS 选队与移动/进攻指挥（`Select Stell [G]`、`circle` 选框光环、`Assault Malis` 集结进攻）、3×3 `breach` 重炮塔（`25 Be`，自动索敌发射 `shell` 弹丸与 `breach-heat` 炮管发热，无目标不误射）、玩家 `evoke` 等离子伤害与 Malis 守卫红色 `missile` 反击，以及两座敌方 Malis 核心（`(288,314)` 与 `(294,223)`）摧毁弹坑废墟与 **`VICTORY — THE ONSET CAPTURED!`** 胜利判定；全部新增战斗实体与胜利横幅均支持 `4096 ↔ 2048` 切包完整重建。

**SD-01 · PLAN-030 Stage H · 战争迷雾、实时小地图、网格寻路避障与拉框 RTS 指挥。** 在零改动 `auto-ui` / `auto-lang` 的前提下，扩展 [onset_play 验证工程](../../examples/onset_play/README.md) 新增 `4×4` `fog` `TileLayerV2`（`pass: "canopy"`, `order: 95`）与 `"__fog_unseen"` 遮罩瓦片（开局预揭开核心盆地半径 `24`，随 `evoke` / `stell` / 新建建筑通过 `set_tile` 动态揭雾，支持 `Fog` 开关与切包揭雾重放）、AGE `Minimap2dConfig` + 半透明烘焙 `minimap_onset.png` 实时小地图（支持 `Map` 开关）、由 `onset.msav` 导出的全峡谷通行图与受界 `32×32` Grid BFS 绕障寻路（青色拐点、不可达负例 `pathBlocked`，并关闭 PLAN-029 `N-02`）及 `Box Sel [B]` 两角拉框子集多选与定向移动。

**SD-01 · PLAN-031 Stage I · CTE 实体注册/分组调度、原版 MLog 目标、`evoke` 建造光束与 G7/E5 会话存读档。** 在零改动 `auto-ui` / `auto-lang` 的前提下，扩展 [onset_play 验证工程](../../examples/onset_play/README.md) 引入对齐 PLAN-017/018 的单调票号实体注册表与四组调度器（`economy` / `combat` / `mlog_world` / `fx`，覆盖 11 类玩家建筑与 `stell`，槽位回收 `cteReused`、过期票号守卫；多文件编译期生成仍保持在独立 `ac-av` 管线）、提取 `onset.msav` 内 4 段真实 zlib 压缩 MLog 脚本（`breachAmmo` / `defStart` / `defDone` / `openMap`）驱动 5 步关卡目标与 `defStart` 突袭兵、金色 Sharded `evoke_build_beam` 建造光束，以及基于 AGE `kv_save` / `kv_load` + `emit_signal:post_load` 的 G7/E5 跨进程落盘存读档（含 `No Save Found` 负例保护）；同时通过显式 `min_size` 修复 `UiTree2d` 默认 `120×42` 导致的按钮重叠（关闭 PLAN-030 `N-02` / `N-03`）。

## Stage B–E 垂直切片偏离登记与 Stage F–I 演进设计

### 源码保真基线与当前偏离清单

**已按源码保真的部分（PLAN-011–023）**：CTE 实体生成与分组调度（独立 AV 验证）、MSAV v11 全量解析（含 743 个建筑中心 `rot/team`）、AATLS 4096/2048 主备图集绑定、`RandomXS128` 变体选择，以及 512×512 完整静态分层地形/阴影/暗化。

**Stage B–E（PLAN-024–027）相对 Mindustry Java `40da0047` 的偏离清单**（当前 `examples/onset_play/` 定位为第一关可玩垂直切片，而非源码等价复刻）：

| 维度 | 当前 Stage B–E 原型表现 | Mindustry Java `40da0047` 实际行为 |
| --- | --- | --- |
| 架构 | 集中式脚本 `examples/onset_play/onset_play.at`，使用整数 ID `state.*` 桶管理建筑/单位 | 模块化实体与组件体系（后续迁回 PLAN-016–018 CTE 架构） |
| 音画反馈 | 尚无背景音乐、音效、粒子爆炸、冲击波环与震屏反馈 | `Musics.java` 分层/场景音乐、`Sounds.java` 交互与战斗音效、`Fx.java` 粒子/爆炸/光效 |
| 武器与单位 | 原型中赋予 `evoke` 双联等离子炮；`breach` 无弹药消耗；`stell` 与战斗结算为简化数值 | `UnitTypes.evoke` 为非战斗建造/采矿/修复核心机（`RepairBeamWeapon`、`targetable = false`）；`breach` 为消耗铍/钨/碳化物弹药的 `ItemTurret`（`ammoPerShot = 2`、穿透 `pierceCap`）；`stell` 为 `health = 850`、`armor = 6`、`reload = 50` ticks、`BasicBulletType(4, 40)` |
| 预设建筑与 AI | `onset.msav` 中 743 座预设建筑目前仅作为静态瓦片绘制；运行时仅简化 2 座 Malis 核心与 2 个守卫节点，敌方不会自动造兵或反拆 | 4 座 Malis `breach` 炮塔、2 座敌方 `tank-fabricator`、敌方墙体与供电网络均为可摧毁、可还击、可产兵的真实运行时建筑 |
| 战场与交互 | 缺少动态迷雾、实时小地图、网格寻路避障与拉框 RTS 多选 | `FogRenderer` 实时视野揭雾、`MinimapRenderer` 实时小地图、`Pathfinder` 寻路避障、拖拽拉框选队 |
| 剧情与持久化 | 缺少关卡引导脚本、建造光束与局内存档/读档 | 内置 `world-processor`（MLog）新手引导与目标提示、`evoke` 核心建造光束与 MSAV 存档/读档（G7/E5） |

### Stage F–I 演进拆分

每阶段采用独立 Plan、独立工作树、自动化回归与独立复审推进：

1. **Stage F（[PLAN-028 已交付](../reports/028-onset-audio-fx.md) · 音频与爆炸特效）**：原样导入 17 个 Mindustry `40da0047` GPL-3.0 `.ogg` 音频文件（3 首音乐 + 14 个 SFX），复用 AGE 2D 既有 `kira` 音频、`layered_bgm`（`ambient`/`combat`）、`play_sfx`/`play_sfx_at`、`ParticleEmitter2d`（`fx2d.spawn_burst`）与 4 槽位膨胀冲击波环（`fx_ring_0..3`），并基于未改动 `auto-ui` `f88589b27` 独立构建 `--release` 播放器（震屏因 `camera_fx_enabled` 覆写 `browse_camera` 暂缓启用）。
2. **Stage G（[PLAN-029 已交付](../reports/029-onset-weapons-buildings-ai.md) · 源码级武器与 743 建筑实体化）**：按 `Damage.java` / `Vars.java` / `BulletType.java` 实现 `apply_armor`（`minArmorDamage = 0.1`）、`scale_bldg_dmg`（`breach = 0.3`）、`pierceCap = 2`、12 槽位飞行实弹 4 子步碰撞；导出 `743` 预设建筑清单并实体化 `16` 座 Malis 战术建筑（`2` 核心、`2` 守卫、`4` `breach`、`2` `tank-fabricator`、`6` `beryllium-wall-large`）+ `4` 动态敌方 `stell` 槽位；注册透明 `"__empty"` 瓦片经 `set_tile` 真实擦除摧毁建筑（`4096 ↔ 2048` 切包保持擦除），核心摧毁触发连锁爆破，接入友军 `stell` `850 HP`、`breach` 弹药缓冲与 `evoke` `RepairBeamWeapon` 修复。
3. **Stage H（[PLAN-030 已交付](../reports/030-onset-fog-minimap-pathfinder.md) · 战争迷雾、小地图与真寻路 RTS）**：交付 `4×4` `fog` 图层动态视野揭雾与切包重放、AGE `Minimap2dConfig` + 烘焙 `minimap_onset.png` 实时小地图、全峡谷通行图 + 受界 `32×32` Grid BFS 绕障寻路（修复 PLAN-029 `N-02`）与两角拉框 RTS 子集多选。
4. **Stage I（[PLAN-031 已交付](../reports/031-onset-cte-mlog-save.md) · CTE 注册/调度、MLog 剧情与存读档）**：在 `onset_play.at` 引入对齐 PLAN-017/018 的票号实体注册表与四组调度器（多文件编译期生成仍留驻独立 `ac-av` 管线），接入提取自 `onset.msav` 的 4 段原版 MLog 目标/标志引擎（含突袭兵）、`evoke` 建造光束与 G7/E5 跨进程存读档。**至此 Stage F–I 全部本地交付。**

### Stage J–L 原版 UX 与系统层演进规划

基于 [Mindustry `40da0047a1` 第一关完整 UX/系统层源码分析](../reports/java-onset-ux-systems.md)，在 Stage B–I 可玩基线之上进一步补齐原版产品级体验：

1. **Stage J（[PLAN-032 已交付](../reports/032-onset-menu-pause-hotkeys.md) · 系统菜单、真暂停与完整快捷键）**：对齐 `GameState.java`、`MenuFragment.java`、`PausedDialog.java`、`SettingsMenuDialog.java` 与 `Binding.java`，交付 `menu`/`playing`/`paused` 真暂停状态机（`update()` / `fire_at()` 早退冻结）、桌面主菜单全屏覆层（`gameState == 0` 隐藏 HUD/小地图）、暂停菜单、多槽位存读档（Slot 1–3）、真实 `audio_bus_vol` 音量与画质设置、原版 `Sector Objective` 面板与完整键位映射（诚实标注 `Space` 与 `E` 在 prebuilt AGE 2D 共用 `interact`）。
2. **Stage K（[PLAN-033 已交付](../reports/033-onset-hud-config-hp.md) · 原版风格建造 HUD、建筑检查/配置面板与血条）**：对齐 `PlacementFragment.java`、`HudFragment.java`、`Block.buildConfiguration`、`Turret.java`、`UnitFactory.java`、`DuctBridge.java`，交付 `Build HUD [Z]` 7 分类图标面板（`icons_hud.png`）、实时造价与可负担属性卡（`cost_card`）、点击已建玩家建筑弹出检查/配置面板（`breach` `15.0` 格射程圈、`tank-fabricator` `10 Be + 10 Si` 启停、`duct-bridge` 旋转重连等）与基于 `white` 区域的动态单位/建筑血条（同时收口 Stage J `N-01`/`N-02`/`N-03`）。
3. **Stage L（[PLAN-034 已交付](../reports/034-onset-intro-guide-fx.md) · 开场空投演出、启示 Guide 与光效/环境音）**：对齐 `CoreBlock.java`、`bundle.properties:2439-2462`（24 条 `onset.*` 引导）、`LExecutor.SetRuleI`（`defDone` `AGE y=300` / `openMap` `AGE y=151`）、`Fx.java` 与 `SoundLoop.java`，交付核心轨道空投演出（含 `Skip Intro`/`Esc` 跳过）、`Guide [L]` 24 条原版引导与自动 `guide_toast`、三段 `mapArea` 边界幕帘、枪口焰与 4 个新增原版循环环境音（共 22 个 `.ogg`）。**至此 Stage J–L 全部本地交付。**

### Stage M–O 战役推进与引擎体验升级规划

基于 Mindustry `40da0047a1` 的 `ErekirTechTree.java` 与 `SectorPresets.java`，在第一关 `onset` 已完整可玩的基础上继续推进战役闭环：

1. **Stage M（[PLAN-035 已交付](../reports/035-onset-techtree-forward-core.md) · Erekir 科技树、前线核心建造与 Sector 88 `aegis` 解锁）**：交付交互式 12 节点科技树弹窗（含前置依赖 DAG、真实资源研发扣费、可选 `Tech Lock` 强制研究门槛）、对齐 `onset.msav` 4 处真实 `4×4` `core-zone`（`64` 格）的前线 `core-bastion` 建造（含空地/敌核存活负例守卫）及 `SectorComplete(onset) + Research(duct-router) + Research(duct-bridge)` → **`Sector 88: Aegis` 解锁**。同时收口 Stage L `N-02`/`N-03`（`start_intro` 隐藏 `cost_card`/`tech_modal`、`restart_sector` 重绘 `mapArea`）。**至此 Stage M 已本地交付（`c28ffae`，未推送）。**
2. **Stage N（[PLAN-036 已交付](../reports/036-aegis-sector-campaign.md) · Sector 2 `aegis.msav` 可玩接入）**：原样导入 `assets/maps/erekir/aegis.msav`（`400×400`、`576` 建筑中心），在 `examples/onset/rules.py` 向后兼容提取 `extract_erekir_map()`，新增独立精简包 **`examples/aegis_play/`**（零改动 `examples/onset_play/` 与底层引擎）：涵盖预建 Sharded 电网（`+180 Pwr`）、`vent-condenser`（`3×3` 喷口产 `30 water/s`）、液体导管/分流器/跨桥 BFS、`impact-drill`（`4×4` 钨矿 + 电/水双门控采钨）、`tungsten-wall`（`6 Tu` 造拆）、`radar`（`34` 格揭雾）、3 处 `core-zone` 前线核心双守卫、Malis 核心摧毁与 **`Sector 41: Lake` 解锁**。**至此 Stage N 已本地交付（`8e6e274`，未推送）。**
3. **Stage O（PLAN-037 · 候选 · AGE 2D 底层 UX 专项增强）**：评估并单列引擎层增强（左键持续拖拽框选/铺管、`Space` 暂停键拆分、`Minimap2dConfig` `512×512` 边界扫描、`camera_shake` 与 `browse_camera` 共存），附完整 WindRest Haven 兼容性回归。

## 最早能看见和验证什么

- **可交互客户端**需要内容目录、真实业务菜单、设置往返和没有世界副作用的空闲状态。
- **首个世界场景**需要能从菜单进入自有地图，看到地形和可选对象，移动相机、查看选择信息并返回菜单，再次进入无残留。
- **首个可玩生产样例**需要能在场景中提交操作，观察资源流入、满仓停止、容量释放后恢复，并核对过程中所有物料去向。

上面三个结果分开验收。当前没有承诺完整战役、联机、模组或跨版本存档兼容。执行顺序和依赖由[上层路线](../roadmaps/autustry-game.md)维护。
