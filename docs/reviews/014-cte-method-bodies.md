---
plan_id: PLAN-014
plan_revision: 1
review_scope: final
reviewer: Codex /root/final14
reviewed_at: 2026-12-29
outcome: pass
reviewed_commit: 51442e896a79c757227a7c9930a6db35d54a0630
language_commit: a41cf190a141a639324da0cf27a8a25a399881af
language_tested_commit: 08c8f7b79f258792f6d31b9e24cb08f738aa5fc4
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-014 r1 · 既有方法体与写入独立终审

**通过。** 在普通 Auto AV 路径证实了按投影重写字段、选择整数计算方法、依序组合可变实例方法并生成类型匹配的写入方法。跨组件自动裁决、任意语句和作用域、提前返回、序列化与网络代码、资源打包、AGE 宿主和其他后端均未因此获得等价性证明。

## 身份与结论

审查者独立于实现。主检出 D:/autostack/autustry 的批准快照 16e0720c2adc6456863794496499c46f6dec9712，交接 9680088cebf732619d6c3d9e07f2d1388a769ba8。归一化任务勾选后 §1 至 §8 一致。核对 E:/autostack/.wt/autustry-014/ 下两仓的登记、分支、祖先与干净状态。

| 项目 | 013 基线 | 014 候选 | 候选树 |
| --- | --- | --- | --- |
| autustry · plan-014-cte-bodies | f74d07eb948fd2f7bfa519ac42334f0501a168e7 | 51442e896a79c757227a7c9930a6db35d54a0630 | 25a5799778b48e4dbc629186d96c1b1ed1cbe6f0 |
| auto-lang · autustry-014-cte | 23112279a9820bd99f5f4ad8c9a4b8cce2344b32 | a41cf190a141a639324da0cf27a8a25a399881af | a5b58cfadd7c3e0bd6f00a2d0d2d630a26ff05c4 |

- AC-01、V01–V02 通过。核对[构建产物](../reports/java-outputs.md)与本地同版 Mindustry 40da0047a1 的已存构建。KAPT 的 291 份 Java 源均在 JAR 的 mindustry/gen 包下找到同名类，该包有 305 份 class。主、备用目录分别有 4、8 张 sprites 图集 PNG。旧版 baseline.log 原 getter 返回 5，两个新标注报 source.attribute-unknown。setters.rs 以可变接收者生成字段原类型的值参数和赋值，跳过只读字段并保留索引。复验嵌套类型、不同实例、不可写字段和手写方法对照。
- AC-02、V03 通过。[独立模块](../../examples/cte/README.md#已有方法与写入)按路径传给预建 AV worker。record_expansion.rs 在局部变换后沿用组合产物。packages/binding/record_rounds.rs 通过已绑定的来源类型继续投影。bodies.rs 重建已选方法的直接字段、参数及算术节点。观察原生 AST、实际调用数和输入变体共同排除固定输出或依次调用两个旧方法。
- AC-03、V02–V04 通过。[探针](../../tests/cte/bodies.py)检查权限、预算、冲突、错误码和诊断位置。手写与生成的整数写入方法传入布尔值均在验证阶段失败。原生用例检查迟发冲突不发布部分结果、表达式及语句共享节点预算。复核正式固定组通过记录。
- AC-04、V05 通过。两仓 git diff --check 通过。核对 preview.log 的交接前预览树 0a77091e8314e6ba800220dc9f7d0e8ad23af45f，后续主仓只有共享计划进度变化。语言实测提交 08c8f7b79f258792f6d31b9e24cb08f738aa5fc4 至候选只变更规范。没有 AGE、WindRest 或 specs.json 改动。

## 独立抽验

2026-12-29 14:38 +08:00 核对机器进程、启动时间、父链与命令。另有 1526 预建及 compare 167 进程，专树无活动固定组租约。按用户隔离并行授权执行，等待 0 秒。证据根 D:/autostack/plan-artifacts/plan-014/autustry-cte/。使用 current/av-worker.exe 和 native2.json 中已预建的 ace_core-99ecfa597140d439.exe，分别校验 SHA-256 为 170a4e361e0a85c720675b92f5e80041c1a97eb4eafeb95cba244ab26fdd4f13 和 091acc3b90619f1e5a05d9db39e627e8006f3f528333546419bcff3f3403e20e。未启动构建。以下时间为秒，单次外层包括子进程及清理，均在十秒内。

程序身份核对 0.049024，含核对的 18 个 AV 和 7 个原生用例共 3.834390，全部通过。AV 用 python -B tests/cte/bodies.py --worker PATH --case NAME。原生调用 --exact NAME --nocapture。未单列发现和清理用时。

| AV 用例 | 外层秒 | 判据 |
| --- | ---: | --- |
| sample | 0.216753 | 209 |
| reverse | 0.193390 | 159 |
| changed | 0.435613 | 209、89、209 |
| renamed | 0.210311 | 209 |
| single | 0.121559 | 148 |
| local | 0.120841 | 714 |
| nested | 0.125076 | 34 |
| wrong-value | 0.244992 | 类型拒绝、4、类型拒绝 |
| setter-import-readonly | 0.172873 | 无写入方法 |
| no-body | 0.166708 | 无 apply |
| mixed | 0.114136 | 方法不兼容 |
| denied | 0.112446 | 缺失方法权限 |
| restore | 0.425170 | 209、权限拒绝、209 |
| retry | 0.284088 | 缺失源、209 |
| eight | 0.129204 | 3805 |
| too-many | 0.116202 | 超过八个输入 |
| arg-alias | 0.120849 | 57 |
| setter-method | 0.156400 | 方法名称冲突 |

原生命名空间为 source::record_expansion 下的 bodies::tests 与 setters::tests。

| 原生用例 | 外层秒 |
| --- | ---: |
| a_late_invalid_source_or_collision_cannot_publish_partial_writes | 0.044836 |
| combines_writes_in_request_order_and_rebinds_a_second_projection | 0.043788 |
| node_budget_is_shared_across_selected_methods | 0.043813 |
| rewrites_instance_reads_and_keeps_only_the_chosen_method | 0.046794 |
| conflicts_preserve_existing_getters_without_partial_setters | 0.046303 |
| no_writable_fields_still_requires_a_valid_setter_template | 0.045251 |
| setters_preserve_indices_types_and_write_the_projected_field | 0.047776 |

另以 [probe.send](../../tests/cte/probe.py) 对三个样例文件做七次内存输入变更，每次使用独立临时目录。含公共准备 0.008441，共 0.851436，结果全部吻合。未增加常设用例。

| 输入变化 | 实测 | 外层秒 |
| --- | --- | ---: |
| 写 7 后 apply(3) | 399，四次调用 | 0.135981 |
| 只读字段提前，使用序号 1 的写入方法 | 209，四次调用 | 0.138265 |
| 第二条赋值乘法后减偏移 | 179，四次调用 | 0.133390 |
| 仅选择 increase | 109，四次调用 | 0.142204 |
| factor 带默认值 2 | z_counter.at 的 ct_methods 报 source.cte.method | 0.099033 |
| 令数量只读 | 同上 | 0.095761 |
| 后轮选择未投影的 scale | a_output.at 的 ct_methods 报 source.cte.method | 0.098077 |

## 复用证据与交付边界

独立核实 Git、产物、计时和结果记录共 0.430564。Cargo.lock SHA-256 为 95d3482696657d4b1765097b9acde232acb82606bac400c739f704a893d90cf1。核验 dev0、prepare2、fixed2 和 native2 的实现身份、固定组准备与执行源码摘要、输入文件与 worker 摘要。final/suite.json 与 144 份日志覆盖 170 个请求，单例最长 0.673147。复用执行阶段 AV 预建 117.650874 和最终用例累计 28.795587，覆盖 53 个新增与 91 个原有样例。

复用预建 808.669945，执行外层 28.392374。逐一核验 1622 个成功事件，包含上述七项原生测试。选中而未执行 0，子项验证有效。筛除未计入成功。以下时间来自工作阶段，组总计含未单列的收尾。

| 固定组 | 通过 | 发现 | 执行 | 组总计 | nextest 跳过 |
| --- | ---: | ---: | ---: | ---: | ---: |
| ace-source | 1480/1480 | 0.639072 | 10.361367 | 11.035736 | 1 |
| ace-comptime | 142/142 | 2.073292 | 13.896222 | 15.980281 | 19 |

SD-01、SD-02 冻结于 auto-lang docs/specs/ace-migration/m2-metaprogramming.md 的生成写入方法与重写已有实例方法章节。SD-03 冻结于 [Autustry 首版对应](../designs/autustry-game.md#首版对应与后续重构)，与[路线](../roadmaps/autustry.md)、[应用报告](../reports/cte-bodies.md)和样例一致。

无阻断项。T-07 尚未执行。先处理两仓 013 依赖，再按实际主线、冲突及冻结的两个固定组与 AV 消费端重核。此次没有合入、推送、周期性全仓批次或图形回归。
