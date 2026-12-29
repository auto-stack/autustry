---
plan_id: PLAN-012
plan_revision: 1
review_scope: final
reviewer: Codex /root/review12
reviewed_at: 2026-12-29
outcome: pass
reviewed_commit: fd58c001f22f3f1d7b36b4e35864f4e82c05996e
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-012 r1 · 记录生成独立终审

**通过。** 编译器在普通单文件 Auto 的声明阶段枚举具体记录的全部字段，按模板产生新记录。每轮可以读取前一轮的实际产物。确认了普通构造、字段读写约束、泛型消费与标量 CTE 查询。自由编写过程宏、返回任意字段描述符列表、生成方法体或跨文件调度均在本次范围之外。

## 基线与范围

本审查者未参与实现。工作组为 D:/autostack/.wt/autustry-012/。下列基线、候选的祖先关系和两仓干净状态均已核验。主检出 D:/autostack/autustry 执行交接 1e3ed0934f1d31e2291790bac62057da91abfcce，5/7。归一化步骤勾选后，计划 §1 至 §8 与初始批准快照一致。

| 仓和分支 | 基线 | 待审提交 | 树 |
| --- | --- | --- | --- |
| autustry · plan-012-cte-records | 3d797d009de04f2ba6b1ab60571432900e9b4cbd | fd58c001f22f3f1d7b36b4e35864f4e82c05996e | a29c977d37728bd22276a3dea8e4b364ca4b1564 |
| auto-lang · autustry-012-cte | 1982bdcfc9494929f8a15719f7919023f9d80f09 | e812b0f32bf853cfad8e2c18517d60a70197bb48 | 778570330f5cb7e03a9f7bbf1b43ab47aebf040d |

## 结果与依据

- AC-01、V01–V02 通过。旧 worker 的记录标注得到 bind/source.attribute-unknown，既有对照返回 121。[新探针](../../tests/cte/records.py)固定查询与模板后，只改输入次序、增项和减项，缓存目录不变，依次得到 21、20、31、10。核对 [Auto 输入](../../examples/cte/records.at)，没有预写两代产物。另以两个同为 int 的字段验证顺序可见。
- AC-02、V02–V03 通过。AV 的 language_source_worker 调用 source/adapter.rs 的 compile_language_source_with_metadata。在标准库引用分析及标量 CTE 前，source/record_expansion.rs 按标注分轮读取字段、克隆类型与只读属性、保留字段位置，创建独立数据记录。原生测试核对中间产物、不继承方法以及跨标注回滚。普通构造和读取的验证包括三轮、八轮、嵌套记录、别名和泛型查询。写只读成员与错误类型均由实际使用点拒绝。
- AC-03、V03–V04 通过。source/cst/project.rs 在泛型投影前按声明位置拒绝泛型来源，修复旧候选将标注误施给同名具体记录的问题。核对原失败 before.log 的实际返回 1，复跑修正例与颠倒声明顺序的反例。原生预算测试仅将 f32 关键字冲突改为 column32，并同步跨度断言。边界仍为 64×32 通过，65×1 和 64×33 拒绝。对照撤权、恢复命中与重复名称拒绝均符合预期。
- AC-04、V05 通过。检查两仓改动范围与 git diff --check。复用 handoff-check.log 的无落地预览 2da104a663862cdd3f1f52f8ba3175e475d4d9a5，42 份 Markdown、405 个相对链接和 30 个 Python 文件均通过。无默认客户端、AGE 或 WindRest 变更。

## 独立复验

2026-12-29 13:13:50 +08:00 全机进程检查见 PLAN-1526 的 Python 验证链 25652 → 33152 以及其他核查作业。按既有隔离并行授权，无额外等待。复用 D:/autostack/plan-artifacts/plan-012/autustry-cte/ 的 dev5、current/av-worker.exe、nativeFinal.json 对应 test 程序，未调用 Cargo 或启动构建。对照批准文本、提交、输入摘要、逐项日志、用时、原生程序和固定组事件耗时 0.164496 秒。

在候选根目录执行 python -B tests/cte/records.py --worker PATH --case NAME。最后一项使用 probe.py。以下为秒，外层另含解释器启动、退出和日志读取。全部通过，未超过十秒。

| 用例 | 结果 | 准备 | 请求与检查 | 清理 | 外层 |
| --- | --- | ---: | ---: | ---: | ---: |
| sample | 217 | 0.061812 | 0.098126 | 0.001906 | 0.186105 |
| changed | 21、20、31、10 | 0.034575 | 0.321826 | 0.002970 | 0.385522 |
| three | 29 | 0.034867 | 0.056813 | 0.000211 | 0.116123 |
| generic-shadow | source.cte.record | 0.033641 | 0.048722 | 0.000203 | 0.106788 |
| revoked | 217、拒绝、217 | 0.034193 | 0.217738 | 0.001773 | 0.277664 |
| wrong-type | source.type-mismatch | 0.036369 | 0.087683 | 0.001752 | 0.149584 |
| nested | 218 | 0.035014 | 0.079658 | 0.001058 | 0.138991 |
| too-many | source.cte.budget | 0.034993 | 0.054071 | 0.000246 | 0.113464 |
| late-clash | source.cte.duplicate | 0.033659 | 0.051066 | 0.000199 | 0.108801 |
| readonly | source.immutable-field | 0.033369 | 0.049753 | 0.000213 | 0.108158 |
| eight | 13 | 0.033433 | 0.055536 | 0.000193 | 0.112799 |
| probe/generic-warm | 1021、1021 | 0.033995 | 0.156975 | 0.002144 | 0.217746 |

复跑 ace-core 预建 lib 的 --exact source::record_expansion::tests 下三个用例。进程外层分别为 a_late_collision_with_a_source_type_rolls_back_all_annotations 0.043255、each_round_reads_the_previous_record_in_declaration_order 0.042881、source_budgets_are_inclusive_and_shared_by_annotations 0.066303。全部通过，内部阶段未单独计时。

另用 probe.send 和独立临时目录对照，计时含目录创建、请求和清理。每个输入只提供初始声明和消费点。

| 输入 | 预期与实测一致 | 总秒 |
| --- | --- | ---: |
| 具体 Root 在前，带标注的同名泛型在后 | source.cte.record | 0.050921 |
| 只标注具体 Root，构造 Out 后读取 val | 27 | 0.054214 |
| Pair 的 left 和 right 均为 int，按序号和字段名组合，第二轮字段加入前一轮类型名，分别赋值 4、9 后取十位和个位 | 49 | 0.195279 |
| 单个字段 f32 | source.unsupported | 0.064634 |
| 单个字段 column32 | 1 | 0.055355 |

## 沿用的执行证据与交付条件

核验现有日志与程序摘要。current/av-worker.exe 的 SHA-256 为 a2e02171e83cd87872fa4c933bab355fea59ccd1ca07771b8ca795f581295ea8。current-run/suite.json 覆盖 37 项新例和 21 项既有例，均通过，最长 0.397756 秒。原生 8 例全部通过，同时计入下述第一组。开发阶段因磁盘空间停用 rustc 增量缓存，保留 Cargo 复用，未引入 release 工具。Python 探针仅调用预建 worker，错误路径无构建回退。

冻结受影响并集为 ace-source 和 ace-comptime，另保留上述 AV 入口对照。核对 prepC/prepared.json 与 runC/results.json 身份一致，debug_tools、两组子项验证与 gate_passed 均为真。实际结果 1465/1465 和 142/142。准备外层 84.110043 秒，运行外层 29.433007 秒。两组发现与执行分别为 0.561、10.588 和 1.725、15.663 秒，清理含在组总时长。忽略项分别为 1 和 2，第二组 nextest 按其筛选口径报告 19 skipped。选中未运行 0，未将跳过项计为通过。终审复用了以上完整组证据，未重启统一回归或周期性全仓测试。

冻结 SD-01、SD-02 到 auto-lang 的 docs/specs/ace-migration/m2-metaprogramming.md 单文件记录生成一节，SD-03 到 [Autustry 上层设计](../designs/autustry-game.md#首版对应与后续重构)。[路线](../roadmaps/autustry.md)、[实验报告](../reports/cte-records.md)、[复验说明](../../examples/cte/README.md)与历史报告补注均保持独立候选语义。声明级 #if 分支直接嵌入带标注记录仍受既有语法限制。包、AGE 和其他后端没有获得本次认证。

本次仅提交独立终审文档。计划主检出由协调者写入 §9 回执。T-07 待另行授权，合入前须重核两仓提交、依赖、工作树、合并结果及证据适用性，再发布、归档和清理。
