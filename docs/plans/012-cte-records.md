---
plan_id: PLAN-012
status: executing
delivered: false
feature_name: cte-records
author: [codex]
created_at: 2026-12-29
updated_at: 2026-12-29
plan_revision: 1
current_step: 0
total_steps: 7
depends_on: [PLAN-011]
affects: [autustry, auto-lang]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-012 · 编译期字段枚举、动态命名与多轮记录生成

## 0. 变更摘要

用户授权在独立 auto-lang 依赖树验证并补齐通用编译能力。沿用独立的非游戏记录，针对既有查询无法取得的字段序列和新声明做真实编译验证。本轮正式合入与推送只覆盖 PLAN-011。

## 1. 目标

给定未预知的记录字段集合，编译器按声明顺序读取全部字段，按源记录名、字段名、零起始序号产生新标识符。让下一轮读取上一轮的声明，在同一 Auto 程序中构造、访问并对生成类型执行 CTE。失败时在源输入上给出诊断。

## 2. 架构方案

在语法投影和声明处理阶段实现有界记录变换，普通绑定、类型检查、泛型和标量 CTE 使用现有管线。保留原始输入和中间记录。测试驱动只提供独立样例与预期，不生成待验证的类型。运行时无新反射或 Java 依赖。

## 3. 技术栈

Windows x64、Python 3.14、Rust、RACE 普通单文件 Auto 入口、dev AV worker。无图形、游戏或宿主修改。固定测试工具与开发构建分离。

## 4. 需求分析与背景调查

- Autustry 106043a。[首版对应](../designs/autustry-game.md#首版对应与后续重构)、[近期顺序](../roadmaps/autustry.md#近期顺序)、[已交付边界](../reports/011-cte-boundaries.md)、[字段实验](../reports/cte-evidence.md)、[现有探针](../../tests/cte/probe.py)。
- auto-lang 1982bdcfc9 相对 b41693a6f 仅 docs 发生变化。crates/core/src/source/mod.rs 的 meta_intrinsic 仅有计数与存在性查询。source/cst/project.rs 已解析记录标注，source/adapter.rs 负责普通 Auto 编译，ace-source-ast 中保留有序字段与位置。现有 #for 可选择预先写出的声明。单看标量结果不能验收动态生成。
- 先用 011 绑定的独立程序对照新语法，再用新依赖构建。用户允许在隔离目录并行，保留原分组、时限和验收标准。其他语言计划和 auto-ui 在开发，不改主检出或他人产物。

## 5. 详细设计

### 规范增量

- SD-01 · auto-lang 的 docs/specs/ace-migration/m2-metaprogramming.md。为普通单文件 Auto 增加 opt-in 记录标注 #[ct_fields("类型模板", "字段模板", ...)]，每一对模板为一轮。类型标记 {type} 表示当轮输入名，字段可引用 {field}、{index} 和 {type}。保留已解析的字段类型、顺序与只读属性。只生成新的数据记录，不复制方法。AC-01、AC-02。
- SD-02 · 同一规范记录权限与失败语义。要求现有 cte.meta.fields/v1。限定具体记录、合法标识符、非空模板对、有界轮次和总产物，冲突、非法参数和无权请求拒绝。生成后使用既有类型检查，不承诺项目包、所有后端、运行期反射、任意代码执行或开放式宏。AC-02、AC-03。
- SD-03 · docs/designs/autustry-game.md 中代码生成的归属。用实际构造、读取和编译期消费证明可用范围，结合 011 的未覆盖项更新状态，不外推到 AGE。AC-04。

另更新 README、总路线、Java 与 CTE 研究的交叉引用，记录运行入口和复验步骤，保留历史报告时点。

## 6. 测试设计

下列检查初始均待执行。work 负责实现与验证，review 独立核查。新增用例含准备、进程、断言、清理各限 10 秒。单独显式构建工具。既有测试保持原条件。

| ID | 命令与观察点 |
| --- | --- |
| V01 | 核对 git、worker 摘要、既有源码、投影与生成边界。以旧 worker 运行新标注得到拒绝，普通输入为成功对照 |
| V02 | 以 cargo build --offline --locked -p ace-av --bin av-worker 预建。用 python -B tests/cte/records.py --worker PATH --case NAME 执行独立 Auto 输入，验证枚举、换序、增删改名、声明真实可用、不同字段类型、二轮以上、首轮和末轮同时可见、生成类型的标量求值 |
| V03 | 对无权限、错误位置、坏参数、非法命名、重复输出、超限、错误成员或类型、缓存与恢复进行对照。检查诊断阶段、位置、实际消费和旧值不可误用。加入语言仓原生测试 |
| V04 | 用同一候选执行原 21 项 tests/cte/probe.py。核对 cargo t --list 与实际受影响组，使用固定组驱动的 dev/test 准备和运行，保留已有失败、未选与排除，不把选择等同执行 |
| V05 | 对照提交、依赖、文档、相对链接、回执与工作树。独立终审同时绑定两个候选提交 |

## 7. 验收标准

- AC-01 · V01、V02 证明编译器读取字段，在不知道列表的变换规则下，输入变化会改变生成声明和结果。
- AC-02 · V02、V03 验证至少两轮新类型和动态名称，访问中间结果，保留字段语义与来源。真实编译即可消费，无手写目标声明、预生成器或仅模拟输出。
- AC-03 · V03、V04 验证负例、权限、预算、旧用例及受影响语言分组。发现回归时修复重测，保留首轮失败。
- AC-04 · V05 证实文档与实测相符，无越界修改，独立终审通过。

## 8. 执行步骤

Autustry 共享主检出单写计划。专属组 D:/autostack/.wt/autustry-012/，autustry 分支 plan-012-cte-records，auto-lang 分支 autustry-012-cte。日志 D:/autostack/plan-artifacts/plan-012/autustry-cte/。无单独任务登记入口，进度以本文件为准。

- [ ] T-01 work · V01 查清基线及原始失败。AC-01。
- [ ] T-02 work · 依赖 T-01，补齐通用 auto-lang 声明变换和诊断、原生测试。V02、V03，AC-01 至 AC-03。
- [ ] T-03 work · 依赖 T-01、T-02，在 examples/cte 与 tests/cte 增加独立正反例并执行 V02、V03。AC-01 至 AC-03。
- [ ] T-04 work · 在候选上执行 V04 回归并记录工具和实际覆盖。AC-03。
- [ ] T-05 work · 同步 SD-01 至 SD-03、路线和实测记录，V05，AC-04。
- [ ] T-06 review · 独立终审 V01 至 V05、两仓实现和交付范围。
- [ ] T-07 merge · 后续获授权再完成合入、报告、归档、清理。

## 9. 复审记录

2026-12-29 · stage: new · PLAN-012 r1 · outcome: pass · next: work。以本计划首次提交的 §1 至 §8 为批准快照。

## 10. 待澄清事项

无阻断。更广的通用宏与其他后端另行验证。
