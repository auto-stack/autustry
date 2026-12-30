# AGE 2D 底层设计 · Autustry 的运行需求

[引擎路线](../roadmaps/age-2d-runtime.md) · [Auto 游戏设计](autustry-game.md) · [已有接口和参数](age-2d-rts.md) · [资源验证](../reports/age-atlas-probe.md)

本页维护 Autustry 如何调用 AGE、何时需要通用引擎扩展及如何验证。底层实现归 auto-ui。AGE 的全局规划继续由该仓库 `docs/design/autographics/` 下的设计维护，特别是 `age-2d-enhancement-roadmap.md` 和 `age-2d-godot-parity-roadmap.md`。下文的候选能力不代表 auto-ui 已立项。

## 版本和调用方向

按[首版对应原则](autustry-game.md#首版对应与后续重构)，只有业务声明以一一对应为目标。平台及引擎入口依照 AGE 的生命周期和线程限制接入。复用前验证 Auto 宿主确实导出了所需能力。接口同名时仍要核对时间单位、坐标系、所有权、事件触发时机和错误返回。保留旧项目默认行为，以 WindRest Haven 作为兼容对照。

[PLAN-011 独立探针](../../examples/cte/README.md)限定为单文件 ac-av/language-source-run-v1 入口，使用预建 av-worker。诊断须有来源位置，正常结果须有可观察的消费值。此路径没有经过 AGE 的宿主导入、加载或窗口。

编译期声明和诊断属于 auto-lang。AGE 消费编译后的普通程序和资源。一个功能通过独立 AV 执行器只代表语言入口通过，嵌入式播放器、包和其他后端仍需分别验证。

| 证据 | 可据此认定的范围 |
| --- | --- |
| auto-ui `2fc5db3ce` | 已提交的同步入口、文件源、地图、图块集、UI、脚本和固定步。按该提交核对即可排除本机开发中的改动 |
| auto-ui `ad81eb24a`、Autustry `5904406` | [PLAN-006](../plans/archived/006-staged-startup.md) 的 Windows 可选启动流程。两仓的[交付记录](../reports/006-staged-startup.md)包含提交映射和回归结果。使用含本次变更的播放器，旧版本没有新参数 |
| auto-ui 本地 `2a0200f51`，远端 `f98e575fb` | [PLAN-008](../reports/008-client-menu.md)中的纹理适配、严格检查、固定整数只读标签和 Windows 实窗错误传递 |
| [双页实验](../reports/age-atlas-probe.md) | 上述计划版的同步无窗入口，实际读取目录与独立 PCK、按页裁切、绘制取样及失败诊断 |

```text
Autustry / Auto       内容选择、规则、页面、持久化
     ↓ 项目声明、意图、可见数据       ↑ 回调、查询结果、错误
AGE 2D 驱动           会话、脚本宿主、UI、输入分发、加载调度
     ↓ 文件请求、渲染命令            ↑ 解码结果、设备状态
AGP                  文件源、图集、地图、批绘、设备和音频
```

图示为职责方向。能否在具体 Auto 回调中使用某项底层能力，必须沿宿主导入表和真实调用点验证。Rust 有公开方法只能证明引擎内部可用。下文路径以 auto-ui 的 `D = crates/autographics-auto-driver/src` 和 `P = crates/autographics-prototype/src` 为基准。

## 宿主和资源生命周期

1. **入口**。保留 `D/bin/age-2d-window.rs` 的同步默认值、无窗脚本和原有录制路径。PLAN-006 的 `--window --staged-loading` 要求显式选择目录或独立 PCK。嵌入式产品包和移动端另行验证。
2. **加载期间**。`D/bin/age_2d_boot/` 负责窗口、设备和加载画面。窗口线程成功呈现首个加载帧后才调度读取线程。读取线程经 `PreparedWindow2d::load` 完成 CPU 准备，复用原文件源与解析器。窗口线程保留关闭、焦点、重绘和尺寸事件。业务输入尚未接管。
3. **上传与激活**。`D/window2d/prepare.rs` 的 `upload_batch` 校验初始页尺寸并复用已解码图像。每批至多 8 张，通常不超过 4 MiB，单张大图单独上传。完整上传后调用 `finish`，激活回调可能早于首帧。绘制通过 `P/renderer/target.rs` 的 `try_present_frame`，编码报错时丢弃该帧。
4. **交接**。项目帧成功呈现后启用已准备的音频，复用同一窗口、设备和呈现目标，重设计时起点。固定步首次推进前 tick 为 0。业务决定何时允许玩家进入一局。
5. **失败或取消**。失败时记录阶段，不能出现成功交接。加载期关闭会取消后续调度。阻塞中的系统调用、单张纹理上传和首帧的单次绘制均不能保证被立即抢占。若要优化长帧，先分别测这三段的时间。

`--loading-report` 的 `worker` 是后台进度产生时间，`events` 是窗口侧观测事件。两个时间不能混为一个指标。临时目录中的启动跟踪不应成为客户端运行依赖。百分比只反映阶段和完成量，具体权重以 `Progress::at` 为准。

## 资源与绘制

| 数据经过的位置 | 直接复用 | 约束和项目动作 |
| --- | --- | --- |
| 打包与读取 | `D/studio2d/packager.rs`、`P/assets/vfs.rs` 中的 `AssetSource`、`DirAssetSource` 和 `PckAssetSource` | 先生成运行时文件集合再导出。单包加载上限 256 MiB。缺文件时比较阶段和相对路径，目录和包的底层错误前缀可能不同 |
| 页描述与像素 | `P/render2d/tileset.rs` 的 `TileSetV2::from_json_bytes`、`P/assets/png.rs` | 当前路径页边长至多 2048，单张解码后至多 16 MiB。页声明、文件摘要、实际尺寸和成功绘制需分开证明 |
| 图块名称与区域 | `TileSetV2::tile_by_name`、`resolve_rect`、`P/renderer/sprite.rs` 的 `frame_uv` | 图块名称有图块集作用域。当前图块帧和变体使用定义所属的页。通用内容目录还需要处理不属于地形的图标与逻辑名称 |
| GPU 注册与绘制 | `P/render2d/tilemap_v2.rs` 的 `TileMapV2Renderer::register_atlas_image`、`SpriteStore::get_or_upload` 和 `D/window2d/render.rs` | 同一窗口重用已有资源。纹理页、矩形和图块编号不充当业务对象 ID。运行期换图、热重载和恢复需单独验证失效行为 |
| 跨文件检查 | `D/window2d/mod.rs` 的图集预读循环 | 同一图块集重复页 ID 会失败。已加载 ID 出现在额外图集时可能被跳过。非初始分区的同名及声明摘要行为需用多区样例补证 |

**扩展条件**　先在项目导出时将内容名绑定到页和像素矩形。若两个互不相关的 2D 项目都需要通用区域查询，或必要语义无法靠现有入口保真表达，再评估 AGE 的只读区域查询。候选输入为作用域和名称，候选输出为页、矩形、原尺寸及偏移或明确错误。未知旋转、越界、重名都要有可区分的反例。回退到哪种内容由项目选择。现阶段不添加第二个纹理缓存或一套并行的文件格式。

### E1 跨页和裁切实测

在 auto-ui `c5e6d2a30` 的 Windows debug 播放器上，[测试工程](../../tests/catalog/README.md)把同一像素区域交给方格地图、常规节点的场景精灵和 UI 控件。2×1 和 1×2 的色块能区分方向，目录和独立包的逐帧摘要相同。右格的 `flip_x` 和替代图块的 `flip_v` 只改变该格。测试没有假定其他绘制入口也能表达翻转。

PLAN-007 的默认 `TextureRect` 在 160×80 的控件内居中绘制 76×76 的方图。2×1 的源区域仍填满该方形，不能依赖它保留源比例。预览精灵可给定 240×120 的目标矩形。控件页缺失或像素矩形越界时，进程可成功返回且脚本错误数为 0，对应区域却只有底色。项目应在导出时拦截错误，验收同时检查像素。普通控件的结论不覆盖建造工具栏、多区热切换、旋转裁边或九宫格。

### E1 普通纹理控件的可选模式

`ui_tree` 和单独加载的 UI 树共用 `UiTree2d`。在控件 `kind` 中指定 `fit`。像素源格式保持左上角和宽高。布局先按每边 2 个逻辑像素留边，再计算居中目标，最后按视口缩放并裁剪。

| fit | 计算方式 | 160×100 控件，2∶1 源 |
| --- | --- | --- |
| square 或省略 | 保留原短边正方形，最小 4 | 96×96 |
| contain | 两个方向取较小缩放比，保持源比例 | 156×78 |
| stretch | 填满留边后的矩形 | 156×96 |

新模式没有有效内部宽高时跳过绘制。换图后的下一次布局使用新源区域。物品槽不变。旧 JSON 读写省略默认值，Rust 直接构造 `TextureRect` 需指定 `fit`，直接构造树需指定 `strict_textures` 或使用构造函数。

树级 `strict_textures` 默认为 false。开启后在绘制前检查可见布局中未被完全裁掉的普通纹理。诊断包含控件 ID、图集和原始区域，已知页还有尺寸。缺页、空矩形或越界不会因裁剪而被掩盖。隐藏节点在进入可见布局后检查。普通窗口和分阶段交接后的窗口都会丢弃错误帧并以非零状态退出。未开启的项目沿用原错误处理。此检查不替代源数据校验，也不保证纯逻辑操作触发绘制。

### SD-02 源素材与绘制证据

[PLAN-010 交付证据](../reports/010-msav-inspection.md)

PLAN-010 把[源端资源调查](../reports/java-sprite-binding.md)与 AGE 自有图集实验分开。下表每行都需要独立证据。

| 证据 | 可确认的事实 | 还需验证的环节 |
| --- | --- | --- |
| 原图 | [只读索引](../../tools/sprite_audit.py)核对文件名及匹配 PNG 的头部尺寸。按三层引用名称的并集计数，air 计入总数并单列为排除项，保留重名冲突与无候选项 | 原图可能在打包前被替换或合成。同名不保证选中，缺同名文件也不能判定缺图 |
| 派生名与变体 | Java 内容定义、生成器和注解可以解释编号序列、组件、图标及回退。例如 duct 需分别核对上下层组件 | 查到部分序列时保留待查状态。变体选择、连接、朝向和动画依赖实际对象及邻域 |
| 图集区域 | 检查器仅报告输入目录中普通和后备图集描述文件的存在性。只读源码树未见两份描述文件，同一提交的[独立构建](../reports/onset-lifecycle.md)另有运行图集 | 需从实际选用的图集核对页、矩形、裁边偏移、翻转和 UV。构建成功只证明产物生成 |
| 绘制层 | 源端地表缓存、方块和建筑各有绘制入口。原版窗口观察能确认特定条件下的可见结果 | 要归因到具体区域和绘制顺序还需逐层观测。AGE 自有跨页样例只覆盖已测入口 |

**复用边界**　AGE 保持现有 API。自有区域继续用 `TileSetV2`、`resolve_rect` 和精灵帧 UV，按现行页尺寸和裁切规则验收。独立检查器只用 `ui_tree`、文本模板、节点脚本事件和目录或 PCK 读取，图表由面板与文字构成。MSAV 版本、名称映射和资源生成规则留在项目工具中。当前没有验证 AGE 直接读取源端图集、跨页动画、源端缓存失效或多层合成等价性。

### SD-02 · 资源检查的宿主接口

[PLAN-020](../../examples/atlas/README.md)在既有脚本入口增加类型化的 Auto 区域选择验证。文件入口先校验索引和图页，导出以主备配置区分的只读数据函数。用户选择提交后，Auto 传给 AGE 的是诊断页 ID 和像素矩形。控件按左上角和宽高采样，切换时替换绑定，查找失败须隐藏旧纹理并清除旧坐标。

原页坐标、占用图中的小图坐标、校准图的采样坐标分开记录。校准页采用至多 2048 × 2048 的独立坐标窗口，原始坐标等于窗口原点加局部坐标。测试读取选框四角和中心的编码色。此结果不包含原始整页上传、实时图层绘制和设备最大尺寸自动检测。没有新增引擎接口。

### SD-02 · 整页 4096 图集与真实 GPU 上限校验（PLAN-021）

为满足桌面端 4096×4096 整页图集上传与设备能力如实观测，同时保持既有 2048 默认限制和 `plan196_tilemap_v2` 契约完全不变：

- `assets/png.rs` 保留 `MAX_SIDE = 2048` / `MAX_DECODED = 16 MiB` 及 `preflight` / `decode_png_bytes` 错误语义不变，新增 `MAX_SIDE_HD = 4096`、`MAX_DECODED_HD = 64 MiB`、`preflight_with_max_side` 与 `decode_png_bytes_with_max_side`。
- `render2d/tileset.rs` 保留 `MAX_TILESET_ATLAS_EDGE = 2048`，新增 `MAX_TILESET_ATLAS_EDGE_HD = 4096` 及 `TileSetV2` 可选字段 `max_atlas_edge`（`1..=4096`，缺省为 2048）。`TileMapV2Renderer::register_tileset_atlases_from_source` 与 `window2d/mod.rs` 的初始及分区图集加载均按 `tileset.max_atlas_edge()` 调用 `decode_png_bytes_with_max_side`。
- `renderer/sprite.rs` 的 `SpriteStore::get_or_upload_with` 在 `create_texture` 前显式校验 `device.limits().max_texture_dimension_2d`；`TileMapV2Renderer` 与 `Game2dReport` 暴露实测 `gpu_max_texture_dimension_2d: Option<u32>`，与项目注入的测试上限（`--limit`）分离记录。

### SD-03 · Auto 运行时图层显隐命令（PLAN-021）

`window2d/script_cmd.rs` 新增 `HostScriptCmd::SetLayerVisible { layer: String, visible: bool }`（协议 `set_layer_visible|<layer_name_or_index>|<bool>`），直接调用既有 `TileMapV2::set_layer_visible`。优先按图层名查找，未命中再尝试解析数字索引；未知图层名安全忽略。与 `try_warp_zone` 配合时，上层 Auto 可在 `zone_entered` 信号中重新下发各层开关状态。

### SD-02 · 紧凑 `grid`/`rle` 瓦片层与懒分块构建（PLAN-023）

为承载 512×512（262,144 格）及以上大地图且不改变旧 `cells` 格式和 `TileSetV2` 4 MiB 限制：

- `render2d/tilemap_v2.rs` 新增 `MAX_TILEMAP_JSON_BYTES = 16 MiB` 与 `MAX_TILEMAP_GRID_CELLS = 1,048,576`，为 `TileLayerV2` 新增可选紧凑载荷 `grid`（`TileLayerGridDoc`）与 `rle`（`TileLayerRleDoc` / `TileRleRun`），兼容既有 `cells` 数组。
- `TileMapV2::from_doc` 解析完成后清空 `dirty_chunks`，改为在渲染时按可见视口懒构建分块；运行期调用 `set_tile` 仍保留即时脏块重建，维持 `plan196_tilemap_v2` 契约不变。

### SD-03 · `rot90` 四分之一圈逆时针瓦片旋转（PLAN-023）

- `renderer/sprite.rs` 保留既有 `SpriteCmd` 结构完全不变，新增 `SpriteQuad` 与 `render_quads_with`，将实例缓冲区扩展至 64 字节步长（尾部 `rot_pad: vec4<f32>`），在 WGSL 顶点着色器按 `rot90 & 3` 执行逆时针 90° 旋转。
- `TileCellV2` 新增可选字段 `rot90`（缺省为 `0`），`tilemap_v2.rs` 通过 `SpriteQuad` / `render_quads_with` 绘制带朝向瓦片（如 `duct`、`plasma-bore`、`breach`、`tank-fabricator` 等），零旋转瓦片与既有视觉逐字节一致。

### SD-04 · 保留缩放的镜头聚焦命令（PLAN-023）

`window2d/browse.rs` 新增 `focus_browse_camera`，`window2d/script_cmd.rs` 新增 `HostScriptCmd::CameraFocus { x, y }`（协议 `camera_focus|<x>|<y>`）。在保持当前缩放比例的前提下将浏览镜头中心移至 `(x, y)` 并按 `camera_bounds` 钳位（视野超界轴自动居中），用于基地快速跳转等书签导航。

### SD-02 · 实时 `on_update` 派发、虚拟 `"Cursor"` 与 `camera_focus|player`（PLAN-024）

为支持实窗 60 Hz 连续单位操控、鼠标 360° 瞄准与 `typed_ffi` 零字符串格式镜头跟随（保持 `fixed_v1`、`ScriptStep` 与 WindRest Haven 100% 兼容）：

- `window2d/mod.rs` 的 `Window2dSession::step_fixed`（仅非 `fixed_v1` 分支）在 `self.step_scripted(...)` 后派发 `if self.has_node_hook("update") { self.dispatch_node_scripts("update", "", 0)?; }`。
- `Window2dSession` 新增 `pointer_world: Option<[f32; 2]>`（初始 `None`），在 `ui_pointer_move` 与 `browse_pointer(Move)` 中通过 `update_pointer_world_from_px` 映射至当前世界坐标；`window2d/script_cmd.rs` 的 `build_script3_shared` 仅在 `pointer_world` 为 `Some` 且场景无同名节点时注入只读虚拟 `"Cursor"` 节点（`node2d.find("Cursor")`）。
- `window2d/script_cmd.rs` 新增 `HostScriptCmd::CameraFocusPlayer`（协议 `camera_focus|player`），直接调用 `focus_browse_camera(ppos)`，使无浮点转串的 `typed_ffi` 脚本也能平滑锁定玩家坐标。

### 既有音频、粒子与导航能力盘点（供 Stage F–H 复用）

以下能力已存在于 PLAN-024 预建 `age-2d-window.exe` 中，Stage F 无需改动 Rust 底层即可直接复用：

- **音频与分层 BGM**：内置 `kira 0.9` OGG Vorbis 解码；`project.json` 支持 `sound_assets`（`key -> relative .ogg`）、`layered_bgm`（`[{ name, sound_key, initial_weight }]`）与 `sfx_pools`（无窗模式下使用确定性 mock 音频后端，实窗模式输出真实音频设备）。
- **粒子与动态光**：`project.json` 的 `particles`（`ParticleDoc`）加载 `ParticleEmitter2d`；支持 `light_spawn` / `light_move` / `light_remove` 动态点光（注：`light_spawn` 会置位 `lighting_enabled = true`，日间地图须注意环境光）。
- **宿主命令与导航**：`play_sfx|<id>`（真实播放并写入 `node_script_sfx_played`）、`play_sfx_at|<id>|<x>|<y>`（带 `max_distance = 14.0` 空间 2D 衰减并递增 `spatial_sfx_played`）、`set_bgm|<layer>|<fade_sec>`（更新 `bgm_layer_weights`）、`set_minimap|<bool>` 与 `nav_find_path|<sx>|<sy>|<gx>|<gy>`。注（PLAN-030 `N-01`）：`Minimap2dConfig` 的 `illustrated: false` 路径调用 `find_occupied_bounds(&self.map)`，该函数仅扫描 `[-64..128, -64..128]` 而未读取 `zone.camera_bounds`，因此 `512×512` 大图的实时黄色玩家点会被钳位至小地图右下角 `(1.0, 1.0)`；零改动引擎时应叠加基于 `onset.msav` 烘焙的半透明 `TextureRect`（`mm_overlay`）呈现真实峡谷地形与基地位置，后续若修改 `auto-ui` 可让其优先读取 `camera_bounds`。
- **`Script3` `fx2d` FFI**：`fx2d.spawn_burst(x, y, preset, count)` 直接驱动 `ParticleEmitter2d` 与 `active_particles`；`fx2d.camera_shake(amp, sec)` 与 `fx2d.flash_tint(id, hex_rgb, sec)` 可直接调用（注：`fx2d.play_sfx` 仅向 `node_script_sfx_played` 追加日志，不调用 `audio_engine.play_sfx`，真实发声应统一通过 `play_sfx` / `play_sfx_at` 命令触发；另 `fx2d.camera_shake` / `cam_shake` 会置位 `camera_fx_enabled = true`，导致后续 `script.rs` 强制执行 `camera2d.follow(ppos)` 覆写 `browse_camera` / `Siege Cam`，因此与自由镜头/书签跳转共存时须避免调用或待后续引擎解耦）。

## 时间、脚本和表现

| 问题 | 已知行为 | 下一步需量化的差异 |
| --- | --- | --- |
| 常规节点 | `D/window2d/script_vm.rs` 和 `script_cmd.rs` 提供脚本编译、节点回调与宿主命令。桌面常规路径限制传入的长帧时间 | 初始化、UI、更新、信号能否同一次完成状态读写，暂停时哪些回调仍执行 |
| 固定步 | `D/window2d/fixed.rs` 的 `feed_fixed` 按 16,666,667 ns 步进，每次最多追 4 步。到期步数达 5 时丢弃余债。先处理命令再执行更新 | 分开记录实际时长、执行步数、余量和丢弃时间。长帧不能只比较总时长 |
| 状态交换 | `fixed_vm.rs` 的固定模式限制为一个权威节点和受限整数状态接口。诊断可读到状态及轨迹 | 实测界面能否读取最新已提交值。先尝试已有绑定，缺口复现后再评估按版本发布的只读值和一次性事件 |
| 回放 | `FixedCommand`、`replay_fixed` 已有会话和时间约束 | 记录和重放相同输入应得到同一状态序列。分开验证脚本摘要、内容版本、图集摘要、随机性和渲染 |

帧、模型更新和业务时间是三个不同量。游戏层决定何时允许世界推进。引擎层负责单调计时、投递、重放和渲染。不得在 Auto 内用第二个主循环补偿设备或脚本限制。

### E2 脚本到标签的实测

- 普通节点的 `on_ui_action` 可以写脚本键值并发出信号，`on_signal` 在同一动作中能从上下文读回新值。模板 `{kv.shown}`、`ui_set_tex` 和 `node_spawn` 的结果在下一次截帧可见。G2 使用普通节点和宿主 KV。
- [固定步对照](../../tests/catalog/fixed_probe.py)通过 `world_pointer` 连点按钮两次。第 0 步没有改状态，两条命令都以第 1 步为目标。第 1 步先后执行两条命令，更新回调读回 9。脚本键值仍为 7，标签与字面量 7 的像素相同。只将初始脚本键值改为 9，标签从第一帧起显示 9。固定整数状态不会自动写入同名脚本键值。
- 固定模式拒绝传统 `ui_click`、常规 UI 回调及固定命令回调返回的非空 UI 命令。最后一项验证了整步回滚。这些写入限制仍然生效。

### E2 已提交整数的只读模板

`fixed_v1` 下的标签可用 `{fixed.count}`。初始帧读取初始整数，之后仅读最后一次成功提交的状态。输入队列、暂停、未提交写入和失败诊断的暂存值不改变显示。重置后读取初值，回放按实际提交状态显示。关闭 trace 也能使用。该路径不授予脚本写界面权限。

`window2d/fixed.rs` 和 `mod.rs` 在通常的 KV 替换前展开固定标签。键非空，不能含花括号，允许 Unicode 和点。缺键为空串，破损标记保持字面值，普通项目不展开。KV 的内容不会再次作为固定标签解释。渲染不回写 KV。

[实测](../../tests/client/state_probe.py)以 7 为初值，两次指针点击只投递命令。单步后只读标签从 7 变为 9，同名 KV 仍为 7。暂停、单步、重置的四帧依次为 7、7、9、7。原生测试另检查失败回滚和长帧上限。该能力只覆盖整数文本，集合、纹理、列表和结构化 HUD 仍需各自的方案。

## E3 与 E4 的浏览基线

[PLAN-009](../reports/009-browse-world.md) 使用 auto-ui 本地 `42a3350c3`，远端 `5cec99617`。示例见 [world.py](../../client/world.py) 和[实窗及像素验收](../../tests/client/README.md)。普通分区通过显式声明启用浏览，既有数据保持默认行为。

- **相机**　分区声明 `browse_camera: true`、`camera_bounds: [left, top, right, bottom]` 和 `spawn`。要求有限且非空的范围，不能同时使用固定模式建造镜头。共用 `window2d/browse.rs` 的平移、锚定和边界计算。先按物理像素与可见区域求等比视口，每格滚轮按 1.25 倍改变缩放并限制到 0.5 至 4 倍。先保留指针处的世界位置，再按边缘约束修正。视野超过地图时让该轴居中。
- **事件**　普通左键仍走 UI 和原有 tile_click 回调。中键拖动，滚轮先检查 UI。按钮等交互控件、模态、文本输入、拖放和黑边阻断相应的世界输入。普通装饰面板不拦截，G3 在信息区放置不可聚焦的按钮接收事件。离窗、失焦、缩放因子变化、调整尺寸及换区清理拖动。脚本的 set_viewport 和 set_stretch_mode 对浏览镜头也调用 world_resize。固定步的建造命令队列保持独立。
- **预载及错误**　`optional: true` 只适用于非初始分区。读取地图后先限制 4 MiB，在能解析出图块集引用时检查相对路径与依赖。地图头无法解析、载入合法图块集后地图数据或图块引用无效时不发布该区。缺文件、超预算、危险路径、图块集加载失败和必需地图错误仍终止加载。可选不等于延迟读取。两张小图的结果不证明大型世界的内存上限。
- **切换**　目标地图、碰撞和相机准备完毕后才替换当前世界。普通节点发出 `try_warp_zone` 加一个目标区参数，已有信号队列在发起回调结束后送回 `zone_entered` 或 `zone_failed`。接收方读当前 zone，每批只发一次请求。失败保留原地图和相机。信号没有请求 ID 和分类错误信息，不能据此并发提交多次切换。原 warp_zone 的错误仍向上传递。

## 视图、输入与地图

- **事件归属**。由窗口宿主处理尺寸、焦点与设备事件。先验证 UI 命中、文本输入和模态框阻断世界动作，再验证相机拖动与格子选择。一次点击只能对应一个消费方。
- **坐标**。记录物理像素、视口与缩放、相机矩形以及最终格坐标。复用 `D/window2d/world_input.rs` 的 `world_resize` 和 `world_pointer`。建造命令路径依赖固定模式、方格投影和有效相机。这一条输入路径的命令参数把两个格坐标分别装进有符号字节，单轴可表达范围为 −128 至 127。该限制不等于地图文件的尺寸上限。常规节点可使用上面的方格浏览路径。非方格地图仍待验证。
- **显示**。优先复用 UI 树、布局、已有地图批绘和裁剪。用同一自有地图在不同窗口大小下检查边缘格、文字、图标和命中位置。设备尺度只在边界转换一次。
- **图标**。`P/gameplay2d/ui_layout.rs` 的 `UiTree2d::set_texture` 接受页和矩形。UI 绘制路径在页尺寸查找或 `frame_uv` 失败时可能略过绘制。检查可见像素比只检查进程退出码更可靠。
- **建造视图**。当前 `D/window2d/world_display.rs`、`builder_hud.rs` 和 `world_input.rs` 的已建对象、预览与工具卡共享 `display.atlas`。`D/window2d/builder.rs` 还要求三张工具卡和声明过的拆除命令。地图跨页成功不能证明这里可以逐卡换页。优先测试已有通用 UI，再决定该路径是否需要可选的逐项页引用。
- **切换**。第一次装载与运行中切换关卡分别测量。当前项目描述要求地图、玩家和相机，纯 UI 项目与任意场景无缝替换均未获本轮证明。

## 通用扩展的验收

每项扩展先给出不依赖游戏名称的最小失败输入和正常对照。新增 API 说明所有权、线程、有效期、单位和错误。保留旧项目默认行为，运行受影响的 AGE 原生用例、目录与独立包、Windows 实窗和 WindRest Haven 兼容集。将原始输入、受控输入、随机种子、版本和排除范围分列。历史结果不能自动证明新引擎或未测开发目录兼容。

具体排期、依赖和退出条件见[底层路线](../roadmaps/age-2d-runtime.md)。
