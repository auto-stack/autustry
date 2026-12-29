---
plan_id: PLAN-013
plan_revision: 1
review_scope: final
reviewer: Codex /root/review13
reviewed_at: 2026-12-29
outcome: pass
reviewed_commit: ea63f76d22e87c2473c5d06733093d6bb22204c3
language_commit: 23112279a9820bd99f5f4ad8c9a4b8cce2344b32
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-013 r1 · 方法合成与跨文件依赖独立终审

**通过。** 普通 Auto 的 AV 入口能生成带字段访问和返回语句的只读实例方法。后续模块能显式导入前一轮生成的类型，继续生成并调用方法。没有验证搬运已有方法体、合并多个实现、生成写入方法、复现 javac 回调协议、接入 AGE 或其他后端。

## 审查基线

本审查者独立于实现。主检出 D:/autostack/autustry 交接 8cbc13a1e48fee49647e5b4d1889db9e7e2af213，5/7。源基线 12b0260f383bf7566852d18d3e510f9b4e921f10，批准快照 e6a97eebe0bc81634532ce52988efd8feed8677d。归一化任务勾选后，计划 §1 至 §8 与批准文本一致。核验两仓祖先关系、分支、工作树登记和无未提交实现。当前专树根为 E:/autostack/.wt/autustry-013/。语言仓 Cargo.lock 的 SHA-256 为 95d3482696657d4b1765097b9acde232acb82606bac400c739f704a893d90cf1。

| 仓和分支 | 实施基线 | 待审提交 | 树 |
| --- | --- | --- | --- |
| autustry · plan-013-cte-methods | e6a97eebe0bc81634532ce52988efd8feed8677d | ea63f76d22e87c2473c5d06733093d6bb22204c3 | 0785dd0ef6cc542c89536f118384a2a3d23eab3d |
| auto-lang · autustry-013-cte | e812b0f32bf853cfad8e2c18517d60a70197bb48 | 23112279a9820bd99f5f4ad8c9a4b8cce2344b32 | fb00296bbd6c5030939cac83cf8cafea15925aac |

## 验收结论

- AC-01、V01–V02 通过。对照 [Java 处理器研究](../reports/java-method-rounds.md) 与本地 Mindustry 40da0047a1b78bd11d384ca5ea82e5722b84e0b5。BaseProcessor 写出源文件。EntityProcess 先保留方法实现和生成接口，再选择既有实现，最后按接口和字段补访问方法。此处为静态核查。initial.log 中旧工具能返回 217、5，对新标注报 source.attribute-unknown。新实现的 source/record_expansion/getters.rs 直接构造只读接收者、字段类型、self 字段访问和 return。两个实例的同型字段读出 1482。方法缺失或类型用错仍会被诊断。
- AC-02、V03 通过。[三个模块](../../examples/cte/README.md#多文件与生成方法)经 [probe.send](../../tests/cte/probe.py) 分路径交给 language_source_worker.run_project，进入 compile_package_product_auto_prepared。源文本按坐标汇集供发射映射使用，没有拼接后重新解析。source/packages/binding/record_rounds.rs 先登记名字、可见性，再按绑定后的导入符号分轮填充，早于包级单态化。逆序输入、第三个生成模块、别名 Iter、同名 Payload、只改变上游字段数量均能区分真实依赖和预置结果。
- AC-03、V02–V04 通过。[探针](../../tests/cte/methods.py)核对成功值、计数、来源摘要，失败时核对阶段、路径和字节跨度。复验别名修复、撤权与恢复、只读字段、循环、第九轮、成员冲突和跨模块类型身份。相同输入的摘要可恢复。直接字段查询未运行标量函数，无从据此推断整包命中增量缓存。固定组事件核验见下。
- AC-04、V05 通过。两仓 git diff --check 均无问题。复核 handoff.log 的交接预览 e36684b9cc05b7f9fddf3040db7b0edbfb3242ec，相对应用候选仅主检出计划更新。无 AGE、WindRest、默认客户端或 specs.json 改动。未执行图形回归。

## 独立复验

2026-12-29 14:03 +08:00 核对全机进程、启动时间、父进程和命令。PLAN-1526 的 25652 → 33152、musk-167 的 39216 → 45452 和独立桌面构建均在运行。按用户隔离并行授权使用独立临时目录，等待 0 秒。没有调用 Cargo、触发预建或重跑固定组。

复用 D:/autostack/plan-artifacts/plan-013/autustry-cte/ 下 current/av-worker.exe，SHA-256 为 c073c95f0767c7b7427e411687c925976fc4640ee5f9e6723921101d5593cec4。native2.json 绑定的 test 程序为 ace_core-4ddb1a65eb108128.exe，SHA-256 为 0fe631da63ee737e02c9d539ca3ce7a49a8d9ecad41f9cece449fb93fda580fe。核验程序摘要 0.034995 秒。以下 17 个 AV 用例与 8 个原生用例全通过，含该核验共 4.901136 秒。无新增常设测试。以下用时均为秒，外层含进程启停与清理，均在十秒内。

在应用专树用 python -B tests/cte/methods.py --worker PATH --case NAME 逐项复跑，末两项按表中脚本名替换。使用预建 dev worker。未单独计时发现阶段。

| 用例 | 结果 | 准备 | 请求与断言 | 清理 | 外层 |
| --- | --- | ---: | ---: | ---: | ---: |
| sample | 227 | 0.034886 | 0.146668 | 0.002651 | 0.209964 |
| single | 1482 | 0.034587 | 0.058915 | 0.000223 | 0.119564 |
| values | 291 | 0.039954 | 0.146350 | 0.002530 | 0.215999 |
| nested | 43 | 0.036272 | 0.135535 | 0.001938 | 0.201719 |
| three | 272 | 0.037373 | 0.159797 | 0.003669 | 0.228659 |
| alias | 227 | 0.040344 | 0.156085 | 0.002146 | 0.227995 |
| changed | 2、2、3、2 | 0.040252 | 0.529247 | 0.003508 | 0.600541 |
| revoked | 227、source.cte.meta-capability、227 | 0.038115 | 0.378966 | 0.002695 | 0.449073 |
| cycle | source.cte.cycle | 0.038494 | 0.105103 | 0.000244 | 0.172758 |
| ninth | source.cte.budget | 0.039544 | 0.100113 | 0.000236 | 0.170627 |
| readonly | source.immutable-field | 0.034410 | 0.110572 | 0.000236 | 0.171607 |
| field-method | source.cte.duplicate | 0.040822 | 0.098086 | 0.000351 | 0.176395 |
| no-getters | source.undefined | 0.034585 | 0.119253 | 0.001027 | 0.180476 |
| wrong-type | source.type-mismatch | 0.034733 | 0.120852 | 0.001161 | 0.182728 |
| recovery | source.cte.record、227 | 0.035231 | 0.234481 | 0.002364 | 0.297370 |
| records.py changed | 21、20、31、10 | 0.035334 | 0.377641 | 0.002096 | 0.439979 |
| probe.py generic-warm | 1021、1021 | 0.036612 | 0.181674 | 0.001975 | 0.246952 |

原生测试按 --exact NAME --nocapture 执行，每次 1 项通过、202 项被过滤。前四项位于 source::packages::binding::record_rounds::tests，后四项位于 source::record_expansion::getters::tests。以下和独立输入都未单独拆分内部阶段。

| 用例 | 核验 | 外层 |
| --- | --- | ---: |
| imported_outputs_keep_their_field_identity_and_get_local_method_origins | 字段身份、只读性、来源与方法归属 | 0.115819 |
| imported_round_counts_towards_the_eight_round_limit | 跨文件轮次共用上限 | 0.130123 |
| package_authorization_does_not_grant_field_metadata | 包权限不授予字段访问权 | 0.053638 |
| private_transform_cannot_reexport_a_public_input | 私有规则限制产物可见性 | 0.087548 |
| duplicate_member_does_not_publish_partial_methods | 冲突时不发布部分方法 | 0.048660 |
| empty_input_still_checks_the_getter_template | 空记录也校验模板 | 0.044057 |
| generated_views_read_the_corresponding_output_fields | 只读方法的函数体和字段对应 | 0.048393 |
| rendered_names_do_not_replace_qualified_owner_or_return_types | 限定后的类型和方法归属 | 0.045146 |

另以 probe.send 对样例做六次独立输入检查，含读取样例、临时目录、执行和清理。使用相同 dev 程序和完整能力，实测均符合预期。

| 输入变化 | 实测 | 秒 |
| --- | --- | ---: |
| 模块示例 low 和 high 改为 5、9 | 259，4 次调用 | 0.166145 |
| 在此基础上移除第二轮 ct_getters | main.at 的 source.undefined | 0.128038 |
| 单文件 SINGLE 重复添加 ct_getters | main.at 的 source.attribute-duplicate | 0.057488 |
| 第二轮使用 read_{other} | a_wire.at 的 source.cte.name | 0.103753 |
| 同名同字段本地 Input 替换显式导入 | a_wire.at 的 source.cte.record | 0.096457 |
| 输入 5、9，改别名为 Counter，消费 CounterWire | 259，4 次调用 | 0.152642 |

## 沿用的执行证据和交付门槛

基线、归一化批准文本、摘要、事件与文档核验合计 0.914145 秒。其中 47 份 Markdown、444 条相对链接及 31 份 Python 解析与结构检查 0.061078 秒。两地记录逐项比对 0.012949 秒。final 与 relocated 的 suite.json 各含 33 个 methods、37 个 records、21 个 probe，全部通过，110 条请求的值、诊断、输入和计数一致。两次最长 0.606939 和 0.772552 秒。新增八个原生测试均有外层计时，也均在 ace-source 的成功事件中。探针只调用预建程序，异常和缓存失效路径不触发构建。

沿用最终候选的 prep2/prepared.json 和 run2/results.json。源状态相同，debug_tools、gate_passed 与两组子项验证均为真。首次 D 盘准备因空间不足中断，未计通过。E 盘实际预建外层 703.906760 秒，执行外层 36.102620 秒。磁盘约束下停用 rustc 增量文件，保留 Cargo 依赖复用。准备和清理开销未按组单独拆分。

| 冻结组 | 成功 / 选中 | 原有忽略 | 发现秒 | 执行秒 | 组总秒 |
| --- | ---: | ---: | ---: | ---: | ---: |
| ace-source | 1473 / 1473 | 1 | 1.053 | 13.171 | 14.310 |
| ace-comptime | 142 / 142 | 2 | 3.390 | 17.298 | 20.704 |

逐一核验 1615 个成功事件，选中未运行 0，错误 0。第二组 nextest 原始筛选显示 19 skipped，未计入通过数。合入时保留两组并集及独立 AV 消费端验证。未执行周期性全仓批次。

SD-01 与 SD-02 冻结至 auto-lang 的 docs/specs/ace-migration/m2-metaprogramming.md 中生成字段读取方法与跨文件记录一节。SD-03 冻结至 [Autustry 上层设计](../designs/autustry-game.md#首版对应与后续重构)。[路线](../roadmaps/autustry.md)、[实验报告](../reports/cte-methods.md)、README 与样例均限于独立候选语义。

无阻断项。仅提交本终审文档，§9 回执由主检出协调者登记。T-07 留待另行授权。合入前复核实际主线及两仓提交、工作树、依赖、合并结果、固定组并集与证据适用性，再发布、归档和清理。
