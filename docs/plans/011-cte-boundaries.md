---
plan_id: PLAN-011
status: executing
delivered: false
feature_name: cte-boundaries
author: [codex]
created_at: 2026-12-29
updated_at: 2026-12-29
plan_revision: 1
current_step: 0
total_steps: 7
depends_on: [PLAN-010]
affects: [autustry]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-011 · Java 编译期处理与 Auto CTE 验证

## 0. 变更摘要

在 PLAN-010 基线之上，先厘清语言编译阶段的责任。以独立、非游戏样例实测 Auto 的声明选择、类型信息与结果消费，区分编译器能力和 AGE 运行时能力。用户已授权研究、开发、必要的通用语言扩展和回归。本次正式归档及推送授权止于 PLAN-010。

## 1. 目标

说明 Java 注解处理器读取什么、何时工作、输出由谁消费。将经验证的语言能力与尚缺的功能分开，给出可重放的成功和拒绝样例。保持现有工程及回归标准。原版仅用作机制观察，不移植游戏实现，不分发原版内容。

## 2. 架构方案

编译器在自有源文件上执行 CTE。Python 只负责把真实源文本送到固定的 AV worker、核验响应和计时。业务层持有自己的类型与约束，宿主不解释 Java 标注。以同一功能的对照输入区分使用固定常量、运行期计算和真实编译期求值。

## 3. 技术栈

Windows x64、CPython 3.14、Auto、ace-av dev、固定的 Cargo.lock、PLAN-009 发布版及冻结兼容程序。构建与日常测试分离。所有产物和临时缓存位于本计划登记的独立范围。

## 4. 需求分析与背景调查

- 基线 4f474d1。[首版对应](../designs/autustry-game.md#首版对应与后续重构)、[近期顺序](../roadmaps/autustry.md#近期顺序)、[引擎边界](../designs/age-2d-runtime.md#版本和调用方向)、[上层路线](../roadmaps/autustry-game.md)、[引擎路线](../roadmaps/age-2d-runtime.md)、[PLAN-010 交付](../reports/010-msav-inspection.md)。G3 与检查器均有独立入口。现有工具没有通过独立 AV 验证 CTE。
- 本地 Mindustry 40da0047，annotations 模块、EntityProcess、LoadRegionProcessor、Gradle 入口和 PLAN-010 构建输出。只读验证处理器发现及实际产物存在性。示例与参考程序独立。
- 依赖 auto-lang b41693a6f，当前 1982bdcfc9 除 docs 外无差异。crates/av/src/language_source_worker.rs、crates/source-cte、crates/core/src/source/packages/binding.rs 与 docs/specs/ace-migration/m2-metaprogramming.md。条件选择和表达式求值阶段不同。auto-ui 主工作区有并行改动，禁止覆盖。用户授权隔离并行，按次核对占用。
- 如有阻断本批通用行为的语言缺口，先证实失败与对照，按实际归属在独立 auto-lang 工作树修复并验证对应固定组，发生契约变化须修订。任意新标识符生成、完整反射和新宏语法须分别论证需要，本轮不预设其为必需条件。

## 5. 详细设计

### 规范增量

- SD-01 · docs/designs/autustry-game.md 的代码生成归属。现有原则增加可验证的声明、字段事实、求值与消费证据，明确失败和能力边界。AC-01、AC-02。
- SD-02 · docs/designs/age-2d-runtime.md 的版本和调用方向。给出 AV 测试所覆盖的调用入口和不能外推的范围，现有 API 与项目配置保持不变。AC-02、AC-03。

补齐总路线、两层路线和 README 的状态及入口。研究报告独立记录处理阶段、构建产物、局限和是否扩展的依据。测试从仓内自有 .at 样本输入，不能让包装脚本预先生成目标声明或替代求值。

## 6. 测试设计

以下初始均未执行。work 逐项记录，review 独立复核。新增用例逐个限 10 秒，包含准备、执行、断言与清理。旧用例保持原时限与所有判据。

| ID | 命令和观察 |
| --- | --- |
| V01 | 只读用 git、rg 和文件核对固定参考提交、处理器注册、轮次、输入种类、产物及消费位置。记录静态与实际构建证据的区别 |
| V02 | 在隔离依赖用 cargo build --locked --offline -p ace-av --bin av-worker 明确准备 dev 程序。python -B tests/cte/probe.py --worker PATH --case NAME，经 case-serve 观察真实声明、字段计数与存在性、函数消费、元数据变化后结果及求值计数。至少一个独立的声明选择和一个普通调用对照 |
| V03 | 同一入口逐项测拒绝。撤去元数据、标量能力，缺失声明或冲突、类型错误。失败应有可辨别的诊断，不得把子进程成功返回或普通运行期调用误计为 CTE。比较失败后恢复与热缓存，明确缓存支持范围 |
| V04 | 核对 PLAN-010 的冻结程序、输入与发布依赖。实跑 WindRest 七区实窗、七区和十区目录与包、十二区 west5-school。原脚本、动作、截图、字段与时限不变。保留历史失败、复用及未覆盖范围，依赖发生变化时补跑受影响项 |
| V05 | 对照批准快照、提交、脚本、文档、链接及预合入树。复核 CLI 正反例、时长与来源，独立审查 |

## 7. 验收标准

- AC-01 · work 以 V01 区分处理器与运行时，能核对来源、真实编译产物和研究限制。
- AC-02 · work 以 V02、V03 验证声明、真实求值、消费和拒绝行为。记录可行边界、缺口及扩展决策。
- AC-03 · work 以 V04 核对兼容程序、配置和原有判据，在覆盖范围内无新增回归。
- AC-04 · work 和 review 以 V05 证明 SD-01、SD-02 及文档与候选相符，独立终审绑定确切提交。

## 8. 执行步骤

D:/autostack/.wt/autustry-011/autustry，分支 plan-011-cte-boundaries。证据根 D:/autostack/plan-artifacts/plan-011/autustry-cte/。依赖在同组独立只读检出准备。无原生任务登记入口，以本计划单一进度为准。

- [ ] T-01 work · V01，新增 docs/reports 下 Java 编译期机制研究，AC-01。
- [ ] T-02 work · V02，独立准备固定依赖，新增 examples/cte 下可调用的 Auto 样本，AC-02。
- [ ] T-03 work · 依赖 T-02，新增 tests/cte/probe.py 验证 V02 与 V03，产出语言缺口决策，AC-02。
- [ ] T-04 work · V04，独立重跑 WindRest 并核对未变依赖，AC-03。
- [ ] T-05 work · 依赖 T-01 至 T-04，更新 SD-01、SD-02、README、路线及测试说明，执行 V05，AC-04。
- [ ] T-06 review · 独立终审 V01 至 V05 及全部验收项。
- [ ] T-07 merge · 待授权执行正式合入、报告、归档和清理。

## 9. 复审记录

2026-12-29 · stage: new · PLAN-011 r1 · outcome: pass · next: work。以首个计划提交的 §1 至 §8 为批准快照。

## 10. 待澄清事项

无阻断。若后续需扩展语言设计，记录最小复现和影响范围，由 auto-lang 维护者复核接口。
