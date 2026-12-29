---
plan_id: PLAN-017
status: executing
delivered: false
feature_name: cte-registry
author: [codex]
created_at: 2026-12-29
updated_at: 2026-12-29
plan_revision: 1
current_step: 0
total_steps: 7
depends_on: [PLAN-016]
affects: [autustry, auto-lang]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-017 · 实体类型注册、工厂和运行时生命周期

## 0. 变更摘要

用户指定本计划并授权制定、执行和扩展 auto-lang。沿 016 两仓候选派生，不合入、发布或清理其他计划。基于本地处理器的只读研究和自有中性样例验证编译器及普通 Auto 运行时。

## 1. 目标

生成统一的类型注册表、按名称与稳定 ID 查询、实体工厂和受活动状态保护的生命周期方法。实际管理器持有多个活实例，按实例标识管理、调度、移除和复用，验证编译期实体进入运行时的行为。

## 2. 架构方案

注册规则导入真实 ct_entity 输出，提供版本化键与编号清单。规则声明阶段预留类型名，包绑定时按身份等待实体生成，核对登记与钩子签名，直接合成普通 Auto 记录、方法和调用。每个实例槽含类型标记、活动状态和各类型的具体数据位置。当前用有界的按值表示验证类型安全，容量策略归应用。运行时只调用生成的方法，不依赖 Python 分派、文件读取或反射。

## 3. 技术栈

Windows x64、Rust、Auto 普通包、预建 dev AV worker、Python。只读 Java 对照，不改 AGE、素材、其他运行后端或默认客户端。

## 4. 需求分析与背景调查

- 主检出 6c56811 的 [016 计划](016-cte-entities.md)，Autustry 059166f54c293e5136fd3b3cb6cd8c348f9eeed1 的 docs/designs/autustry-game.md 首版对应、docs/roadmaps/autustry.md 近期顺序、docs/reports/java-entity-generation.md、cte-entities.md、examples/cte/entities 和 tests/cte/entities.py。016 能生成组件合成类型及访问器，尚无注册、实例分配与调度。
- auto-lang 1395e53b930e71b9bee890b41b3b1552b8db2abb，docs/specs/ace-migration/m2-metaprogramming.md、crates/ace-source-ast/src/ast.rs 与 metadata.rs、crates/core/src/source 下的 cst/project.rs、record_expansion.rs 与 entities.rs、packages/binding/record_rounds.rs、resolve.rs 及 crates/av/tests/cases/av_method_modes.rs。包绑定器已能调度跨文件依赖和记录方法来源。可变调用须使用命名局部接收者。共享 rust/ 仍有在途文件，沿用 Autustry 跨仓编号。
- E:/github/Mindustry 40da0047a1，annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java 第 234–274、294–324、499–514、640–646、709–825 行与 annotations/src/main/resources/classids.properties。另对照 core/src/mindustry/entities/comp/EntityComp.java、entities/EntityGroup.java 与 core/Logic.java。区分历史类型 ID、运行时实例 ID 和组索引，区分创建和入组。

## 5. 详细设计

### 规范增量

- SD-01 · auto-lang docs/specs/ace-migration/m2-metaprogramming.md。新增普通包 ct_registry("输出名", "0=key 7=old …", "导入实体", "key alias …", …)。数字为 0 至 255 的规范十进制，键与别名使用区分大小写的 ASCII 名字。每个活动项的首名必须在清单，未活动项的编号、键均保留。显式别名参与查找。拒绝重复 ID、键、别名、保留名被占用、重复真实类型、缺少历史编号、非实体记录、无权限及非法声明。1 至 8 个活动项。类型身份按绑定符号验证，源文件或注册顺序、导入别名不参与编号。沿用 016 轮次、字段、类型预算和字段、方法两项授权。AC-01、AC-03。
- SD-02 · 同一规范。空规则记录输出一个普通实例槽类型。生成静态 id_for(name str) int、registered(id int) bool、create(id int) 槽类型，以及实例 class_id() int、is_added() bool、可变 add()、update()、remove()。有效实例创建时零值且未入组。未知、退役及越界返回无效标记 -1 且生命周期无作用。重复添加或移除不会重调钩子，未入组不更新。若对应 ct_entity 存在同名生命周期钩子，必须为无参数可变 void，调用一次合并后的方法，写回正确类型数据。未提供钩子时仍有状态管理。AC-02、AC-03。
- SD-03 · Autustry docs/designs/autustry-game.md 首版对应。应用维护稳定清单，以历史最大值后追加和保留退役键作为演进规则，提供可复验的增量分配和历史一致性检查。显式静态注册，编译器不回写文件。Auto 示例管理实际实例，维护独立实例标识、同类多份与异类状态，支持更新、移除、旧句柄拒绝、复用和清空。同步路线、README、源码依据和差异。动态插件注册、池回收、序列化、所有组筛选、游戏接入和并发调度不在范围。AC-01、AC-02、AC-04。

## 6. 测试设计

work 执行 V01 至 V05，review 独立核查，merge 另验实际合入。正式检查初始均未执行。遵循用户授权的隔离并行，每次预建及统一执行前检查占用。新例含启动、子进程及清理不超过 10 秒。记录首测失败和复验版本。

| ID | 入口与区分断言 |
| --- | --- |
| V01 | 确认本地 Java 版本、行号、清单与生命周期。用已绑定 016 worker 复核原入口、工厂语法和未知新标注 |
| V02 | cargo build --locked --offline -p ace-av --bin av-worker。包绑定原生检查真实生成来源、依赖身份、生命周期与错误定位。核实清单重排、历史保留、追加、上限与冲突 |
| V03 | python -B tests/cte/registry.py --worker PATH --case NAME。跨文件输入从组件到两个实体、登记、管理器、运行。检查类型查找、实例独立、重复操作、提前退出、按类型更新、移除复用及清空。校验值、调用次数、失败阶段与位置、零调用和恢复 |
| V04 | 原有 AV 282 项。cargo t --list 和 cargo t ace-source ace-comptime --select-only，实际完成受影响固定组，按改动扩充，原有条件不变 |
| V05 | 分支祖先、git diff --check、文档和脚本、两仓合并预览。交接绑定候选与实测提交 |

## 7. 验收标准

- AC-01 · V01 至 V03。历史键与类型 ID 对应关系可复验，重排、增量、退役处理正确。不能静默覆盖已分配的名称或编号。
- AC-02 · V02、V03。工厂与生命周期由编译器真实生成，实际管理器可同时管理同型与异型对象，更新、移除、复用和句柄失效可观察。
- AC-03 · V02 至 V04。权限、预算、无效输入和恢复有效。旧例与完整受影响组通过。
- AC-04 · V05。文档符合真实行为，已有开发未受损，独立终审通过。

## 8. 执行步骤

单写共享计划。D:/autostack/.wt/autustry-017/ 下 autustry 分支 plan-017-cte-registry、auto-lang 分支 autustry-017-cte。证据 D:/autostack/plan-artifacts/plan-017/autustry-cte/。

- [ ] T-01 work · 处理器研究、旧编译器及表示对照。V01，AC-01。
- [ ] T-02 work · 依赖 T-01。登记、稳定清单和包调度。V02，AC-01、AC-03。
- [ ] T-03 work · 依赖 T-02。工厂和生命周期生成及 Auto 管理器。V02、V03，AC-02。
- [ ] T-04 work · 依赖 T-02、T-03。新增 examples/cte/registry 与 tests/cte/registry.py，完成 V02 至 V04，AC-01 至 AC-03。
- [ ] T-05 work · 完成 SD-01 至 SD-03、报告与路线，V05，AC-04。
- [ ] T-06 review · 独立终审核对两仓候选、V01 至 V05。
- [ ] T-07 merge · 待后续合入、归档与交付。

## 9. 复审记录

2026-12-29 · stage: new · PLAN-017 r1 · outcome: pass · next: work。批准快照为本计划首次提交 §1 至 §8。

## 10. 待澄清事项

无阻断。运行入口为普通 Auto AV，图形回归与其他后端不在此计划。
