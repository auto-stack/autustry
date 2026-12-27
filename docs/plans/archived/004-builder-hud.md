---
plan_id: PLAN-004
status: archived
delivered: true
feature_name: builder-hud
author: [codex]
created_at: 2026-12-27
updated_at: 2026-12-28
plan_revision: 1
current_step: 5
total_steps: 6
depends_on: [PLAN-003]
affects: [autustry, auto-ui/autographics-auto-driver]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-004 · 建造菜单、资源 HUD、拆除与合法性提示

## 0. 变更摘要

按用户授权执行[路线 S2](../../roadmaps/autustry.md#s2) 的建造界面与施工反馈，依赖[相机与拖建](003-world-camera.md)。本轮实施和验证。合入本计划另行处理。

## 1. 目标

在原有 Breakwater 地形上能选择设施、读取实时资源、看到当前位置或整条拖建中各锚点能否施工及原因，能从任一占用格拆除并取回原消耗。

## 2. 架构方案

AGE 在 fixed_v1 的 world_input 上增加可选建造工具和 HUD。选择、指针、悬浮提示和缩放为会话表现。释放只提交有序的世界命令。Auto 权威脚本决定每座的地形、占用、两种成本、计数和退还。预览复用同一逻辑，对临时状态依次判定，不写正式状态、序号或录制。

## 3. 技术栈

Auto Script3、AGE TileMapV2、Rust、winit、Python。沿用现有原创图集和地图生成器。Windows x64 debug 验证。

## 4. 需求分析与背景调查

- [设计 E04、E05、E09](../../designs/age-2d-rts.md) 与 [PLAN-003 接口](../../designs/world-camera.md)。Autustry `a611f39` 中 tools/prepare_camera.py 仅用单一 2×2 设施，src/world.at 已支持占地回查，未在窗口暴露拆除。保留旧入口和基线。
- auto-ui 本地 `70454d075`，远端 `33f6b8636`，驱动目录一致。window2d/world_input.rs 负责指针与释放，fixed.rs 负责命令和回放，world_display.rs 和 render.rs 负责画面。仅扩展新配置。在研 WindRest HUD、剑术与角色动画仍在主检出开发，隔离验证两版样例。age-examples `c9a64b7`，auto-lang `65a33ebc6a`。
- 两棵工作树 D:/autostack/.wt/autustry-004/{autustry,auto-ui} 在 plan-004-builder-hud。证据 D:/autostack/plan-artifacts/plan-004/autustry-hud/。沿用 PLAN-003 具名保留的测试工具与 debug 缓存。

## 5. 详细设计

初始方案为 100 资金、24 合金。钻机 2×2 消耗 5 和 2，传送带 1×1 消耗 2 和 0，仓库 2×2 消耗 12 和 4。选择工具后单击或拖动施工。侧栏显示资源、设施数、工具和成本。水面、岩石、越界、占用、资金或合金不足时给出区分提示。拆除在整座设施范围内提示目标，空地不退费，重复拆除不增发。预览与结算按同一顺序处理，允许同批中合法项成功、不合法项拒绝。侧栏与地图输入互斥，取消和失焦不发令。沿用回放和 PCK。物流、采矿产出、旋转、撤销暂不属于本轮。

### 规范增量

SD-01 · 在实施分支更新设计 E04/E09、新样例操作、数据结构、可验证行为和余额语义。旧场景合同保持。S2 继续保留未交付范围。

## 6. 测试设计

| 项目 | 覆盖 |
| --- | --- |
| V01 | 在真实脚本和驱动上验证 1×1 与 2×2、重叠、水面、岩石、边界、资源不足、单次拆除退费和重置。 |
| V02 | 窗口和可重放脚本共用输入。测试侧栏拦截、切换、悬停或拖动、预览不扣费、取消和同批先后次序。实机图、目录与 PCK 同轨迹重播。 |
| V03 | 保留旧固定步、地图与相机测试，按原条件复测。 |
| V04 | 对照 PLAN-003 的 WindRest Haven 冻结集。保留七区、十区的 51 项、原窗口与 Studio 170 项及 9 项相机、旧运行器 84 项。另跑在研战斗 HUD。相同游戏内容下比对目录、包和未叠加本计划的渲染结果。记录在研变动，原断言与失败记录不删除。 |

## 7. 验收标准

- AC-01 work · V01 工具各自成本与占地正确，拆除整座退款一次，失败无残留。
- AC-02 work · V02 菜单可操作，HUD 可读且与实际余额一致。合法与非法可区分，UI 无穿透，预览不污染正式状态，回放状态和逐步命令一致。
- AC-03 work · V03、V04 不新增回归。新增用例连准备和清理不超过 10 秒，原有长验证独立计时。
- AC-04 review / merge · 复核交付范围与 SD-01，合入与归档另行登记。

## 8. 执行步骤

- [x] T-01 work · 场景、工具配置、Auto 判定及 V01，AC-01。
- [x] T-02 work · 依赖 T-01 接线。指针、试算与资源 HUD，AC-02。
- [x] T-03 work · 依赖 T-01、T-02。窗口、截图、包回放与 SD-01，AC-02。
- [x] T-04 work · 依赖上述实现。兼容性和 V03、V04，AC-03。
- [x] T-05 review · 依赖 T-03、T-04。独立复审 AC-01 至 AC-04。
- [ ] T-06 merge · 依赖 T-05。合入、归档与清理。

## 9. 复审记录

2026-12-27 · stage: new · PLAN-004 r1 · outcome: pass · next: work。用户已授权实施，按 §1–8 执行。验收待实测。

### 实施与交互验证

2026-12-27 · stage: work · PLAN-004 r1 · outcome: in_progress · next: V04。T-01 至 T-03、AC-01、AC-02 和 SD-01 的实施完成。T-04 等待游戏长回归。契约为 `7b54d2e:docs/plans/004-builder-hud.md`，文件 SHA-256 为 `c9068d5b7de8a1520d611f970f8a34a34335f458f16b78a34901aa04b2d2857b`。§1–8 正文未变，仅登记任务进度。

- 实施分支均为 `plan-004-builder-hud`，两棵工作树和证据根见 §4。Autustry `9f764e9` 为脚本和演示，`fa1462c` 为 V01，`87e43fe`、`d478017` 为窗口和脚本验证，`3f1ad6b` 为 README、设计 E04/E09、docs/designs/builder-hud.md、两张实机图与配套补丁。SD-01 已包含余额含义、命令顺序与复现命令。沿用自有 Breakwater 资产，旧启动器和测试保持原样。
- auto-ui `0f2c5b686` 与 `2fc5db3ce0c790ef4191737b5e23f9014eb5983f` 为可选面板、输入、权威试算、绘制和测试。为读取下步队列，在 AGP 的 core/events.rs 给 Queue 增加只读 iter。新增配置未启用时不绘制面板，不输出 builder 字段。补丁 SHA-256 为 `3e0be03ea3dba6f1c22553368abb3d8f4d25e6b1dc1337a6345eeb24be71a3d5`，已在两个临时索引分别从本地 `70454d075` 和远端 `33f6b8636` 正向应用，比对 13 个 blob 均与 HEAD 相同，反向检查也通过。
- Auto 依赖 `65a33ebc6a`，age-examples `c9a64b7` 及冻结在研树。Windows 调试构建复用 PLAN-003 的 target，隔离副本只重定位 Cargo 同级路径。clean-driver 第一次编译 100.9723 秒，因窗口退出时汇总预览需要可变会话而失败。改传可变借用后 37.1623 秒通过。早期截图探查 smoke1 在并发构建下耗时 21.2180 秒，超出单项预算，仅作诊断。完成输入和队列调整后，独立窗口与 Studio 构建 22.8011 秒。重新用 Cargo JSON 解析探针依赖 13.9388 秒，rustc 编译 map_probe 2.1566 秒。构建与用例分开计时。
- 独立播放器 SHA-256 为 `9f5ce5cc6e2a846fb04f2ce3de7c0cc6c079e5c677db51606b921a6f57051817`。实施树 out 目录的播放器与脚本生成的五个文件均逐字节核对。check_launch.py 通过 launch-builder.cmd 实际启动并向该子窗口发出建造、取消和拆除手势，含退出 3.5924 秒。未纳入版本库。
- 叠加测试仅在副本进行。以在研快照和旧测试快照各自为一方，以 `70454d075` 为基线，叠加同一批 PLAN-004 文件。schema.rs 的 Game2dReport 插入点冲突，保留角色、装备、战利品、锻造等字段及新增可选 builder。构建前后校验输入。叠加版播放器 SHA-256 为 `461a2f6395de12c940709ff4bcce54584f12078e7acde387885f96e5ee0c1874`。

#### V01、V02

下表为 game4.py 调用实施树验证器的实测秒数，含 Python 启动、子进程和清理。命令、脚本及程序散列、逐例计时和原始输出位于 validation1、overlay-check 的 receipt.json、对应子目录和日志。所有用例均通过。

| 项目 | 独立版 | 在研叠加版 | 观测 |
| --- | ---: | ---: | --- |
| verify_builder_rules.py | 2.0633 | 2.3278 | 40 步、98 条命令，包含拒绝、占地、拆除、余额下限、重置 |
| verify_builder.py input | 2.9138 | 3.0418 | 七组输入，含侧栏拦截、取消、越界和水、等待中的占地与退款、未来步排除、合金与资金不足 |
| verify_builder.py frames | 4.2897 | 5.1308 | 7 张实际渲染帧，比对图集、占地颜色、余额区、取消、拆除与 5/7 比例条，两版七图逐字节相同 |
| verify_builder.py replay | 2.8230 | 3.3377 | 目录与隔离 PCK 的指针输入和录制重播均为 5 步 18 条，余额 71 和 22，设施 13，版本 15，末次空地拆除返回 7 |
| verify_builder_window.py | 3.7852 | 3.8892 | 实际子窗口，独立版 1280×880、54 步，仅 6 条命令。四条传送带留存，从非锚点拆除钻机，余额 92 和 24，重播逐步相同 |

#### V03

在独立版复跑历史脚本，使用原相机和地图输入、重新编译的地图探针。validation1 中 camera 为 2.8476 秒，包含帧及隔离包。drag 为 2.8470 秒，窗口建成 4 座，重播至第 72 步，锚点漂移 0 像素。world 为 9/9、3.9535 秒。fixed 为 14/14、4.8608 秒。pack 为 v07 六项及 v02.bulk、4.4257 秒。fixed-window 为 2/2、6.5943 秒，故障冻结于第 2 步，正常用例 57 步。以上均为外层耗时。

#### V04 · WindRest Haven

首次验收在 wind/final 目录，来源为 PLAN-003 保留的 gate 源与当前在研快照，两者都叠加了 `2fc5db3ce` 相对 `70454d075` 的全部实现。登记的项目基线见 scope.json、current-sources.json、clean-sources.json 和 test-scope-source.json。旧一代与在研窗口的源码分别记录 691、700 项散列。旧测试中两条格挡规则已经由在研开发替换，另有 6 条新增和 13 条内容调整。分别按各自原始源码运行，未放宽断言。独立参考组 wind/reference 先对同输入执行 pair、field、trades，分别用时 137.80、266.20、555.49 秒，并行墙钟 557.83 秒。当前配置允许轻击消耗 0 点体力，保留原规则测试。

准备使用离线锁定的 debug/test 构建。先检查全机负载，在独立目录与已有增量缓存上限流串行编译。其他开发任务继续运行，未结束他人进程。复用上轮测试的 wgpu-core codegen-units=4 链接设置。build-times.txt 中 runner 73.66 秒、runner-unit 56.37 秒、gate-native 77.43 秒、native 84.03 秒、driver 71.29 秒。源文件与二进制在运行前后核对，保留独立测试可执行文件和输出，不在用例中临时编译。下表记录本轮新跑的结果，各组有并行，耗时不相加。

| 检查 | 外层秒数 | 结果 |
| --- | ---: | --- |
| rustsuite.py gate-native | 83.42 | 183/183，保留最初 170 项、9 项相机与全部 4 项建造测试 |
| rustsuite.py native | 87.25 | 187/187，含在研基线 183 项及 4 项新测试。两套均实际执行手柄热重载 |
| rustsuite.py runner-unit | 308.53 | 84/84，旧入口整套运行 |
| game.py 4 | 767.04 | 51/51 首轮通过，含两版 W2D、双战斗入口、P7–P17、装备、锻造、掉落、职业、导出、目录与包。current-p17c 的 30 项链式检查全部通过，旧入口 8 组共 19 张截图 |
| field.py | 157.85 | 城镇与战斗快捷栏、键鼠、手柄、拖放、拒绝、解绑、跨进程恢复和返回 |
| audit_final.py | 13.29 | 核对源、实测日志、测试名、可执行文件、历史差异及同输入结果。见 audit-final.json、game/summary.json 和各组 result.json |

新增 Rust 测试在旧代与在研版分别单独启动，计时含进程和临时文件清理。待发队列试算 0.1523 / 0.1399 秒，非法配置 0.1553 / 0.1697 秒，切换取消与重置 0.3217 / 0.2614 秒，工具卡片命中 0.0733 / 0.0750 秒。原有长测试仍按原标准执行。早期的 smoke1 另在正式独立版按原脚本复跑，含进程共 6.6007 秒、5 张图完全相同，见 smoke-final.log。

七区为 201 条命令、15 字段、6 张图，十区为 331 条命令、20 字段、9 张图。每版均验证目录与隔离包，且与不含 PLAN-004 的同输入参考组逐张同散列，字段只差播放器身份。七区仍匹配所有历史画面。十区美术在先前开发中更新，较 PLAN-003 gate 差 8 张、较 PLAN-003 live 差 1 张，这两组差异在参考版与候选版完全一致。未改写历史对照图。

#### 在研快照更新后的补测

首次全量验收期间主检出仍在开发。audit-final.json 登记 12 个剑术学派相关文件。再次冻结时另有 verify_school.py，共 13 个变动文件及 AGE 的学派、技能、绘制与手柄等在研代码。另取 wind/school 下的 297 个游戏文件，同时制作不含本次改动的对照与叠加 PLAN-004 的副本。没有改写主检出。补测只覆盖受影响的运行路径，完整 51 项的基线仍为上一节的固定输入。

等待其他 AGE 构建 73.86 秒。首个在研副本因 school_fx.rs 的 diamond 参数类型推断失败，耗时 82.98 秒。工作中的上游随后已明确参数类型，两份隔离副本都只同步此处 dx 和 dy 的 f32 标注。见 original-school_fx.rs、before-annotation.json 与 engine-bound.json。叠加版和对照版的离线 debug 构建分别为 42.65、90.22 秒。

- 叠加与对照的 field 战斗 HUD 均通过，分别用时 187.11、161.39 秒。十区目录与隔离包分别为 70.29、82.42 秒，均为 331 条命令、20 个字段、9 张截图。除播放器身份外两版逐项相同。
- 两版的首份在研 verify_school.py 都在直接编辑临时存档后未得到有效存档路径，分别于 120.09、110.79 秒触发 spell overlap isolated slot。旧脚本仍保留失败记录。开发者后续的原样验证脚本 SHA-256 为 `1efad628e0e2fbf5cceac4929a03127325440e273f8c6dbc66d9037f3757d2d6`。它改用训练目标获得技能点，并用游戏生成不带学派扩展的存档。两版分别用时 114.26、115.37 秒，鼠标、手柄、技能前置、30 点分配、冷却叠加、九种技能、渲染器切换和旧存档均通过。详见 wind/school/actual-comparison.json 和 checks/{app,control}。这两轮使用的是在研工程自带的长验证，未在本计划中删除断言。

### 工作交接

2026-12-27 · stage: work · PLAN-004 r1 · outcome: pass · next: review。T-01 至 T-04、AC-01 至 AC-03 及 SD-01 的实施与验证已完成。Autustry `3f1ad6b0040bfd6a204c55076fd86ae4ddf5eda9`、auto-ui `2fc5db3ce0c790ef4191737b5e23f9014eb5983f` 两棵实施树均干净。T-05 须独立复审 AC-01 至 AC-04 和设计增量。T-06 的合入、发布、归档与清理未执行。

### 独立复审

2026-12-27 · stage: review · PLAN-004 r1 · review_scope: final · outcome: pass · next: merge。独立复审者 `/root/builder_final` 按交接 `2e305b2` 复核 Autustry `3f1ad6b`、auto-ui `2fc5db3ce`，AC-01 至 AC-03、AC-04 复审部分及 SD-01 通过，T-05 完成。复算 38 份报告，检查实际日志与画面，未重新构建或运行产品。无阻断项。正式复审为实施树的独立文档提交 `2aa1255e4f39d805f572a6fc3e40d6619c576839`，可用 `git show 2aa1255:docs/reviews/004-builder-hud.md` 查看。实施树的 143 个相对链接与锚点检查通过。T-06 待正式合入、补仓内相对链接、发布、归档和清理。合入时一并区分 E02 中的全量 drain 消费与只读 Queue::iter()。本轮未发布本计划。

### 交付

2026-12-28 · stage: merge · PLAN-004 r1。prepared、landed、canonical_verified。主仓快进到 `c1c2caf`，引擎本地 `2fc5db3ce` 和远端 `6381012db`，复审代码一致。原始版本见[独立复审](../../reviews/004-builder-hud.md)，交付复验、归档与清理见[交付报告](../../reports/004-builder-hud.md)。归档 `9bba66c`。184 个链接及锚点检查通过。三棵工作树经 wt-guard、提交归属和干净性检查后移除，三个分支已删除。保留供 PLAN-005 回归的旧测试源、二进制、截图及原始记录，见具名保留登记。自动审批按策略拒绝移除空父目录 D:/autostack/.wt/autustry-004，T-06 仅剩此项。

## 10. 待澄清事项

当前无阻塞。数值属于局部建造样例，后续经济平衡另议。
