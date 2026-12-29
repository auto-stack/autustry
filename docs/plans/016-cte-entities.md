---
plan_id: PLAN-016
status: executing
delivered: false
feature_name: cte-entities
author: [codex]
created_at: 2026-12-29
updated_at: 2026-12-29
plan_revision: 1
current_step: 1
total_steps: 7
depends_on: [PLAN-015]
affects: [autustry, auto-lang]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-016 · 编译期发现组件并生成完整实体记录

## 0. 变更摘要

用户指定 PLAN-016 并授权立即执行和扩展 auto-lang。延续 012 至 015 的普通 Auto 包路线。将原先显式列全依赖、布局和单个方法的样例扩展为从根组件生成完整可用的实体记录。保留原在途分支，不合入或发布。

## 1. 目标

实体声明只提供输出名和根组件。自动求出实际参与者、每个数据字段的唯一归属及全部实例方法组。实体可跨文件导入、直接构造、访问和修改字段、执行有序方法、返回值，并作为下一轮类型生成的输入。用独立中性记录核对行为。

## 2. 架构方案

在现有包绑定器声明输出、建立组件表和导入身份。类型解析完成后以标注组件之间的强类型字段表达组合关系。使用已绑定类型，遍历根和隐式基础组件，再生成扁平布局、访问器和实例方法。复用 015 的选择器和语句重写，交现有检查与 AV 消费。应用不手写最终实体、依赖表、运行分派或外部生成器。

## 3. 技术栈

Windows x64，Auto、Rust、Python、dev AV worker。Java 只读分析。此处完整实体指当前语言子集内的可执行数据和方法，不含游戏运行时注册、网络、持久化或 Java 继承。

## 4. 需求分析与背景调查

- Autustry [015 计划](015-cte-components.md)，审查候选 c5e94541dbdd46c59f9394fac68d0bfd1722b2e4 的 docs/designs/autustry-game.md 首版对应、docs/roadmaps/autustry.md 近期顺序、docs/reports/cte-components.md 及 tests/cte/components.py。015 要求给出共享布局、所有组件、每条依赖边和一个目标方法。012 已支持字段枚举和命名，013 支持跨文件轮次和取值方法，014 支持写入。
- auto-lang d2edf85323913168efc50c0d0030e7cccfed6488，docs/specs/ace-migration/m2-metaprogramming.md、crates/ace-source-ast/src/metadata.rs、crates/core/src/source/ 下的 cst/project.rs、packages/binding.rs、packages/binding/record_rounds.rs、record_expansion.rs 和子模块 selection、merge_bodies。类型名已在 finish 前解析，适合发现依赖。共享 rust/ 存在在途工作。沿 Autustry 跨仓扩展，不另取 auto-lang 计划号。
- E:/github/Mindustry 40da0047a1，annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java 的 55–128、280–292、338–407、436–493、827–905、931–994 和 Annotations.java 的 43–82。区分默认基础组件、Java 超类、导入字段与实际存储。来源、偏离及验收对应另记应用报告。

## 5. 详细设计

### 规范增量

- SD-01 · auto-lang docs/specs/ace-migration/m2-metaprogramming.md。新增包级 ct_component("normal" 或 "base", "空白分隔的借用字段名", 可选重复的 "源方法名", "有限 f32 优先级", "normal" 或 "replace")，ct_entity("输出类型模板", "导入根名", …)。在公开具体组件中，指向已标注组件的记录类型字段表示依赖，链接不占实体槽。基于实际导入符号解析别名，实体无需列间接依赖。非基础组件自动包含同一包内公开 base，按身份去重、查环。根必须显式导入且可见。保留 ct_from 与 ct_merge 的原行为。AC-01、AC-03。
- SD-02 · 同一规范。实体保留每个所有者的源字段名和只读属性。支持 int/i32 和布尔数据字段，借用必须存在兼容的唯一所有者。两个所有者同名、链接到非组件、重复规则、缺失或不兼容的借用、未授权或非法输入均诊断。按稳定身份顺序构造布局，按原名自动分组所有方法，未配置时优先级为 0、模式 normal，未实现该方法的节点仍参与依赖数计算。继承 015 签名、写权限、词法作用域与退出规则。允许叠加 ct_getters、ct_setters，拒绝成员碰撞。普通 Auto 记录构造即实例化。生成输出有绑定来源并可继续 ct_from。字段和方法两项权限均必需。最多 8 个根及 8 个可达组件，方法数与标注有界，沿用 8 轮、64 个输出、2048 个字段及每合成方法 256 节点等限制。不做任意方法体或动态反射。AC-02、AC-03。
- SD-03 · Autustry docs/designs/autustry-game.md 首版对应，明确应用的根组件、借用及策略声明与通用编译器的职责。同步 docs/roadmaps/autustry.md、README、Java 对照、示例复现和限制。AC-04。

## 6. 测试设计

以下初始均未执行，work 负责执行，review 独立验收。用户已允许隔离并行，预建及统一执行前记录占用，计入等待和每个新例含清理的外层时间，单例上限 10 秒。固定组使用显式预建和源状态校验。

| ID | 入口与区分断言 |
| --- | --- |
| V01 | 核实本地 Java 的版本与关键路径。复用已绑定 015 的预建 AV 验原路径成功、新规则未知 |
| V02 | cargo build --locked --offline -p ace-av --bin av-worker。原生包绑定测试检查真实字段槽、方法集合和来源，别名、共享基础、菱形路径、环、重复归属或边界反例 |
| V03 | python -B tests/cte/entities.py --worker PATH --case NAME。实际多文件包只导入根，含隐式基础与多级依赖，构造、读写、合并、提前退出、值方法、上游变更及下一轮消费。断言结果和调用数。反例检查错误阶段、代码、位置、零调用及恢复。对比不同根或方法策略并检查能力与预算 |
| V04 | 复跑 015 已有 AV 226 项。cargo t --list 和 cargo t ace-source ace-comptime --select-only，完整执行受影响固定组，按实际改动增补。保留原判据 |
| V05 | 核查祖先、工作区、git diff --check、文档、脚本与两仓合并预览。复审批准确切提交，merge 另核实际并集 |

## 7. 验收标准

- AC-01 · V01、V02、V03。仅给根可自动闭包，实际身份可区分同名与别名，基础与共享依赖只合成一次，非法图被拒绝。
- AC-02 · V02、V03。唯一所有者，借用读写同一槽。可同时生成多种实例方法和访问器，按 015 的顺序、胜者与退出行为执行，跨文件派生类型可用。
- AC-03 · V02 至 V04。权限、预算、定位和失败恢复有效。没有放宽旧入口或降低测试标准。所选完整固定组通过。
- AC-04 · V05。可复验文档和边界准确，保留已有开发，独立终审通过。

## 8. 执行步骤

单写共享计划。D:/autostack/.wt/autustry-016/ 下 autustry 分支 plan-016-cte-entities 与 auto-lang 分支 autustry-016-cte，从各自 015 审查后提交派生。证据 D:/autostack/plan-artifacts/plan-016/autustry-cte/。

- [x] T-01 work · 对照处理器和 015 旧入口。V01，AC-01。
- [ ] T-02 work · 依赖 T-01。标注、实际身份、自动发现和字段归属。V02，AC-01、AC-03。
- [ ] T-03 work · 依赖 T-02。多方法、访问器与跨轮生成。V02、V03，AC-02、AC-03。
- [ ] T-04 work · 依赖 T-02、T-03。实施 examples/cte/entities 和 tests/cte/entities.py，执行 V02 至 V04，AC-01 至 AC-03。
- [ ] T-05 work · 交付 SD-01 至 SD-03 文档并验证 V05，AC-04。
- [ ] T-06 review · 独立终审两仓候选与 V01 至 V05。
- [ ] T-07 merge · 后续合入、交付、归档与清理。

## 9. 复审记录

2026-12-29 · stage: new · PLAN-016 r1 · outcome: pass · next: work。批准快照为本计划首次提交 §1 至 §8。

### 2026-12-29 · stage: work · PLAN-016 r1

批准 1160299d4cb9ebbdf91fc17bbe37f71b372cc56a。按 §4、§8 操作。D 盘专树从两仓 015 终审提交建立。D:/autostack/plan-artifacts/plan-016/autustry-cte/ 为本组证据目录，以下称 $s。用户允许隔离并行。构建、统一预建与执行前在 occ-*.json 保留进程、父进程、创建时间和命令。存在其他 Python、Cargo 等进程，未操作其他任务，无额外排队。下列日期 2026-12-29，时区 +08:00，单位为秒。

#### T-01 · V01 · AC-01

- 本地只读核对 E:/github/Mindustry 40da0047a1，python -B java.py 逐一确认实体处理器及注解的 13 个源码片段、关键字与行号，本地文件与固定提交相符，0.429726，含启动 0.527403。docs/reports/java-entity-generation.md SHA-256 efac468aaeda80b65c156c08bbd109ef883ecccde6072015880d4a6f8f036335。未重新编译 Java。
- 15:56 baseline.py 复用 015 实测 3a31396040 的 worker，核对至 d2edf85323 只增规范。SHA-256 3f81e07c1386934bc9021e900eb800a9bb30e558240a13283bfc5b4826e47b99。原合并入口 1812、一次运行调用，0.140784。新实体、新组件标注各在相应模块报 source.attribute-unknown，零运行调用，0.090211、0.097102。含启动共 0.448401。

#### T-02 至 T-04 · 早期验证

- 81049176cb 标注与参数，9dc0ae15b2 图、归属和方法，0486e5ffdf 声明与轮次，bf9ace5e3a 新增原生检查。Windows x64、CPython 3.14.2、rustc 与 cargo 1.98.0。cargo build --locked --offline -p ace-av --bin av-worker -j 6。15:58 dev0 42.770491，16:01 dev3 0.375769。独立工作树预建，Cargo.lock SHA-256 95D3482696657D4B1765097B9ACDE232ACB82606BAC400C739F704A893D90CF1，两次 worker 相同 23ba3a8a4aa5ac8fd296b0eca22c06906c7d0820a904f5a6f8ea642ac9c8f55a。
- 初步 walk.py 0.814532。七文件样例 211812、最小投影 5，循环、双重拥有和缺少所有者均在绑定期拒绝，五例 0.294854、0.132711、0.096219、0.098106、0.098109。e303ba5 的样例，0db82bb 的验收脚本。AV1 56/56，外层逐项合计 11.948055，最长 0.578733。all1 282/282，外层逐项合计 63.283276，最长 0.891258。spec_check.py 直接运行拟提交规范中的三个文件，返回 71，运行时调用两次，内部 0.224631，外层 0.291258。
- 16:01 预建 cargo build --locked --offline --manifest-path scripts/full-regression-driver/Cargo.toml 0.323648，cargo t --list 0.240823，cargo t ace-source ace-comptime --select-only 0.130067。首次 prep3 的第一组打包后，于 16:04:35 运行 native3.py native3，核对实际归档和可执行文件，共 0.933363。六项中两项通过，四项共用的输入在文本解析阶段失败。保留逐项首测秒数如下。

| 原生用例 | 首测 | 耗时 |
| --- | --- | ---: |
| cycle_through_an_implicit_base_is_diagnosed_at_the_entity | 失败 | 0.070488 |
| entity_and_following_projections_share_one_round_limit | 失败 | 0.074211 |
| implicit_base_and_diamond_publish_one_slot_per_owner_and_all_method_origins | 失败 | 0.070880 |
| ownership_fails_before_emitting_accessors_or_partial_methods | 失败 | 0.071941 |
| same_simple_name_in_two_modules_keeps_distinct_identities_and_stable_indices | 通过 | 0.134979 |
| support_vertices_count_toward_the_reachable_limit | 通过 | 0.138738 |

- parts.py 对照 0.947126。将共享输入字段 shared 改名 link 后可直接运行。原输入、改名、改类型名、改其他字段名、借用不兼容、隐式基础环分别 0.110064、0.149672、0.169235、0.184872、0.135777、0.135634。后两项恢复到预期的 source.cte.ownership 与 source.cte.cycle。
- parts2.py 0.1 至 0.3 秒级逐项核对，外层 1.735464。七次后续投影成功，第八次在 next7 的 ct_from 报预算。双重拥有和写只读分别报重复和方法错误。Iter 可作显式根别名。普通字段类型引用中将 Iter 作别名时，手写与标注记录均拒绝，使用 ValueType 时两者均正常。九项依次 0.249822、0.187792、0.137037、0.158381、0.209030、0.155905、0.150424、0.196445、0.204967。该边界沿用普通类型注解规则。

## 10. 待澄清事项

无阻断。AGE、图形回归和其他后端未纳入此通用编译器计划。
