---
plan_id: PLAN-018
status: executing
delivered: false
feature_name: entity-scheduler
author: [codex]
created_at: 2026-12-29
updated_at: 2026-12-29
plan_revision: 1
current_step: 0
total_steps: 7
depends_on: [PLAN-017]
affects: [autustry]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-018 · 实体分组、池化与批量调度

## 0. 变更摘要

用户授权制定并执行，可按需扩展 auto-lang，沿用隔离并行授权。保留其他计划及主树在途改动，不合入或推送。

## 1. 目标

让 017 生成实体按组加入、更新、移除和延迟复用。在千级或更大实际负载下核对状态和成本。

## 2. 架构方案

稠密成员表、反向位置、分代句柄、待回收队列和空闲栈。单线程分离结构修改、回收和生命周期调用。先验证 AV 的列表和预算。如有影响目标的语言缺口先追加具体规范增量与固定组再改语言。

## 3. 技术栈

Windows x64、普通 Auto 包、自有样例、预建 dev AV、Python。Java 只读。不改图形、物理、网络、存档和游戏客户端。

## 4. 需求分析与背景调查

- 共享 main 2e61fea，[017 计划](017-cte-registry.md)。Autustry eaa88bf81bb133b26d1b352430a7642d78f7ceae 的 docs/designs/autustry-game.md 首版对应、docs/roadmaps/autustry.md 近期顺序、docs/reports/cte-registry.md、examples/cte/registry 下声明和 manager.at、tests/cte/probe.py。原 World 固定扫描三位置且立即复用。
- auto-lang 7e18869d7f76c880dc0a887d02f8265f8ee996ee 的 docs/specs/ace-migration/m2-metaprogramming.md 017 规范及 crates/core/src/source/record_expansion/registry_emit.rs。Slot 按值持有全部载荷。预建 worker 对应 78c320c09e69748ca66ff3473f99ced066502346，至候选仅规范变化。
- E:/github/Mindustry 40da0047a1。annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java 234–274、499–514、604–646、650–746，core/src/mindustry/entities/EntityGroup.java 88–99、258–339 和 core/src/mindustry/core/Logic.java 464 起。组选择、索引、尾项补位与延迟回收。

## 5. 详细设计

### 规范增量

- SD-01 · docs/designs/autustry-game.md 首版对应。新增 examples/cte/scheduler 的 Auto 运行时，沿用 017 声明、工厂和 add/update/remove。活动实例进入总组及按类型选择的子组。独立维护反向索引和有效长度，删除时尾项补位并修正，按句柄直接验证存活性。只在回收阶段归还，复用重置载荷，旧句柄和重复请求无效。无回绕复活。清空走生命周期。AC-01、AC-02。
- SD-02 · 同一设计。显式帧阶段，组筛选及有界批处理。每个选中实例每轮更新一次，结构变更在安全边界生效，定义更新期间移除语义。记录阶段、访问量、分配与复用数和位置高水位。AC-02、AC-03。

同步 README、examples/cte/README.md、docs/roadmaps/autustry.md、新增 docs/reports/java-entity-scheduler.md 和 entity-scheduler.md。记录与 Java 的差异、限制与复验方式。

## 6. 测试设计

执行方负责 V01 至 V05，独立复审验收。初始未执行。执行前检查占用，隔离输出。每个新增用例含准备、断言、子进程和清理不超过 10 秒。保留失败与复测。

| ID | 命令或检查与判据 |
| --- | --- |
| V01 | 核对 Java 行号与提交。用 017 worker 的 case-serve 验证列表和写回 |
| V02 | python -B tests/cte/scheduler.py --worker PATH --case NAME。检查两类实体、总组和子组、首中尾移除、补位再删、无效 ID、满池、重复、延迟回收、跨型复用、陈旧票号、耗尽及清空 |
| V03 | 同一入口核对阶段顺序、筛选、批边界、更新期移除、未选组保持、载荷、工作量和重复运行。对照独立预期 |
| V04 | 相同 worker 至少三档规模，最大至少 1024 个同时活动的生成实例，探测万级。对照满载、稀疏和移除后复用。报告多次用时、分配和遍历量及存储成本。复验 340 个 AV 和 28 个清单测试 |
| V05 | 身份、git diff --check、语法及文档链接、未落地合并预览。如需扩展语言追加固定组与预建证据 |

## 7. 验收标准

- AC-01 · V01、V02。真实使用 017 生成物，组与反向索引始终一致。验证删除补位、复用、无重复回收和过期句柄拒绝。
- AC-02 · V02、V03。批大小和筛选生效，结构修改不引起漏更或重复，钩子与预期一致，可清空后重新使用。
- AC-03 · V04。大规模实体同时驻留和调度，按活动组遍历，归还后再次分配不突破历史高水位。规模、时间、存储与对照可复核。
- AC-04 · V01 至 V05。文档准确，原回归通过，保留在途开发，独立终审通过。

## 8. 执行步骤

共享计划位于 Autustry main。实施树 D:/autostack/.wt/autustry-018/autustry，分支 plan-018-entity-scheduler。若需修改语言再建同组 auto-lang。证据 D:/autostack/plan-artifacts/plan-018/autustry-cte/。

- [ ] T-01 work · 处理器、运行时源码和已有语言能力调查。V01，AC-01。
- [ ] T-02 work · 依赖 T-01。新增 Auto 实例池、分组和反向索引。V02，AC-01。
- [ ] T-03 work · 依赖 T-02。批量调度、阶段顺序与变更安全。V03，AC-02。
- [ ] T-04 work · 依赖 T-03。规模测试、成本对照和兼容性回归。V02 至 V04，AC-01 至 AC-03。
- [ ] T-05 work · 文档、证据和交接。V05，AC-04。
- [ ] T-06 review · 独立终审核查全部 AC、SD 和候选。
- [ ] T-07 merge · 待后续合入、归档与交付。

## 9. 复审记录

2026-12-29 · stage: new · PLAN-018 r1 · outcome: pass · next: work。批准快照为本计划首次提交 §1 至 §8。

## 10. 待澄清事项

无阻断。以 Auto 运行样例验证，不将 AV 耗时外推为游戏帧率。
