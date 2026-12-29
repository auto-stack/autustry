---
plan_id: PLAN-016
status: archived
delivered: true
feature_name: cte-entities
author: [codex]
created_at: 2026-12-29
updated_at: 2026-12-29
plan_revision: 1
current_step: 7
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
- [x] T-02 work · 依赖 T-01。标注、实际身份、自动发现和字段归属。V02，AC-01、AC-03。
- [x] T-03 work · 依赖 T-02。多方法、访问器与跨轮生成。V02、V03，AC-02、AC-03。
- [x] T-04 work · 依赖 T-02、T-03。实施 examples/cte/entities 和 tests/cte/entities.py，执行 V02 至 V04，AC-01 至 AC-03。
- [x] T-05 work · 交付 SD-01 至 SD-03 文档并验证 V05，AC-04。
- [x] T-06 review · 独立终审两仓候选与 V01 至 V05。
- [x] T-07 merge · 后续合入、交付、归档与清理。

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

#### T-02 至 T-04 · V02、V03、V04 · 最终复验

- 首轮预建 prep3 用时 433.170606，仅抽跑上列 6 项，未将其作为正式组结果。1fdf128fdc 仅将原生夹具的 shared 字段改名 link、同步变体选择位置，并补充外包存在同名基础字段但不参与本包的断言。未改产品行为或削弱失败判据。16:09 以相同命令预建 dev4 3.879785。worker4/av-worker.exe SHA-256 001d7c2006a6c1a1dc194c9eb84c59aec11ab23bf3158d9ab83bbdebaa02911e。不同版本的二进制摘要不同，按新提交完整重测。
- 用例入口为 python -B tests/cte/文件.py --worker PATH --case 名称。PATH 为 $s/worker4/av-worker.exe，文件和名称按表中首个连字符区分。单独进程，每项上限 10 秒。16:09:52 至 16:10:51 共 282/282 通过，326 次请求，外层逐项累计 58.242870，最长 0.606008。新增 entities 56/56、62 请求，耗时合计 11.880222，最长 0.506978。已有 components、bodies、methods、records、probe 分别 82、53、33、37、21 项，均通过，无跳过。stats.py 0.237387 复核两版相同输入、各请求的值、诊断及运行调用数。final2/suite.json SHA-256 074beafe71e286c68368ea81c4bc238e1080a2cd210f55695dac17303c087dbb。下表含准备、请求与断言、清理、包含进程开销的外层和按请求次序的值或诊断，None 表示无值通道。

| 用例 | 准备 | 请求与断言 | 清理 | 外层 | 返回值或指定诊断 |
| --- | ---: | ---: | ---: | ---: | --- |
| entities-sample | 0.037389 | 0.274181 | 0.002241 | 0.338740 | 211812 |
| entities-early | 0.036345 | 0.151182 | 0.002398 | 0.214946 | 110812 |
| entities-priority | 0.040248 | 0.151657 | 0.002370 | 0.220952 | 161321 |
| entities-equal-priority | 0.037115 | 0.156790 | 0.003251 | 0.221939 | 211812 |
| entities-replace | 0.039160 | 0.174733 | 0.002531 | 0.245561 | 110802 |
| entities-higher | 0.038456 | 0.145687 | 0.002604 | 0.213241 | 120901 |
| entities-value-priority | 0.037748 | 0.157626 | 0.002379 | 0.222678 | 681812 |
| entities-diamond-tie | 0.037312 | 0.110017 | 0.000132 | 0.172075 | b_make.at source.cte.ambiguous |
| entities-two-roots | 0.039319 | 0.174084 | 0.002616 | 0.242666 | 681812 |
| entities-repeated-path | 0.036020 | 0.147642 | 0.002240 | 0.211286 | 211812 |
| entities-root-subset | 0.036376 | 0.191911 | 0.002283 | 0.256263 | 590901 |
| entities-two-entities | 0.037843 | 0.149960 | 0.002914 | 0.216460 | 141812 |
| entities-aliases | 0.037797 | 0.162475 | 0.002332 | 0.228760 | 211812 |
| entities-unrelated | 0.037941 | 0.145663 | 0.002505 | 0.212377 | 211812 |
| entities-separate-base | 0.037616 | 0.149251 | 0.002363 | 0.215587 | 211812 |
| entities-template | 0.045010 | 0.164337 | 0.002375 | 0.238404 | 211812 |
| entities-changed | 0.038146 | 0.438347 | 0.002422 | 0.506978 | 211812 → 302712 → 211812 |
| entities-expanded | 0.037980 | 0.145789 | 0.002560 | 0.211662 | 211812 |
| entities-order | 0.036669 | 0.284829 | 0.002376 | 0.349023 | 211812 → 211812 |
| entities-borrow-type | 0.036506 | 0.113569 | 0.000153 | 0.176818 | b_make.at source.cte.ownership |
| entities-readonly | 0.037903 | 0.150702 | 0.002155 | 0.216478 | 211812 |
| entities-bool | 0.039583 | 0.148715 | 0.002626 | 0.219862 | 211812 |
| entities-project-method | 0.036917 | 0.148576 | 0.002423 | 0.214911 | 211812 |
| entities-all-rounds | 0.037577 | 0.170881 | 0.002768 | 0.237761 | 211812 |
| entities-eight | 0.037288 | 0.156026 | 0.002280 | 0.221264 | 211812 |
| entities-nine | 0.037910 | 0.118548 | 0.000135 | 0.183171 | b_make.at source.cte.budget |
| entities-method-limit | 0.036144 | 0.292456 | 0.011842 | 0.365387 | 211812 → b_make.at source.cte.budget |
| entities-alias-duplicate | 0.035937 | 0.109812 | 0.000133 | 0.171574 | b_make.at source.cte.duplicate |
| entities-overlap | 0.035618 | 0.109052 | 0.000138 | 0.171389 | b_make.at source.cte.duplicate |
| entities-fields-denied | 0.037679 | 0.104686 | 0.000137 | 0.171444 | b_make.at source.cte.meta-capability |
| entities-methods-denied | 0.037951 | 0.101621 | 0.000130 | 0.164353 | b_make.at source.cte.method-capability |
| entities-recovery | 0.038095 | 0.398380 | 0.002399 | 0.465785 | 211812 → b_make.at source.cte.ownership → 211812 |
| entities-root-not-imported | 0.038376 | 0.108501 | 0.000143 | 0.173599 | b_make.at source.cte.component |
| entities-duplicate-root | 0.039912 | 0.107685 | 0.000138 | 0.174252 | b_make.at source.cte.duplicate |
| entities-unmarked-root | 0.036054 | 0.108639 | 0.000137 | 0.169857 | b_make.at source.cte.component |
| entities-unmarked-link | 0.036210 | 0.108651 | 0.000139 | 0.169852 | b_make.at source.cte.component |
| entities-missing-owner | 0.038903 | 0.117145 | 0.000209 | 0.182537 | b_make.at source.cte.ownership |
| entities-two-owners | 0.047507 | 0.124244 | 0.000172 | 0.200637 | b_make.at source.cte.duplicate |
| entities-missing-local-field | 0.040330 | 0.111668 | 0.000144 | 0.179937 | b_make.at source.cte.component |
| entities-missing-method | 0.039941 | 0.115656 | 0.000128 | 0.185702 | b_make.at source.cte.component |
| entities-readonly-owner | 0.036197 | 0.109774 | 0.000145 | 0.172430 | b_make.at source.cte.method |
| entities-bad-signature | 0.038190 | 0.108661 | 0.000151 | 0.172255 | b_make.at source.cte.method |
| entities-out-of-scope | 0.036887 | 0.110199 | 0.000169 | 0.172541 | b_make.at source.cte.method |
| entities-method-field-clash | 0.038970 | 0.109821 | 0.000148 | 0.174528 | b_make.at source.cte.duplicate |
| entities-path-to-self | 0.039042 | 0.108683 | 0.000134 | 0.174496 | b_make.at source.cte.cycle |
| entities-member-clash | 0.038405 | 0.110700 | 0.000135 | 0.174516 | b_make.at source.cte.duplicate |
| entities-invalid-role | 0.036251 | 0.110683 | 0.000133 | 0.171928 | z_right.at source.cte.component |
| entities-invalid-mode | 0.038236 | 0.107440 | 0.000140 | 0.172206 | z_right.at source.cte.component |
| entities-invalid-priority | 0.039254 | 0.106002 | 0.000139 | 0.171469 | z_right.at source.cte.component |
| entities-duplicate-borrow | 0.036204 | 0.107231 | 0.000158 | 0.168843 | z_right.at source.cte.duplicate |
| entities-duplicate-policy | 0.036669 | 0.108175 | 0.000132 | 0.170287 | z_right.at source.cte.duplicate |
| entities-component-arity | 0.036698 | 0.100507 | 0.000148 | 0.162292 | z_right.at source.attribute-argument |
| entities-entity-arity | 0.036337 | 0.119869 | 0.000176 | 0.182285 | b_make.at source.attribute-argument |
| entities-non-string | 0.038677 | 0.092837 | 0.000131 | 0.157839 | b_make.at source.attribute-argument |
| entities-root-limit | 0.037087 | 0.091866 | 0.000138 | 0.155406 | b_make.at source.cte.budget |
| entities-bad-name | 0.036874 | 0.108371 | 0.000149 | 0.170733 | b_make.at source.cte.name |
| components-plain-method | 0.039838 | 0.058229 | 0.000654 | 0.127390 | 6 |
| components-plain-else | 0.040073 | 0.060624 | 0.000143 | 0.127376 | 7 |
| components-fallthrough | 0.039156 | 0.055980 | 0.000158 | 0.121934 | 7 |
| components-plain-nested | 0.037475 | 0.059755 | 0.000146 | 0.123994 | 42 |
| components-plain-loop | 0.037376 | 0.056093 | 0.000126 | 0.122081 | 42 |
| components-plain-loop-break | 0.038676 | 0.061282 | 0.000277 | 0.128257 | 12 |
| components-plain-loop-nested | 0.036655 | 0.056940 | 0.000139 | 0.120410 | 42 |
| components-break-bypasses-return | 0.039139 | 0.054065 | 0.000136 | 0.123586 | 42 |
| components-break-before-arms | 0.035542 | 0.056023 | 0.000139 | 0.117208 | 42 |
| components-break-inner | 0.036062 | 0.055220 | 0.000137 | 0.117263 | 42 |
| components-continue-only | 0.036325 | 0.054686 | 0.000130 | 0.116438 | 42 |
| components-script-return | 0.037063 | 0.053063 | 0.000131 | 0.116073 | None |
| components-script-fallthrough | 0.038387 | 0.053236 | 0.000130 | 0.116560 | None |
| components-explicit-dead | 0.037015 | 0.060359 | 0.000136 | 0.124082 | main.at verify.block-structure |
| components-sample | 0.035813 | 0.142980 | 0.002573 | 0.207256 | 1812 |
| components-order | 0.037258 | 0.409204 | 0.001610 | 0.473947 | 1812 → 1812 → 1812 |
| components-priority | 0.039938 | 0.140391 | 0.001368 | 0.209713 | 1321 |
| components-negative-zero | 0.036689 | 0.137064 | 0.002354 | 0.201787 | 1321 |
| components-early | 0.036969 | 0.269842 | 0.001853 | 0.337104 | 812 → 612 |
| components-early-last | 0.044225 | 0.160858 | 0.001357 | 0.240373 | 912 |
| components-both-branches | 0.036196 | 0.265248 | 0.001477 | 0.329325 | 812 → 1012 |
| components-inner | 0.035711 | 0.264581 | 0.001499 | 0.328236 | 1812 → 1012 |
| components-rebind | 0.040756 | 0.152203 | 0.001614 | 0.228665 | 2012 |
| components-component-local | 0.041217 | 0.144151 | 0.001657 | 0.214771 | 1812 |
| components-no-argument | 0.045820 | 0.146818 | 0.001681 | 0.229189 | 1812 |
| components-changed | 0.037630 | 0.414654 | 0.001589 | 0.481414 | 1812 → 2712 → 1812 |
| components-replace | 0.038425 | 0.138799 | 0.001412 | 0.204298 | 802 |
| components-higher | 0.036311 | 0.135526 | 0.001614 | 0.198753 | 901 |
| components-tie | 0.037190 | 0.103289 | 0.000128 | 0.166173 | a_join.at source.cte.ambiguous |
| components-value | 0.036372 | 0.144755 | 0.001344 | 0.208131 | 38 |
| components-value-else | 0.035972 | 0.261112 | 0.001545 | 0.324829 | 3 → 6 |
| components-specific | 0.038323 | 0.395025 | 0.001393 | 0.461971 | 6 |
| components-diamond | 0.036669 | 0.105825 | 0.000141 | 0.169424 | a_join.at source.cte.ambiguous |
| components-duplicate-path | 0.035716 | 0.110670 | 0.000130 | 0.172162 | a_join.at source.cte.ambiguous |
| components-support-cycle | 0.036617 | 0.105690 | 0.000130 | 0.169131 | a_join.at source.cte.cycle |
| components-replace-over-deps | 0.042412 | 0.153145 | 0.001411 | 0.223209 | 38 |
| components-lower-tie | 0.040254 | 0.137096 | 0.001424 | 0.205155 | 82 |
| components-loser-signature | 0.036373 | 0.100270 | 0.000132 | 0.162128 | a_join.at source.cte.method |
| components-two-aliases | 0.035915 | 0.101990 | 0.000150 | 0.164099 | a_join.at source.cte.duplicate |
| components-same-name | 0.037081 | 0.108268 | 0.000208 | 0.171810 | a_join.at source.cte.ambiguous |
| components-getter | 0.043720 | 0.140482 | 0.001904 | 0.212637 | 1812 |
| components-conflict | 0.036730 | 0.103806 | 0.000136 | 0.166303 | a_join.at source.cte.record |
| components-orphan | 0.038652 | 0.105402 | 0.000144 | 0.172871 | a_join.at source.cte.record |
| components-standalone | 0.043496 | 0.060946 | 0.000143 | 0.133546 | main.at source.attribute-position |
| components-private | 0.037653 | 0.118454 | 0.000147 | 0.184584 | a_join.at source.module-private |
| components-denied | 0.038744 | 0.389978 | 0.001689 | 0.457376 | 1812 → a_join.at source.cte.method-capability → 1812 |
| components-fields-denied | 0.037606 | 0.111750 | 0.000157 | 0.177721 | a_join.at source.cte.meta-capability |
| components-recovery | 0.039759 | 0.399300 | 0.001384 | 0.471825 | 1812 → a_join.at source.cte.ambiguous → 1812 |
| components-no-implicit | 0.039322 | 0.117777 | 0.000222 | 0.185293 | main.at source.undefined |
| components-component-round | 0.043140 | 0.253330 | 0.002758 | 0.338156 | 4 |
| components-eight | 0.056312 | 0.260064 | 0.002537 | 0.366098 | 1812 |
| components-fits | 0.066691 | 0.286367 | 0.001980 | 0.395071 | 12600 |
| components-over-budget | 0.061356 | 0.232755 | 0.000187 | 0.336086 | a_join.at source.cte.budget |
| components-full-depth | 0.060144 | 0.500309 | 0.002424 | 0.606008 | 4012 |
| components-no-import | 0.069054 | 0.267335 | 0.000183 | 0.387887 | a_join.at source.cte.component |
| components-duplicate | 0.066951 | 0.239656 | 0.000225 | 0.383365 | a_join.at source.cte.duplicate |
| components-nan | 0.058472 | 0.227384 | 0.000183 | 0.330727 | a_join.at source.cte.component |
| components-overflow | 0.072128 | 0.244440 | 0.000204 | 0.373868 | a_join.at source.cte.component |
| components-bad-mode | 0.058283 | 0.256594 | 0.000199 | 0.366964 | a_join.at source.cte.component |
| components-bad-dep | 0.058089 | 0.245087 | 0.000189 | 0.357771 | a_join.at source.cte.component |
| components-cycle | 0.068228 | 0.228696 | 0.000201 | 0.365462 | a_join.at source.cte.cycle |
| components-self-cycle | 0.058323 | 0.225962 | 0.000235 | 0.331895 | a_join.at source.cte.cycle |
| components-only-support | 0.056864 | 0.219278 | 0.000190 | 0.322395 | a_join.at source.cte.component |
| components-two-replacements | 0.056996 | 0.236226 | 0.000181 | 0.342667 | a_join.at source.cte.ambiguous |
| components-missing-method | 0.058837 | 0.203961 | 0.000181 | 0.311726 | a_join.at source.cte.method |
| components-name | 0.074090 | 0.244792 | 0.000180 | 0.379216 | a_join.at source.cte.name |
| components-field-clash | 0.062356 | 0.211351 | 0.000188 | 0.328830 | a_join.at source.cte.duplicate |
| components-arity | 0.054840 | 0.182375 | 0.000179 | 0.279174 | a_join.at source.attribute-argument |
| components-non-string | 0.064355 | 0.205532 | 0.000191 | 0.312471 | a_join.at source.attribute-argument |
| components-too-many | 0.056239 | 0.222675 | 0.000194 | 0.333077 | a_join.at source.cte.budget |
| components-edge-budget | 0.056336 | 0.248325 | 0.000175 | 0.346758 | a_join.at source.cte.budget |
| components-readonly-layout | 0.081679 | 0.278486 | 0.000188 | 0.411054 | a_join.at source.cte.method |
| components-wrong-layout | 0.064283 | 0.250284 | 0.000206 | 0.364674 | a_join.at source.cte.method |
| components-no-layout | 0.062639 | 0.238718 | 0.000245 | 0.366292 | a_join.at source.cte.method |
| components-arity-mismatch | 0.092930 | 0.316873 | 0.000212 | 0.470209 | a_join.at source.cte.method |
| components-local-leak | 0.056203 | 0.227172 | 0.000179 | 0.343236 | a_join.at source.cte.method |
| components-mutating-let | 0.064377 | 0.235615 | 0.000182 | 0.353010 | a_join.at source.cte.method |
| components-free-call | 0.069995 | 0.221498 | 0.000188 | 0.335949 | a_join.at source.cte.method |
| components-loop | 0.046964 | 0.128742 | 0.000140 | 0.208357 | a_join.at source.cte.method |
| components-branch-leak | 0.041657 | 0.111888 | 0.000142 | 0.182618 | a_join.at source.cte.method |
| components-bad-return | 0.048780 | 0.111528 | 0.000246 | 0.189540 | a_join.at source.cte.method |
| components-over-depth | 0.040367 | 0.103266 | 0.000135 | 0.173991 | a_join.at source.cte.budget |
| bodies-sample | 0.041494 | 0.158650 | 0.002916 | 0.229638 | 209 |
| bodies-reverse | 0.035367 | 0.138738 | 0.002556 | 0.203634 | 159 |
| bodies-changed | 0.038086 | 0.376550 | 0.001894 | 0.441920 | 209 → 89 → 209 |
| bodies-renamed | 0.035656 | 0.136629 | 0.001683 | 0.200450 | 209 |
| bodies-single | 0.035556 | 0.062690 | 0.000130 | 0.124348 | 148 |
| bodies-select | 0.036675 | 0.074944 | 0.000171 | 0.137289 | 34 |
| bodies-nested | 0.035342 | 0.060561 | 0.000210 | 0.121877 | 34 |
| bodies-local | 0.035942 | 0.066020 | 0.000143 | 0.127505 | 714 |
| bodies-view | 0.034716 | 0.058729 | 0.000157 | 0.119318 | 57 |
| bodies-readonly | 0.035436 | 0.053104 | 0.000133 | 0.115287 | main.at source.undefined |
| bodies-immutable | 0.039208 | 0.057673 | 0.000138 | 0.122464 | main.at verify.immutable-write |
| bodies-wrong-value | 0.034905 | 0.169559 | 0.000141 | 0.230457 | main.at verify.type-mismatch → 4 → main.at verify.type-mismatch |
| bodies-no-setters | 0.038827 | 0.052995 | 0.000123 | 0.118430 | main.at source.undefined |
| bodies-setter-only | 0.039065 | 0.058600 | 0.000153 | 0.123875 | 148 |
| bodies-no-body | 0.037101 | 0.098627 | 0.000123 | 0.161178 | main.at source.undefined |
| bodies-no-fields | 0.035156 | 0.053125 | 0.000134 | 0.114144 | main.at source.cte.meta-capability |
| bodies-denied | 0.034353 | 0.054831 | 0.000142 | 0.115800 | main.at source.cte.method-capability |
| bodies-restore | 0.038697 | 0.401588 | 0.002506 | 0.468746 | 209 → a_output.at source.cte.method-capability → 209 |
| bodies-retry | 0.037151 | 0.255575 | 0.001580 | 0.320942 | z_counter.at source.cte.method → 209 |
| bodies-bad-signature | 0.035149 | 0.096026 | 0.000135 | 0.156988 | z_counter.at source.cte.method |
| bodies-mixed | 0.037532 | 0.054220 | 0.000133 | 0.117237 | main.at source.cte.method |
| bodies-readonly-input | 0.037531 | 0.055359 | 0.000132 | 0.119336 | main.at source.cte.method |
| bodies-depth | 0.043570 | 0.070131 | 0.000184 | 0.139745 | 37 |
| bodies-local-missing | 0.036463 | 0.054847 | 0.000210 | 0.117173 | main.at source.cte.method |
| bodies-eight | 0.035805 | 0.067789 | 0.000161 | 0.130051 | 3805 |
| bodies-arg-alias | 0.036052 | 0.058657 | 0.000156 | 0.119980 | 57 |
| bodies-view-no-arg | 0.034300 | 0.058547 | 0.000138 | 0.119015 | 53 |
| bodies-boolean | 0.034769 | 0.058852 | 0.000142 | 0.120485 | 8 |
| bodies-setter-denied | 0.037352 | 0.054063 | 0.000134 | 0.117898 | main.at source.cte.meta-capability |
| bodies-setter-import-readonly | 0.040272 | 0.158476 | 0.000205 | 0.246175 | main.at source.undefined |
| bodies-literal | 0.058445 | 0.093451 | 0.000211 | 0.204929 | main.at source.cte.name |
| bodies-missing | 0.068940 | 0.118965 | 0.000209 | 0.248397 | main.at source.cte.method |
| bodies-repeat | 0.059205 | 0.093699 | 0.000171 | 0.203798 | main.at source.cte.duplicate |
| bodies-competing | 0.061871 | 0.105934 | 0.000202 | 0.213005 | main.at source.cte.method |
| bodies-field-clash | 0.063416 | 0.101910 | 0.000170 | 0.219188 | main.at source.cte.duplicate |
| bodies-wrong-argument | 0.055072 | 0.103715 | 0.000193 | 0.215731 | main.at source.attribute-argument |
| bodies-empty-list | 0.055549 | 0.154731 | 0.000187 | 0.260736 | main.at source.attribute-argument |
| bodies-too-many | 0.054356 | 0.117785 | 0.000197 | 0.218145 | main.at source.cte.budget |
| bodies-over-depth | 0.058193 | 0.076181 | 0.000231 | 0.175727 | main.at source.cte.budget |
| bodies-call | 0.042809 | 0.065726 | 0.000242 | 0.142273 | main.at source.cte.method |
| bodies-control | 0.043060 | 0.067949 | 0.000246 | 0.144105 | main.at source.cte.method |
| bodies-two-args | 0.056164 | 0.061508 | 0.000229 | 0.154552 | main.at source.cte.method |
| bodies-orphan | 0.039671 | 0.066615 | 0.000138 | 0.138013 | main.at source.cte.record |
| bodies-foreign | 0.046759 | 0.057779 | 0.000208 | 0.135536 | main.at source.cte.method |
| bodies-setter-name | 0.042456 | 0.079817 | 0.000219 | 0.155017 | main.at source.cte.name |
| bodies-setter-arity | 0.053691 | 0.070185 | 0.000270 | 0.165529 | main.at source.attribute-argument |
| bodies-setter-field | 0.041717 | 0.058175 | 0.000234 | 0.131663 | main.at source.cte.duplicate |
| bodies-setter-getter | 0.037496 | 0.065583 | 0.000242 | 0.132266 | main.at source.cte.duplicate |
| bodies-setter-same | 0.043435 | 0.055166 | 0.000147 | 0.129899 | main.at source.cte.duplicate |
| bodies-missing-import-method | 0.038319 | 0.098734 | 0.000152 | 0.166867 | a_output.at source.cte.method |
| bodies-setter-method | 0.037011 | 0.099235 | 0.000138 | 0.163425 | a_output.at source.cte.duplicate |
| bodies-getter-method | 0.038522 | 0.101141 | 0.000152 | 0.166889 | a_output.at source.cte.duplicate |
| bodies-setter-import | 0.039361 | 0.097507 | 0.000132 | 0.174980 | a_output.at source.cte.duplicate |
| methods-sample | 0.034523 | 0.159633 | 0.001570 | 0.222845 | 227 |
| methods-single | 0.033734 | 0.067799 | 0.000131 | 0.127768 | 1482 |
| methods-values | 0.034255 | 0.148329 | 0.001384 | 0.211476 | 291 |
| methods-rename | 0.038111 | 0.152554 | 0.002521 | 0.221014 | 227 |
| methods-nested | 0.036310 | 0.130458 | 0.002079 | 0.195533 | 43 |
| methods-three | 0.035506 | 0.159459 | 0.001571 | 0.222999 | 272 |
| methods-changed | 0.035321 | 0.500643 | 0.002884 | 0.564584 | 2 → 2 → 3 → 2 |
| methods-meta-only | 0.037035 | 0.147636 | 0.002254 | 0.214516 | 227 |
| methods-plain | 0.036397 | 0.121059 | 0.000948 | 0.184506 | 31 |
| methods-alias | 0.034508 | 0.140472 | 0.001373 | 0.202653 | 227 |
| methods-private | 0.036096 | 0.094850 | 0.000132 | 0.156287 | a_wire.at source.module-private |
| methods-private-output | 0.035881 | 0.102158 | 0.000150 | 0.163726 | main.at source.module-private |
| methods-revoked | 0.036147 | 0.358125 | 0.001413 | 0.422340 | 227 → a_wire.at source.cte.meta-capability → 227 |
| methods-no-meta | 0.033992 | 0.052520 | 0.000135 | 0.112921 | main.at source.cte.meta-capability |
| methods-cycle | 0.032978 | 0.093623 | 0.000138 | 0.151882 | a_rule.at source.cte.cycle |
| methods-ninth | 0.034571 | 0.094082 | 0.000133 | 0.154065 | a_wire.at source.cte.budget |
| methods-readonly | 0.033123 | 0.094291 | 0.000134 | 0.152169 | main.at source.immutable-field |
| methods-unknown | 0.033185 | 0.360834 | 0.000573 | 0.419712 | main.at source.undefined |
| methods-wrong-type | 0.036963 | 0.126147 | 0.000568 | 0.194511 | main.at source.type-mismatch |
| methods-orphan | 0.035882 | 0.058251 | 0.000137 | 0.120695 | main.at source.cte.record |
| methods-standalone | 0.036645 | 0.062823 | 0.000138 | 0.125934 | main.at source.attribute-position |
| methods-no-getters | 0.034396 | 0.122016 | 0.000617 | 0.181580 | main.at source.undefined |
| methods-recovery | 0.033356 | 0.240234 | 0.001297 | 0.300246 | a_wire.at source.cte.record → 227 |
| methods-missing | 0.034237 | 0.095548 | 0.000139 | 0.156127 | a_wire.at source.module-symbol |
| methods-nonempty | 0.034682 | 0.095559 | 0.000138 | 0.156209 | a_wire.at source.cte.record |
| methods-duplicate | 0.033400 | 0.094334 | 0.000138 | 0.152677 | a_wire.at source.cte.duplicate |
| methods-same-method | 0.034075 | 0.094831 | 0.000133 | 0.154205 | a_wire.at source.cte.duplicate |
| methods-field-method | 0.035107 | 0.097539 | 0.000213 | 0.158524 | a_wire.at source.cte.duplicate |
| methods-keyword | 0.034271 | 0.096212 | 0.000141 | 0.157228 | a_wire.at source.cte.name |
| methods-bad-field | 0.035287 | 0.098349 | 0.000129 | 0.158899 | a_wire.at source.cte.name |
| methods-rule-type | 0.033792 | 0.088550 | 0.000141 | 0.147251 | a_wire.at source.attribute-argument |
| methods-getter-arity | 0.034002 | 0.089765 | 0.000135 | 0.148940 | a_wire.at source.attribute-argument |
| methods-two-rules | 0.033764 | 0.096714 | 0.000137 | 0.155347 | a_wire.at source.cte.duplicate |
| records-sample | 0.036562 | 0.092177 | 0.000966 | 0.156149 | 217 |
| records-three | 0.034472 | 0.059683 | 0.000142 | 0.119632 | 29 |
| records-order | 0.037095 | 0.086280 | 0.000922 | 0.149457 | 20 |
| records-rename | 0.036692 | 0.100916 | 0.002205 | 0.168516 | 20 |
| records-add | 0.035765 | 0.086615 | 0.000953 | 0.149978 | 31 |
| records-remove | 0.037359 | 0.088487 | 0.000910 | 0.151104 | 10 |
| records-changed | 0.032888 | 0.303709 | 0.001289 | 0.362398 | 21 → 20 → 31 → 10 |
| records-new-names | 0.033562 | 0.088804 | 0.001180 | 0.148983 | 217 |
| records-no-meta | 0.033237 | 0.049680 | 0.000133 | 0.107416 | main.at source.cte.meta-capability |
| records-revoked | 0.036173 | 0.213608 | 0.001879 | 0.277238 | 217 → main.at source.cte.meta-capability → 217 |
| records-no-scalar | 0.036655 | 0.057901 | 0.000135 | 0.119612 | main.at source.cte.capability |
| records-recovery | 0.035850 | 0.146241 | 0.001013 | 0.209637 | main.at source.cte.duplicate → 217 |
| records-wrong-type | 0.036726 | 0.087816 | 0.001077 | 0.151935 | main.at source.type-mismatch |
| records-unknown | 0.034227 | 0.104477 | 0.001265 | 0.164682 | main.at source.undefined |
| records-readonly | 0.035965 | 0.050596 | 0.000136 | 0.111230 | main.at source.immutable-field |
| records-eight | 0.033853 | 0.059278 | 0.000132 | 0.118800 | 13 |
| records-plain | 0.034711 | 0.061006 | 0.000221 | 0.121660 | 1 |
| records-nested | 0.035195 | 0.084817 | 0.000596 | 0.145865 | 218 |
| records-empty-input | 0.034992 | 0.077876 | 0.000564 | 0.137694 | 0 |
| records-position | 0.033659 | 0.048688 | 0.000135 | 0.108626 | main.at source.attribute-position |
| records-duplicate-rule | 0.037170 | 0.062195 | 0.000140 | 0.124105 | main.at source.attribute-duplicate |
| records-generic | 0.034202 | 0.050325 | 0.000142 | 0.109851 | main.at source.cte.record |
| records-generic-shadow | 0.032576 | 0.048573 | 0.000133 | 0.105190 | main.at source.cte.record |
| records-alias | 0.034453 | 0.058007 | 0.000132 | 0.118506 | main.at source.cte.duplicate |
| records-type-clash | 0.038925 | 0.049390 | 0.000220 | 0.114723 | main.at source.cte.duplicate |
| records-late-clash | 0.035496 | 0.054251 | 0.000135 | 0.114830 | main.at source.cte.duplicate |
| records-field-clash | 0.040833 | 0.061283 | 0.000209 | 0.128225 | main.at source.cte.duplicate |
| records-odd | 0.033283 | 0.052051 | 0.000310 | 0.112478 | main.at source.attribute-argument |
| records-named | 0.040809 | 0.050303 | 0.000166 | 0.123434 | main.at source.attribute-argument |
| records-non-string | 0.036708 | 0.049227 | 0.000209 | 0.113746 | main.at source.attribute-argument |
| records-empty | 0.035913 | 0.051105 | 0.000127 | 0.114934 | main.at source.cte.name |
| records-empty-record | 0.034906 | 0.051475 | 0.000208 | 0.112250 | main.at source.cte.name |
| records-bad-tag | 0.035109 | 0.051610 | 0.000208 | 0.113344 | main.at source.cte.name |
| records-keyword | 0.036038 | 0.051774 | 0.000218 | 0.115378 | main.at source.cte.name |
| records-invalid | 0.044043 | 0.060049 | 0.000241 | 0.132484 | main.at source.cte.name |
| records-long | 0.037863 | 0.067687 | 0.000315 | 0.141468 | main.at source.cte.budget |
| records-too-many | 0.039891 | 0.066193 | 0.000238 | 0.140341 | main.at source.cte.budget |
| probe-reading | 0.046437 | 0.107659 | 0.001362 | 0.184701 | 121 |
| probe-alternate | 0.041159 | 0.100670 | 0.001849 | 0.173960 | 210 |
| probe-rename | 0.037412 | 0.087519 | 0.000947 | 0.149445 | 120 |
| probe-add-field | 0.034455 | 0.087911 | 0.000931 | 0.146495 | 131 |
| probe-unselected | 0.033919 | 0.091112 | 0.001000 | 0.149172 | 121 |
| probe-runtime | 0.036593 | 0.058671 | 0.000143 | 0.118613 | 121 |
| probe-warm | 0.033910 | 0.154395 | 0.001119 | 0.212475 | 121 → 121 |
| probe-changed | 0.034076 | 0.245657 | 0.001123 | 0.305180 | 121 → 120 → 131 |
| probe-generic | 0.034302 | 0.089655 | 0.001048 | 0.147863 | 1021 |
| probe-generic-warm | 0.034370 | 0.153811 | 0.001226 | 0.212432 | 1021 → 1021 |
| probe-generic-rename | 0.036591 | 0.090756 | 0.001026 | 0.151490 | 1020 |
| probe-functions | 0.034739 | 0.057105 | 0.000138 | 0.116311 | 37 |
| probe-missing | 0.034085 | 0.057987 | 0.000137 | 0.115557 | main.at source.undefined |
| probe-duplicate | 0.034823 | 0.052751 | 0.000159 | 0.110374 | main.at source.duplicate |
| probe-no-meta | 0.035950 | 0.079734 | 0.000601 | 0.140290 | main.at source.cte.meta-capability |
| probe-no-scalar | 0.035290 | 0.055962 | 0.000145 | 0.116118 | main.at source.cte.capability |
| probe-unknown-type | 0.038475 | 0.321582 | 0.001207 | 0.389795 | main.at cte.meta/unknown-type |
| probe-bad-result | 0.037554 | 0.100430 | 0.001059 | 0.164356 | main.at source.type-mismatch |
| probe-recovery | 0.036528 | 0.174882 | 0.001070 | 0.239294 | main.at source.type-mismatch → 121 |
| probe-revoked | 0.037747 | 0.219567 | 0.000998 | 0.284205 | 121 → main.at source.cte.meta-capability → 121 |
| probe-local-query | 0.035986 | 0.084057 | 0.000574 | 0.144729 | 102 |

16:09:23 重查 cargo t ace-source ace-comptime --select-only，耗时 0.140603。变动在语法标注、包绑定和类型展开。完整受影响组由 cargo t 对应的固定驱动运行。

- python -B scripts/fixed-tests.py ace-source ace-comptime --prepare-only --debug-tools --out "$s/prep4"。外层 31.224891，驱动 30.942437。prep4/prepared.json SHA-256 495a2c6ad3c30194b9b444f88d3d526f7cede75ba22e445bcaeacc3e52a11a38。
- python -B scripts/fixed-tests.py ace-source ace-comptime --run-prepared "$s/prep4/prepared.json" --out "$s/run4" --timings。外层 33.779728，驱动 33.021524。run4/results.json SHA-256 5d128441d982d480509d89d59d174ea69d81aecf8a3a6e0b4f834b8d8bc81f18。源码状态一致，debug_tools、gate_passed 和子进程核验通过。gates.py 在 0.031836 内核对 1645 个成功事件。已选未执行 0。nextest 跳过含配置筛除与显式忽略，不叠加、不计成功。未另计的准备与清理包含在外层。
- ace-source 通过 1503/1503。制备归档 11.413324，发现 0.614691，执行 12.686889，组计 13.335997。nextest 跳过 1。显式忽略项为 link::tests::run_exe_60s_deadline_bounds_descendant_pipe_hold。
- ace-comptime 通过 142/142。制备归档 4.949105，发现 1.964609，执行 17.665055，组计 19.644043。nextest 跳过 19。显式忽略项为 cte_resources_tests::resources_revision_cost_probe、cte_resources_tests::resources_short_cost_probe。

16:09:47 运行 python -B native4.py native4，核对归档中 ace-core lib 二进制与实测程序 SHA-256 51d2081414199f48e1c185851ff710fc24f300a9ebef7eee9162297321c62e3a。列名 0.007077，含归档核对、列名和逐项 --exact --nocapture 合计 0.830624。下列 7 个新增原生测试均已计入固定组通过数。

| 原生用例 | 外层秒 | 结果 |
| --- | ---: | --- |
| cycle_through_an_implicit_base_is_diagnosed_at_the_entity | 0.088536 | 通过 |
| entity_and_following_projections_share_one_round_limit | 0.105173 | 通过 |
| implicit_base_and_diamond_publish_one_slot_per_owner_and_all_method_origins | 0.086793 | 通过 |
| implicit_bases_cannot_cross_package_boundaries | 0.093532 | 通过 |
| ownership_fails_before_emitting_accessors_or_partial_methods | 0.099401 | 通过 |
| same_simple_name_in_two_modules_keeps_distinct_identities_and_stable_indices | 0.087919 | 通过 |
| support_vertices_count_toward_the_reachable_limit | 0.110640 | 通过 |

#### T-05 · V05 · AC-04

SD-01 与 SD-02 见 auto-lang 9d039fc95b70a17467a869279b79db2f34a75e97。相对实测 1fdf128fdcf278ce6010f2f0fe0b45cb87ab9d35 仅 docs/specs/ace-migration/m2-metaprogramming.md 有改动。16:11:07 使用 worker4 重新执行三文件规范示例，返回 71、两次调用，内部 0.137457，外层 0.193068。SD-03、路线、README、对照和实测见 Autustry 11589c12ebdf7e20d9b55710d4b7b2947b9b41b1。未修改 AGE、WindRest、共享 rust/ 或 specs.json，未运行图形回归及全仓周期性批次。

verify.py 核实依赖、分支、批准快照、git diff --check、文档和 Python 语法、两仓未落地合并预览。应用预览树 aea688d9e541e069354f7dcb3475ae313a167a82，核验耗时 0.998702。计划在共享 main。合并预览覆盖 59 份 Markdown、540 条相对链接和 34 个 Python 文件，无错误。交付时须处理 013 至 015 依赖并复核实际合入结果。

stage: work · outcome: execution_done · next: review。T-01 至 T-05 和 AC-01 至 AC-03 的实施验证完成，AC-04 交独立终审。

#### T-05 · 命名规则复核与勘误

独立审查 65eea39 时发现 SD-02 名称预算的说明范围不清。暂停评审后使用 worker4 复现，names.py 含启动 1.395036。128 字节的原名方法、显式策略名和实体字段均返回 4，耗时 0.206148、0.154969、0.205472。129 字节的原名方法返回 4，0.217777。129 字节的显式策略名和实体字段分别在 ct_component 和 ct_entity 报 source.cte.budget，零调用，0.236821、0.228038。行为符合 §5 按原名发现与标注有界的要求。

stage: work · outcome: execution_done · next: review。auto-lang 规范候选更新为 1395e53b930e71b9bee890b41b3b1552b8db2abb，仅澄清标注、模板名称与普通源方法名的边界。verify.py 用时 1.469069，确认相对于实测 1fdf128fdcf278ce6010f2f0fe0b45cb87ab9d35 仅规范文件变动，未改应用候选、实现、测试或验收。复用上述实测与完整回归。

### 2026-12-29 · stage: review · PLAN-016 r1

review_scope: final · outcome: pass · next: merge。批准 1160299d4cb9ebbdf91fc17bbe37f71b372cc56a，执行交接 9ed07d1f51431b1ff57cf1a78344e5f5b8a000b5。独立终审见 plan-016-cte-entities 分支 docs/reviews/016-cte-entities.md，仅复审文档提交 059166f54c293e5136fd3b3cb6cd8c348f9eeed1。Autustry 候选 11589c12ebdf7e20d9b55710d4b7b2947b9b41b1。auto-lang 候选 1395e53b930e71b9bee890b41b3b1552b8db2abb，相对实测 1fdf128fdcf278ce6010f2f0fe0b45cb87ab9d35 仅补充规范。AC-01 至 AC-04 通过，SD-01 与 SD-02 属于 auto-lang，SD-03 属于 Autustry。

本轮验证普通 Auto AV 中的组件发现、共享字段归属、多方法合成、构造与跨文件派生。保留 013 至 016 开发分支。T-07 尚未执行，交付时先处理依赖，再核对两仓合并结果、固定组并集和实际消费入口。

### 2026-12-29 · stage: merge · PLAN-016 r1

prepared · 批准方案核对通过。终审 Git 对象 ee69b20577db0db32833976f8f31c3d849722f4c。受审候选 11589c12ebdf7e20d9b55710d4b7b2947b9b41b1 在主线对应 19c67e31df7c4dc0d36e1e19b11d174485ec513e。三组固定测试共通过 1664 项，原有忽略 3 项，已选未执行 0 项。统一准备 159.553019 秒，运行 86.001883 秒。复核 018 的 AV、账本、规模和帧共 455 项冻结记录，输入摘要一致。

landed · auto-lang master d2edf85323913168efc50c0d0030e7cccfed6488 → 1395e53b930e71b9bee890b41b3b1552b8db2abb。Autustry main 快进 3685e91b111290401cbdc6cfdf202e6aec7b3afa → 216d00fc45e1beccb61839df1a4a2e991412178b。range-diff 等价，e303ba5c17 → e5f0c060c2，0db82bb3dd → d385b5cba1，11589c12eb → 19c67e31df，059166f54c → 216d00fc45。

canonical_verified · 交付树 7c44d5279bd452df7dd4f9280b11b95f92871f26 与预览一致。规范对象、实际执行清单和限制见[联合核验](../../reports/013-020-integration.md)。

archived · 7/7，见[交付报告](../../reports/016-cte-entities.md)及[独立终审](../../reviews/016-cte-entities.md)。

cleaned · 归档提交 5af833658e5ca5fb79ea80dfc00c3aa0010e34ae。两仓各一棵开发树及对应分支已移除。登记目录 autustry-cte 下的 804 个文件已清理，共 309828850 字节。位置、祖先、状态及 wt-guard 均已验证。登记表已刷新。跨计划清理合计与批次检查见[联合核验](../../reports/013-020-integration.md)。

## 10. 待澄清事项

无阻断。AGE、图形回归和其他后端未纳入此通用编译器计划。
