---
plan_id: PLAN-003
status: archived
delivered: true
feature_name: world-camera
author: [codex]
created_at: 2026-12-27
updated_at: 2026-12-27
plan_revision: 1
current_step: 5
total_steps: 6
depends_on: [PLAN-002]
affects: [autustry, auto-ui/autographics-auto-driver]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-003 · 自由相机、锚定缩放与拖建

## 0. 变更摘要

按本轮指令启动[路线 S2](../../roadmaps/autustry.md#s2) 的 E04、E05 与 E09 输入隔离。延续 [PLAN-002](002-world-grid.md) 的世界坐标与建拆规则。

## 1. 目标

在可启动的 Windows 地图窗口内，玩家能用中键平移、滚轮缩放、左键点建或拖建，右键取消。屏幕输入转换为世界格命令，回放独立于镜头。旧版游戏保持当前操作。

## 2. 架构方案

在 AGE 2D 驱动 fixed_v1 模式下增加可选 world_input 配置和会话指针状态。使用物理视口与现有相机正反投影，UI 优先。拖动期间只更新局部预览，释放后把去重的格子发往下一开放步。Auto 仍掌握占地、余额和每座设施的成败。

## 3. 技术栈

Windows x64，winit、Rust、AGE TileMapV2、Auto Script3，Python 标准库验证。使用 debug 产物。避免接入新的第三方内容。

## 4. 需求分析与背景调查

- 基线 Autustry `7ba07c2`，[设计 §3–4](../../designs/age-2d-rts.md)。[旧探针](../../../tools/verify_world.py)依赖五文件目录和完整初值。采用独立可选场景，保留原始探针。
- auto-ui 本地 `4f4f61818` 含 PLAN-001。bin/age-2d-window.rs 的固定步鼠标仅触发 UI，window2d/mod.rs 的 clicked_tile 以物理视口映射世界，UI 留黑只作裁剪，fixed.rs 只把按键或按钮转入本地队列。旧滚轮、背包和手柄输入需保持。
- age-examples `c9a64b7`、auto-lang `65a33ebc6a`。开发中的窗口、角色渲染与样例在独立副本叠加核对。此次授权实施和验证，不直接改写这些主检出。工作树在 `D:/autostack/.wt/autustry-003/{autustry,auto-ui}`，分支均为 `plan-003-world-camera`。证据目录 `D:/autostack/plan-artifacts/plan-003/autustry-camera/`。

## 5. 详细设计

- 只在显式启用时使用新路由。缩放保持鼠标下世界点，缩放上下限及世界边界可配置。边界截断时优先保持地图可见。窗口与脚本测试共用输入实现。焦点丢失、取消、离窗、重设和视口变化应清空未提交的拖建。无有效指针时不发令。
- 只允许世界内开始拖建。UI、模态、文本焦点和留黑优先。按配置格距沿指针路径补齐稀疏事件，重复格只提交一次。拖建期间不扣款。提交时按顺序发送带原整数坐标的命令，保留每座 2×2 事务的独立校验。移动与缩放本身不写录制。
- 用本仓图集展示地表、矿脉及施工反馈。暂不涉及生产物流、多选指挥、旋转、触屏或完整 HUD。

### 规范增量

SD-01 · 在 `docs/designs/age-2d-rts.md` §3 更新 E04、E05 的接口、启用和兼容边界（AC-01 至 AC-03），另写场景操作与验证说明。路线图继续保留未完成的 S2 功能。

## 6. 测试设计

| 项目 | 入口及预期 |
| --- | --- |
| V01 | 新增驱动单元测试，从实际项目加载。检查中键方向、非中心锚点、不同物理尺寸、边界夹取、最小和最大缩放。 |
| V02 | 驱动真实 UI 与脚本队列，含模态或控件、留黑、失焦、离开、取消、重置、反向拖动与插值。比较完整录制事件及状态。 |
| V03 | 新场景经 age-2d-window 窗口投递鼠标消息，检查画面与状态、取消无命令，重放同轨迹。原 verify_world.py 与 verify_fixed.py 保留原始断言。 |
| V04 | 对照上次兼容集，复跑 WindRest Haven 已提交七区、在研十区，保留全部原始脚本与窗口、Studio、runner 检查。报告版本差异、失败或缺测，不缩减分母。 |

## 7. 验收标准

- AC-01 work · V01 无边界截断时锚点漂移 ≤ 1 物理像素，缩放或换视口后拾取正确。
- AC-02 work · V02、V03 只在释放时提交，格子、序号、所属步可复查，取消和 UI 捕获无泄漏。原始回放与实际世界状态一致。
- AC-03 work · V04 无新增回归，明确基线和在研状态。保留原验收条件与测试规模。新增用例含子进程 ≤ 10 秒，独立记录时间。
- AC-04 review / merge · 复核版本与文档，后续合入、报告与清理分开登记。

## 8. 执行步骤

- [x] T-01 work · 建立 world_input 配置，通用相机与 V01。AC-01。
- [x] T-02 work · 依赖 T-01。接入指针、UI、拖建与队列，补 V02。AC-02。
- [x] T-03 work · 依赖 T-02。接入场景及可视反馈，验证 V03，准备 SD-01。AC-02。
- [x] T-04 work · 依赖 T-02。引擎集成与 V04 兼容复测。AC-03。
- [x] T-05 review · 依赖 T-03、T-04。独立复审 AC-01 至 AC-04。
- [ ] T-06 merge · 依赖 T-05。合入与归档。AC-04。

## 9. 复审记录

2026-12-27 · stage: new · PLAN-003 r1 · outcome: pass · next: work。按用户指令进入执行。§5–8 为首轮执行边界，V01 至 V04 待实测。

### 执行记录

2026-12-27 · stage: work · PLAN-003 r1 · outcome: pass · next: review。T-01 至 T-04 完成。AC-01、AC-02、AC-03 和 SD-01 有实测证据。

- §4 的两棵实施工作树均在 `plan-003-world-camera`。Autustry 起点 `b7b2bce36e0bf61ef0bdb9ac8cc55681da699b0b`，受测提交 `f65b958ddcdc45a94818d6267b6431af71aeae70`。auto-ui 起点 `4f4f618188015c49a2459924c06376df792d7bba`，受测提交 `70454d07542cbf0a685bfa00b869536f82ad281d`。场景、SD-01 和补丁在实施分支。用 `git show f65b958:docs/designs/world-camera.md` 查看操作和重现步骤。九文件驱动补丁的 SHA-256 为 `7acce5b6eca2d283c736907d2f3c6627db2bb464e7cc62f8d17f7b2738787f8b`。补丁反向检查、Git 空白检查、三个 Rust 文件的 rustfmt 检查与 87 个链接检查通过。
- 隔离目录采用 §4 所列路径。clean 为独立引擎，gate 为在研引擎快照叠加本计划的代码。现有窗口导入行和补丁上下文不同，按文件三方合并，保留开发中的窗口和渲染代码。仅在隔离副本中将 Cargo 依赖改指同版 auto-lang `65a33ebc6a268b282bf71817cfd798f08f6b1d2b` 的绝对路径。未改动 auto-ui 或 age-examples 的主检出。
- 在驱动目录执行 `cargo build --locked --offline -j 5 --bin age-2d-window --bin age-2d-studio`、`cargo test --locked --offline -j 5 --lib --no-run`。独立版最终构建 66.8174 和 35.9824 秒，叠加版 327.1222 和 119.9750 秒。叠加版播放器构建后只有一处测试路径修订，核对 688 个引擎输入，仅 fixed_replay_tests.rs 变化。已重新编译测试。保留 build-times.txt、wind-gate/before-pan-test 和 wind-gate/engine-at-test.json。构建独立计时，不作为验证用例。
- 独立播放器 SHA-256 为 `6c0e8d1c82765d840815ac287358916123e3947dcd425d536a14c59e6f9514e3`，叠加播放器为 `1e15cb3a78f0a9759873580ad98bd784fc8c66b91381a3f74d6b17f01789e991`。本机实施树 out 目录留有独立版可执行文件和场景，未纳入版本库。

#### V01、V02 · 驱动

`cargo test` 生成的驱动测试程序逐条执行 `--exact window2d::tests::fixed_replay_tests::<用例>`。计时含进程和临时项目准备、清理。两套全部通过。原始记录见 clean-nine/times.txt、wind-gate/checks-native/result.json。

| 用例 | 独立版秒 | 叠加版秒 |
| --- | ---: | ---: |
| world_camera_letterbox_preserves_access_to_edges | 0.5124 | 0.2600 |
| world_camera_pan_clamps_and_cancels | 0.2626 | 1.0441 |
| world_camera_startup_matches_window_and_validates_atlas | 0.5175 | 0.6171 |
| world_camera_zoom_and_pick_after_resize | 1.5545 | 0.5726 |
| world_drag_deduplicates_stages_and_replays | 0.7713 | 0.5987 |
| world_drag_disabled_button_blocks_world_until_hidden | 0.6706 | 0.2905 |
| world_drag_sparse_pointer_does_not_cross_ui | 0.6669 | 0.3206 |
| world_drag_text_focus_blocks_until_cancel | 0.6976 | 0.3826 |
| world_drag_ui_cancel_and_legacy_isolation | 0.9905 | 0.5530 |

实测反例在 before 和 old-edge。禁用按钮漏发了 x=8，留黑时只能平移到 x=0，宽屏首次拾取得到 x=2，稀疏移动跨按钮提交六个锚点，文本框空动作触发未知命令。修正后，独立控制脚本在 gate-edge 和 after-gate 分别观察到禁用按钮零提交、最左格 −2、宽屏 x=1、跨按钮零提交、退出文本框后一次提交。合计 6.4908 秒。整段检测启用后，新增的中键测试曾误将穿过按钮的斜线当作空白路径而失败。保留取消断言，增加绕行控制，仍要求相机到达 (−8,−8)。

#### V03 · 实机和回放

`python -B tools/prepare_camera.py --out <camera>` 后，执行实施树 world-camera.md 的两条验证命令。证据目录以 window、frames 开头。下列为最终版本，秒数包含子进程，外层含 Python 启动。无全局鼠标操作。

| 版本 | V03.window | 窗口外层 | V03.frames | V03.pck | 截图与包外层 |
| --- | ---: | ---: | ---: | ---: | ---: |
| clean-gate | 3.6345 | 4.2417 | 1.3359 | 1.8730 | 3.6586 |
| gate | 6.5537 | 8.0066 | 1.2730 | 5.0371 | 7.1206 |

两版窗口均为 800×800 物理像素，右移 50 像素后在 (200,200) 缩放，漂移 0 像素。独立版第 47 步提交四座，重播至 72 步。叠加版第 51 步提交四座，重播至 76 步。差异来自窗口投递时刻，分别对比各自录制与完整轨迹。跨步按住和取消不扣款，五帧验证候选及已建各增加四个四边形，地形分块无重建。独立版 built.png 与文档图片字节一致。

早期模拟消息分次投递时，真实光标在窗口外导致系统插入离窗事件，拖建按预期取消。见 window-v4/window.log。现用连续消息模拟每个手势，单测离窗、失焦和右键取消，另在脚本中跨步保持预览。首轮截图外层耗时 11.4333 秒超限，最终两版保持原断言和 10 秒上限通过。

兼容入口复跑结果如下。未修改历史测试。

| 程序和选择 | 证据目录 | 结果和外层秒数 |
| --- | --- | --- |
| verify_world.py，含 map_probe、Studio 和 PCK | world-clean-gate | 9/9，4.6987。独立 map_probe 编译 2.1449 秒 |
| verify_fixed.py，v02、v04、v06 | fixed-step-j_qjhocz | 14/14，4.4798 |
| verify_fixed.py，--pack 和 v07 | fixed-step-whqcf5sm | 6/6 加 v02.bulk，4.5749。打包 0.3700 秒包含在内 |
| verify_fixed_window.py，v06、v08 | fixed-window-1pjp1av_ | 2/2，6.3873。故障冻结于第 2 步，正常场景 56 步 |

并发构建期间 v07 的旧包回放先后耗时 24.5756 秒和外层 10.1233 秒，均记为超限。保留 fixed-step-kmk3g5cb、fixed-step-cu6j15bu。负载下降后同命令和输入完整通过。

#### V04 · WindRest Haven

AC-03 通过。基线是 PLAN-001 手柄修复时的兼容集，age-examples `c9a64b7203fd454ca5ff6c983422494eaa0e5554` 的七区项目和本轮开跑时冻结的十区项目。原脚本、既有超时、用例名和图像断言保留。旧脚本耗时独立记账，不按新用例拆减。专用测试目录中旧脚本要求的 release 路径放入已核对哈希的 debug 产物。运行前核查全机进程，固化输入并分开调度两批 51 项。未停止其他开发任务。

- 本机 wind-gate 目录内用 `python -B -u rustsuite.py native` 运行窗口与 Studio 179/179，包含手柄热重载、原 170 项和新增 9 项。16 个固定步用例单独计时，其余 163 项单线程含 ignored，合计子进程 239.3769 秒。独立旧运行器 `rustsuite.py runner-unit` 为 84/84，503.6812 秒。旧运行器在 windrest 执行，只依赖这两版间未改变的 AGP，核对同一测试程序、输入及完整结果后沿用。
- 首轮 windrest 运行 `python -B -u game.py 3` 为 51/51，1754.1156 秒。最终 wind-gate 重新执行全部 51 项，1418.2981 秒，无重试。含 P7–P17 两版各 33 项、W2D 18/19/22/23/25、交叉验证、双战斗模式、锻造、装备、掉落、职业、生成一致性和 8 组旧入口的 19 张截图。旧版本 7/7 区、201 条命令，目录与包 15 个字段和 6 张图相同。在研版 10/10 区、331 条命令，20 个字段和 9 张图相同。两版共 15 张图和 PLAN-001 参考图逐字节相同，历史字段仅播放器和在研项目身份变化。
- `python -B audit_final.py` 在 wind-gate 通过。输入清单 clean-sources.json 共 400 文件、current-sources.json 共 578 文件，SHA-256 分别为 `01287090b4becd12931d50d72fa180df4ff863ce4a6399552ae14daeb569a198` 和 `14b9436daf14d91404bfc9fa033db8b9d32abed072ec4828143e05eae819b851`。engine-at-test.json 为 `846bf511efa9eba1ba85a14002802add68f3d0e387eca662397e2729f4cdb73e`。audit-final.json 为 `1015afff1744ad2e1465748886ae15d10768dc724f2943f6f6ed7e6115fa62c8`。此时主检出已有 15 个登记文件变化，未将其混入原始快照。

#### 补充验证 · 开跑后发生的在研变化

另取后续工作树验证，结果与 V04 的 51 项分列。21:36 的 wind-followup 快照中，12 个敌人的前摇值尚未同步，且 battle_hud.png 尚未写入。生成检查、目录加载及交易在该副本失败。已用 wind-sync 独立副本定位，未写回开发目录。

21:47 再取 wind-live 快照（584 文件）及同时期 auto-ui，包含战斗 HUD。recent 目录叠加本计划，plain 为完全相同的在研源码去掉本计划。两边均另建 debug 播放器。叠加版 verify_field.py 通过，198.7814 秒。verify_w2d_25.py 含验证链通过，72.8595 秒。目录与包对照通过，91.6210 秒。V03.window 2.7234 秒，外层 2.9779 秒。V03.frames 1.2332 秒，V03.pck 1.5077 秒，外层 3.0947 秒。

该补充版 verify_trades.py 第 125 行体力断言在叠加版和未叠加版都失败，预期 48，实际 51。对比 window2d/sword_flow.rs，新增法力逻辑时删去了原有 work_cost 和命中扣费，配置的战斗消耗为 3。与本计划无关。保留现有测试、开发中的战斗代码和对照日志，不把补充版计入基准全量通过数。是否继续保留该体力规则归 WindRest 战斗设计决定。

#### 交接

执行契约为 `b7b2bce:docs/plans/003-world-camera.md` 的 §1–8，完整原文件 SHA-256 为 `92cbefc0e4285d7103573a604823820c9e3048d4c7fefdf0d706b334c8b9be58`，仅更新执行状态、任务勾选和证据。T-05 须独立复审 AC-01 至 AC-04 与 SD-01。T-06 另行合入、归档和清理。

### 最终复审

2026-12-27 · stage: review · PLAN-003 r1 · review_scope: final · outcome: pass · next: merge。独立复审者 `camera_final` 按交接提交 `88f6d4d` 核查了 Autustry `f65b958` 和 auto-ui `70454d075`。AC-01 至 AC-03、AC-04 复审部分和 SD-01 通过。复审者独立核算了录制、逐步状态、截图、PCK、修复前后反例和两轮兼容集，未重新构建。T-05 完成。正式复审记录在实施分支的文档提交 `61af505a35e52d7b6f565879432ac4799264da59`，可用 `git show 61af505:docs/reviews/003-world-camera.md` 查看。T-06 尚未执行，后续合入时补仓内相对链接、归档、发布报告并清理。

额外体力对照在 wind-live/compatibility.md。独立的 restore-combat-stamina.patch（SHA-256 `3e61f6146337d12452865d9fb8e2911c6e67f1e3b847012140d7804d0f7cfbcd`）仅在隔离目录试验，保留新版法力机制。原交易和战斗 HUD 专项均通过，前者日志跨度约 296 秒，后者外层 187.9819 秒。原在研版、叠加 PLAN-003 版、再恢复体力的版本各自目录及包的 9 张图和除播放器身份外的 19 个字段均相同。补丁未合入任一仓库，未改变本计划的受审提交或原始兼容性结论。

### 合入与归档

2026-12-27 · stage: merge · PLAN-003 r1。按用户授权合入两个主分支。prepared、landed、canonical_verified 完成，Autustry 快进到 `2197db2`，auto-ui 本地 master 快进到 `70454d075`，远端 master 为 `33f6b8636`。受审版本和交付版本内容等价，见[复审](../../reviews/003-world-camera.md)和[交付报告](../../reports/003-world-camera.md)。归档提交 `4c83aa6`。108 个链接和锚点、主线归属、三棵工作树保护检查通过。三棵工作树和已合入分支均已通过 Git 清理。试玩文件复制到主检出的 out 并逐字节核对。自动审批拒绝删除空父目录，T-06 仅剩这一项。本机保留 autustry-003 具名兼容性证据，供 PLAN-004 的同输入对照和在研差异复核。

## 10. 待澄清事项

当前无阻塞。大地图性能和多层建造另行验证。
