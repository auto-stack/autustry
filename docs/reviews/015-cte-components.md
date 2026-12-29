---
plan_id: PLAN-015
plan_revision: 1
review_scope: final
reviewer: Codex /root/final15
reviewed_at: 2026-12-29
outcome: pass
reviewed_commit: 8c51c435db82c6b0c2723a70b27bb4888e7557ee
language_commit: d2edf85323913168efc50c0d0030e7cccfed6488
language_tested_commit: 3a313960407e5c128b90bae6b5a7325aa229d80c
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-015 r1 · 跨组件方法与控制流独立终审

**通过。** 一次普通 Auto AV 方法调用能按原组件名和优先级合并写入。组件内提前退出时，下一组件读到已经写入的状态。需要唯一胜者时，最高项并列会在绑定期报歧义，运行调用数为零。结论限于显式导入、显式依赖和受限方法体。

## 审查基线

审查者独立于实现，仅在候选树提交本文。共享计划 D:/autostack/autustry 的批准版本 e73a6a81ae38dc404675ef7c0eace8cd2f9fbc26 与交接 f3cef6d87f1eb1c082b463a19f070a55822d91a7 在归一化任务勾选后 §1 至 §8 一致。核对 E:/autostack/.wt/autustry-015/ 下两棵工作树的登记、分支、祖先与干净状态。

| 仓与分支 | 014 基线 | 015 候选 | 候选树 |
| --- | --- | --- | --- |
| autustry · plan-015-cte-components | 03111d3042073c441c15e130cef81cef06af151d | 8c51c435db82c6b0c2723a70b27bb4888e7557ee | 29b637a0f30c77ff179f34036983cc2a7bba091c |
| auto-lang · autustry-015-cte | a41cf190a141a639324da0cf27a8a25a399881af | d2edf85323913168efc50c0d0030e7cccfed6488 | 1efb03496fa618b53f581ced7cc525c622c9b14b |

## 验收裁定

- **AC-01 · V01、V02 通过。** 只读核对 Mindustry 40da0047a1b78bd11d384ca5ea82e5722b84e0b5 的 EntityProcess.java 404–468、488–495、564–602、965–989 行及 MethodPriority，与[处理器对照](../reports/java-component-order.md)一致。旧 worker 对原样例返回 209，新增标注报 source.attribute-unknown。新入口在 source/cst/project.rs 解析规则，packages/binding/record_rounds.rs 绑定真实类型并等待生成依赖。record_expansion/selection.rs 先检查全部参与者签名。普通可变方法按有限 f32 与原名升序，替换或只读方法按优先级、替换标志、去重传递依赖数选最大。重名排序和最高项平局均拒绝，次高项平局不影响胜者。
- **AC-02 · V02、V03 通过。** [五个输入文件](../../examples/cte/README.md#跨组件方法)通过普通包入口送入 AV。merge_bodies.rs 按字段名查布局，按投影位置读写，按位置绑定参数。每个组件重建局部表，分支结束时恢复外层。原生测试直接检查两个独立循环、局部名与字段重写、无值返回变为本轮 break、只读返回保留值。额外验证同名内层变量遮蔽后仍读取外层值。source/adapter.rs、source/resolve.rs、verify.rs 与 lowering/src/hir_adapter.rs 保留条件 break 的目标，避免全返回分支的多余返回及尾循环的无来源出口。
- **AC-03 · V02 至 V04 通过。** [用例](../../tests/cte/components.py)检查输入散列、权限、错误阶段、文件、跨度与调用数。原生测试覆盖失败时不发布部分方法、生成路径轮数、真实循环参与者定位。重放验证同目录失败再成功，127 次常量写入含合成循环与出口恰好占满 256 节点，增加一次便报预算错误。脚本要求预建程序，probe.send 仅调用 case-serve，失败和缓存未命中均无构建分支。固定组逐项核对如下。
- **AC-04 · V05 通过。** 两仓 git diff --check 通过。语言实测到候选只改规范，应用预览 22ff0d5be9a889a9604d10e601ced670d059b340 后至交接仅共享计划有变化。核对设计、路线、README、报告、示例与代码，无 AGE、WindRest、旧 specs.json 或既有 144 例改动。预建日志已有警告，未见指向本次改行的警告或新调试打印。新增 Rust 文件通过 rustfmt 检查。对 14 份变更 Rust 文件只读比对格式及警告耗时 2.159634 秒，已有大文件 adapter.rs、verify.rs、hir_adapter.rs 的部分新增行与 rustfmt 折行不同，未整文件重排。

## 终审独立实测

2026-12-29 15:27–15:28 +08:00 分两次核对机器进程、创建时间、父链与命令。另有 1526、206、095 等任务，未见占用 015 的构建或测试。按用户隔离并行授权执行，等待 0 秒。只用 D:/autostack/plan-artifacts/plan-015/autustry-cte/ 下 worker3/av-worker.exe，未构建或重跑统一组。Windows x64，CPython 3.14.2，Rust 1.98.0 dev。worker SHA-256 为 3f81e07c1386934bc9021e900eb800a9bb30e558240a13283bfc5b4826e47b99。

逐项运行 `python -B tests/cte/components.py --worker PATH --case NAME`，末项用 methods.py。22 项全部通过，含程序校验 0.030455 秒合计 6.402889 秒。每项外层含解释器启动、准备、子进程、断言与清理，阶段未另计，无跳过。下表时间单位为秒。

| 用例 | 外层 | 观察结果 |
| --- | ---: | --- |
| order | 0.727578 | 1812、1812、1812 |
| negative-zero | 0.302390 | 1321 |
| both-branches | 0.447968 | 812、1012 |
| early | 0.594519 | 812、612 |
| rebind | 0.209229 | 2012 |
| specific | 0.214324 | 6 |
| diamond | 0.234695 | source.cte.ambiguous |
| higher | 0.242544 | 901 |
| replace-over-deps | 0.207918 | 38 |
| lower-tie | 0.205945 | 82 |
| loser-signature | 0.161944 | source.cte.method |
| local-leak | 0.163830 | source.cte.method |
| component-round | 0.332755 | 4 |
| recovery | 0.455814 | 1812、source.cte.ambiguous、1812 |
| denied | 0.571332 | 1812、source.cte.method-capability、1812 |
| fits | 0.332071 | 12600 |
| over-budget | 0.165919 | source.cte.budget |
| break-before-arms | 0.232616 | 42，两次调用 |
| break-inner | 0.117331 | 42 |
| continue-only | 0.118352 | 42 |
| explicit-dead | 0.117343 | verify.block-structure，定位到手写赋值 |
| methods.py · readonly | 0.215790 | source.immutable-field |

另经 [probe.send](../../tests/cte/probe.py) 在内存改变输入，每次使用独立临时目录。10 项均符合预期，含公共准备 0.031753 秒共 1.210016 秒。每项含请求和目录清理，未增加常设测试。负例均在 a_join.at 的 ct_merge 处拒绝且无运行调用。

| 单项变体 | 观察结果 | 秒 |
| --- | --- | ---: |
| 增加 setter，先将 amount 写为 7 | 2412，两次调用 | 0.141112 |
| 重复 ct_merge | source.attribute-duplicate | 0.090933 |
| Alpha 的 amount 只读 | source.cte.method | 0.105259 |
| 内层用新名称取 value 加 10 写入，退出后加外层 value | 4412 | 0.143973 |
| 上项内层也命名为 value | 4412 | 0.143293 |
| 条件内将局部布尔量改为真，再据此写入 | 1212 | 0.151265 |
| Beta 一臂将局部值加 7，另一臂直接返回 | 1612 | 0.151749 |
| Beta 改为泛型 | source.cte.component | 0.113620 |
| 手写循环两臂分别 continue、return，选择返回臂 | 42 | 0.064181 |
| 手写嵌套循环两臂均经内层返回 | 42 | 0.072733 |

## 复用的实施证据

独立核对 Git 身份、输入文件、二进制、测试清单、逐项输出与计时耗时 0.464053 秒，写入裁定前复核同一基线耗时 0.520178 秒。固定驱动 scripts/fixed-tests.py 的 discovery_complete 仅用于单独发现模式，本次按执行模式核实 gate_passed、子进程校验及每组所选名称与实际成功事件逐一对应。预建与执行源码摘要均为 b5d8972293994e9e6af0225de2749a976365aac842b3122af3ee07725c7e49ff。以下 SHA-256 对应同一证据根。

| 输入或记录 | SHA-256 |
| --- | --- |
| auto-lang Cargo.lock | 95d3482696657d4b1765097b9acde232acb82606bac400c739f704a893d90cf1 |
| final2/suite.json | f210bfecc09b8fc5d81d35cd8b7174452e17d0777b5b69be3316808e2cfd2f96 |
| prep3/prepared.json | ff4ec4bc442fdb232771396adb930c79b4d5bccfe2362cadfe4018077351ae1d |
| run3/results.json | 97c675f48ffdd9ae9b6bee4043c73e3cfb0be0adc9484ca33f291e1cb77ba8b0 |
| native3.json | 7a281259d2464fb18d0e1c1e0191e5b48bb831595e6bafe8fe88a40a67833511 |

AV 预建 19.062182 秒。首轮 final 的旧例 methods-readonly 在 23.349103 秒超时，保留为失败。相同 worker 和输入从头重跑 final2，226/226、264 请求，无跳过。逐项外层共 54.387259 秒，新增 82 例的 94 次请求均已覆盖。最长 components-fits 为 7.450398 秒，methods-readonly 为 0.180052 秒。新增 16 个原生用例由 native3.json 逐项计时，最慢 0.098552 秒，已包含在 ace-source 中。全部新增例的逐项时长见共享计划 §9。

复用固定组 debug 预建 627.710362 秒与执行外层 28.994053 秒。选中 1650，实跑通过 1650，未执行 0。收尾计在外层，未单独计时。nextest 跳过包含配置筛除和显式忽略，均未计作通过。

| 固定组 | 通过 | 发现秒 | 执行秒 | 组总秒 | nextest 跳过 | 显式忽略 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ace-source | 1496 | 0.640641 | 11.203137 | 11.870769 | 1 | 1 |
| ace-comptime | 142 | 1.808266 | 13.771636 | 15.593059 | 19 | 2 |
| ace-lowering | 12 | 0.293998 | 0.365185 | 0.667198 | 0 | 0 |

## 冻结文档与交付边界

SD-01、SD-02 冻结于 auto-lang docs/specs/ace-migration/m2-metaprogramming.md 的跨组件实例方法选择与合并章节。SD-03 冻结于[首版对应](../designs/autustry-game.md#首版对应与后续重构)，与[路线](../roadmaps/autustry.md)、[应用实测](../reports/cte-components.md)及示例一致。Java 的隐式基础依赖需显式列入规则。自动接口扫描、字段归属推导、任意语法、生命周期插入、宿主及其他后端未覆盖。

无阻断项。T-07 待后续处理两仓 013、014 依赖、实际主线及冲突，复核 ace-source、ace-comptime、ace-lowering 与 AV 消费端并集。此次未合入、推送、归档、清理或运行全仓周期批次与图形回归。
