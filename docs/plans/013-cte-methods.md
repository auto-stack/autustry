---
plan_id: PLAN-013
status: executing
delivered: false
feature_name: cte-methods
author: [codex]
created_at: 2026-12-29
updated_at: 2026-12-29
plan_revision: 1
current_step: 0
total_steps: 7
depends_on: [PLAN-012]
affects: [autustry, auto-lang]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-013 · 编译期方法体与跨文件记录生成

## 0. 变更摘要

用户授权完成 012 交付后研究 Mindustry 的 Java 注解处理器并扩展通用 auto-lang。在自有数据记录上验证方法体生成和跨模块的连续类型生成。本轮正式合入与推送只覆盖 PLAN-012。

## 1. 目标

由编译器创建含字段访问和返回语句的实例方法。A 文件产生新记录，B 导入实际产物并再生成，C 构造两轮产物、调用方法、验证编译期元数据和运行时值。禁止宿主脚本拼接源文件、预写产物或只断言常量。

## 2. 架构方案

复用已有投影、记录展开、包绑定、类型检查与 AV。先登记输出名，待输入经包绑定取得确切身份后按依赖完成跨文件字段和方法。

## 3. 技术栈

Windows x64、Python、Rust、普通 Auto 单文件和包、预建 dev av-worker。无新增 Java 运行时依赖、游戏资产或图形修改。

## 4. 需求分析与背景调查

- Autustry main 12b0260。[首版对应](../designs/autustry-game.md#首版对应与后续重构)、[近期顺序](../roadmaps/autustry.md#近期顺序)、[Java 处理器](../reports/java-compile-time.md)、[012 交付](../reports/012-cte-records.md)、[记录生成](../reports/cte-records.md)。原规则只生成字段，包入口尚不接受。
- E:/github/Mindustry 40da0047a1，annotations/src/main/java/mindustry/annotations 下 BaseProcessor.process/write、entity/EntityProcess.process。核对前轮写出接口、后轮读取生成标注及补方法的分工。区分 javac 回调、处理器有效轮次与 Auto 显式依赖。
- auto-lang master e812b0f32b。crates/core/src/source 下 record_expansion.rs、cst/project.rs、cst/frontdoor.rs、packages/binding.rs 的 bind_package_syntax_inner、Walker::type_name、单态化和源定位。crates/av/src/language_source_worker.rs 的 run_project 支持多文件请求。主检出 rust/ 有在途文件，隔离不动。用户已允许隔离并行，保留验收条件。

## 5. 详细设计

### 规范增量

- SD-01 · auto-lang docs/specs/ace-migration/m2-metaprogramming.md。在 012 基础上增加显式 ct_getters("方法名模板") 配合记录变换。为生成字段合成无参只读实例方法，按输出字段名、输出类型和序号命名。返回类型取自字段，方法体通过 self 访问。非法名称、方法重名或与字段冲突均拒绝。AC-01、AC-03。
- SD-02 · 同一规范。普通 Auto 包允许 ct_fields，规则的公开性决定产物可见性。增加包内 ct_from("导入的类型名", "输出类型模板", "字段模板")，由空的具体规则记录承载。通过显式导入及别名解析源类型，输出名以输入在本模块的名字为准，不要求用户写输出类型声明。产物可继续生成。保留类型身份与只读性，限制轮次、记录和字段数。复用 cte.meta.fields/v1。缺失、私有、成环、非法规则或超预算均不能形成可执行结果。AC-02、AC-03。
- SD-03 · docs/designs/autustry-game.md 首版对应章节。说明 auto-lang 负责编译期变换，应用持有规则与调用。区分有限方法合成、任意方法搬运和宿主接入。AC-04。

另同步 README、路线与研究报告。首批验证普通 AV 值字段和具体记录。任意过程宏、setter、已有方法体拼接、其他后端不在范围内。

## 6. 测试设计

下列检查均待执行。work 实施，review 复核。新用例每项含准备、进程、断言、清理限 10 秒，记录实际耗时。显式预建，保留首次失败和既有测试原条件。

| ID | 输入、入口与区分断言 |
| --- | --- |
| V01 | 核对本地 Java 版本与源码行、Auto 主线与 AV 包入口。用 e812b0f32b 的 worker 验旧规则成功与新增功能拒绝 |
| V02 | cargo build --offline --locked -p ace-av --bin av-worker 预建。python -B tests/cte/methods.py --worker PATH --case NAME 执行。原生核对真实方法体、返回类型和 owner。AV 用不同实例、同型字段、调用数、拼错方法验证动态读值 |
| V03 | project 提供独立文件，反向模块排序，验证跨文件两轮及以上、导入别名、中间与最终构造、同名嵌套记录、末轮 CTE。对照改变字段、撤销授权、恢复、重名、循环、私有与缺失。核对错误阶段、源文件和跨度 |
| V04 | 重跑 012 的 37 项及 011 的 21 项。核对 cargo t --list、--select-only，完整执行 ace-source 与 ace-comptime 及因实际修改新增的必要组。独立 AV worker 覆盖消费端。未执行和排除不计为通过 |
| V05 | 对照依赖身份、改动范围、文档、链接与合并预览，独立终审绑定两仓提交。合入阶段另验冻结并集 |

## 7. 验收标准

- AC-01 · V01、V02。明确 Java 机制，实测可调用的方法体，执行值由接收者决定，普通类型检查仍有效。
- AC-02 · V03。跨文件规则确实读取前轮生成物，产物可被其他文件导入，无源拼接或预生成器。
- AC-03 · V02 至 V04。权限、诊断、类型身份、缓存与预算反例成立，修复并复测实际回归，受影响组通过。
- AC-04 · V05。规范与实测一致，保留开发改动，独立终审通过。

## 8. 执行步骤

主检出单写计划。D:/autostack/.wt/autustry-013/ 下 autustry 分支 plan-013-cte-methods，auto-lang 分支 autustry-013-cte。证据 D:/autostack/plan-artifacts/plan-013/autustry-cte/。进度以本计划为准。

- [ ] T-01 work · V01，AC-01，核实 Java 机制与原入口，保留正反例。
- [ ] T-02 work · 依赖 T-01，在 auto-lang 投影与展开端实现 SD-01 和原生测试，V02，AC-01、AC-03。
- [ ] T-03 work · 依赖 T-01、T-02，扩展包绑定及多轮生成，实现 SD-02，V03，AC-02、AC-03。
- [ ] T-04 work · 依赖 T-02、T-03，在 examples/cte、tests/cte 落实并执行 V02 至 V04，AC-01 至 AC-03。
- [ ] T-05 work · 同步 SD-01 至 SD-03 和研究、路线，V05，AC-04。
- [ ] T-06 review · 独立验证两仓候选及 V01 至 V05。
- [ ] T-07 merge · 后续获授权合入、报告、归档、清理。

## 9. 复审记录

2026-12-29 · stage: new · PLAN-013 r1 · outcome: pass · next: work。以首个计划提交的 §1 至 §8 为批准快照。

## 10. 待澄清事项

无阻断。用户可编程宏和 Java 代码兼容性另验。
