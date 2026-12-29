---
plan_id: PLAN-014
status: executing
delivered: false
feature_name: cte-method-bodies
author: [codex]
created_at: 2026-12-29
updated_at: 2026-12-29
plan_revision: 1
current_step: 0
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

- [ ] T-01 work · 调研与验证生成物和旧版入口，V01，AC-01。
- [ ] T-02 work · 依赖 T-01，扩展标注与写入方法，V02，AC-01、AC-03。
- [ ] T-03 work · 依赖 T-01，实现语法树重写、组合与绑定，V03，AC-02、AC-03。
- [ ] T-04 work · 依赖 T-02、T-03，补 examples/cte、tests/cte 和原生用例并执行 V02 至 V04，AC-01 至 AC-03。
- [ ] T-05 work · 同步 SD-01 至 SD-03 和路线、报告，V05，AC-04。
- [ ] T-06 review · 独立终审两仓候选及 V01 至 V05。
- [ ] T-07 merge · 后续合入、报告、归档、清理。

## 9. 复审记录

2026-12-29 · stage: new · PLAN-014 r1 · outcome: pass · next: work。批准基线为首次提交的 §1 至 §8。

## 10. 待澄清事项

无阻断。完整组件方法组合与资源构建链保留为后续研究。
