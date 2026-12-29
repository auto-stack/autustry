---
plan_id: PLAN-015
status: archived
delivered: true
feature_name: cte-components
author: [codex]
created_at: 2026-12-29
updated_at: 2026-12-29
plan_revision: 1
current_step: 7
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

- [x] T-01 work · 调研 Java 语义和旧编译器，V01、AC-01。
- [x] T-02 work · 依赖 T-01，投影、候选、绑定和裁决，V02、AC-01、AC-03。
- [x] T-03 work · 依赖 T-01，语句重写、局部范围与提前退出，V02、V03、AC-02、AC-03。
- [x] T-04 work · 依赖 T-02、T-03，新增 examples/cte 与 tests/cte，执行 V02 至 V04，AC-01 至 AC-03。
- [x] T-05 work · 完成 SD-01 至 SD-03、报告和路线，V05、AC-04。
- [x] T-06 review · 独立终审两仓候选及 V01 至 V05。
- [x] T-07 merge · 待后续合入、交付、归档与清理。

## 9. 复审记录

2026-12-29 · stage: new · PLAN-015 r1 · outcome: pass · next: work。批准快照为本计划首次提交 §1 至 §8。

### 2026-12-29 · stage: work · PLAN-015 r1

批准 e73a6a81ae38dc404675ef7c0eace8cd2f9fbc26。按 §4、§8 在两棵隔离树执行。auto-lang 实测 3a313960407e5c128b90bae6b5a7325aa229d80c，应用候选 8c51c435db82c6b0c2723a70b27bb4888e7557ee。013、014 的实现和用户原有工作不在本次修改范围。遵循用户授权的隔离并行，构建与测试前在证据目录的 occ-*.json 留存 PID、父进程、创建时间和命令，另有 Python、Cargo、rustc 等活动，未操作其他任务。以下日期为 2026-12-29，时区 +08:00，耗时单位为秒。

#### T-01 · V01 · AC-01

- 本地只读核对 Mindustry 40da0047a1，python -B java.py 确认 7 个行号片段、关键词及本地文件与提交内容。外层 0.414881，内部 0.213726。Arc 的 Structs 比较器另用 javap 核查 0.421408。详见候选 docs/reports/java-component-order.md，SHA-256 915da3078e0a822eb1d4503ce058b09df26c79d16c4cdff994d0b67aa8c457c0。未编译游戏或读取素材。
- baseline.py 复用 014 的 08c8f7b79f dev worker，核实与 a41cf190a1 仅规范变更。SHA-256 170a4e361e0a85c720675b92f5e80041c1a97eb4eafeb95cba244ab26fdd4f13。旧入口得到 209、四次调用，增加 ct_merge 后在 a_output.at 报 bind/source.attribute-unknown，零调用。内部 0.140637、0.092593，含启动 0.355801。

#### T-02、T-03 · V02、V03 · AC-01 至 AC-03

Windows x64、CPython 3.14.2、rustc 和 cargo 1.98.0。各次均在独立树预建 cargo build --locked --offline -p ace-av --bin av-worker -j 6。Cargo.lock SHA-256 95D3482696657D4B1765097B9ACDE232ACB82606BAC400C739F704A893D90CF1。每次预建均在用例外，dev0 至 dev3 的 json 留存版本、时刻、命令和返回码。实际变更顺序如下。

- 9e6cb1de85 实现签名、排序、依赖图和唯一胜者，8a599a0e7f 实现真实导入、生成调度与来源，15bd7d2abd 实现字段与局部变量重绑定、控制流和预算，4f507a3831 接入标注、权限和包入口。14:55 dev0 预建 51.815307。explore.py 0.945170，依次得到 1812、812、1321、source.cte.ambiguous 和 38，内部 0.356625、0.135709、0.152230、0.103849、0.141785。
- AV1 64/68，外层逐项合计 15.185626，最长 0.536039。首轮 local-leak、free-call 的文本替换没有唯一命中，0.075112、0.074627。缩小替换位置。over-depth 超深输入在 0.198121 得到预算错误，改为精确断言 source.cte.budget。AV2 3/3，外层逐项合计 0.831385，最长 0.301631。剩余 both-branches 在 0.191110 触发 verify.block-structure。早期 prep2 的原生 14 项另验全过，native2.json 共 1.238187，未将旧产物用于验收。
- before.py 用手写方法复现，014 和 dev0 均在两臂返回时误补 Unit，单侧落空正常，显式死代码仍被拒绝。外层 0.909410，依次 0.103256、0.091933、0.087416、0.092450、0.096155、0.099194、0.095233、0.090859。tails.py 另查自由函数、脚本、闭包和嵌套控制流，外层 0.660018，依次 0.089848、0.077748、0.082223、0.075121、0.085639、0.083023、0.081801。两项闭包的返回类型推断报 source.type-mismatch，合并子集不含闭包，未修改其推断。ctrl-before 3/9，外层逐项合计 1.311950，最长 0.182360。
- 6feafa6668 修正手写和生成函数及脚本的末尾返回。15:06 dev1 预建 13.011989。ctrl-after 8/9，外层逐项合计 1.622818，最长 0.391257，只余无 break 的终止循环出现 lower.unwired-block。ctrl.py 复核两个原生样例外层 0.201996，得到 3 和定位到 dead 的原诊断，内部 0.089200、0.056510。
- 048ce4d71a 在 lowering 为无异常展开的尾循环按需建立出口，按实际类型计量开销。15:10 dev2 预建 7.181143。ctrl-repair 10/11，外层逐项合计 1.676650，最长 0.332365。plain-loop-break 返回 12 正确，测试同时调用两次 choose 却按一次断言，0.121336。校正为精确两次。mixed.py 比较 dev0 和 dev2，发现条件 break 绕过后续 return 的路径会从旧的结构错误变为出口错误。八例分别 0.199107、0.101298、0.066139、0.714093、0.074473、0.063788、0.069922、0.067060。
- 3a31396040 在前端与 HIR 验证按目标循环记录 break，continue 不生成出口。15:12 dev3 预建 19.062182，worker3/av-worker.exe SHA-256 3f81e07c1386934bc9021e900eb800a9bb30e558240a13283bfc5b4826e47b99。增加条件 break、嵌套目标与 continue 覆盖。ctrl-verified 15/15，外层逐项合计 2.445197，最长 0.446058。不接受源组件自带的循环，手写循环用于通用路径对照。

#### T-04 应用侧 · V03、V04

- 用例入口 python -B tests/cte/文件.py --worker worker3/av-worker.exe --case 名称，worker 用证据目录的绝对路径，文件和名称按下表首个连字符分开。临时目录隔离，外层含解释器、准备、请求、断言和清理。结果列按请求顺序列值或诊断，None 为脚本无值通道。原 144 项文件与验收条件不变。
- 5015377 的 all1 226/226，外层逐项合计 43.514406，最长 1.020592。之后只补应用文档。候选首次 final 225/226，外层逐项合计 82.318098，最长 23.349103，methods-readonly 超过 10 秒，无可用输出，保留超时为失败。构建并行，不能单据此确定超时原因。timing-control 1/1，外层逐项合计 0.161224，最长 0.161224，正确拒绝只读字段写入。未放宽时限。
- 15:17:27 重新从头执行。final2 226/226，外层逐项合计 54.387259，最长 7.450398。methods-readonly 用时 0.180052。82 个新增用例与原有 144 项，264 个请求。stats.py 用时 0.072158，核对两轮输入与 worker 摘要、逐项清单、断言与计时。final2/suite.json SHA-256 f210bfecc09b8fc5d81d35cd8b7174452e17d0777b5b69be3316808e2cfd2f96，无跳过。

| 用例 | 准备 | 请求与断言 | 清理 | 外层 | 返回值或指定诊断 |
| --- | ---: | ---: | ---: | ---: | --- |
| components-plain-method | 0.039558 | 0.058743 | 0.000166 | 0.126028 | 6 |
| components-plain-else | 0.041146 | 0.059689 | 0.000161 | 0.128872 | 7 |
| components-fallthrough | 0.038688 | 0.059114 | 0.000156 | 0.125084 | 7 |
| components-plain-nested | 0.040836 | 0.059728 | 0.000159 | 0.128107 | 42 |
| components-plain-loop | 0.040315 | 0.057618 | 0.000177 | 0.125954 | 42 |
| components-plain-loop-break | 0.038961 | 0.057696 | 0.000157 | 0.125701 | 12 |
| components-plain-loop-nested | 0.038098 | 0.058450 | 0.000221 | 0.123317 | 42 |
| components-break-bypasses-return | 0.039750 | 0.058243 | 0.000142 | 0.125832 | 42 |
| components-break-before-arms | 0.037866 | 0.058313 | 0.000154 | 0.124372 | 42 |
| components-break-inner | 0.043461 | 0.069770 | 0.000167 | 0.141358 | 42 |
| components-continue-only | 0.038118 | 0.066728 | 0.000180 | 0.133669 | 42 |
| components-script-return | 0.038235 | 0.055422 | 0.000166 | 0.121462 | None |
| components-script-fallthrough | 0.039513 | 0.061901 | 0.000165 | 0.142590 | None |
| components-explicit-dead | 0.039005 | 0.063373 | 0.000165 | 0.131523 | main.at verify.block-structure |
| components-sample | 0.039613 | 0.146235 | 0.001577 | 0.214003 | 1812 |
| components-order | 0.040451 | 0.407897 | 0.001456 | 0.476680 | 1812 → 1812 → 1812 |
| components-priority | 0.038140 | 0.160402 | 0.002550 | 0.237071 | 1321 |
| components-negative-zero | 0.039162 | 0.148997 | 0.001432 | 0.227263 | 1321 |
| components-early | 0.038348 | 0.305073 | 0.002301 | 0.380942 | 812 → 612 |
| components-early-last | 0.042886 | 0.154183 | 0.001547 | 0.235855 | 912 |
| components-both-branches | 0.039960 | 0.272919 | 0.001562 | 0.344405 | 812 → 1012 |
| components-inner | 0.040520 | 0.295466 | 0.001580 | 0.370533 | 1812 → 1012 |
| components-rebind | 0.040483 | 0.147632 | 0.002020 | 0.225061 | 2012 |
| components-component-local | 0.038366 | 0.176247 | 0.001528 | 0.246715 | 1812 |
| components-no-argument | 0.040098 | 0.192783 | 0.002760 | 0.267517 | 1812 |
| components-changed | 0.039188 | 0.409368 | 0.001918 | 0.488105 | 1812 → 2712 → 1812 |
| components-replace | 0.039280 | 0.144380 | 0.001570 | 0.216548 | 802 |
| components-higher | 0.063218 | 0.223751 | 0.002544 | 0.326838 | 901 |
| components-tie | 0.056604 | 0.133421 | 0.000235 | 0.233593 | a_join.at source.cte.ambiguous |
| components-value | 0.040128 | 0.145989 | 0.001771 | 0.217720 | 38 |
| components-value-else | 0.039869 | 0.270373 | 0.001627 | 0.342271 | 3 → 6 |
| components-specific | 0.039104 | 0.144490 | 0.001493 | 0.212716 | 6 |
| components-diamond | 0.038520 | 0.112230 | 0.000170 | 0.180905 | a_join.at source.cte.ambiguous |
| components-duplicate-path | 0.041010 | 0.124209 | 0.000165 | 0.199213 | a_join.at source.cte.ambiguous |
| components-support-cycle | 0.040827 | 0.110977 | 0.000166 | 0.189371 | a_join.at source.cte.cycle |
| components-replace-over-deps | 0.038306 | 0.144343 | 0.001526 | 0.212482 | 38 |
| components-lower-tie | 0.039506 | 0.148301 | 0.001544 | 0.219266 | 82 |
| components-loser-signature | 0.041448 | 0.111217 | 0.000183 | 0.181858 | a_join.at source.cte.method |
| components-two-aliases | 0.039496 | 0.123339 | 0.000244 | 0.196025 | a_join.at source.cte.duplicate |
| components-same-name | 0.062201 | 0.173591 | 0.000225 | 0.291481 | a_join.at source.cte.ambiguous |
| components-getter | 0.067637 | 0.215611 | 0.002957 | 0.335673 | 1812 |
| components-conflict | 0.054258 | 0.131128 | 0.000216 | 0.224276 | a_join.at source.cte.record |
| components-orphan | 0.040254 | 0.112363 | 0.000168 | 0.182191 | a_join.at source.cte.record |
| components-standalone | 0.041821 | 0.057512 | 0.000196 | 0.138135 | main.at source.attribute-position |
| components-private | 0.040520 | 0.108954 | 0.000149 | 0.179234 | a_join.at source.module-private |
| components-denied | 0.038296 | 0.385219 | 0.001394 | 0.455152 | 1812 → a_join.at source.cte.method-capability → 1812 |
| components-fields-denied | 0.038988 | 0.105990 | 0.000154 | 0.174781 | a_join.at source.cte.meta-capability |
| components-recovery | 0.047394 | 0.441080 | 0.001453 | 0.526601 | 1812 → a_join.at source.cte.ambiguous → 1812 |
| components-no-implicit | 0.037628 | 0.111308 | 0.000158 | 0.204236 | main.at source.undefined |
| components-component-round | 0.049093 | 0.156753 | 0.005629 | 0.260391 | 4 |
| components-eight | 0.040497 | 0.169499 | 0.003423 | 0.280687 | 1812 |
| components-fits | 0.047242 | 7.325661 | 0.004060 | 7.450398 | 12600 |
| components-over-budget | 0.041448 | 0.113042 | 0.000134 | 0.189646 | a_join.at source.cte.budget |
| components-full-depth | 0.060551 | 0.180352 | 0.001580 | 0.285531 | 4012 |
| components-no-import | 0.044076 | 0.170211 | 0.000239 | 0.250840 | a_join.at source.cte.component |
| components-duplicate | 0.046357 | 0.129128 | 0.000177 | 0.220501 | a_join.at source.cte.duplicate |
| components-nan | 0.043220 | 0.119852 | 0.000171 | 0.198311 | a_join.at source.cte.component |
| components-overflow | 0.040406 | 0.106130 | 0.000162 | 0.177837 | a_join.at source.cte.component |
| components-bad-mode | 0.038945 | 0.108752 | 0.000129 | 0.177142 | a_join.at source.cte.component |
| components-bad-dep | 0.041430 | 0.118212 | 0.000162 | 0.190732 | a_join.at source.cte.component |
| components-cycle | 0.039263 | 0.106251 | 0.000139 | 0.176754 | a_join.at source.cte.cycle |
| components-self-cycle | 0.042264 | 0.108894 | 0.000223 | 0.188699 | a_join.at source.cte.cycle |
| components-only-support | 0.041700 | 0.110178 | 0.000178 | 0.182377 | a_join.at source.cte.component |
| components-two-replacements | 0.039402 | 0.116452 | 0.000169 | 0.187253 | a_join.at source.cte.ambiguous |
| components-missing-method | 0.057101 | 0.141486 | 0.000192 | 0.232434 | a_join.at source.cte.method |
| components-name | 0.043793 | 0.109362 | 0.000172 | 0.186144 | a_join.at source.cte.name |
| components-field-clash | 0.046559 | 0.106973 | 0.000193 | 0.187136 | a_join.at source.cte.duplicate |
| components-arity | 0.042481 | 0.092652 | 0.000169 | 0.166943 | a_join.at source.attribute-argument |
| components-non-string | 0.044489 | 0.092800 | 0.000159 | 0.173929 | a_join.at source.attribute-argument |
| components-too-many | 0.039199 | 0.104072 | 0.000214 | 0.179733 | a_join.at source.cte.budget |
| components-edge-budget | 0.050912 | 0.112556 | 0.000147 | 0.195549 | a_join.at source.cte.budget |
| components-readonly-layout | 0.040982 | 0.111716 | 0.000155 | 0.186051 | a_join.at source.cte.method |
| components-wrong-layout | 0.040768 | 0.113434 | 0.000161 | 0.190724 | a_join.at source.cte.method |
| components-no-layout | 0.039935 | 0.112965 | 0.000143 | 0.184516 | a_join.at source.cte.method |
| components-arity-mismatch | 0.040190 | 0.109232 | 0.000162 | 0.187073 | a_join.at source.cte.method |
| components-local-leak | 0.040520 | 0.111943 | 0.000160 | 0.185820 | a_join.at source.cte.method |
| components-mutating-let | 0.040611 | 0.115965 | 0.000152 | 0.190723 | a_join.at source.cte.method |
| components-free-call | 0.040227 | 0.110298 | 0.000163 | 0.184832 | a_join.at source.cte.method |
| components-loop | 0.038051 | 0.111099 | 0.000151 | 0.181934 | a_join.at source.cte.method |
| components-branch-leak | 0.038544 | 0.111149 | 0.000152 | 0.180164 | a_join.at source.cte.method |
| components-bad-return | 0.038626 | 0.112114 | 0.000163 | 0.187477 | a_join.at source.cte.method |
| components-over-depth | 0.039765 | 0.114932 | 0.000167 | 0.189849 | a_join.at source.cte.budget |
| bodies-sample | 0.037487 | 0.137535 | 0.001875 | 0.210079 | 209 |
| bodies-reverse | 0.036491 | 0.143975 | 0.001921 | 0.212980 | 159 |
| bodies-changed | 0.036458 | 0.447525 | 0.001988 | 0.517532 | 209 → 89 → 209 |
| bodies-renamed | 0.044694 | 0.160342 | 0.004166 | 0.242945 | 209 |
| bodies-single | 0.047286 | 0.073391 | 0.000155 | 0.189367 | 148 |
| bodies-select | 0.036819 | 0.072155 | 0.000155 | 0.139392 | 34 |
| bodies-nested | 0.037665 | 0.079479 | 0.000164 | 0.172624 | 34 |
| bodies-local | 0.054013 | 0.085133 | 0.000160 | 0.190658 | 714 |
| bodies-view | 0.042986 | 0.089168 | 0.000157 | 0.177389 | 57 |
| bodies-readonly | 0.047123 | 0.078361 | 0.000158 | 0.156157 | main.at source.undefined |
| bodies-immutable | 0.045181 | 0.104869 | 0.000173 | 0.181066 | main.at verify.immutable-write |
| bodies-wrong-value | 0.036902 | 0.220645 | 0.000168 | 0.284481 | main.at verify.type-mismatch → 4 → main.at verify.type-mismatch |
| bodies-no-setters | 0.038959 | 0.075239 | 0.000173 | 0.162805 | main.at source.undefined |
| bodies-setter-only | 0.037914 | 0.105302 | 0.000158 | 0.178150 | 148 |
| bodies-no-body | 0.043835 | 0.118796 | 0.000167 | 0.239248 | main.at source.undefined |
| bodies-no-fields | 0.035927 | 0.115030 | 0.000152 | 0.221249 | main.at source.cte.meta-capability |
| bodies-denied | 0.041708 | 0.096811 | 0.000160 | 0.178254 | main.at source.cte.method-capability |
| bodies-restore | 0.035836 | 0.500589 | 0.002670 | 0.601805 | 209 → a_output.at source.cte.method-capability → 209 |
| bodies-retry | 0.036121 | 0.264406 | 0.001655 | 0.374446 | z_counter.at source.cte.method → 209 |
| bodies-bad-signature | 0.036086 | 0.115465 | 0.000176 | 0.188447 | z_counter.at source.cte.method |
| bodies-mixed | 0.035396 | 0.077825 | 0.000153 | 0.174745 | main.at source.cte.method |
| bodies-readonly-input | 0.036494 | 0.076280 | 0.000161 | 0.155636 | main.at source.cte.method |
| bodies-depth | 0.036475 | 0.074853 | 0.000147 | 0.149134 | 37 |
| bodies-local-missing | 0.036935 | 0.075578 | 0.000131 | 0.150644 | main.at source.cte.method |
| bodies-eight | 0.036158 | 0.122321 | 0.000160 | 0.199451 | 3805 |
| bodies-arg-alias | 0.037118 | 0.074762 | 0.000171 | 0.153215 | 57 |
| bodies-view-no-arg | 0.038240 | 0.084103 | 0.000180 | 0.159218 | 53 |
| bodies-boolean | 0.040882 | 0.078836 | 0.000163 | 0.168337 | 8 |
| bodies-setter-denied | 0.035858 | 0.072170 | 0.000161 | 0.190442 | main.at source.cte.meta-capability |
| bodies-setter-import-readonly | 0.036587 | 0.117778 | 0.000167 | 0.212200 | main.at source.undefined |
| bodies-literal | 0.035736 | 0.076867 | 0.000161 | 0.151541 | main.at source.cte.name |
| bodies-missing | 0.036039 | 0.078701 | 0.000157 | 0.155336 | main.at source.cte.method |
| bodies-repeat | 0.035417 | 0.075703 | 0.000167 | 0.173861 | main.at source.cte.duplicate |
| bodies-competing | 0.036675 | 0.076528 | 0.000158 | 0.154499 | main.at source.cte.method |
| bodies-field-clash | 0.036590 | 0.071066 | 0.000160 | 0.164111 | main.at source.cte.duplicate |
| bodies-wrong-argument | 0.036864 | 0.070849 | 0.000160 | 0.159708 | main.at source.attribute-argument |
| bodies-empty-list | 0.038696 | 0.083992 | 0.000148 | 0.175386 | main.at source.attribute-argument |
| bodies-too-many | 0.043972 | 0.082804 | 0.000149 | 0.176360 | main.at source.cte.budget |
| bodies-over-depth | 0.040208 | 0.074805 | 0.000171 | 0.152437 | main.at source.cte.budget |
| bodies-call | 0.035950 | 0.071082 | 0.000136 | 0.136473 | main.at source.cte.method |
| bodies-control | 0.036765 | 0.073046 | 0.000156 | 0.151420 | main.at source.cte.method |
| bodies-two-args | 0.056577 | 0.094135 | 0.000155 | 0.190902 | main.at source.cte.method |
| bodies-orphan | 0.035542 | 0.076110 | 0.000162 | 0.182094 | main.at source.cte.record |
| bodies-foreign | 0.050854 | 0.094780 | 0.000166 | 0.183515 | main.at source.cte.method |
| bodies-setter-name | 0.052895 | 0.099600 | 0.000165 | 0.194574 | main.at source.cte.name |
| bodies-setter-arity | 0.035501 | 0.072473 | 0.000151 | 0.148789 | main.at source.attribute-argument |
| bodies-setter-field | 0.037969 | 0.074384 | 0.000156 | 0.161872 | main.at source.cte.duplicate |
| bodies-setter-getter | 0.041586 | 0.121314 | 0.000158 | 0.203285 | main.at source.cte.duplicate |
| bodies-setter-same | 0.079472 | 0.093493 | 0.000143 | 0.247308 | main.at source.cte.duplicate |
| bodies-missing-import-method | 0.037232 | 0.131074 | 0.000172 | 0.200669 | a_output.at source.cte.method |
| bodies-setter-method | 0.057588 | 0.113655 | 0.000155 | 0.222137 | a_output.at source.cte.duplicate |
| bodies-getter-method | 0.042340 | 0.138535 | 0.000153 | 0.283139 | a_output.at source.cte.duplicate |
| bodies-setter-import | 0.037592 | 0.116086 | 0.000174 | 0.188117 | a_output.at source.cte.duplicate |
| methods-sample | 0.035642 | 0.184162 | 0.001751 | 0.271878 | 227 |
| methods-single | 0.036942 | 0.074208 | 0.000148 | 0.172968 | 1482 |
| methods-values | 0.034976 | 0.584735 | 0.005443 | 0.677539 | 291 |
| methods-rename | 0.048738 | 0.191366 | 0.002194 | 0.316009 | 227 |
| methods-nested | 0.033251 | 0.148833 | 0.001180 | 0.230617 | 43 |
| methods-three | 0.035712 | 0.198151 | 0.004750 | 0.277468 | 272 |
| methods-changed | 0.034129 | 0.632099 | 0.002127 | 0.729634 | 2 → 2 → 3 → 2 |
| methods-meta-only | 0.034563 | 0.185073 | 0.003837 | 0.306838 | 227 |
| methods-plain | 0.034704 | 0.141919 | 0.001009 | 0.221684 | 31 |
| methods-alias | 0.034607 | 0.172933 | 0.003480 | 0.245909 | 227 |
| methods-private | 0.034222 | 0.106038 | 0.000167 | 0.205090 | a_wire.at source.module-private |
| methods-private-output | 0.033701 | 0.101845 | 0.000160 | 0.166989 | main.at source.module-private |
| methods-revoked | 0.034216 | 0.427828 | 0.002551 | 0.497724 | 227 → a_wire.at source.cte.meta-capability → 227 |
| methods-no-meta | 0.034385 | 0.064143 | 0.000163 | 0.151562 | main.at source.cte.meta-capability |
| methods-cycle | 0.039829 | 0.104784 | 0.000163 | 0.180260 | a_rule.at source.cte.cycle |
| methods-ninth | 0.036244 | 0.113200 | 0.000153 | 0.180880 | a_wire.at source.cte.budget |
| methods-readonly | 0.035705 | 0.107582 | 0.000164 | 0.180052 | main.at source.immutable-field |
| methods-unknown | 0.044802 | 0.140444 | 0.001339 | 0.230075 | main.at source.undefined |
| methods-wrong-type | 0.043295 | 0.139027 | 0.000700 | 0.241738 | main.at source.type-mismatch |
| methods-orphan | 0.039329 | 0.061483 | 0.000160 | 0.129675 | main.at source.cte.record |
| methods-standalone | 0.034048 | 0.056518 | 0.000159 | 0.123487 | main.at source.attribute-position |
| methods-no-getters | 0.033791 | 0.138530 | 0.001322 | 0.205820 | main.at source.undefined |
| methods-recovery | 0.069952 | 0.272662 | 0.003813 | 0.441442 | a_wire.at source.cte.record → 227 |
| methods-missing | 0.045267 | 0.112761 | 0.000186 | 0.209686 | a_wire.at source.module-symbol |
| methods-nonempty | 0.037880 | 0.112505 | 0.000162 | 0.231136 | a_wire.at source.cte.record |
| methods-duplicate | 0.036373 | 0.104556 | 0.000160 | 0.171038 | a_wire.at source.cte.duplicate |
| methods-same-method | 0.033927 | 0.102681 | 0.000165 | 0.167675 | a_wire.at source.cte.duplicate |
| methods-field-method | 0.033989 | 0.101324 | 0.000155 | 0.164320 | a_wire.at source.cte.duplicate |
| methods-keyword | 0.034171 | 0.101703 | 0.000149 | 0.165782 | a_wire.at source.cte.name |
| methods-bad-field | 0.041480 | 0.105824 | 0.000157 | 0.182540 | a_wire.at source.cte.name |
| methods-rule-type | 0.051708 | 0.096263 | 0.000128 | 0.180192 | a_wire.at source.attribute-argument |
| methods-getter-arity | 0.034634 | 0.096987 | 0.000158 | 0.164829 | a_wire.at source.attribute-argument |
| methods-two-rules | 0.033606 | 0.100562 | 0.000171 | 0.165494 | a_wire.at source.cte.duplicate |
| records-sample | 0.033895 | 0.111595 | 0.001040 | 0.180501 | 217 |
| records-three | 0.034510 | 0.065183 | 0.000167 | 0.128082 | 29 |
| records-order | 0.035552 | 0.094704 | 0.001076 | 0.163200 | 20 |
| records-rename | 0.038053 | 0.103226 | 0.001043 | 0.171656 | 20 |
| records-add | 0.038137 | 0.096348 | 0.001105 | 0.168636 | 31 |
| records-remove | 0.037871 | 0.105891 | 0.001005 | 0.178593 | 10 |
| records-changed | 0.033829 | 0.340791 | 0.003911 | 0.411051 | 21 → 20 → 31 → 10 |
| records-new-names | 0.049559 | 0.136159 | 0.000973 | 0.260888 | 217 |
| records-no-meta | 0.049184 | 0.082792 | 0.000159 | 0.185732 | main.at source.cte.meta-capability |
| records-revoked | 0.039298 | 0.351329 | 0.001058 | 0.448954 | 217 → main.at source.cte.meta-capability → 217 |
| records-no-scalar | 0.037200 | 0.071975 | 0.000172 | 0.158420 | main.at source.cte.capability |
| records-recovery | 0.041843 | 0.164737 | 0.001518 | 0.255272 | main.at source.cte.duplicate → 217 |
| records-wrong-type | 0.033808 | 0.109033 | 0.002654 | 0.181775 | main.at source.type-mismatch |
| records-unknown | 0.033813 | 0.152716 | 0.001645 | 0.230024 | main.at source.undefined |
| records-readonly | 0.071597 | 0.064794 | 0.000161 | 0.210592 | main.at source.immutable-field |
| records-eight | 0.034844 | 0.062394 | 0.000162 | 0.125303 | 13 |
| records-plain | 0.033710 | 0.062533 | 0.000225 | 0.132765 | 1 |
| records-nested | 0.035141 | 0.101373 | 0.000598 | 0.207917 | 218 |
| records-empty-input | 0.049292 | 0.101035 | 0.001981 | 0.201061 | 0 |
| records-position | 0.035884 | 0.059516 | 0.000157 | 0.175014 | main.at source.attribute-position |
| records-duplicate-rule | 0.037911 | 0.058723 | 0.000158 | 0.129406 | main.at source.attribute-duplicate |
| records-generic | 0.035027 | 0.053410 | 0.000164 | 0.117869 | main.at source.cte.record |
| records-generic-shadow | 0.036270 | 0.058536 | 0.000141 | 0.127304 | main.at source.cte.record |
| records-alias | 0.041646 | 0.061429 | 0.000185 | 0.134279 | main.at source.cte.duplicate |
| records-type-clash | 0.040964 | 0.062989 | 0.000240 | 0.152558 | main.at source.cte.duplicate |
| records-late-clash | 0.035541 | 0.064364 | 0.000147 | 0.133262 | main.at source.cte.duplicate |
| records-field-clash | 0.036854 | 0.062259 | 0.000163 | 0.133920 | main.at source.cte.duplicate |
| records-odd | 0.036170 | 0.066708 | 0.000154 | 0.133391 | main.at source.attribute-argument |
| records-named | 0.035666 | 0.059787 | 0.000150 | 0.129967 | main.at source.attribute-argument |
| records-non-string | 0.036883 | 0.058626 | 0.000171 | 0.125953 | main.at source.attribute-argument |
| records-empty | 0.035772 | 0.058844 | 0.000172 | 0.123346 | main.at source.cte.name |
| records-empty-record | 0.035671 | 0.060592 | 0.000171 | 0.128567 | main.at source.cte.name |
| records-bad-tag | 0.035589 | 0.056127 | 0.000163 | 0.127866 | main.at source.cte.name |
| records-keyword | 0.035642 | 0.057284 | 0.000164 | 0.124515 | main.at source.cte.name |
| records-invalid | 0.038822 | 0.086202 | 0.000249 | 0.160870 | main.at source.cte.name |
| records-long | 0.058660 | 0.092056 | 0.000220 | 0.198445 | main.at source.cte.budget |
| records-too-many | 0.048934 | 0.064245 | 0.000249 | 0.161550 | main.at source.cte.budget |
| probe-reading | 0.037907 | 0.097220 | 0.001079 | 0.168343 | 121 |
| probe-alternate | 0.036046 | 0.095147 | 0.001042 | 0.158276 | 210 |
| probe-rename | 0.036972 | 0.097498 | 0.000993 | 0.163277 | 120 |
| probe-add-field | 0.035226 | 0.111691 | 0.000980 | 0.182193 | 131 |
| probe-unselected | 0.035755 | 0.103464 | 0.000968 | 0.167237 | 121 |
| probe-runtime | 0.036027 | 0.066019 | 0.000175 | 0.130505 | 121 |
| probe-warm | 0.035711 | 0.255567 | 0.001213 | 0.332225 | 121 → 121 |
| probe-changed | 0.045184 | 0.266425 | 0.001160 | 0.359503 | 121 → 120 → 131 |
| probe-generic | 0.040437 | 0.112652 | 0.001396 | 0.185874 | 1021 |
| probe-generic-warm | 0.036362 | 0.172048 | 0.001429 | 0.239765 | 1021 → 1021 |
| probe-generic-rename | 0.039818 | 0.172843 | 0.001092 | 0.242729 | 1020 |
| probe-functions | 0.036961 | 0.065318 | 0.000166 | 0.134687 | 37 |
| probe-missing | 0.034948 | 0.060347 | 0.000170 | 0.121783 | main.at source.undefined |
| probe-duplicate | 0.036583 | 0.057900 | 0.000170 | 0.124497 | main.at source.duplicate |
| probe-no-meta | 0.038954 | 0.096849 | 0.000578 | 0.163654 | main.at source.cte.meta-capability |
| probe-no-scalar | 0.041058 | 0.061670 | 0.000170 | 0.131223 | main.at source.cte.capability |
| probe-unknown-type | 0.035244 | 0.087709 | 0.000651 | 0.149205 | main.at cte.meta/unknown-type |
| probe-bad-result | 0.036548 | 0.094925 | 0.000999 | 0.161006 | main.at source.type-mismatch |
| probe-recovery | 0.038422 | 0.178712 | 0.001148 | 0.249825 | main.at source.type-mismatch → 121 |
| probe-revoked | 0.035293 | 0.234089 | 0.001055 | 0.300583 | 121 → main.at source.cte.meta-capability → 121 |
| probe-local-query | 0.037110 | 0.109523 | 0.000653 | 0.177996 | 102 |

#### T-04 · V04 固定回归

- 15:22 使用相同的预建 worker 追加核对 timing-confirm，components-fits、components-over-budget、methods-readonly 依次 0.233006、0.174511、0.157802。三项的输入、值、诊断和运行调用数与 all1 及 final2 均相同，未替换整轮测量。
- 14:56 cargo build --locked --offline --manifest-path scripts/full-regression-driver/Cargo.toml 0.316298，cargo t --list 0.199869，cargo t ace-source ace-comptime --select-only 0.137550。dev0 首轮准备 prep2 耗时 531.914425，编译器修复后作废。因修改 HIR 到 MIR 的出口生成，增补 ace-lowering。15:13 cargo t ace-source ace-comptime ace-lowering --select-only 0.415298。选择清单不计执行。ace-source 覆盖 ace-core 的绑定、语句规划、推断入口和 HIR 验证，ace-comptime 覆盖编译期通道，ace-lowering 覆盖中间代码生成。
- 证据目录为 $s，使用 cargo t 转发的驱动。python -B scripts/fixed-tests.py ace-source ace-comptime ace-lowering --prepare-only --debug-tools --out "$s/prep3"，外层 627.710362，驱动 627.391626。prep3/prepared.json SHA-256 ff4ec4bc442fdb232771396adb930c79b4d5bccfe2362cadfe4018077351ae1d。
- python -B scripts/fixed-tests.py ace-source ace-comptime ace-lowering --run-prepared "$s/prep3/prepared.json" --out "$s/run3" --timings，外层 28.994053，驱动 28.172237，run3/results.json SHA-256 97c675f48ffdd9ae9b6bee4043c73e3cfb0be0adc9484ca33f291e1cb77ba8b0。源码状态匹配，debug_tools、gate_passed 和各组子进程验证均为真。gates.py 在 0.044877 内核对 1650 个成功事件，未执行的选中条目为 0。下列 nextest 跳过数包含配置筛除和显式忽略，二者不叠加，不计为通过。其余准备和清理计入外层。
- ace-source 通过 1496/1496。制备归档 211.238186，发现 0.640641，执行 11.203137，组计 11.870769。nextest 跳过 1。显式忽略项为 link::tests::run_exe_60s_deadline_bounds_descendant_pipe_hold。
- ace-comptime 通过 142/142。制备归档 129.212397，发现 1.808266，执行 13.771636，组计 15.593059。nextest 跳过 19。显式忽略项为 cte_resources_tests::resources_revision_cost_probe、cte_resources_tests::resources_short_cost_probe。
- ace-lowering 通过 12/12。制备归档 172.667987，发现 0.293998，执行 0.365185，组计 0.667198。nextest 跳过 0。显式忽略项为 无。

15:17:15 运行 python -B native3.py native3，核对归档中 ace-core lib 二进制与实测程序 SHA-256 bb82072845664c43b1d434b5736f2dec76fe07ced77effcc455e9913e7b2e122。列名 0.009157，含归档核对、列名和逐项 --exact --nocapture 合计 1.163741。下列 16 个新增原生测试均已计入固定组通过数。

| 原生用例 | 外层秒 | 结果 |
| --- | ---: | --- |
| explicit_dead_code_after_returning_arms_still_fails_at_the_user_statement | 0.058994 | 通过 |
| nested_terminators_do_not_create_an_unreachable_synthetic_return | 0.059606 | 通过 |
| component_cycle_reports_a_participant_not_a_downstream_consumer | 0.095154 | 通过 |
| component_path_alone_can_exhaust_the_round_budget | 0.098552 | 通过 |
| generated_component_is_ready_before_its_consumer_and_uses_local_origins | 0.083708 | 通过 |
| layout_may_participate_once_but_aliases_cannot_duplicate_it | 0.085306 | 通过 |
| local_type_cannot_substitute_for_an_explicitly_imported_component | 0.082810 | 通过 |
| bad_write_or_capture_cannot_publish_a_partial_merge | 0.044215 | 通过 |
| budget_includes_generated_loop_and_fallthrough_exit | 0.044412 | 通过 |
| rebases_fields_and_scopes_bare_returns_to_one_component | 0.044495 | 通过 |
| value_returns_do_not_become_component_exits | 0.045083 | 通过 |
| graph_checks_cover_disconnected_support_components | 0.044620 | 通过 |
| higher_priority_can_defeat_replacement_but_replacement_defeats_dependency_count | 0.044476 | 通过 |
| losing_implementations_are_signature_checked_before_selection | 0.044726 | 通过 |
| ordinary_writes_use_original_names_after_priority_and_reject_indistinguishable_order | 0.045960 | 通过 |
| return_winner_uses_transitive_unique_dependencies_and_rejects_equal_maxima | 0.044724 | 通过 |

#### T-05 · V05 · AC-04

SD-01 与 SD-02 见 auto-lang d2edf85323913168efc50c0d0030e7cccfed6488。相对实测 3a313960407e5c128b90bae6b5a7325aa229d80c 仅 docs/specs/ace-migration/m2-metaprogramming.md 有改动。SD-03、路线、README、对照和实测见 Autustry 8c51c435db82c6b0c2723a70b27bb4888e7557ee。本轮未改 AGE、WindRest、共享 rust/ 或 specs.json，未运行图形回归及全仓周期性批次。共享 auto-lang 的三个原有未跟踪 Rust 源文件摘要保持不变。

verify.py 核实依赖、分支、批准快照、git diff --check、文档和 Python 语法、两仓未落地合并预览。应用预览树 22ff0d5be9a889a9604d10e601ced670d059b340，核验耗时 1.495841。计划在共享 main，候选和计划合并后的预览覆盖 55 份 Markdown、504 条相对链接和 33 个 Python 文件，无错误。交付时须处理 013、014 依赖并复核实际合入结果。

stage: work · outcome: execution_done · next: review。T-01 至 T-05 和 AC-01 至 AC-03 的实施验证完成，AC-04 交独立终审。

### 2026-12-29 · stage: review · PLAN-015 r1

review_scope: final · outcome: pass · next: merge。批准 e73a6a81ae38dc404675ef7c0eace8cd2f9fbc26，执行交接 f3cef6d87f1eb1c082b463a19f070a55822d91a7。独立终审见 plan-015-cte-components 分支 docs/reviews/015-cte-components.md，仅复审文档提交 c5e94541dbdd46c59f9394fac68d0bfd1722b2e4。Autustry 候选 8c51c435db82c6b0c2723a70b27bb4888e7557ee。auto-lang 候选 d2edf85323913168efc50c0d0030e7cccfed6488，相对实测 3a313960407e5c128b90bae6b5a7325aa229d80c 仅补充规范。AC-01 至 AC-04 通过，SD-01 与 SD-02 属于 auto-lang，SD-03 属于 Autustry。

本轮验证普通 Auto AV 中的显式跨组件合并、作用域、提前退出与冲突处理。保留 013 至 015 开发分支。T-07 尚未执行，交付时先处理依赖，再核对两仓合并结果、固定组并集和实际消费入口。

### 2026-12-29 · stage: merge · PLAN-015 r1

prepared · 批准方案核对通过。终审 Git 对象 62c3741d92fb1dcaa8d94ae1368c42501b49bf81。受审候选 8c51c435db82c6b0c2723a70b27bb4888e7557ee 在主线对应 56d5385d6e87bdd64f1f01333835c9a6381b9c37。三组固定测试共通过 1664 项，原有忽略 3 项，已选未执行 0 项。统一准备 159.553019 秒，运行 86.001883 秒。复核 018 的 AV、账本、规模和帧共 455 项冻结记录，输入摘要一致。

landed · auto-lang master a41cf190a141a639324da0cf27a8a25a399881af → d2edf85323913168efc50c0d0030e7cccfed6488。Autustry main 快进 8f2059cb91e1ea4eb60d3b6888b1886d60f549b8 → 3685e91b111290401cbdc6cfdf202e6aec7b3afa。range-diff 等价，6ac7158aa5 → 7037ed4060，5015377cab → c323ef10df，8c51c435db → 56d5385d6e，c5e94541db → 3685e91b11。

canonical_verified · 交付树 8f9c89bf4db8c95424adb3b896389e6899fdf126 与预览一致。规范对象、实际执行清单和限制见[联合核验](../../reports/013-020-integration.md)。

archived · 7/7，见[交付报告](../../reports/015-cte-components.md)及[独立终审](../../reviews/015-cte-components.md)。

cleaned · 归档提交 5af833658e5ca5fb79ea80dfc00c3aa0010e34ae。两仓各一棵开发树及对应分支已移除。登记目录 autustry-cte 下的 1009 个文件已清理，共 360738926 字节。位置、祖先、状态及 wt-guard 均已验证。登记表已刷新。跨计划清理合计与批次检查见[联合核验](../../reports/013-020-integration.md)。

## 10. 待澄清事项

无阻断。宿主、其他后端和完整游戏行为不在此编译器计划中。
