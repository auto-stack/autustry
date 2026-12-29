---
plan_id: PLAN-015
status: executing
delivered: false
feature_name: cte-components
author: [codex]
created_at: 2026-12-29
updated_at: 2026-12-29
plan_revision: 1
current_step: 0
total_steps: 7
depends_on: [PLAN-014]
affects: [autustry, auto-lang]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-015 · 跨组件方法合并与控制流

## 0. 变更摘要

用户要求结合 EntityProcess.java 解决跨组件方法合并、局部作用域、提前返回与优先级裁决，授权扩展 auto-lang。沿已审的 014 开发分支派生，保留 013、014 和其他开发状态，本次不合入或推送。

## 1. 目标

从多个真实 Auto 组件记录取出同名方法，编译期裁决并生成一个可执行方法。对比相同输入下的不同顺序、提前退出和歧义。应用提供规则和中性数据，语言实现通用语义。

## 2. 架构方案

沿用普通 Auto 包的 ct_from 显式布局、导入身份、轮次、来源位置与字段权限。新增独立 ct_merge 规则，不放宽 ct_methods。计算候选依赖闭包，选择实现或排序，按字段名投影、按位置绑定参数、独立作用域重建受限语句，交普通类型检查与 AV。禁止宿主预生成结果或运行时分派。

## 3. 技术栈

Windows x64、Rust、Python、Auto AV worker。Java 源码与本地构建只读对照，无游戏资产或引擎修改。

## 4. 需求分析与背景调查

- 主检出 8864c7a 的 [014 计划](014-cte-method-bodies.md)，候选 03111d3042073c441c15e130cef81cef06af151d 的 docs/designs/autustry-game.md 首版对应、docs/roadmaps/autustry.md 近期顺序、docs/reports/java-outputs.md 和 cte-bodies.md。014 只能显式排列同一类型内的直接写入。
- auto-lang a41cf190a141a639324da0cf27a8a25a399881af，crates/core/src/source/cst/project.rs、record_expansion.rs 和子模块 bodies.rs、packages/binding/record_rounds.rs，crates/ace-source-ast/src/metadata.rs。绑定导入后可查名义类型与原名，在单态化前生成。共享 rust/ 仍有在途文件。
- E:/github/Mindustry 40da0047a1，annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java 第 404–468、493、564–601、965–989 行，Annotations.java 的 MethodPriority。普通 void 合并、替换与多个非 void 唯一胜者、局部块内提前退出分别对照。

## 5. 详细设计

### 规范增量

- SD-01 · auto-lang docs/specs/ace-migration/m2-metaprogramming.md。继 014 增加包规则 ct_merge("输出方法", "源方法", "导入组件", "优先级", "模式", "直接依赖", …)，配合 ct_from 的共享布局。每组四个位置字符串，1 至 8 组。依赖为按空白分隔的组件导入名，空串为无依赖。模式 normal、replace 或仅供依赖计数的 support。优先级用有限 f32。须同时具备字段、方法权限。仅接受显式导入的具体类型，按真实符号检查重名与生成依赖，禁止同一类型的不同别名冒充多个组件、无效声明、缺失或循环依赖。与 ct_methods 互斥，支持 getter 和 setter。AC-01、AC-03。
- SD-02 · 同一规范。按名称选择每个参与组件的唯一方法，先检查兼容签名。普通 void 按优先级、原始组件名升序，拒绝无法消除的排序歧义。存在 replace 或多个返回值实现时，取优先级、替换标志、去重传递依赖数的字典序最大项，最高项平手报错。依赖图显式提供，基类关系须列为边。按组件字段名找到布局字段再投影到输出，写入同时遵守源与布局只读限制。支持零或一个整数值参数、只读 int 返回和可变 void。覆盖带初值 let、var、局部赋值、嵌套 if/else、整数运算和比较。无值提前返回只结束当前组件，带值返回保持调用结果。限制输入和重写规模，拒绝捕获、任意调用和输入循环。不支持任意 Java 代码、完整组件字段所有权推导或自动接口扫描。AC-01 至 AC-03。
- SD-03 · Autustry docs/designs/autustry-game.md 首版对应明确编译器与应用规则的职责。同步路线、README、Java 对照与实测，标记未覆盖能力。AC-04。

## 6. 测试设计

work 负责实施，review 独立复核。以下初始均未执行。沿用用户允许的隔离并行，统一组及准备前查占用，显式预建。每项新例含准备、子进程与清理不超过 10 秒，记录实际耗时、未运行和首轮失败。

| ID | 输入、入口与区分断言 |
| --- | --- |
| V01 | 核对本地 Java 原理和版本，014 预建 worker 验旧入口与新标注拒绝 |
| V02 | cargo build --locked --offline -p ace-av --bin av-worker。普通包、原生测试验证真实导入、别名反序、优先级与替换、依赖去重、并列歧义、冲突拒绝和布局投影 |
| V03 | python -B tests/cte/components.py --worker PATH --case NAME。不同模块同名局部变量与不同形参、改顺序或分支、嵌套提前返回后下一组件仍写入、只读返回、不可见局部、无权限与恢复。比较返回值、运行调用数、错误阶段及源位置，核对真实生成结构与预算 |
| V04 | 原 144 个 AV 用例。cargo t --list、cargo t ace-source ace-comptime --select-only 后跑完整受影响组，按实际改动增补。保留既有样本和验收条件 |
| V05 | 核对两仓基线、分支及依赖、git diff --check、文档链接和脚本、合并预览。独立终审绑定提交、证据与 SD，合入另核并集 |

## 7. 验收标准

- AC-01 · V01、V02。跨真实组件按指定规则排序或选出唯一胜者，拒绝歧义。解释与 Java 的联系和边界。
- AC-02 · V02、V03。局部变量互不泄漏，提前返回不跳过下一组件，重命名和跨模块绑定保持正确。
- AC-03 · V02 至 V04。权限、错误定位、预算和失败恢复有效，完整受影响测试通过。
- AC-04 · V05。文档与实际行为匹配，保留其他开发改动，独立复审通过。

## 8. 执行步骤

单写共享计划。E:/autostack/.wt/autustry-015/ 下 autustry 分支 plan-015-cte-components、auto-lang 分支 autustry-015-cte。证据 D:/autostack/plan-artifacts/plan-015/autustry-cte/。

- [ ] T-01 work · 调研 Java 语义和旧编译器，V01、AC-01。
- [ ] T-02 work · 依赖 T-01，投影、候选、绑定和裁决，V02、AC-01、AC-03。
- [ ] T-03 work · 依赖 T-01，语句重写、局部范围与提前退出，V02、V03、AC-02、AC-03。
- [ ] T-04 work · 依赖 T-02、T-03，新增 examples/cte 与 tests/cte，执行 V02 至 V04，AC-01 至 AC-03。
- [ ] T-05 work · 完成 SD-01 至 SD-03、报告和路线，V05、AC-04。
- [ ] T-06 review · 独立终审两仓候选及 V01 至 V05。
- [ ] T-07 merge · 待后续合入、交付、归档与清理。

## 9. 复审记录

2026-12-29 · stage: new · PLAN-015 r1 · outcome: pass · next: work。批准快照为本计划首次提交 §1 至 §8。

## 10. 待澄清事项

无阻断。宿主、其他后端和完整游戏行为不在此编译器计划中。
