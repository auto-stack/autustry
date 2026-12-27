# PLAN-004 r1 · Breakwater 建造与资源面板最终复审

2026-12-27 · review_scope: final · verdict: pass · 第 1 轮

独立复审者 Codex 子代理 `/root/builder_final`，未参与实施。AC-01 至 AC-03、AC-04 的复审部分与 SD-01 通过。没有阻断发现。结论只覆盖以下两棵实施树及具名冻结输入。主线尚未交付，T-06 待合入者处理。

## 契约与基线

[共享计划](../plans/archived/004-builder-hud.md)的批准提交为 `7b54d2eac69ca6591e24ec7c80e259123927de5e`，文件 SHA-256 为 `c9068d5b7de8a1520d611f970f8a34a34335f458f16b78a34901aa04b2d2857b`。主检出交接提交为 `2e305b2ead4d8d7d05c8a4c157f9d0b3f88c1544`。比对 §1–8，只有 T-01 至 T-04 的勾选变化。依赖 [PLAN-003](../plans/archived/003-world-camera.md)。

实施根为 `D:/autostack/.wt/autustry-004/`，分支均为 `plan-004-builder-hud`。已核实工作树归属、祖先关系和提交，开始与记录结论前均无未提交改动。本复审文档另行提交，不改变下列 reviewed_commit。

| 工作树 | base | reviewed_commit |
| --- | --- | --- |
| autustry | `7b54d2eac69ca6591e24ec7c80e259123927de5e` | `3f1ad6b0040bfd6a204c55076fd86ae4ddf5eda9` |
| auto-ui | `70454d07542cbf0a685bfa00b869536f82ad281d` | `2fc5db3ce0c790ef4191737b5e23f9014eb5983f` |

Auto 依赖 `65a33ebc6a268b282bf71817cfd798f08f6b1d2b`。age-examples 基线 `c9a64b7203fd454ca5ff6c983422494eaa0e5554`，在研变动另按快照核验。证据根为 `D:/autostack/plan-artifacts/plan-004/autustry-hud/`。Windows x64 调试播放器 SHA-256 分别为 `9f5ce5cc6e2a846fb04f2ce3de7c0cc6c079e5c677db51606b921a6f57051817` 和 `461a2f6395de12c940709ff4bcce54584f12078e7acde387885f96e5ee0c1874`。脚本、场景五文件、播放器与 Studio 对应 `validation1` 和 `overlay-check` 的 `inputs.json`、`receipt.json`。WindRest 以 `wind/final` 的 `scope.json`、两版 sources、engine-at-build/test 和 `wind/school/engine-bound.json` 为准。

## 独立核验

本轮用只读 Python 检查原始 JSON、日志、图像字节与 Git 对象，另审读实现、测试及两张实机图。未重建、重跑播放器或启动全量回归，未新增产品用例。下表总耗时含进程启动和退出，准备、发现、清理未分项测量。无构建或资源等待。

| 本轮检查 | 结果与范围 | 总秒数 |
| --- | --- | ---: |
| V01、V02 独立复算 | 两套各 19 份报告，逐步命令、状态、预览、录制和截图检查通过，未抽掉失败命令 | 0.7886 |
| V04 结果与截图核验 | 51 份结果，三组原生测试日志，七区、十区和学派共 12 套目录或包输出，均符合下述对照关系 | 0.3982 |
| 契约、两棵树及调试副本 | 批准文件散列和 13 个引擎文件一致 | 0.4626 |
| 补丁、战斗 HUD 与截图数 | 补丁逐字节等于引擎两提交间的 `git diff --full-index`，战斗 HUD 日志两项通过，两版各 7 图 | 0.3130 |

首次复算用到了 PLAN-002 探针的地形，资金场景第 4 步误判为岩石，定位耗时两次分别为 0.5300、0.4844 秒。改用 [Breakwater 的 ISLAND](../../tools/prepare_camera.py) 并先核对全部水面、岩石坐标后得到表中结果。未修改项目或证据。

### AC-01 · 施工与退款

从 [生成器](../../tools/prepare_builder.py)、[权威脚本](../../src/builder.at) 和 [V01](../../tools/verify_builder_rules.py) 核对每个命令入口。按 100 资金、24 合金另建计算模型，逐格检查边界、地形、占用，再扣除钻机 5/2、传送带 2/0、仓库 12/4。拆除以点击格的 owner 找到实际锚点和类型，按整座成本退还。

两版 `rules/*/report.json` 各 40 步、98 条命令，72 条成功、26 条拒绝。结果码 1 至 8 的拒绝次数依次为 5、4、2、2、4、2、5、2。核对完整状态含显式清零键。第四格水面、岩石或重叠均不留残格。仓库从右下格拆除后同批再拆锚点只退一次，后续重建可用。重置后旧会话待发拆除未执行。

### AC-02 · 输入、预览、画面与重播

沿 `bin/age-2d-window.rs` 的失焦、离窗、鼠标和键盘分派，以及脚本入口跟到 `window2d/world_input.rs`、`builder.rs`、`fixed.rs` 和 `fixed_vm.rs`。工具卡绘制和命中共用物理边界。取消清除拖动，只有释放提交。试算读取下步队列并在状态副本上按序调用同一 Auto 钩子。HUD 余额直接来自已结算状态。

- [V02 输入](../../tools/verify_builder.py) 的 `guards` 无命令。`pending` 中下步钻机占用两格，第三步传送带不影响当前预览，三格结果为 5、5、0。`pending-remove` 横跨同一待建钻机两格只发一次拆除。资金和合金分别在最后一个可负担位置后出现 6 和 8。
- [混合拖建](../builder-mixed.png) 和 [拆除](../builder-remove.png) 与原始帧散列一致。画面可读出余额 69/18、设施 9、五绿两红、5/7 和岩石原因。橙框覆盖仓库四格。两版七图一致，取消恢复初始画面。
- `replay/{release,replay,packed-input,pck}` 的四条路径分别比对每步命令、状态和录制，均为 5 步 18 条。先扣 10 资金再退 12/4，最终 71/22、13 座、版本 15，空地返回 7。[真实子窗口](../../tools/verify_builder_window.py) 两版各 54 步 6 条命令，均与自身重播一致，剩四段传送带及 92/24。

### AC-03 · 成本和兼容性

下表复用实施期原始计时，单位为秒。Python 外层含准备、子进程和退出，Rust 取独立启动的用例。新增项均通过 10.000 秒门槛。前三个 Rust 名均位于 `window2d::tests::fixed_replay_tests::builder_tests`。

| 新增检查 | 主要断言 | 独立或旧代 | 叠加或在研 |
| --- | --- | ---: | ---: |
| verify_builder_rules.py | 全状态和拒绝原子性 | 2.0633 | 2.3278 |
| verify_builder.py input | 七组输入及 HUD | 2.9138 | 3.0418 |
| verify_builder.py frames | 七帧、图集、标记与比例条 | 4.2897 | 5.1308 |
| verify_builder.py replay | 包内容与逐步重播 | 2.8230 | 3.3377 |
| verify_builder_window.py | 子窗口手势与重播 | 3.7852 | 3.8892 |
| builder_projects_pending_commands_without_consuming_or_recording_them | 重复试算后序号仍为 1、2 | 0.1523 | 0.1398 |
| builder_rejects_ambiguous_commands_missing_costs_and_invalid_icons | 拒绝重复命令、缺成本、坏图标 | 0.1553 | 0.1697 |
| builder_selection_cancels_stroke_and_reset_restores_first_tool | 换工具取消，重置恢复 | 0.3217 | 0.2614 |
| window2d::builder_hud::tests::palette_hits_only_the_four_visible_faces | 四种尺寸半开边界 | 0.0733 | 0.0750 |

V01 的 project、rejections、build、alloy、funds、reset 内层独立版为 0.008540、0.374687、0.381272、0.339680、0.385029、0.353866，叠加版为 0.007851、0.441878、0.415451、0.440392、0.420646、0.385168。V02 的 input、frames、replay、window 内层独立版为 2.627546、4.034292、2.554914、3.578706，叠加版为 2.698320、4.839957、3.019098、3.698106。其余细项见各组 `timings.json`。

准备独立于用例。已检查启动器、验证器及子调用，使用预备播放器、Studio、探针与测试程序，缺件路径未发现按需编译。学派验证目录名含 release，`school_build.py` 实际复制 debug 产物。调试构建早期失败 100.9723 秒，修正后 37.1623 秒，最终独立版 22.8011 秒。runner、runner-unit、gate-native、native、driver 分别为 73.66、56.37、77.43、84.03、71.29 秒。早期截图探查 21.2180 秒超限，保留记录，最终同探查 6.6007 秒通过。未累计并行时长。

| 复用的既有检查 | 核验结果 | 实施外层秒数 |
| --- | --- | --- |
| V03 相机、实机拖建 | 帧和隔离包通过，四座设施，漂移 0 像素 | 2.8476、2.8470 |
| V03 世界、固定步、包、固定步窗口 | 9/9、14/14、6/6 加 bulk 对照、2/2，故障冻结于第 2 步 | 3.9535、4.8608、4.4257、6.5943 |
| V04 gate-native、native、runner-unit | 183/183、187/187、84/84，范围外分别 54、54、0。旧代包含完整 170 项及 9 项相机 | 83.42、87.25、308.53 |
| V04 游戏和战斗 HUD | PLAN-003 同名 51/51，含 P17c 链 30 项。战斗 HUD 键鼠、手柄、拖放及恢复通过 | 767.04、157.85 |

两代源清单在构建和测试时一致，分别 691、700 项。在研组替换了两条旧格挡规则，旧代保留原断言。逐张核对 `wind/{reference,final}/game/pair/parity` 的目录和包，七区为 201 条命令、15 字段、6 张图，十区为 331 条命令、20 字段、9 张图。同输入除播放器身份外一致，无 builder 字段。十区对 PLAN-003 gate、live 分别有 8、1 张历史画面变动，两组同输入对照均保留该差异。

学派补测只覆盖更新后的相关路径。首构建因上游类型推断失败 82.98 秒，同步同一类型标注后叠加和对照构建分别为 42.65、90.22 秒。两版 field 为 187.11、161.39 秒，十区目录和包为 70.29、82.42 秒，均通过。原学派脚本均在 `spell overlap isolated slot` 失败，耗时 120.09、110.79 秒。两版更新脚本 SHA-256 均为 `1efad628e0e2fbf5cceac4929a03127325440e273f8c6dbc66d9037f3757d2d6`，分别 114.26、115.37 秒通过。保留 `wind/school/checks/{app,control}` 两轮记录，不能将早期失败计为通过或把补测外推为新快照全量验证。

## AC-04 与 SD-01

冻结 [E04、E09](../designs/age-2d-rts.md)、[建造契约](../designs/builder-hud.md)、[操作入口](../../README.md)、两张实机图和 [配套补丁](../../engine/age-2d-builder-hud.patch)。补丁 SHA-256 为 `3e0be03ea3dba6f1c22553368abb3d8f4d25e6b1dc1337a6345eeb24be71a3d5`。配置、占地、结果码、结算余额、队列与回放语义和实际实现一致。既有场景默认关闭面板。E02 的全量 drain 描述仍适用于消费，发布时可补充 `Queue::iter()` 支持只读查看。

`supersedes_spec_components: []`、`new_spec_components: []`、`touched_goals: []` 保持不变。未改写旧规范数据库。[路线 S2](../roadmaps/autustry.md#s2) 未整体交付，旋转、撤销和后续生产物流不在本次验收范围内。

T-06 负责核对合入目标与在研差异、两仓集成、必要的受影响回归、发布、归档及清理。尤其应保留在研报告字段与可选 builder 字段。若代码、契约或冻结输入改变，重新核验受影响证据。本轮未合并、推送或变更主检出计划。
