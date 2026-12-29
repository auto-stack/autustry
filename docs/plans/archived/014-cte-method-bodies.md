---
plan_id: PLAN-014
status: archived
delivered: true
feature_name: cte-method-bodies
author: [codex]
created_at: 2026-12-29
updated_at: 2026-12-29
plan_revision: 1
current_step: 7
total_steps: 7
depends_on: [PLAN-013]
affects: [autustry, auto-lang]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-014 · 既有方法体的重写、组合与写入

## 0. 变更摘要

用户要求继续 PLAN-014，明确 Java 注解生成、素材生产与当前 Auto 的边界。沿用对 auto-lang 的扩展授权。沿已审的 013 分支继续，保留两个计划各自的交付状态。本轮无合入或推送。

## 1. 目标

核实 Mindustry 编译产物。用自有 Auto 数据记录验证既有方法的计算、按序写回、字段重命名与 setter。

## 2. 架构方案

Auto 在记录展开时显式选择源方法，验证后按结构重建函数，按投影映射字段。生成方法进入普通绑定、类型检查与 AV 执行。应用持有声明、规则与用例。AGE 无变动。

## 3. 技术栈

Windows x64、Rust、Python、Auto AV 单文件和包入口。Java 侧只读核验源码与已有 KAPT、JAR、图集。

## 4. 需求分析与背景调查

- Autustry 主检出 c292c1e 的 [013 计划](013-cte-methods.md)，013 分支 f74d07eb948fd2f7bfa519ac42334f0501a168e7 的 docs/designs/autustry-game.md 首版对应、docs/roadmaps/autustry.md 近期顺序、docs/reports/java-method-rounds.md 与 cte-methods.md。013 仅从字段生成读取方法。主分支尚无 013 实现。
- auto-lang 013 分支 23112279a9820bd99f5f4ad8c9a4b8cce2344b32。crates/ace-source-ast/src/metadata.rs、crates/core/src/source/cst/project.rs、record_expansion.rs、packages/binding/record_rounds.rs 分别持有标注、投影、局部与导入记录展开。已有 mut fn 支持写回，见 crates/auto-lang/test/cases/language/12_ownership/borrows-moves.case.ad。保留主检出 rust/。
- E:/github/Mindustry 40da0047a1。BaseProcessor、EntityProcess、AssetsProcess、tools/build.gradle。实际构建来自 E:/autustry-010-check/Mindustry，独立核对版本、目录、源与类对应，不生成或搬运游戏内容。

## 5. 详细设计

### 规范增量

- SD-01 · auto-lang docs/specs/ace-migration/m2-metaprogramming.md 生成字段读取方法与跨文件记录。新 ct_setters("set_{field}") 与 ct_fields 或 ct_from 同用，复用字段权限。按输出字段类型生成可变接收者的单参数写入方法，略过 readonly，序号按原字段计。模板、重名和空输入均检查。AC-01、AC-03。
- SD-02 · 同一规范新增 ct_methods("输出名", "源方法", …)。显式选 1 至 8 个不同输入方法。除 cte.meta.fields/v1 还需 cte.meta.methods/v1。单个只读实例以一条 int 返回表达式重建。可变 void 实例将直接写字段的语句按指定顺序合并，各方法限相同签名的零或一个 int 值参数，按位置统一参数引用。支持整数、参数、self 直接字段、加减乘。只接收具体非泛型实际实现，拒绝引用其他声明、任意调用、控制流、重复源、重名、歧义、多个有返回值方法、签名不符及超预算。限定表达式深度和总节点数，原子提交。每项规则只产生一个组合方法，连续局部轮次延续该方法。显式导入时按前轮具体类型选择。未标注时不隐式搬运。AC-02、AC-03。
- SD-03 · Autustry docs/designs/autustry-game.md 首版对应，明确编译器、规则和素材任务的分工。同步 README、路线、研究报告，区分已验证与未验证功能。AC-04。

不实现通用宏、Java 源码输出、任意控制流搬运、优先级自动推断或图形宿主。

## 6. 测试设计

work 实施、review 独立复核。以下初始均未执行。隔离并行沿用用户授权。测试前检查占用、显式预建，每项新增测试从准备至清理限 10 秒。保留失败和原有验收条件。

| ID | 输入与可区分的结果 |
| --- | --- |
| V01 | 复核上述同版源码和产物，区分 Java 源、类、元数据和图集。旧版 worker 跑既有与新增标注对照 |
| V02 | cargo build --locked --offline -p ace-av --bin av-worker。预建后 python -B tests/cte/bodies.py --worker PATH --case NAME。写入后重读不同实例、只读跳过、不可变接收者、无效实参和冲突。原生检查 AST 及源位置 |
| V03 | 单文件、跨文件和下游导入。改字段和参数名、改变输入方法体、交换非交换写入顺序、显式选择与冲突、权限撤销恢复、错误定位、预算、失败后不发布。核对返回值与执行状态，避免常量或调用旧对象也能通过 |
| V04 | 原 91 项 AV 以及 cargo t --list、cargo t ace-source ace-comptime --select-only 后完整跑两固定组，按真实改动增补。记录预建、实际成功、忽略、错误和未运行 |
| V05 | git diff --check，合并预览、文档链接与脚本检查，独立复审绑定两仓、依赖、基线和 SD 增量。正式合入另核冻结并集 |

## 7. 验收标准

- AC-01 · V01、V02。明确实际生成物，写入方法在正确实例生效并遵守原字段限制。
- AC-02 · V03。真实方法体经结构重写，跨文件可用，结果依赖输入、选择与顺序。
- AC-03 · V02 至 V04。诊断、预算、权限与失败原子性成立，原有行为保留，受影响组全过。
- AC-04 · V05。规范与结果一致，保留开发状态，独立复审通过。

## 8. 执行步骤

单写共享计划。E:/autostack/.wt/autustry-014/ 同组 autustry 分支 plan-014-cte-bodies 与 auto-lang 分支 autustry-014-cte，基线见 §4。证据限 D:/autostack/plan-artifacts/plan-014/autustry-cte/。

- [x] T-01 work · 调研与验证生成物和旧版入口，V01，AC-01。
- [x] T-02 work · 依赖 T-01，扩展标注与写入方法，V02，AC-01、AC-03。
- [x] T-03 work · 依赖 T-01，实现语法树重写、组合与绑定，V03，AC-02、AC-03。
- [x] T-04 work · 依赖 T-02、T-03，补 examples/cte、tests/cte 和原生用例并执行 V02 至 V04，AC-01 至 AC-03。
- [x] T-05 work · 同步 SD-01 至 SD-03 和路线、报告，V05，AC-04。
- [x] T-06 review · 独立终审两仓候选及 V01 至 V05。
- [x] T-07 merge · 后续合入、报告、归档、清理。

## 9. 复审记录

2026-12-29 · stage: new · PLAN-014 r1 · outcome: pass · next: work。批准基线为首次提交的 §1 至 §8。

### 2026-12-29 · stage: work · PLAN-014 r1

批准 16e0720c2adc6456863794496499c46f6dec9712。隔离树、基线、证据目录和分支均按 §4、§8。实现 auto-lang 08c8f7b79f258792f6d31b9e24cb08f738aa5fc4，应用候选 51442e896a79c757227a7c9930a6db35d54a0630。本轮从未合入的 013 分支派生。未更动 013 两棵专树。用户已允许隔离并行。执行前在证据目录 occ-*.json 记录 PID、创建时间、父进程和命令行，另有 Cargo、rustc、Python 及其他构建，未操作其他任务。独立目标目录及固定组租约，无额外排队。时间为 2026-12-29 +08:00，单位为秒。

#### T-01 · V01 · AC-01

- 对照 40da0047a1 的本地源码和 E:/autustry-010-check/Mindustry 已有构建，详见 5d14be3 的 docs/reports/java-outputs.md，SHA-256 b7f3055cf43774131598efa7455129d29c219dcb0330eda99e8465f91021dc20。11 份文本与对应仓库提交相符，KAPT 的 291 份 Java 均在 JAR 的 305 个类文件中找到同包同名类。核验主与后备图集分别含 4 和 8 张图。Python -B 只读核查 0.701493，核对日志、源码行和 205 份已跟踪修订记录 0.161493，12 处远端行号与链接等检查 0.184991。未重新运行 Gradle。
- 14:17 baseline.py 复用 013 迁移后记录中已绑定 23112279a9 的 dev worker，SHA-256 c073c95f0767c7b7427e411687c925976fc4640ee5f9e6723921101d5593cec4。原 getter 返回 5，0.089089。增加 ct_setters 或 ct_methods，均在标注处报 bind/source.attribute-unknown，分别为 0.072016 和 0.082683。含启动 0.464422。

#### T-02、T-03 与 T-04 应用侧 · V02、V03、V04 · AC-01 至 AC-03

- db7a92568b 的写入生成、0b90e6e344 的重写与组合、08c8f7b79f 的权限、投影及本地和包接入。Windows x64、Python 3.14.2、cargo 及 rustc 1.98.0。14:21 cargo build --locked --offline -p ace-av --bin av-worker -j 6，预建 117.650874，dev0.json。Cargo.lock SHA-256 95D3482696657D4B1765097B9ACDE232ACB82606BAC400C739F704A893D90CF1，worker 170a4e361e0a85c720675b92f5e80041c1a97eb4eafeb95cba244ab26fdd4f13。预建在用例外，后续复用同一二进制。
- explore.py 0.720476。只读、写入和跨文件调用返回 57、54 和 209，分别 0.353387、0.059351、0.150298。撤销方法权限 0.097132，报 a_output.at 的 source.cte.method-capability，零次调用。
- 初轮 AV1 共 47 例累计 7.532076，46 通过。wrong-value 在 0.126207 拒绝错误类型，测试预想绑定阶段，实际在验证阶段。用手写整数 setter 分别传 true、4，013 与 014 均为 verify.type-mismatch 和成功返回 4。manual.py 外层 0.405609，四例依次 0.142731、0.084169、0.059111、0.061622。加入该手写对照，生成调用严格断言同一阶段、代码、路径、完整调用与零执行。加入边界例及校正后八项复测 AV2 通过，共 1.237165。未修改原有测试。
- 41fa1b1 的 144 项首轮全过，累计 26.030535。最终版本 51442e8，14:28:52 至 14:29:22 逐项 python -B tests/cte/<脚本>.py --worker <证据目录>/current/av-worker.exe --case <名称>。四组分别为 bodies 53 项 60 次请求 9.806738，methods 33 项 39 次请求 8.357616，records 37 项 43 次请求 6.283189，probe 21 项 28 次请求 4.348045。共 144 项 170 次请求，全部通过。累计外层 28.795587，最长 0.673147。无跳过。脚本分别提供 CASES 清单，进程启动与退出计入外层。每项单独运行。final/suite.json SHA-256 1d9474a6934a0d9c54cdcbb2347a5398e1d081c0f7760a4ca080b5e6f2ec73d6，stats.py 复核 0.103759。
- 规范示例 sample.py 另验，显式构造 CounterRow，写入 5 再 update(2)，两次调用返回 14。含启动 0.234070，内部 0.094854。未计入上述 144 项。

| 用例 | 准备 | 请求与断言 | 清理 | 外层 | 返回值或指定诊断 |
| --- | ---: | ---: | ---: | ---: | --- |
| bodies-sample | 0.038402 | 0.405676 | 0.002100 | 0.474990 | 209 |
| bodies-reverse | 0.042185 | 0.166690 | 0.001751 | 0.240061 | 159 |
| bodies-changed | 0.037074 | 0.473271 | 0.002334 | 0.549292 | 209 → 89 → 209 |
| bodies-renamed | 0.038347 | 0.142501 | 0.002853 | 0.219712 | 209 |
| bodies-single | 0.046922 | 0.060963 | 0.000150 | 0.149323 | 148 |
| bodies-select | 0.037795 | 0.061663 | 0.000154 | 0.126075 | 34 |
| bodies-nested | 0.038061 | 0.065942 | 0.000157 | 0.131327 | 34 |
| bodies-local | 0.039824 | 0.062297 | 0.000171 | 0.129337 | 714 |
| bodies-view | 0.037080 | 0.061173 | 0.000162 | 0.126590 | 57 |
| bodies-readonly | 0.037794 | 0.055042 | 0.000177 | 0.119993 | main.at source.undefined |
| bodies-immutable | 0.041331 | 0.082083 | 0.000245 | 0.152130 | main.at verify.immutable-write |
| bodies-wrong-value | 0.037925 | 0.195454 | 0.000170 | 0.266284 | main.at verify.type-mismatch → 4 → main.at verify.type-mismatch |
| bodies-no-setters | 0.040844 | 0.064982 | 0.000177 | 0.136222 | main.at source.undefined |
| bodies-setter-only | 0.038080 | 0.081237 | 0.000172 | 0.154504 | 148 |
| bodies-no-body | 0.037189 | 0.111513 | 0.000180 | 0.184362 | main.at source.undefined |
| bodies-no-fields | 0.037148 | 0.066715 | 0.000164 | 0.134876 | main.at source.cte.meta-capability |
| bodies-denied | 0.067637 | 0.062442 | 0.000205 | 0.169784 | main.at source.cte.method-capability |
| bodies-restore | 0.039765 | 0.419456 | 0.001686 | 0.499100 | 209 → a_output.at source.cte.method-capability → 209 |
| bodies-retry | 0.041926 | 0.256375 | 0.001696 | 0.336184 | z_counter.at source.cte.method → 209 |
| bodies-bad-signature | 0.038989 | 0.111234 | 0.000193 | 0.189069 | z_counter.at source.cte.method |
| bodies-mixed | 0.038059 | 0.071021 | 0.000171 | 0.151729 | main.at source.cte.method |
| bodies-readonly-input | 0.042925 | 0.074656 | 0.000166 | 0.169116 | main.at source.cte.method |
| bodies-depth | 0.040222 | 0.074522 | 0.000217 | 0.148631 | 37 |
| bodies-local-missing | 0.037032 | 0.058251 | 0.000155 | 0.134790 | main.at source.cte.method |
| bodies-eight | 0.045581 | 0.077616 | 0.000187 | 0.166280 | 3805 |
| bodies-arg-alias | 0.038138 | 0.072385 | 0.000186 | 0.146743 | 57 |
| bodies-view-no-arg | 0.038377 | 0.109059 | 0.000230 | 0.188650 | 53 |
| bodies-boolean | 0.048782 | 0.077999 | 0.000156 | 0.171839 | 8 |
| bodies-setter-denied | 0.042167 | 0.068270 | 0.000173 | 0.151828 | main.at source.cte.meta-capability |
| bodies-setter-import-readonly | 0.051888 | 0.110703 | 0.000177 | 0.198891 | main.at source.undefined |
| bodies-literal | 0.073241 | 0.065523 | 0.000173 | 0.180441 | main.at source.cte.name |
| bodies-missing | 0.038358 | 0.058781 | 0.000240 | 0.133714 | main.at source.cte.method |
| bodies-repeat | 0.054849 | 0.084458 | 0.000182 | 0.190101 | main.at source.cte.duplicate |
| bodies-competing | 0.041513 | 0.062942 | 0.000176 | 0.154988 | main.at source.cte.method |
| bodies-field-clash | 0.040214 | 0.061243 | 0.000167 | 0.154398 | main.at source.cte.duplicate |
| bodies-wrong-argument | 0.064659 | 0.112659 | 0.000429 | 0.229345 | main.at source.attribute-argument |
| bodies-empty-list | 0.063314 | 0.068534 | 0.000177 | 0.186774 | main.at source.attribute-argument |
| bodies-too-many | 0.049509 | 0.057419 | 0.000192 | 0.153290 | main.at source.cte.budget |
| bodies-over-depth | 0.046979 | 0.074155 | 0.000165 | 0.156354 | main.at source.cte.budget |
| bodies-call | 0.045908 | 0.085487 | 0.000178 | 0.168942 | main.at source.cte.method |
| bodies-control | 0.041956 | 0.081974 | 0.000166 | 0.153194 | main.at source.cte.method |
| bodies-two-args | 0.046663 | 0.080588 | 0.000182 | 0.162036 | main.at source.cte.method |
| bodies-orphan | 0.040850 | 0.055511 | 0.000167 | 0.135439 | main.at source.cte.record |
| bodies-foreign | 0.041838 | 0.078164 | 0.000266 | 0.155705 | main.at source.cte.method |
| bodies-setter-name | 0.040112 | 0.062771 | 0.000165 | 0.154073 | main.at source.cte.name |
| bodies-setter-arity | 0.036557 | 0.054685 | 0.000161 | 0.125117 | main.at source.attribute-argument |
| bodies-setter-field | 0.043420 | 0.057735 | 0.000168 | 0.134853 | main.at source.cte.duplicate |
| bodies-setter-getter | 0.041311 | 0.054065 | 0.000211 | 0.124470 | main.at source.cte.duplicate |
| bodies-setter-same | 0.039870 | 0.060154 | 0.000182 | 0.128189 | main.at source.cte.duplicate |
| bodies-missing-import-method | 0.037558 | 0.104089 | 0.000175 | 0.171077 | a_output.at source.cte.method |
| bodies-setter-method | 0.037326 | 0.106323 | 0.000151 | 0.172391 | a_output.at source.cte.duplicate |
| bodies-getter-method | 0.046009 | 0.117092 | 0.000156 | 0.197341 | a_output.at source.cte.duplicate |
| bodies-setter-import | 0.037792 | 0.100745 | 0.000172 | 0.166795 | a_output.at source.cte.duplicate |
| methods-sample | 0.038155 | 0.150664 | 0.001830 | 0.221827 | 227 |
| methods-single | 0.035238 | 0.064338 | 0.000171 | 0.133710 | 1482 |
| methods-values | 0.038632 | 0.152121 | 0.001599 | 0.230386 | 291 |
| methods-rename | 0.037886 | 0.143083 | 0.001406 | 0.210356 | 227 |
| methods-nested | 0.035823 | 0.133766 | 0.001245 | 0.199225 | 43 |
| methods-three | 0.037978 | 0.181416 | 0.001793 | 0.251839 | 272 |
| methods-changed | 0.037630 | 0.597095 | 0.002232 | 0.673147 | 2 → 2 → 3 → 2 |
| methods-meta-only | 0.035929 | 0.132847 | 0.001578 | 0.203011 | 227 |
| methods-plain | 0.037115 | 0.144932 | 0.001019 | 0.212872 | 31 |
| methods-alias | 0.036977 | 0.525319 | 0.001531 | 0.593242 | 227 |
| methods-private | 0.038177 | 0.102844 | 0.000224 | 0.175423 | a_wire.at source.module-private |
| methods-private-output | 0.038110 | 0.108013 | 0.000191 | 0.179404 | main.at source.module-private |
| methods-revoked | 0.037369 | 0.414614 | 0.001476 | 0.487360 | 227 → a_wire.at source.cte.meta-capability → 227 |
| methods-no-meta | 0.038897 | 0.062447 | 0.000201 | 0.135997 | main.at source.cte.meta-capability |
| methods-cycle | 0.039304 | 0.114548 | 0.000209 | 0.197665 | a_rule.at source.cte.cycle |
| methods-ninth | 0.060000 | 0.132820 | 0.000187 | 0.234325 | a_wire.at source.cte.budget |
| methods-readonly | 0.039406 | 0.105001 | 0.000192 | 0.181998 | main.at source.immutable-field |
| methods-unknown | 0.038489 | 0.135262 | 0.000626 | 0.210673 | main.at source.undefined |
| methods-wrong-type | 0.036984 | 0.139396 | 0.000714 | 0.214750 | main.at source.type-mismatch |
| methods-orphan | 0.042423 | 0.062471 | 0.000162 | 0.140108 | main.at source.cte.record |
| methods-standalone | 0.037106 | 0.064285 | 0.000167 | 0.132875 | main.at source.attribute-position |
| methods-no-getters | 0.036577 | 0.159591 | 0.000721 | 0.231931 | main.at source.undefined |
| methods-recovery | 0.041428 | 0.300346 | 0.002879 | 0.394601 | a_wire.at source.cte.record → 227 |
| methods-missing | 0.044443 | 0.128177 | 0.000161 | 0.267738 | a_wire.at source.module-symbol |
| methods-nonempty | 0.062505 | 0.117504 | 0.000249 | 0.228874 | a_wire.at source.cte.record |
| methods-duplicate | 0.079411 | 0.146743 | 0.000157 | 0.272611 | a_wire.at source.cte.duplicate |
| methods-same-method | 0.060282 | 0.136650 | 0.000148 | 0.287132 | a_wire.at source.cte.duplicate |
| methods-field-method | 0.072552 | 0.161166 | 0.000176 | 0.313831 | a_wire.at source.cte.duplicate |
| methods-keyword | 0.046006 | 0.139794 | 0.000165 | 0.252727 | a_wire.at source.cte.name |
| methods-bad-field | 0.052590 | 0.110941 | 0.000183 | 0.206591 | a_wire.at source.cte.name |
| methods-rule-type | 0.041593 | 0.148320 | 0.000163 | 0.225552 | a_wire.at source.attribute-argument |
| methods-getter-arity | 0.039284 | 0.104788 | 0.000171 | 0.181759 | a_wire.at source.attribute-argument |
| methods-two-rules | 0.058416 | 0.154032 | 0.000174 | 0.274073 | a_wire.at source.cte.duplicate |
| records-sample | 0.038467 | 0.193776 | 0.001003 | 0.272501 | 217 |
| records-three | 0.037418 | 0.076624 | 0.000150 | 0.151736 | 29 |
| records-order | 0.035949 | 0.100441 | 0.001078 | 0.169261 | 20 |
| records-rename | 0.039923 | 0.099590 | 0.002145 | 0.188026 | 20 |
| records-add | 0.036068 | 0.098888 | 0.000985 | 0.171192 | 31 |
| records-remove | 0.038609 | 0.104418 | 0.000977 | 0.175220 | 10 |
| records-changed | 0.035787 | 0.345461 | 0.001332 | 0.418244 | 21 → 20 → 31 → 10 |
| records-new-names | 0.036142 | 0.100401 | 0.001795 | 0.170411 | 217 |
| records-no-meta | 0.042674 | 0.059370 | 0.000177 | 0.143484 | main.at source.cte.meta-capability |
| records-revoked | 0.036226 | 0.233785 | 0.001054 | 0.304204 | 217 → main.at source.cte.meta-capability → 217 |
| records-no-scalar | 0.036195 | 0.065002 | 0.000169 | 0.137281 | main.at source.cte.capability |
| records-recovery | 0.035568 | 0.174048 | 0.001005 | 0.246558 | main.at source.cte.duplicate → 217 |
| records-wrong-type | 0.038243 | 0.095307 | 0.000955 | 0.172217 | main.at source.type-mismatch |
| records-unknown | 0.036175 | 0.096714 | 0.001038 | 0.171499 | main.at source.undefined |
| records-readonly | 0.038418 | 0.061888 | 0.000178 | 0.134212 | main.at source.immutable-field |
| records-eight | 0.047240 | 0.065243 | 0.000218 | 0.142817 | 13 |
| records-plain | 0.038866 | 0.063953 | 0.000168 | 0.139825 | 1 |
| records-nested | 0.036620 | 0.100904 | 0.000643 | 0.172347 | 218 |
| records-empty-input | 0.035550 | 0.086720 | 0.000820 | 0.155657 | 0 |
| records-position | 0.038630 | 0.060657 | 0.000231 | 0.131856 | main.at source.attribute-position |
| records-duplicate-rule | 0.035606 | 0.061586 | 0.000157 | 0.129627 | main.at source.attribute-duplicate |
| records-generic | 0.039341 | 0.059638 | 0.000175 | 0.128463 | main.at source.cte.record |
| records-generic-shadow | 0.036062 | 0.065339 | 0.000199 | 0.130172 | main.at source.cte.record |
| records-alias | 0.036128 | 0.058716 | 0.000183 | 0.128361 | main.at source.cte.duplicate |
| records-type-clash | 0.035888 | 0.067032 | 0.000181 | 0.136310 | main.at source.cte.duplicate |
| records-late-clash | 0.035735 | 0.060711 | 0.000173 | 0.126769 | main.at source.cte.duplicate |
| records-field-clash | 0.034909 | 0.065352 | 0.000173 | 0.130137 | main.at source.cte.duplicate |
| records-odd | 0.052169 | 0.071921 | 0.000178 | 0.169445 | main.at source.attribute-argument |
| records-named | 0.055426 | 0.117323 | 0.000199 | 0.233343 | main.at source.attribute-argument |
| records-non-string | 0.048707 | 0.066560 | 0.000166 | 0.156031 | main.at source.attribute-argument |
| records-empty | 0.035779 | 0.061177 | 0.000170 | 0.132945 | main.at source.cte.name |
| records-empty-record | 0.037083 | 0.096302 | 0.000192 | 0.168618 | main.at source.cte.name |
| records-bad-tag | 0.044210 | 0.081078 | 0.000175 | 0.177536 | main.at source.cte.name |
| records-keyword | 0.040556 | 0.075909 | 0.000177 | 0.147256 | main.at source.cte.name |
| records-invalid | 0.035125 | 0.063916 | 0.000171 | 0.133626 | main.at source.cte.name |
| records-long | 0.049178 | 0.079882 | 0.000163 | 0.162941 | main.at source.cte.budget |
| records-too-many | 0.037528 | 0.056034 | 0.000176 | 0.123061 | main.at source.cte.budget |
| probe-reading | 0.047555 | 0.100636 | 0.001075 | 0.190659 | 121 |
| probe-alternate | 0.036083 | 0.101156 | 0.001127 | 0.169794 | 210 |
| probe-rename | 0.038536 | 0.101110 | 0.001046 | 0.181584 | 120 |
| probe-add-field | 0.038817 | 0.093783 | 0.001136 | 0.159316 | 131 |
| probe-unselected | 0.041840 | 0.090365 | 0.001008 | 0.160888 | 121 |
| probe-runtime | 0.037048 | 0.064757 | 0.000212 | 0.129310 | 121 |
| probe-warm | 0.046574 | 0.202398 | 0.001072 | 0.282011 | 121 → 121 |
| probe-changed | 0.039803 | 0.314025 | 0.001204 | 0.389145 | 121 → 120 → 131 |
| probe-generic | 0.037751 | 0.157290 | 0.001893 | 0.227178 | 1021 |
| probe-generic-warm | 0.045000 | 0.185647 | 0.001123 | 0.260699 | 1021 → 1021 |
| probe-generic-rename | 0.036367 | 0.107979 | 0.001370 | 0.176452 | 1020 |
| probe-functions | 0.058657 | 0.075796 | 0.000224 | 0.166030 | 37 |
| probe-missing | 0.038581 | 0.085513 | 0.000422 | 0.151762 | main.at source.undefined |
| probe-duplicate | 0.040709 | 0.077013 | 0.000398 | 0.168064 | main.at source.duplicate |
| probe-no-meta | 0.038272 | 0.104168 | 0.000659 | 0.179884 | main.at source.cte.meta-capability |
| probe-no-scalar | 0.054146 | 0.077785 | 0.000195 | 0.182395 | main.at source.cte.capability |
| probe-unknown-type | 0.039281 | 0.086309 | 0.001725 | 0.174718 | main.at cte.meta/unknown-type |
| probe-bad-result | 0.036938 | 0.116951 | 0.001211 | 0.192775 | main.at source.type-mismatch |
| probe-recovery | 0.046213 | 0.196853 | 0.001535 | 0.287895 | main.at source.type-mismatch → 121 |
| probe-revoked | 0.060853 | 0.242947 | 0.001207 | 0.345880 | 121 → main.at source.cte.meta-capability → 121 |
| probe-local-query | 0.044404 | 0.086946 | 0.000621 | 0.171606 | 102 |

#### T-04 · V04 固定回归

14:23 cargo build --locked --offline --manifest-path scripts/full-regression-driver/Cargo.toml 0.308995，cargo t --list 0.321550，cargo t ace-source ace-comptime --select-only 0.178470。选择清单只供核对。修改了 ace-source-ast 和 ace-core 的字段与方法展开，使用对应 ace-source 和 ace-comptime 完整固定组，未改 AV，使用独立 worker 验其消费。组驱动为 cargo t 所转发的 scripts/fixed-tests.py。证据目录以 $s 表示。

- python -B scripts/fixed-tests.py ace-source ace-comptime --prepare-only --debug-tools --out "$s/prep2"。外层 808.669945，驱动 808.198。两组 nextest archive 含编译分别为 315.603165 和 198.084742。归档和所需工具均完成。prep2/prepared.json SHA-256 0d5e752f02059f6a17c355fd0aa19626899a36f928eb10f8c26dfdf5fc8cbd95。
- python -B scripts/fixed-tests.py ace-source ace-comptime --run-prepared "$s/prep2/prepared.json" --out "$s/run2" --timings。外层 28.392374，驱动 27.056。run2/results.json SHA-256 7768b2350c9670dd0bf0974c6eef01164035984dbde8833747d0c881fe7e25f7。准备与执行源码状态一致，debug_tools、gate_passed 均为真。fixednote.py 首次汇总时误将 discovery_complete 作为执行条件。查固定驱动第 1389 行，该位仅在 discover-only 模式设置。已按执行模式核对两组发现与执行退出码均为零、明确的通过事件和总门禁。nextest 原始摘要分别显示 1 和 19 skipped，与下面列出的显式忽略项口径有重叠，不重复计算。gates.py 用时 0.079711，核验 1622 个成功事件、子项、无错误与选中未运行 0。已有忽略或筛除未计入成功。没有单独计时的组准备和清理开销含在相应总时间。
- ace-source 通过 1480/1480。发现 0.639072，执行 10.361367，组计 11.035736。原有排除 link::tests::run_exe_60s_deadline_bounds_descendant_pipe_hold。
- ace-comptime 通过 142/142。发现 2.073292，执行 13.896222，组计 15.980281。原有排除 cte_resources_tests::resources_revision_cost_probe、cte_resources_tests::resources_short_cost_probe。

14:28:46 另执行 python -B native.py native2，在首组归档内核验 ace-core lib 可执行文件 SHA-256 091acc3b90619f1e5a05d9db39e627e8006f3f528333546419bcff3f3403e20e。对 source::record_expansion::setters::tests 与 source::record_expansion::bodies::tests 逐项 --exact --nocapture。列名 0.186549，含解包核对、列名及七次调用 0.805691。已包含在固定组通过数中，下表不重复计数。另于 14:32 复核同版生成目录中 Unitc、UnitEntity、EntityMapping、Call、Tex、Icon、Sounds、Musics、ContentRegions 的实际类型声明，0.286521。

| 原生用例 | 外层秒 | 结果 |
| --- | ---: | --- |
| a_late_invalid_source_or_collision_cannot_publish_partial_writes | 0.067735 | 通过 |
| combines_writes_in_request_order_and_rebinds_a_second_projection | 0.068620 | 通过 |
| node_budget_is_shared_across_selected_methods | 0.053408 | 通过 |
| rewrites_instance_reads_and_keeps_only_the_chosen_method | 0.055147 | 通过 |
| conflicts_preserve_existing_getters_without_partial_setters | 0.056689 | 通过 |
| no_writable_fields_still_requires_a_valid_setter_template | 0.052424 | 通过 |
| setters_preserve_indices_types_and_write_the_projected_field | 0.054431 | 通过 |

#### T-05 · V05 · AC-04

SD-01 与 SD-02 见 auto-lang a41cf190a141a639324da0cf27a8a25a399881af。这是相对于实测版本 08c8f7b79f258792f6d31b9e24cb08f738aa5fc4 的单一规范文件提交，git diff --name-only 已核验。预建与执行全程锁定上述实测版本。SD-03、路线、README、代码与实测报告见 Autustry 51442e896a79c757227a7c9930a6db35d54a0630。没有更改 013、AGE、WindRest、共享 rust/ 或 specs.json，未运行图形回归及周期性全仓批次。

verify.py 核对分支、批准快照与方案正文、实际变动、git diff --check、语言依赖和两仓未落地合并预览。当前应用预览 0a77091e8314e6ba800220dc9f7d0e8ad23af45f。核验耗时 1.189802，候选 50 份 Markdown、474 条相对链接和 32 个 Python 文件。应用预览还包含本计划，共 51 份 Markdown、475 条相对链接和 32 个 Python 文件。两仓 013 分支保留，实际交付时须先处理 013 再重验 014。

stage: work · outcome: execution_done · next: review。T-01 至 T-05 及 AC-01 至 AC-03 的实施验证完成，AC-04 交独立终审。

### 2026-12-29 · stage: review · PLAN-014 r1

review_scope: final · outcome: pass · next: merge。批准 16e0720c2adc6456863794496499c46f6dec9712，执行交接 9680088cebf732619d6c3d9e07f2d1388a769ba8。独立终审见 plan-014-cte-bodies 分支 docs/reviews/014-cte-method-bodies.md，仅复审文档提交 03111d3042073c441c15e130cef81cef06af151d。Autustry 候选 51442e896a79c757227a7c9930a6db35d54a0630。auto-lang 候选 a41cf190a141a639324da0cf27a8a25a399881af，相对于实测 08c8f7b79f258792f6d31b9e24cb08f738aa5fc4 仅补充规范。AC-01 至 AC-04 通过，SD-01 与 SD-02 属于 auto-lang，SD-03 属于 Autustry。

本轮验证普通 Auto AV 的字段写入、受限方法投影与有序语句组合。PLAN-013 与 PLAN-014 均保留专属分支。T-07 尚未执行，交付时先处理依赖，再核对两仓合并结果、固定组并集和实际消费入口。

### 2026-12-29 · stage: merge · PLAN-014 r1

prepared · 批准方案核对通过。终审 Git 对象 40c93448b818797001c910ef9d1d8fbf64227c34。受审候选 51442e896a79c757227a7c9930a6db35d54a0630 在主线对应 33de6e06f38e0b594b89d306ca9cd4659d387a87。三组固定测试共通过 1664 项，原有忽略 3 项，已选未执行 0 项。统一准备 159.553019 秒，运行 86.001883 秒。复核 018 的 AV、账本、规模和帧共 455 项冻结记录，输入摘要一致。

landed · auto-lang master 23112279a9820bd99f5f4ad8c9a4b8cce2344b32 → a41cf190a141a639324da0cf27a8a25a399881af。Autustry main 快进 6c2c1339421df205945ff0638cc7b4bb9e1efaf1 → 8f2059cb91e1ea4eb60d3b6888b1886d60f549b8。range-diff 等价，5d14be3b64 → e9d90149c7，41fa1b1da6 → bc7f41213a，51442e896a → 33de6e06f3，03111d3042 → 8f2059cb91。

canonical_verified · 交付树 f76aaba8f3ff29f95f19bf36346c7f66df7ab70c 与预览一致。规范对象、实际执行清单和限制见[联合核验](../../reports/013-020-integration.md)。

archived · 7/7，见[交付报告](../../reports/014-cte-method-bodies.md)及[独立终审](../../reviews/014-cte-method-bodies.md)。

cleaned · 归档提交 5af833658e5ca5fb79ea80dfc00c3aa0010e34ae。两仓各一棵开发树及对应分支已移除。登记目录 autustry-cte 下的 463 个文件已清理，共 133951491 字节。位置、祖先、状态及 wt-guard 均已验证。登记表已刷新。跨计划清理合计与批次检查见[联合核验](../../reports/013-020-integration.md)。

## 10. 待澄清事项

无阻断。完整组件方法组合与资源构建链保留为后续研究。
