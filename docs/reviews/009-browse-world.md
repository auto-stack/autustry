---
plan_id: PLAN-009
plan_revision: 1
review_scope: final
reviewer: Codex /root/r9pre
reviewed_at: 2026-12-28
outcome: pass
reviewed_commit: 24d5efb692d3a99acbf7ef145893ab65ede8d338
reviewed_auto_ui_commit: 42a3350c34177de234754bf7b2f6093d19fed013
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-009 r1 · 可浏览世界独立终审

**T-07 通过。** 两仓冻结实现满足 AC-01 至 AC-05。预审发现的视口错误已修复。WindRest Haven 原始 51 项直接通过 44 项，受控补测 7 项通过，保留全部原始异常。当前证据没有显示新增回归。结论限于下列候选及兼容组合，T-08 待授权。

## 冻结对象

独立复审者 Codex `/root/r9pre` 做过只读预审，未参与实现或测试脚本开发。本次按主检出 `D:/autostack/autustry` 的 [PLAN-009](../plans/archived/009-browse-world.md) 工作回执 `5e786251ba8d4c73d18e490411f1294bea4a1777` 终审，交接状态为 `execution_done`、6/8。对比批准快照与交接版 §1 至 §8，统一任务勾选后内容一致。主检出维护者负责 §9 及进度。本文单独提交，保留被审实现的版本号。

两仓均在 `D:/autostack/.wt/autustry-009/` 下，分支 `plan-009-browse-world`。版本、工作区状态和祖先关系在审前、记录结论前复核。

| 检出 | 基线 | 受审版本 |
| --- | --- | --- |
| Autustry | `947ded2d5e97c3f0dc22340a5ce3c286f81c7a32` | `24d5efb692d3a99acbf7ef145893ab65ede8d338` |
| auto-ui | `2a0200f51f32ff4cf8e21cbfd511e5a169fe686e` | `42a3350c34177de234754bf7b2f6093d19fed013` |
| auto-lang | 同组只读 | `b41693a6f91d94e2f07c27c485dc9b5b0084fc8f` |

证据目录为 `D:/autostack/plan-artifacts/plan-009/autustry-world/`。主线用 Windows x64、rustc 1.98.0，预建 dev 播放器及 Studio、test 库测试。核实 app 和 test 构建的日志、首尾源码状态与程序。播放器 SHA-256 为 `ed353282efcfb1972e7eb8563c7aed69ce2be291a971a716bc4a1bd54fa2c042`。新增 Python 入口只调用传入的预建播放器，测试期间未发现隐式编译路径。

## 判据和实证

### AC-01 · V01、V02

对照本机 Java 检出 `40da0047a1b78bd11d384ca5ea82e5722b84e0b5` 与[调用链](../reports/java-world-lifecycle.md)。从 MapPlayDialog 到 Control.playMap、World.loadMap 的普通图路径与带存档的 playSector、编辑器两种试玩入口分开。WorldLoadEndEvent 早于邻接整理，WorldLoadEvent 与控制器继续处理规则及实际首帧又分属不同阶段。这里只验证自有静态地图浏览，未运行来源客户端或验证战役、编辑器、对局与视觉还原。

[菜单](../../client/menu.at)在详情页按当前候选请求切换，收到成功信号后才显示世界。两张图由[同一数据结构](../../client/world.py)生成，运行时使用 AGE 分区、图块、道具和 Auto。核对 `client.json` 的五份源码和导出的 17 个文件，按两个 PCK 清单的偏移与长度逐项读取。正常包 SHA-256 为 `5ad2d776c9bed29a265e7f68c4951a8fc7af427bb0987ae6b48279aa8b9faeaa`。两图中心格 (32,20) 分别选中 Mesa Station 与 Tidal Station，地形和站点颜色另有像素判据。[交互探针](../../tests/client/world_probe.py)的 17 对目录和独立包回执有 39 对画面摘要、相机与会话状态一致。最小缩放分别核对八个站点的已知位置、选框和八个不同标题。

### AC-02 · V03

追踪 `age-2d-window.rs` 到 `window2d/browse.rs`、`world_input.rs` 与普通 UI 回调。普通浏览显式启用，左键沿用点击和拖放，Esc 可回到 Auto。固定步复用平移、缩放和边界计算，保留其步进、笔划与命令入口。中键拖动跨控件、失焦或离窗时取消。图外边界、黑边、按钮、遮挡和拖放分别有原生或播放器对照。在 (720,150) 滚两格后选中 Ridge Relay，相机约为 (12.57, 6.65, 10.24, 5.76)。拖到边缘后左上角为 (0,0)，仍可命中 North Lookout。

预审确认 `aa573008e` 的脚本 SetViewport 未同步浏览镜头。由 960×540 进入 Mesa 后切到 800×600，`runs/world-scaled-attempt.log` 的相机为 (8.25, 5.75, 16, 9)，应为 (8.25, 4.25, 16, 12)。`42a3350c3` 在 SetViewport 和 SetStretchMode 下为浏览模式调用 world_resize。逐项核对修复后两种入口的 scaled、stretch 日志。前者得到原期望，后者为 (9.85, 4.39, 12.8, 9.6)，均在拖动中改变设置，选框与站点检查通过。

[实窗探针](../../tests/client/window_probe.py)从加载到返回始终核实同一子进程窗口，检查客户区九处状态、加载轨迹与退出码。目录、包均为 1200×750 客户区。输入方式为定向窗口消息及 PrintWindow，未验证物理鼠标或不同 DPI 设备。

### AC-03 · V02、V04

清空按钮、点空格均恢复未选中画面。切图后改用当前分区解释坐标，退回再进入同图恢复起始画面与镜头，保留 Night 菜单偏好。坏包 SHA-256 为 `1ec96d56aeb3cec8c5ee776cf76f93cbd4a1f306b802b4e2e2f6f0af3c9213b7`，解析后仅 Mesa 第一格 tile_id 变成 999999。坏图请求停在详情页，错误文字出现，当前地图仍为 main。取消后可进入另一张图并选中 Tidal Station。

`window2d/mod.rs` 对已读入的非初始可选地图隔离文档错误。必需图、初始图、依赖、预算和不安全路径仍有严格负对照。切换在替换旧状态前准备目标碰撞体，原生反例用无效 autobump 验证当前图、相机、玩家位置、访问记录和目标道具未被破坏，修正后同一目标可进入。普通节点的 `try_warp_zone` 经原信号队列在回调结束后通知，每批一个请求。信号无请求编号及分类错误，不能证明并发切换安全。

### AC-04 · V05

核对 `wind/report9.json`（SHA-256 `e9fb307e592065dc0719b00b24629daaeec1d0b0959b5db7f9e5dd255dff0448`）和 `wind/wind/land/audit-final.json`（`71bf3d9db61247d3047cc986df2d9a05e4644787b63121dd67ddc52060adb359`）。兼容组合使用三代历史副本，累计补丁从 `ad81eb24a` 到 `aa573008e54c474ec4f43f81edf625c7d6c450f9`。核对各 15 个文件、795 个语言输入及独立可执行文件。库测试直接依赖 12 个改动文件，另一个 ui_layout.rs 在三代 agp 依赖中。播放器覆盖 11 个，Studio 覆盖 9 个。gate5 只跑库测试。

- 72 次调度的命令回执、日志、返回码和 008 对齐。63 次直接通过。原始 51 项中 current-p11b、current-p7a、current-p7b、current-w2d_25、head-on-current、source 为项目生成顺序问题。current-p17c 的 306 项包为 280,985,526 字节，超过 268,435,456 字节。去掉创作图后仍有顺序问题。按原运行时清单与顺序同时处理，297 项包为 263,054,345 字节，受控七项均通过。
- 七区和十区目录、包分别核对 15 和 20 个字段。与 008 对照仅播放器摘要变化。两组 6、9 张图，加草地 3、技能 25、十二区 11 张受控图均一致。另有 19 张历史图沿用工作回执。未固定时目录与包有 1 张差异，西区 3 张，固定草地后技能仍有 20/25 张不同。保留 seed-school 失败，与前项 runtime-current-p17c 共同计入九次原始异常。
- 确认受测前身与最终引擎仅相差两个浏览开关内的脚本重算。复查 1,287 份输入、1,264 份生成或同步文件和 28 个调度脚本均无浏览开关。工作阶段扫描后新增的 kv_slot1.json 也计入本轮。三代新测试不使用这两种脚本动作。最终主线程序另外运行全部浏览、旧入口及七区实窗。未据此推断开发中的十二区实窗已通过。

### AC-05 · V06

SD-01 固定到[游戏设计的 G3 浏览会话](../designs/autustry-game.md)，涵盖选择、确认、错误和退出。SD-02 和 SD-03 固定到[引擎设计的 E3 与 E4 浏览基线](../designs/age-2d-runtime.md)，涵盖默认关闭、物理像素投影、输入隔离、预载及可恢复失败的界限。复核[总路线](../roadmaps/autustry.md)、[游戏路线](../roadmaps/autustry-game.md)、[引擎路线](../roadmaps/age-2d-runtime.md)、[入口](../../README.md)和[测试说明](../../tests/client/README.md)。未新增独立组件或目标登记，没有改写历史契约。

## 核验时间

本轮仅用 Python 3.14、Git 和文件读取核验，未启动产品、重建或发起统一回归。没有新增产品用例或调度等待。内层计入准备和文件关闭，外层用 PowerShell 秒表计至子进程退出，发现、清理未分计。下表单位为秒，人工走读另计。

| 检查 | 本轮结果 | 内层 | 外层 |
| --- | --- | ---: | ---: |
| R1 基线与文档 | 14 + 10 个变更、8 篇文档的 119 个本地引用、5 份 Python 语法 | 0.4793131 | 0.5972303 |
| R2 主线构建、包及调用 | 两包各 17 项，179 份调用记录，最终选 86 份，核对 G3 和 G2 的 39、14 对画面 | 0.6764420 | 0.7790977 |
| R3 原生日志 | 两轮各 133 项，三代 684 项，运行器 84 项 | 0.0518697 | 0.1513930 |
| R4 兼容回执与画面 | 72 次调度，54 张受控图与 008 对比 | 0.0749804 | 0.1892490 |
| R5 源码和构建 | 三代累计补丁、795 份输入、八次构建及独立运行器，脚本修复边界 | 0.9901757 | 1.1641669 |
| R6 适用范围 | 兼容输入、生成文件、调度脚本、三代新增测试及两份播放器入口 | 0.7378405 | 0.8477532 |
| R7 提交前核对 | 13 个本地引用、各仓身份与状态、AC 及 SD 编号、10 个新增方法 | 0.1935392 | 0.2909706 |

R5 最初把 13 个文件都计为驱动直接依赖，0.2177206 秒发现不符。第二次按 prototype 查档名，0.2728277 秒未找到。复核实际包名 agp 并检查其依赖首行，确认三代各有同一个间接文件。查目录时另一次探查漏掉内层 wind，0.1412137 秒中止，正式核对使用上文实际路径。

### 复用的工作阶段实测

以下用时来自交接版 §9、`ledger9.md`、`runs/`、`testsuite-212434/` 和 `wind/wind9.md`。已有分阶段耗时、原型错误和所有重试保留在工作回执中。时间包含子进程和清理，并发范围不相加。

| 范围 | 结果 | 秒 |
| --- | --- | ---: |
| 主线 app、库测试预建 | dev、test 各一次，修复版 | 248.0180174、57.5322839 |
| G3 目录、包、实窗 | 17/17、17/17、2/2 | 50.2084754、47.5233286、8.9861607 |
| 主线 window2d、studio2d | 93/93、40/40，另 54 项未选 | 38.1980154 |
| G2 目录、包、状态、纹理 | 8/8、6/6、3/3、10/10 | 24.9742762、17.7788000、7.6747150、16.5906598 |
| 启动和七区实窗 | 22/22、1/1 | 24.5224501、4.2873877 |
| WindRest 四路及独立运行器 | 原始 44/51，受控 7/7，运行器 84/84 未排除 | 1745.6317566、386.8572153 |
| 四路中 gate-native、native、west5-unit | 201、235、248 个唯一 ID 全通过，各未选 54。保留 214、284、310 条执行记录 | 106.5608181、91.5228135、115.1421209 |

新增正式用例均满足 10 秒要求。实窗早期诊断曾超时 10.1652834 秒，两个临时平移探针无完整外层计时，均未计为通过。最终实窗保留原阈值、离窗取消和退出检查，目录及包分别为 4.6839626、4.3021981 秒。修复前 scaled 失败 3.4491568 秒。

| world_probe 用例 | 目录秒 | 包秒 |
| --- | ---: | ---: |
| anchor | 2.7544853 | 2.4509764 |
| blocked | 2.6218681 | 2.2464443 |
| broken | 2.7740381 | 2.4666546 |
| clear | 3.0700207 | 2.8627900 |
| delta | 2.9716571 | 2.5066993 |
| edge | 2.7442009 | 2.4481100 |
| keyboard | 2.7485469 | 2.4727639 |
| leave | 2.5571038 | 2.3732058 |
| mesa | 3.0572360 | 2.7855872 |
| pan | 3.0452371 | 2.7325165 |
| recover | 2.4671917 | 2.5520595 |
| reenter | 2.8736070 | 2.7182867 |
| scaled | 2.5981143 | 2.4649191 |
| sites-delta | 4.0874805 | 4.6312268 |
| sites-mesa | 4.4123159 | 4.7008552 |
| stretch | 2.6119346 | 2.4928017 |
| switch | 2.8134374 | 2.6174316 |

新增 test 用例完整前缀为 `window2d::tests::`。三代副本各按相同 ID 单独核实，最长分别为 0.2665212、0.2985071、0.3289162 秒。下列为最终主线逐例秒数。

- `browse_tests::browse_clamps_edges_and_resets_on_warp` 0.3963742 秒
- `browse_tests::browse_consumes_controls_and_cancels_interrupted_pan` 0.4731169 秒
- `browse_tests::browse_zoom_preserves_pick_and_visible_aspect` 0.3835242 秒
- `zone_tests::browse_zone_requires_nonempty_bounds_and_exclusive_camera` 0.1372532 秒
- `zone_tests::failed_collider_preserves_active_map_camera_and_destination` 0.1435436 秒
- `zone_tests::optional_zone_keeps_budget_and_dependency_errors_fatal` 0.1020832 秒
- `zone_tests::optional_zone_never_masks_required_or_initial_map_errors` 0.1114130 秒
- `zone_tests::optional_zone_rejects_bad_cells_before_publishing_any_map` 0.1206535 秒
- `zone_tests::optional_zone_rejects_unsafe_paths_even_for_nested_assets` 0.1013498 秒
- `zone_tests::optional_zone_reports_both_outcomes_to_auto` 0.3757487 秒

**后续门槛。** T-08 若获授权，合入时重新核对实际开发树，保留手柄、物品点击和区域退出逻辑。重点复核 age-2d-window.rs、window2d/mod.rs、schema.rs 的冲突及脚本合并结果，重新验证受影响的入口。本文未合并、归档或推送。
