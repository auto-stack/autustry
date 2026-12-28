---
plan_id: PLAN-009
status: archived
delivered: true
feature_name: browse-world
author: [codex]
created_at: 2026-12-28
updated_at: 2026-12-28
plan_revision: 1
current_step: 8
total_steps: 8
depends_on: [PLAN-008]
affects: [autustry, auto-ui]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-009 · 从桌面菜单进入可浏览世界

## 0. 变更摘要

用户授权在 PLAN-008 正式交付后执行 G3，沿用隔离并行与原验收条件。先把一个世界从选图到退出走通，再以第二个世界检验复用性。保留所有在研修改。只在计划分支开发，主检出记录计划。

## 1. 目标

用户从桌面菜单选择、确认并进入一张有地形和对象的方格地图，拖动相机、滚轮缩放、点选查看、返回菜单。相同场景重复进入和不同场景交替进入均可验证。加载失败可见、无半初始化场景。保留设置和原取消路径。

## 2. 架构方案

按 Java 的模块职责、调用顺序及异常路径建立对照。Auto 掌握选择、进入请求、确认、说明和清理。AGE 通用层负责资源解析与失败隔离、地图切换、相机投影、输入遮挡、实际绘制。复用已有分区、图集和普通节点。仅使用本项目自制资源。G3 为静态浏览会话，不含战役进度、经济、战斗、地图编辑器、存档或对原端视觉一致的承诺。

## 3. 技术栈

Windows x64、Auto、AGE 2D、Rust dev/test、Python 生成数据与验证、Pillow 生成自有图块。使用普通目录和独立 PCK，运行不依赖源码目录、Java、Python 或调试报告。

## 4. 需求分析与背景调查

- [上层 G3](../../roadmaps/autustry-game.md)、[游戏层设计](../../designs/autustry-game.md)、[E3 与 E4](../../roadmaps/age-2d-runtime.md)、[引擎层设计](../../designs/age-2d-runtime.md)、[上一阶段](../../reports/008-client-menu.md)。
- 本机 E:/github/Mindustry `40da0047`。核对 MapPlayDialog、Control.playMap 与 playSector、World、Logic、DesktopInput、Renderer、选择反馈与 MapEditor。编辑器试玩也依赖开局，战役额外引入区域进度。G3 先走普通地图。
- Autustry `92e2c0c` 的 client/menu.at 与 client/build.py 停在预览。auto-ui 本地 `2a0200f51` 的 window2d/mod.rs 预载分区，错误会阻断启动，switch_zone 尚有交换后失败路径。world_input.rs 的镜头依赖固定模式，普通 UI 回调不能直接复用其建造命令。冻结 auto-lang `b41693a6f` 与上一计划一致。
- 两仓主检出及并行的 WindRest 开发、PLAN-1526 均独立。主 auto-ui 的未提交内容不进入计划。冻结兼容组合、实窗补充与现场未覆盖范围分别陈述。

## 5. 详细设计

### 规范增量

- SD-01 · `docs/designs/autustry-game.md`。从候选预览扩展到确认进入、选择、清空、退出与错误恢复。地图定义提供确定地形、坐标和对象说明。初始选择为空，同一地图重入恢复初始相机及可选对象，退出不保留世界指令或标记。AC-01、AC-02、AC-03。
- SD-02 · `docs/designs/age-2d-runtime.md`。普通分区可显式启用浏览镜头。中键拖动、指针锚定缩放、边界、遮挡和退出释放。未启用项、普通 UI、固定步和物品栏的处理保持兼容。AC-02、AC-04。
- SD-03 · 同一引擎设计。非初始可选分区的坏地图隔离，尝试进入结果传回 Auto，成功才切换业务页面。验证失败不得覆盖当前地图及相机。保留必需图错误与路径限制，声明可恢复的错误类别。AC-01、AC-03、AC-04。

更新两层路线、总路线、README 和模块研究文档。用共享的地图结构实例化 Copper Mesa 与 Tidal Reach。美术、对象信息、按钮名称只出现在 Autustry。尽量采用既有点击、道具与信号回调，禁止在测试驱动器中代做路由或调整业务状态。

## 6. 测试设计

下列项目初始均未执行。由 work 运行，review 独立核对。单个新增用例含准备、子进程、断言与清理不超过 10 秒。测试前显式编译程序并记录输入，保留旧套件条件、失败和重试，不用更低的像素标准或更长时限。

| ID | 入口、样本及操作 | 必须观察 |
| --- | --- | --- |
| V01 | 本地 Java 静态分析、Auto 源和 AGE 调用点 | 按模块记录意图、输入输出、状态归属与未迁移点。区分地图、战役、编辑器 |
| V02 | Windows dev 播放器及 Studio，client/build.py 导出，tests/client 下新增浏览验证，目录和移开原目录后的 PCK | 两张地图能从原菜单进入，有可见不同地形和对象。相同动作的跨入口画面与会话状态一致。重复进入同图、换图、返回、设置和取消。实窗交接 |
| V03 | 驱动原生单测和播放器事件流 | 中键移动、非中心滚轮锚点、越界、控件遮挡、取消、选格信息、高亮与清空。断言真实画面或投影坐标与命中结果，不能只验命令存在 |
| V04 | 损坏一张可选地图，保留另一张。必需图或不安全路径负对照 | 可选图失败显示错误，可返回并进入好图，原会话不受污染。必要资源错误仍明确拒绝 |
| V05 | 预建驱动 window2d 和 studio2d、原 G2、原启动、WindRest 冻结 51 项、受控重试、三代原生、独立运行器、七区十区十二区与目录/包/截图 | 标出候选源码进入各程序的范围、输入与历史差异、未选项、时长和原始失败。复核七区实窗。新旧代码有差异的路径重新验证 |
| V06 | 两仓差异、设计、说明与链接、独立复审 | 实现和试验依据可重现，明确后续限制 |

## 7. 验收标准

- AC-01 · V01、V02 证明真实菜单到世界的模块职责，两个场景可用、目录和包一致。
- AC-02 · V03 相机和点选生效，世界输入与 UI 隔离，边界和解除拖动正确。
- AC-03 · V02、V04 证明重入、清理、错误恢复，不污染另一会话。
- AC-04 · V05 原受控兼容范围无新增回归，不掩盖既有失败。
- AC-05 · V06 文档同步，复审结论和证据绑定双方提交。

## 8. 执行步骤

工作树 `D:/autostack/.wt/autustry-009/{autustry,auto-ui}`，各自分支 `plan-009-browse-world`。同组只读 auto-lang。证据根 `D:/autostack/plan-artifacts/plan-009/autustry-world/`。

- [x] T-01 work · 调研普通开局、战役和编辑器，新增 docs/reports/java-world-lifecycle.md。V01。
- [x] T-02 work · 基于既有 world_input、脚本与窗口输入增加浏览相机。V03。
- [x] T-03 work · 扩展分区加载、切换与回调，显式隔离可恢复失败。V04。
- [x] T-04 work · 在 T-01 的边界内完成两张自有地图、Auto 会话与 HUD，接入 T-02、T-03。V02、V03。
- [x] T-05 work · 补齐玩家入口、损坏与兼容对照，完成 V02 至 V05。
- [x] T-06 work · 更新 SD-01 至 SD-03、路线与操作说明，核对 V06。
- [x] T-07 review · 独立终审 V01 至 V06。
- [x] T-08 merge · 后续正式合入、归档与发布。

## 9. 复审记录

2026-12-28 · stage: new · PLAN-009 r1 · outcome: pass · next: work。以本次提交 §1 至 §8 为批准快照。用户授权开发 G3 和兼容回归，保留原验收条件。

### 2026-12-28 · T-01 至 T-04

stage: work · status: executing · next: T-05。批准快照 Autustry `947ded2`。主检出只记录计划，候选分支均为 `plan-009-browse-world`。保留 auto-ui 主检出及 WindRest Haven 的并行开发。

- T-01 · `a3bacc9` 通过本地 Java 静态对照，普通图先行，战役进度和编辑器试玩分离。详见候选 docs/reports/java-world-lifecycle.md。
- T-02、T-03 · auto-ui `3ea1ec12e`、`aa573008e`，加入普通分区的有界浏览镜头与失败隔离。V03 首次缩到 800×600 时脚本路径仍返回 16×9，实窗已更新。复用 world_resize 修复脚本的缩放和拉伸，限定在新开关，提交 `42a3350c3`。原断言不变。
- T-04 · Autustry `c19bebe`。两张 64×40 地图各有 8 个静态对象。Auto 在分区结果信号后切换页面。单函数生成点选表会超过编译期分配预算，已按对象拆分。实窗和目录、PCK 的交互均通过，兼容长任务在独立目录进行中。

### 2026-12-28 · stage: work · PLAN-009 r1 · T-05、T-06

V01 · §1 至 §8 批准基线 `947ded2`。在 `E:/github/Mindustry` 的 `40da0047a1b78bd11d384ca5ea82e5722b84e0b5` 对照菜单选图、两种编辑器试玩入口、普通地图与战役、格式读取、分区生成收尾、渲染响应、输入和错误恢复。WorldLoadEndEvent、WorldLoadEvent、规则校验与第一帧是不同观察点。未运行来源程序。未导入原游戏代码、美术、音频、战役或外部存档。

- Autustry `c19bebe` 的源码与项目清单见 client.json。测试 `d191c2d`。SD-01 在游戏设计中明确 Auto 状态、两图共用数据结构、成功后再切页和失败撤销。SD-02 与 SD-03 在 AGE 设计中明确坐标、相机、输入隔离和错误边界。两层设计、两层路线、总路线和操作说明 `86f7938`，调用链及两种试玩入口 `24d5efb`。后两次提交只改文档。
- 证据在 §8 目录，以下相对路径均从该处开始。Windows x64，auto-lang `b41693a6f91d94e2f07c27c485dc9b5b0084fc8f`，auto-ui 基线 `2a0200f51`。21:05:56、21:11:21、21:18:53、21:24:04 及后续批次查进程，发现其它 Studio、PLAN-1526 和 WindRest 并发构建或回归，例如父 PID 2216、子 35772。依照用户授权，独立工作树、target、测试输入和程序，等待 0 秒。
- 运行 `python -B -u prep.py app test`，驱动目录 Cargo build 指定 age-2d-window 和 age-2d-studio，Cargo test 指定 --lib --no-run，均用 --offline --locked -j 4 --config profile.dev.package.wgpu-core.codegen-units=4，RUST_MIN_STACK=16777216。预热 --lib 308.7438057 秒时源码尚在开发，仅用作缓存。首轮 `aa573008e` 的 app/test 为 35.4067250 / 46.2643805 秒，修复版 `42a3350c3` 为 248.0180174 / 57.5322839 秒。核对两次开始和结束时的输入及状态。app-*、test-* 的 JSON 分别绑定编译器、参数、日志和文件摘要。最终播放器 `ed353282efcfb1972e7eb8563c7aed69ce2be291a971a716bc4a1bd54fa2c042`。
- `python -B client/build.py --out $new` 准备 0.6301467 秒。首版 Studio 生成完整包 0.9392663 秒，坏包 1.3089937 秒。移开两个原导出目录。最终 `python -B repack9.py` 从空临时目录重新生成，准备 0.2520800、生成 1.1873995、完整包 1.8442681、坏包 0.9992556、清理 0.0036630，内层 4.2866662、外层 4.3679700 秒。两份输入、清单、PCK 与首版逐字节一致。17 项正常包 SHA-256 `5ad2d776c9bed29a265e7f68c4951a8fc7af427bb0987ae6b48279aa8b9faeaa`，坏包 `1ec96d56aeb3cec8c5ee776cf76f93cbd4a1f306b802b4e2e2f6f0af3c9213b7`。仅把 mesa 第一格的 tile_id 改成 999999。
- 根目录执行 `python -B tests/client/world_probe.py --player $dev --case $name`，分别追加 --project 或 --pck 和对应路径。另跑 `tests/client/window_probe.py`，目录和包各一次。真实进程客户区 1200×750。对子进程窗口投递连续鼠标消息，从同一 HWND 取帧核对九个视觉状态和正常退出。未接管全局指针。七区实窗另用 `tests/age_boot/staged.py --external-project`。原有 menu_probe、texture_probe、state_probe、age_boot/check、age_boot/window 及 staged 原断言与超时不变。runs/ 每一项 JSON 均含实际命令、输入程序摘要和计时，配套同名日志。脚本只传递已有事件和读取回执。
- `python -B native.py test` 在预建的 test 程序中选取全部 window2d 93 项、studio2d 40 项。与 008 的 123 项清单逐项对齐。新增 10 项各用 --exact，原组用 --test-threads=2 排除这 10 项重计。选定范围内无排除。两次程序及日志另见 testsuite-211302、testsuite-212434。
- `python -B ledger9.py` 核对程序、脚本、日志、实际帧与状态，0.5682105 秒。最终 86 个独立子进程全部通过，含 G3 34 个目录或包用例和 2 个实窗，原有 50 项。首轮 g3/attempt 使用 aa573008e。修复后 fix/next 和 final 使用 42a3350c3。补全两张图最小缩放下全部对象的点选、标题差异与选框检查后，sites 对同一程序重跑全部 G3 目录和独立包，live 实窗测试代码未变。最终覆盖只算一次。

#### 失败、修正与诊断边界

- 原型 first 用时 1.6162448 秒。Auto 的单函数验证估算 41,997,360 字节超过 16,777,216 上限。按每个 3×3 站点拆分函数，不改预算。第二轮布局 second、delta、zoom、exit 分别 3.0267356、3.3053939、4.1534570、3.5301377 秒。第三轮 third、sea、press 分别 2.9492366、3.1097587、2.9412275 秒。它们只用于检查画面与操作。最终包的 mesaFinal、deltaFinal、zoomFinal 取帧分别 4.3932289、3.0832555、2.6066461 秒，核对画面摘要及工作目录 demo9.json 用时 0.1181649 秒。
- 首版目录 scaled 失败时相机仍是 (8.25,5.75,16,9)，正确结果为 (8.25,4.25,16,12)。脚本与窗口入口共用重算后原断言通过，补测拉伸与键盘确认。修复仅影响显式开启的普通浏览分区。此前成功的原组也在新程序上复测。
- 实窗定位中，直接在窗口 DC 取色停留在首帧。早期探针 9.7914019、9.7976008、10.1652834 秒均失败，包含清理超时及一次超过 10 秒。进程均已退出。同步消息诊断 6.3178941 秒仍失败。仅临时诊断二进制增加事件日志，三次独立构建用时 18.1707656、6.7958582、6.9160948 秒，未进入最终程序。三次诊断 6.3490078、6.3880281、5.5936389 秒含一次首页取色异常和两次选图取色异常。日志显示 Auto 已到 maps。额外状态追踪 5.2878741 秒，sized1 3.9015181 秒为旧坐标负对照，没有进入地图。
- PrintWindow 获取客户区后可验证实际变化。中键动作间穿插系统 CursorLeft，旧诊断 pw9 与 pw9trace 的平移失败，分别在进入平移后约 1.6 秒中止，未记录完整外层秒数。连续投递动作后的 pw9burst 在 4.9320665 秒内通过。保留引擎的离窗取消和测试的取色阈值。临时诊断源已移走。正式测试使用原程序，另查实际进程返回值、选框移动、指针缩放、退出与完整启动轨迹。

#### 玩家、驱动及原有对照的逐项结果

V02 至 V04 · 最终 G3 目录和独立包逐例 17 对，合计 39 对 PNG 摘要、相机和状态一致。另有 2 次 Windows 交接与鼠标链路。下表单位为秒。前项为准备、运行与断言、清理、进程内总时长，末项为含 Python 启停的外层。

| 用例 | 目录 | 独立包 |
| --- | --- | --- |
| anchor | 0.0653034 / 2.6524337 / 0.0008886 / 2.7187147 / 2.7544853 | 0.0584314 / 2.3524948 / 0.0007803 / 2.4118046 / 2.4509764 |
| blocked | 0.0639661 / 2.5222878 / 0.0009501 / 2.5873049 / 2.6218681 | 0.0562701 / 2.1550092 / 0.0009916 / 2.2124177 / 2.2464443 |
| broken | 0.0804996 / 2.6596943 / 0.0019848 / 2.7423266 / 2.7740381 | 0.0517730 / 2.3837475 / 0.0010708 / 2.4367737 / 2.4666546 |
| clear | 0.0651884 / 2.9628144 / 0.0016328 / 3.0300232 / 3.0700207 | 0.0612900 / 2.7702229 / 0.0009987 / 2.8328679 / 2.8627900 |
| delta | 0.0654394 / 2.8703280 / 0.0008056 / 2.9367463 / 2.9716571 | 0.0593490 / 2.4126880 / 0.0007195 / 2.4729445 / 2.5066993 |
| edge | 0.2405205 / 2.4697603 / 0.0008074 / 2.7111550 / 2.7442009 | 0.0582497 / 2.3516041 / 0.0005698 / 2.4104935 / 2.4481100 |
| keyboard | 0.0585463 / 2.6546487 / 0.0012438 / 2.7145073 / 2.7485469 | 0.0585319 / 2.3803543 / 0.0008166 / 2.4398233 / 2.4727639 |
| leave | 0.0787100 / 2.4366520 / 0.0007449 / 2.5161963 / 2.5571038 | 0.0692032 / 2.2656720 / 0.0005449 / 2.3354838 / 2.3732058 |
| mesa | 0.0603686 / 2.9571275 / 0.0007206 / 3.0183508 / 3.0572360 | 0.0615911 / 2.6894047 / 0.0007320 / 2.7518544 / 2.7855872 |
| pan | 0.3788409 / 2.6297869 / 0.0006507 / 3.0093628 / 3.0452371 | 0.0617776 / 2.6331997 / 0.0005609 / 2.6956099 / 2.7325165 |
| recover | 0.0724158 / 2.3580685 / 0.0026796 / 2.4332729 / 2.4671917 | 0.0663394 / 2.4545494 / 0.0005847 / 2.5215474 / 2.5520595 |
| reenter | 0.0675813 / 2.7659978 / 0.0010724 / 2.8348604 / 2.8736070 | 0.0563395 / 2.6317689 / 0.0006801 / 2.6890083 / 2.7182867 |
| scaled | 0.2203584 / 2.3433892 / 0.0007855 / 2.5646287 / 2.5981143 | 0.0595753 / 2.3726337 / 0.0006204 / 2.4330351 / 2.4649191 |
| sites-delta | 0.0587187 / 3.9873642 / 0.0023230 / 4.0493241 / 4.0874805 | 0.0830667 / 4.5015789 / 0.0021201 / 4.5879687 / 4.6312268 |
| sites-mesa | 0.0631536 / 4.3117158 / 0.0027014 / 4.3782420 / 4.4123159 | 0.0581932 / 4.5973890 / 0.0021329 / 4.6583600 / 4.7008552 |
| stretch | 0.0614636 / 2.5126439 / 0.0006020 / 2.5747775 / 2.6119346 | 0.0554732 / 2.4050463 / 0.0008311 / 2.4614683 / 2.4928017 |
| switch | 0.0645659 / 2.7152200 / 0.0010468 / 2.7810226 / 2.8134374 | 0.0536924 / 2.5265981 / 0.0010040 / 2.5814885 / 2.6174316 |
| Windows | 0.1006429 / 4.5016358 / 0.0008742 / 4.6031529 / 4.6839626 | 0.0666551 / 4.1366053 / 0.0008875 / 4.2041479 / 4.3021981 |

原生驱动记录。程序输入和日志见 testsuite-212434/times.json。程序哈希核对等准备 0.2269436 秒，发现 0.1658250 秒，原 123 项 35.4505025 秒。每个新增方法单独启动。含准备、发现和执行总计 38.1980154 秒。

| 新增方法 | 外层秒 |
| --- | --- |
| `browse_clamps_edges_and_resets_on_warp` | 0.3963742 |
| `browse_consumes_controls_and_cancels_interrupted_pan` | 0.4731169 |
| `browse_zoom_preserves_pick_and_visible_aspect` | 0.3835242 |
| `browse_zone_requires_nonempty_bounds_and_exclusive_camera` | 0.1372532 |
| `failed_collider_preserves_active_map_camera_and_destination` | 0.1435436 |
| `optional_zone_keeps_budget_and_dependency_errors_fatal` | 0.1020832 |
| `optional_zone_never_masks_required_or_initial_map_errors` | 0.1114130 |
| `optional_zone_rejects_bad_cells_before_publishing_any_map` | 0.1206535 |
| `optional_zone_rejects_unsafe_paths_even_for_nested_assets` | 0.1013498 |
| `optional_zone_reports_both_outcomes_to_auto` | 0.3757487 |

V05 · 旧入口由最终程序运行。既有 G2 相同动作核对 14 对画面和状态，其余各入口沿用原断言。下面逐项列出外层秒。

| 分组 | 通过数 | 逐次用时 | 总秒 |
| --- | --- | --- | --- |
| menu | 8 | cancel 3.5056256、idle 3.5046300、keyboard 3.2676300、modal 3.0611295、roundtrip 4.1259773、scaled 2.8065973、settings 3.6106681、uncovered 1.0920184 | 24.9742762 |
| menupack | 6 | cancel 2.9466614、idle 2.8079992、keyboard 2.7350353、roundtrip 3.2935685、scaled 2.7804621、settings 3.2150735 | 17.7788000 |
| state | 3 | commit 2.4309897、kv-control 2.6322255、paused-reset 2.6114998 | 7.6747150 |
| texture | 10 | clip 0.6519469、contain 2.2119259、dynamic-error 1.9983608、hidden 2.1663858、legacy 2.1350120、missing 0.7073238、outside 0.6287099、staged-error 2.5975277、stretch 2.4564964、window-error 1.0369706 | 16.5906598 |
| boot | 22 | alias-record 0.1410694、bad-pck 1.0400474、bad-project 0.8852392、both 0.1572491、cancel 2.2480898、check-capture 2.0216544、check 0.9673354、check-studio-capture 3.0515324、check-studio 1.7434702、corrupt 1.1642424、dimensions 1.2108754、directory 1.5664984、missing 1.3052072、no-source 0.1657253、no-staged 0.1530775、no-window 0.1596601、pck 1.9629234、replay 0.1566585、resize 2.3375310、same-report 0.1568878、script 0.1578796、window 1.7695962 | 24.5224501 |
| wind | 1 | seven 4.2873877 | 4.2873877 |

首轮、修复和增补过程记录。每次调用计入各自轮次，未计入最终覆盖数。除特别注明，均通过。秒数为外层耗时。

| 轮次 | 分组 | 用例和秒数 |
| --- | --- | --- |
| g3 | boot | alias-record 0.2237358、bad-pck 1.0386283、bad-project 1.1263641、both 0.1791829、cancel 2.1313775、check-capture 2.1881973、check 2.1116364、check-studio-capture 3.4640171、check-studio 2.3513836、corrupt 1.8578009、dimensions 1.8625019、directory 1.9915982、missing 1.3382490、no-source 0.1719211、no-staged 0.1716446、no-window 0.1706322、pck 2.2505591、replay 0.1827009、resize 2.5873737、same-report 0.1826846、script 0.1750037、window 1.8649438 |
| g3 | menu | cancel 3.6381294、idle 3.2580684、keyboard 3.5056161、modal 3.1049171、roundtrip 7.9899202、scaled 3.2392750、settings 3.8340821、uncovered 1.3543705 |
| g3 | menupack | cancel 6.0656249、idle 4.9640602、keyboard 3.5946355、roundtrip 5.3944114、scaled 3.3187392、settings 5.0209308 |
| g3 | state | commit 3.8242970、kv-control 3.3489009、paused-reset 3.2752673 |
| g3 | texture | clip 0.8150497、contain 7.3360979、dynamic-error 2.7105091、hidden 2.9528113、legacy 2.4711980、missing 0.7527956、outside 1.5517962、staged-error 2.9953591、stretch 2.7909608、window-error 1.5148639 |
| g3 | wind | seven 5.3501444 |
| attempt | world | anchor 3.1031318、blocked 5.4031828、broken 3.4594045、clear 3.5461623、delta 3.1676508、edge 3.0027357、leave 3.1912822、mesa 3.3672579、pan 3.0832597、recover 3.1847773、reenter 3.6305244、scaled 3.4491568 未通过、switch 3.6477651 |
| fix | world | keyboard 3.7909093、scaled 3.9763053、stretch 4.1074336 |
| next | world | anchor 3.2807982、blocked 3.9974525、broken 3.8980784、clear 4.1009626、delta 3.6929596、edge 3.3175842、leave 3.6265251、mesa 4.3860597、pan 3.7519730、recover 3.8796910、reenter 4.5545253、switch 4.2906879 |
| next | worldpack | anchor 3.9539734、blocked 3.1700318、broken 3.2285365、clear 4.1752670、delta 3.8780375、edge 3.2654365、keyboard 3.5001306、leave 3.1717397、mesa 3.7741638、pan 3.5000249、recover 3.1328021、reenter 3.3733636、scaled 3.6893997、stretch 3.1256620、switch 3.4957202 |

首轮 testsuite-211302 共 133 项原生用例通过。准备 0.1826821 秒，发现 0.4119341 秒，既有组 28.4988224 秒，合计 31.1189103 秒。首轮新增项外层秒数按方法列出。

- browse_clamps_edges_and_resets_on_warp 0.3106689
- browse_consumes_controls_and_cancels_interrupted_pan 0.3272123
- browse_zoom_preserves_pick_and_visible_aspect 0.4674822
- browse_zone_requires_nonempty_bounds_and_exclusive_camera 0.0903214
- failed_collider_preserves_active_map_camera_and_destination 0.1229040
- optional_zone_keeps_budget_and_dependency_errors_fatal 0.0912217
- optional_zone_never_masks_required_or_initial_map_errors 0.0807547
- optional_zone_rejects_bad_cells_before_publishing_any_map 0.0920825
- optional_zone_rejects_unsafe_paths_even_for_nested_assets 0.0936102
- optional_zone_reports_both_outcomes_to_auto 0.3411507

上述两轮共选 window2d、studio2d 全部方法，均无忽略。未选 authoring 37、lighting_env_scene 6、m1_evidence 9、squash_host 1、tilemap_v2 1。

#### V05 · WindRest Haven 冻结兼容组

**原始 44/51，受控补测 7/7，核对全部 51 项后无新增失败。** 本机时间 21:14:39 至 21:43:45，原始与附加对照共 72 次，63 次直接通过。三代驱动按版本分别去重后共 684 项，独立运行器 84 项，均通过。原始异常与随机对照另列。

证据根 `D:/autostack/plan-artifacts/plan-009/autustry-world/wind/`。在 PLAN-006 的 gate5、integration 与 west5 独立源码中，先重建并逐字节核对 PLAN-008 的五文件变更，再加入窗口绘制失败回传、固定标签测试和本次 G3 的十文件变更。覆盖从 `ad81eb24a` 到 `aa573008e54c474ec4f43f81edf625c7d6c450f9` 的 15 个累计改动文件，PLAN-009 源码基线 `2a0200f51`。保留各代窗口输入、装扮预览、战斗与 HUD 逻辑，切图时在目标碰撞体准备成功后才清除离开区域的战斗状态。Windows x64，rustc 1.98.0。只读 auto-lang `b41693a6f91d94e2f07c27c485dc9b5b0084fc8f` 的 795 个依赖输入与 PLAN-008 一致。

用 `dep-outputs/` 快照核对每次显式构建的 Cargo 依赖。integration 和 west5 的播放器各含 11 个运行期变更文件，含窗口与分阶段入口。Studio 覆盖 9 个，不含这两个入口。三代库测试各覆盖 13 个，含 4 个测试文件，gate5 只构建库测试。10 项新增测试函数逐一与候选源码核对。这里验证冻结组合，十区与当前开发项目在审计时有 595 个文件差异，19 个在旧清单中，576 个为清单外文件。其中 477 个位于 balance-replays 目录。未在本组运行开发中的十二区实窗。历史运行器的 19 张图另列。

运行 `python -B -u init9.py`，输入与源码准备 30.1357568 秒，其中 2,323 个冻结输入复制与核对 20.8958117 秒。路径与依赖 1.0510549 秒，旧五文件核对 3.0972696 秒，`wind/land/preflight6.py` 预检 13.9734841 秒。`bind9.ps1` 调用 `overlay9.py` 和 `configure9.py`，分别用时 4.5069724、2.1111783 秒，生成 `overlay9.json`、`admission.json` 和 `suite9.json`。21:06:17、21:07:19、21:13:46、21:14:39、21:26:55 核对进程、父进程和锁。检测到 PLAN-1526 等任务，沿用隔离并行授权，占用等待 0 秒。各组仅在预建完成后启动。四路和独立运行器启动器等待外部预建 95.4463035、729.3876305 秒，和构建时段交叠。

显式预热 `base6.build('integration-pre','prep')`，只用编译缓存。正式准备运行 `python -B -u seed9.py integration integration-seed integration-school west5 west5-school integration-unit gate5-unit west5-unit runner`，Cargo 统一 `--offline --locked -j 3`，dev 或 test，库测试使用 `--no-run`。旧测试查找程序的 release 目录不改变构建配置。以下时间以秒计。

| 预建目标 | 秒 |
| --- | ---: |
| 预热 | 378.3568519 |
| `integration` | 48.8447476 |
| `integration-seed` | 30.0429212 |
| `integration-school` | 30.0910299 |
| `west5` | 111.7786052 |
| `west5-school` | 29.9207615 |
| `integration-unit` | 92.1485936 |
| `gate5-unit` | 140.6804682 |
| `west5-unit` | 91.7277859 |
| 运行器源准备与构建 | 3.1960714 + 203.4343765 |

两个 `launch9.ps1` 入口分别以 suite 和 runner 启动。四路调用 `wind/land/run6.py`、`audit6.py`、`summary6.py`。原生逐代全选 window2d 与 studio2d，保留原单例与组跑的重复部分。表内原生三行属于四路。另用 `python -B -u runner_land.py run` 串行执行历史 84 项，和四路并行。下列时间不可相加。

| 范围 | 结果 | 准备 | 发现 | 执行 | 清理 | 总计 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 四路调度 | 63/72 直接通过 | 3.0491811 | 0.0852027 | 1742.4973491 | 0.0000068 | 1745.6317566 |
| `gate-native` | 201/201，执行记录 214，另 54 未选 | 0.5381858 | 0.8612435 | 105.0106578 | 0.1502419 | 106.5608181 |
| `native` | 235/235，执行记录 284，另 54 未选 | 0.7101511 | 2.2801814 | 88.4068775 | 0.1250401 | 91.5228135 |
| `west5-unit` | 248/248，执行记录 310，另 54 未选 | 0.8245769 | 1.5242442 | 112.6699527 | 0.1224927 | 115.1421209 |
| 新运行器 | 84/84，未排除 | 0.5246151 | 0.6123808 | 385.7183422 | 未分计 | 386.8572153 |

下表用例完整前缀 `window2d::tests::`，在 test 配置下以 `--include-ignored --exact` 分别运行。每项含准备、断言和清理，全部低于 10 秒。

| 用例 | 判据 | gate-native | native | west5-unit |
| --- | --- | ---: | ---: | ---: |
| `browse_tests::browse_clamps_edges_and_resets_on_warp` | 四边限制、退出、重入 | 0.2658911 | 0.2677370 | 0.3289162 |
| `browse_tests::browse_consumes_controls_and_cancels_interrupted_pan` | 控件隔离和中断拖动 | 0.2665212 | 0.2943482 | 0.2927068 |
| `browse_tests::browse_zoom_preserves_pick_and_visible_aspect` | 缩放锚点、宽高比与选格 | 0.2631425 | 0.2790916 | 0.2931193 |
| `zone_tests::browse_zone_requires_nonempty_bounds_and_exclusive_camera` | 边界和镜头互斥 | 0.0919452 | 0.0900970 | 0.0883737 |
| `zone_tests::failed_collider_preserves_active_map_camera_and_destination` | 碰撞体失败保留两端状态 | 0.0912274 | 0.0931253 | 0.0951160 |
| `zone_tests::optional_zone_keeps_budget_and_dependency_errors_fatal` | 预算及依赖异常继续报错 | 0.0916765 | 0.0933003 | 0.0890049 |
| `zone_tests::optional_zone_never_masks_required_or_initial_map_errors` | 必要或初始地图错误可见 | 0.0771548 | 0.0763700 | 0.0785316 |
| `zone_tests::optional_zone_rejects_bad_cells_before_publishing_any_map` | 坏格不发布地图及道具 | 0.0934185 | 0.0928911 | 0.0904025 |
| `zone_tests::optional_zone_rejects_unsafe_paths_even_for_nested_assets` | 路径约束覆盖嵌套资源 | 0.0753830 | 0.0752719 | 0.0764539 |
| `zone_tests::optional_zone_reports_both_outcomes_to_auto` | 失败和成功均传至 Auto | 0.2509047 | 0.2985071 | 0.2869245 |

- `current-p11b`、`current-p7a`、`current-p7b`、`current-w2d_25`、`head-on-current`、`source` 仍受项目生成顺序影响。只在临时副本按原工具调整两行顺序，保持 JSON 语义。`current-p17c` 为 306 项 280,985,526 字节，超过 268,435,456 字节。只去创作图的 `runtime-current-p17c` 仍受顺序影响。同时应用原运行时清单和生成顺序后 297 项 263,054,345 字节，30 项链通过。原 51 项和受控 7 项的开始至结束分别为 1649.5905990、1684.8497470 秒，两者交叠。
- 目录和包按七区 15 个字段、十区 20 个字段核对。固定相关随机种子后七区 6、十区 9、草地 3、技能 25、十二区 11 张图共 54 张与 PLAN-005、006、008 一致。另核验历史运行器八项 19 张图。未固定种子时目录与包有 1 张图不同，西区与历史对照有 3 张图不同。只固定草地时技能图与参考有 20/25 张不同，008 为 20 张。沿用 008 的同一旧程序重复验证，仍有 4 张差异，本轮没有重跑该额外旧程序对照。
- `python -B checkimpact.py` 在 1.0650959 秒内核对 1,287 份输入、1,263 份生成或同步文件、28 份调度脚本，均无 browse_camera。25 份输入和 28 份生成文件含 set_viewport，分区均关闭浏览。三代镜头测试直接调 world_resize。追加 `impact9b.py` 对照 `42a3350c34177de234754bf7b2f6093d19fed013`，首轮后处理器误写变量名 z，改为实际的 zone 后用时 1.2490413 秒。仅 script.rs 中 SetViewport 和 SetStretchMode 各新增一个受 has_browse_camera 保护的 world_resize 调用，移除两段后与受测前身逐字节相同。2 份输入和 4 份生成文件含 set_stretch_mode，同样未启用浏览。新增三代测试均无两种脚本动作。本兼容组不覆盖后续仅启用浏览时的离屏处理，主线结果另列。

独立程序不依赖构建缓存。`preserve9.py` 留存 2,096 份 Cargo .d 与指纹，核验 10 个独立执行程序，耗时 2.5970682 秒。按计划使用 `release9.ps1` 复核路径、链接、程序和占用，显式 cargo clean 回收 18.7 GiB，耗时 6.3563333 秒。详见 `cache9.json`、`cargo-dependencies9.zip`、`dep-outputs/` 与 `release9.json`。审计 28.4226615 秒，摘要 0.0106880 秒，`python -B deps9.py final` 3.4502832 秒，`python -B report9.py` 1.2781447 秒。`wind/land/audit-final.json` SHA-256 为 `71bf3d9db61247d3047cc986df2d9a05e4644787b63121dd67ddc52060adb359`，`report9.json` 为 `e9fb307e592065dc0719b00b24629daaeec1d0b0959b5db7f9e5dd255dff0448`。逐项命令、程序与日志摘要另见 `wind/land/jobs`、`final-deps.json`。

对照 008、009 的 progress.json，72 个任务身份和返回码逐项一致，未遗漏。return-codes9.json 耗时 0.0201893 秒。这里不把原始失败或附加反例计为直接通过。

#### V06 · 文档、边界和并行开发

- 候选更新了 SD-01 至 SD-03 和所有约定的路线、说明与源码对照。在不改变主检出的情况下运行 `python -B reviewcheck9.py pre`。用 `git merge-tree --write-tree` 和临时解包核实，合并结果相对候选仅有本计划的进度差异。比较批准的 §1 至 §8 并检查两仓差异。24 份 Markdown、220 个相对链接、13 个测试 Python 与 4 个客户端 Python 通过。准备 2.9253353、检查 0.3913655、清理 0.0057312，合计 3.3224320 秒。见 readiness-pre.json。
- 工作分支与工作检出相互独立。21:39:26 至 21:39:30，overlap9/snapshot-213926/snapshot.json 记录 auto-ui `2a0200f51`、`42a3350c3` 与在研副本的指纹。快照准备 2.1142420、比对 1.5717137、含复核 4.4044663 秒。十个目标路径在本地基线及 origin/master `f98e575fb` 上一致。当时 71 个已跟踪改动中的 5 个与候选重叠，首尾目标文件稳定。临时统一 LF 后用 `git merge-file -p --diff3`，script.rs 与 script_cmd.rs 可文本合并。age-2d-window.rs、window2d/mod.rs 各 2 处，schema.rs 有 1 处冲突。
- 后续正式合入复核当时的文件。兼顾 PlayerPad、物品点击和 cursor_active 初始化，保留新增及开发中的分区选项默认值。西区、战斗、掉落等退出清理须在目标准备成功后按旧区判定，成功时保留镜头复位和 HUD 同步。这里仅预检，无写入或合入共享在研副本。兼容组合有单独实测，未用冻结输入推断整个十二区开发现场通过。

outcome: pass · next: review。T-01 至 T-06 完成。AC-01 至 AC-04 见以上范围，AC-05 待独立终审。冻结 Autustry `24d5efb692d3a99acbf7ef145893ab65ede8d338`、auto-ui `42a3350c34177de234754bf7b2f6093d19fed013`。本次未授权 T-08。

### 2026-12-28 · stage: review · PLAN-009 r1

review_scope: final · outcome: pass · next: merge。独立复审人 Codex /root/r9pre 核对批准基线 `947ded2`、工作回执 `5e786251ba8d4c73d18e490411f1294bea4a1777`，AC-01 至 AC-05 通过。T-07 完成。T-08 留待后续正式交付。

- reviewed_commit · Autustry `24d5efb692d3a99acbf7ef145893ab65ede8d338`，auto-ui `42a3350c34177de234754bf7b2f6093d19fed013`。后继 `bdeb2903b4d312b9aeadae3e6ff32a2f20a2d7b6` 仅增加复审报告。可用 `git show bdeb290:docs/reviews/009-browse-world.md` 核对。
- 终审约 6 分 02 秒，独立核实冻结输入、程序、原始失败、修复前后效果、图片和兼容边界。复用了工作阶段实测，无新一轮构建。原始 7 项失败及两个附加反例仍保留。兼容审计相对 §8 证据根为 `wind/wind/land/audit-final.json`，摘要 `wind/report9.json`。三代库测试每代对应 13 个变更文件，驱动直接依赖 12 个，另 1 个 ui_layout.rs 在图形库 agp 的依赖中核实。
- 运行 `python -B reviewcheck9.py work`，检查临时合并树用时 1.0070058 秒。加入复审报告后运行 `python -B reviewcheck9.py reviewed`，临时解包准备 0.4266591、检查 0.1282641、清理 0.0033829、合计 0.5583061 秒。通过 25 篇 Markdown、233 个内部链接、13 个测试和 4 个客户端 Python 文件。合并结果相对候选仅有本计划进度差异，尚未写入主线。

### 2026-12-28 · stage: merge · PLAN-009 r1

prepared · 批准快照、[终审](../../reviews/009-browse-world.md)及主线交付差异已核对。六项与三项 range-diff 均等价。发布与在研副本的命令、程序输入、实际时长和未选范围见[交付报告](../../reports/009-browse-world.md)。

landed · 本地 auto-ui master `2a0200f51 → 42a3350c3`，远端 master `f98e575fb → 5cec99617`，Autustry main `0069acc → ec6ba4a`。原在研逻辑与已审变更分别核实，未将共享在研内容推入远端。

canonical_verified · 交付树与受审临时合并一致。游戏脚本与世界数据代码分别为 `6de21535ca94`、`5a8b700b9627`。浏览验证为 `7b18bdaf9b1c`，Java 报告为 `ec8aa76934cc`。归档前底层和游戏设计分别为 `69cee315736e`、`9cff8d89475f`，总路线为 `497fda777139`。仅同步交付状态和引用。

archived · 正式合入并完成 T-08，8/8。

cleaned · 归档提交 `b44daef`。归档写入与核对 0.5854549 秒，其中 26 个 Markdown、246 个相对链接和 13 个 Python 检查 0.0403618 秒。已核对版本、祖先、路径和 wt-guard，移除五个计划工作树、三个已经落地的分支和两个空分组，9.1882212 秒。独立程序和依赖保留，E 盘隔离缓存复核 1.2553212 秒，清理及复核 3.2067952 秒，共回收约 9.2 GiB。登记 `autustry-009` 暂留 G3 播放器、测试输入与 WindRest 包体、生成顺序及种子差异对照，待 PLAN-010 归档及替代基线保存后释放。outcome: pass。

## 10. 待澄清事项

无阻断。G3 以浏览为边界。选择具体场景和按调用链逐模块实现可以同时进行。战役和创作工具后续单独设计。
