---
plan_id: PLAN-006
plan_revision: 1
review_scope: final
reviewer: Codex /root/review6
reviewed_at: 2026-12-28
outcome: pass
reviewed_commit: 5904406515f551ae99c3d55f4845081d5e06643b
auto_ui_reviewed_commit: ad81eb24a78ecdf4b786a3665cd1bb83e3c9aafb
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-006 r1 · 分阶段窗口启动最终复审

**通过 T-05。** AC-01 至 AC-03 和 AC-04 的独立复核部分满足 [r1 合同](../plans/archived/006-staged-startup.md)。在本次冻结的 WindRest 输入上未发现新增回归。原始 51 项中 7 项仍失败，受控复测的适用范围见下文。T-06 仍待集成，尚未交付。

## 审查对象

复审人是未参与实现的独立 Codex 子会话 `/root/review6`。审查实装、测试程序、冻结副本、原始日志及图像。本轮只运行只读证据和文档检查，未启动产品、构建或统一测试。复审提交仅含本文。计划 §9 由主检出维护者记录。

| 位置 | 基线 | 冻结实现 |
| --- | --- | --- |
| `D:/autostack/.wt/autustry-006/autustry` | `fe868b91ae24c9afa9a3a8877f03b585d2f5b89e` | `5904406515f551ae99c3d55f4845081d5e06643b` |
| `D:/autostack/.wt/autustry-006/auto-ui` | `2fc5db3ce0c790ef4191737b5e23f9014eb5983f` | `ad81eb24a78ecdf4b786a3665cd1bb83e3c9aafb` |

两个工作树均为 `plan-006-staged-startup`，基线是对应实现的祖先，审查开始时无未提交更改。权威计划取 `D:/autostack/autustry` 的 main `63a68ee0cc33eb2cf0d6e6bc28789ee0e52ab890`。批准时的计划文件 Git blob 为 `c6915cab5cd71dea507343bc349801b59bd48d6b`。将勾选框恢复为未勾选后，§1 至 §8 与批准快照相同。

证据根为 `D:/autostack/plan-artifacts/plan-006/autustry-startup`，下文写作 E。Windows x64 MSVC，rustc 1.98.0，auto-lang `65a33ebc6a268b282bf71817cfd798f08f6b1d2b`。`entry-deps.json` 和 `exit-deps.json` 的 781 项、字体、编译器相同。核对 `clean-build.json` 与 `clean-unit-build.json` 的 546 项、工作树 Rust 源文件和构建产物。播放器 SHA-256 为 `b5b3a49e970e83a2eed09c25a3a424956ebfc432c148f46c4e41cce456db8a55`，Studio 为 `55f0980b8c3b795ab8df7c8f6dac6d22082752124a37d24fd6b38f5913f4eb60`。

## AC-01 与 AC-02 · 启动顺序和反例

- `crates/autographics-auto-driver/src/bin/age-2d-window.rs` 的 `main` 在原同步解析前分流。`age_2d_boot/mod.rs` 的 `Boot::redraw` 收到加载帧 `Presented` 后才调用 `begin`。`window2d/prepare.rs` 用同一 `AssetSource` 跟踪嵌套读取，`window2d/mod.rs` 共用解析器。`paint.rs` 的时间变量只移动图标。窗口绘制的是已完成的工作量和阶段权重。
- 核对 [staged.py](../../tests/age_boot/staged.py) 与 `E/acceptance` 的文件机会锁、进程号、可见 HWND 和事件序列。目录的首次呈现、开始读取、项目帧依次在 731005、731012、1092230 μs，HWND 9768510。移除目录后的独立包为 542007、542016、926184 μs，HWND 4588878。两者交接时均为 tick 0，退出时为 17、18。固定步检查还核对录制、调用次数、状态和含丢帧的计时预算。
- 第二张图集阻塞时，`resize` 在 1194474 和 1449542 μs 均为 1/2、52%，接管保留 842×477 客户区。`cancel` 在同一阻塞点以 0 退出，无项目帧或模拟报告。窗口关闭丢弃接收端并置取消标志，不等待系统读取。原生对照中，中止时读两次，继续时会再读 `next.json`。
- `PreparedWindow2d::upload_batch` 验证当前地图图集实际尺寸，批次受 8 张和 4 MiB 约束，单张超限可独占一批。`finish` 激活初始回调。`crates/autographics-prototype/src/renderer/target.rs` 的 `try_present_frame` 在编码失败时提前返回，成功呈现才允许 `project_frame`。此后用原窗口、设备与目标接管，迁移音频样本，重设计时，才转发游戏事件。尺寸错误的实测在上传前失败，真正绘制失败的丢帧分支由代码复核，未注入设备故障。
- 复看 `E/inspect24-1798440628708028300-{splash,ready}.png` 和同名 JSON。加载页显示 Loading textures、53% 和进度条，项目地图显示 READY。单次系统调用、单张上传和首帧渲染耗时仍可能阻塞相应线程。这里验证应用呈现时序，不推断桌面合成时间或冷启动收益。

### 新增用例时限

均为工作阶段 Windows debug 或 test 增量结果。`E/cases6.jsonl` 中的外层墙钟含 Python 启动、准备、子进程、断言和清理，逐段用时见权威计划 §9 与各自日志。下表前 17 行均为 `tests/age_boot/staged.py --case`，每次独立运行。所有有效新增用例均通过 ≤10.000 s 门槛。

| 用例 | 核对结果 | 秒 |
| --- | --- | ---: |
| directory | 项目文件锁、同窗及固定步 | 1.8578201 |
| pck | Studio 导出后删除目录，独立包加载 | 2.0363906 |
| resize | 两次缩放，等待不涨进度 | 2.2630819 |
| cancel | 文件仍锁定时正常退出 | 1.8075618 |
| bad-project | 项目 JSON 失败 | 0.8521005 |
| bad-pck | 包头失败 | 0.7652134 |
| missing | 缺 swatch.png | 0.9580857 |
| corrupt | 摘要匹配但 PNG 解码失败 | 0.9342921 |
| dimensions | 2×2 声明为 4×2 被拒 | 1.0086398 |
| no-window | 缺窗口参数，退出 2 | 0.1365450 |
| no-source | 无显式输入，退出 2 | 0.1350189 |
| both | 两个资源来源冲突，退出 2 | 0.1385928 |
| script | 批处理冲突，退出 2 | 0.1384559 |
| replay | 回放冲突，退出 2 | 0.1392755 |
| no-staged | 同步入口拒绝启动诊断，退出 2 | 0.1236333 |
| same-report | 拒绝报告重名 | 0.1418561 |
| alias-record | 拒绝大小写不同的同名录制 | 0.1394851 |
| `staged.py --external-project` | WindRest 七区 HWND 3606984 保持，项目帧 4176137 μs | 5.1633545 |
| `window2d::prepare::cancellation_stops_before_next_read` | 嵌套读取对照，依次为 clean、gate-native、native、west5-unit | 0.0774230、0.0770272、0.0796878、0.0951556 |

附加观察见 `sample-times.jsonl`、`demo-outer.txt`、`demo-start.log` 和 `probe-native.log`。0 页、24 页、暂停取图、启动器各为 2.1837028、2.0155099、2.4982920、2.8139090 s。初次遮挡作废 2.7382026 s，探针失败 1.7032506 s，均未当作有效截图。原生初检 0.6740616 s。

## AC-03 · 默认路径和 WindRest

同步入口继续使用原绘制校验和事件循环。`check.py` 的目录、截帧、打包、打包加截帧，以及 `window.py` 分别用时 0.8236675、1.6641931、1.3953520、2.4709184、1.4907448 s，5/5 通过，含清理。目录与包的 640×360 帧摘要均为 `c6668ef1375c31ea869a1bd738e98a269f65da4638881f398d7475c0414f987f`，保留换图、缺图与错误尺寸对照。

兼容证据位于 `E/wind/final`。`audit-final.json` 的 SHA-256 为 `640d8d974d0efaf3810e6ff51fd929ec244c9eed7d5d53a3b2b4e95d74032b89`。逐文件核对 `input.json` 的 2323 项及 15 份历史引用。age-examples `c9a64b7203fd454ca5ff6c983422494eaa0e5554` 与历史开发快照分别对应七区 400、十区 637、十二区 363 个文件。清单名为 `clean-sources.json`、`current-sources.json`、`west-sources.json`。兼容副本通过 `E/sync6.py` 引入本次变更，保留既有农田、字段与呈现回退。七区新入口使用 integration 播放器 `cfc0fc830ce20576ccd8e70ccdf95925f2267b94e7bb11925f5bd6fb12901f02`。共享目录相对十区快照有 103 处差异，不在本结论覆盖范围。

1. `game/plan.json` 的 51 个任务名与 PLAN-005 完全相同。核对 `run-checks.json`、`jobs/*` 的 72 组回执和子日志，调度层 63 成功、9 失败。原始 51 项有 44 项成功。`current-p11b`、`current-p7a`、`current-p7b`、`current-w2d_25`、`head-on-current`、`source` 因 `project.json` 文本顺序失败。生成副本仅交换第 2673、2674 行，解析结果相同，六项复测通过。
2. `current-p17c` 的 306 项原包为 280985526 字节，触发原上限 268435456。`runtime-current-p17c` 仅去掉九张创作原图后仍报生成顺序错误。`synced-current-p17c` 同时纠正顺序后以 297 项、263054345 字节通过 30 项链，未提高上限。三份清单均与 PLAN-005 相同。原始七项失败与 PLAN-005 名单一致，采用上述明确条件后覆盖 51/51。
3. 另一失败 `seed-school` 只固定草地，四张技能图不同。另查随机对照，`pair-random` 的子过程退出 1，有一张草地图不同，西区有三张不同。`seed6.py` 只在临时副本将相应草地、掉落、锻造种子设为 42。独立重算七区 6、十区 9、草地 3、技能 25、十二区 11 张 PNG 的哈希，54/54 与 PLAN-005 同条件图像一致。七区、十区的目录与包结果相同。八个历史运行器用例的 19 张图另核，不计入 54 张。

### 复用的工作阶段运行记录

显式 `cargo build --offline --locked` 和 `cargo test --no-run`，使用开发或测试配置。已查 Studio 的导出路径、脚本子进程、缺文件分支和预备程序。PCK 由已构建的 Studio 在测试中按数据格式导出。旧脚本 `target/release` 路径的播放器及 Studio 哈希与已准备的 debug 程序一致。未发现本次引入的隐式编译。`occupancy.jsonl` 记录统一准备前约 2845 s 等待，14:48:36 进程清单为空。

| 实际范围 | 通过与排除 | 构建 s | 准备 / 发现 s | 测试 s | 清理 s | 构建外总计 s |
| --- | --- | ---: | --- | --- | --- | ---: |
| clean 播放器、Studio | 17 新、5 原通过 | 34.4156171 | 见逐项日志 | 含在逐项时间内 | 同左 | 13.5760485 + 7.8448758 |
| clean 驱动库 | 117 通过，54 未选 | 48.6445069 | 0.2492784 / 0.4650546 | 30.0602467 + 0.0774230 | 含在用例内 | 30.8540603 |
| `runner6/results.json`，重新链接 AGP | 84 通过，0 排除 | 144.8781038 | 0.3053096 / 0.1439824 | 451.0861235 | 含在用例内 | 451.5362858 |
| V04 四路并行 | 72 次，结果见上 | 单列 | 2.6057976 / 0.0581033 | 1611.1583549 | 0.0000069 | 1613.8222925 |
| 其中 gate-native | 185 通过，54 未选 | 136.6432217 | 0.8797938 / 0.7501208 | 100.8573825 | 0.1401629 | 102.6282801 |
| 其中 native | 219 通过，54 未选 | 50.6830986 | 0.7310183 / 0.5392758 | 124.0127276 | 0.1187090 | 125.4027202 |
| 其中 west5-unit | 232 通过，54 未选 | 81.6696555 | 0.6592141 / 0.5443847 | 102.4598068 | 0.1318947 | 103.7958321 |

库预热 248.3294187 s。`E/times.txt` 中 integration、integration-seed、integration-school、west5、west5-school 依次为 78.1113166、21.0271350、39.1349517、92.7934633、156.8343032 s。旧套未改变规模。各代均核对历史选择集合、新增断言和实际通过名称。`summary6.json` 的旧运行器 84 项是历史对照，另以本次 `runner6/run.log` 为准，不重复计数。并发组与其中各模块不累加。

## AC-04 · SD-01 和移交

[设计](../designs/age-2d-rts.md) 的“已有 API 与边界的补充”和“优先验证的通用能力”已明确参数、线程职责、进度、错误、取消、首帧与兼容范围。[首页](../../README.md) 和[验证说明](../../tests/age_boot/README.md#分阶段窗口) 给出运行方法。[路线](../roadmaps/autustry.md) 只更新装载调查状态，未宣告其他候选交付。引擎侧两个通用辅助接口服务于设备提交和音频样本移交，未改变包体限制、业务内容或旧入口默认行为。无旧规范索引写入，无新增目标 ID，文首三组映射保持空数组。

本轮复审的独立只读检查以 Python `perf_counter` 计时。基线、程序、脚本、驱动库与运行器回执核对 1.3871849 s。冻结输入、72 项原始和受控记录、三代测试名及 54 张图核对 2.7446881 s。路径别名、19 张历史运行器截图、字段与随机差异核对 0.5497898 s。均通过，无单列发现或清理成本，无新产品用例。文档及最终基线检查见计划 §9。复审未另行排队，不对其他平台、未冻结的开发输入或合入后的提交作结论。

T-06 负责重新对齐两仓主线、处理集成差异并核验受影响范围，然后按授权发布和归档。输入或语义变化须重新核对相应证据。
