---
plan_id: PLAN-013
status: archived
delivered: true
feature_name: cte-methods
author: [codex]
created_at: 2026-12-29
updated_at: 2026-12-29
plan_revision: 1
current_step: 7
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

- Autustry main 12b0260。[首版对应](../../designs/autustry-game.md#首版对应与后续重构)、[近期顺序](../../roadmaps/autustry.md#近期顺序)、[Java 处理器](../../reports/java-compile-time.md)、[012 交付](../../reports/012-cte-records.md)、[记录生成](../../reports/cte-records.md)。原规则只生成字段，包入口尚不接受。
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

- [x] T-01 work · V01，AC-01，核实 Java 机制与原入口，保留正反例。
- [x] T-02 work · 依赖 T-01，在 auto-lang 投影与展开端实现 SD-01 和原生测试，V02，AC-01、AC-03。
- [x] T-03 work · 依赖 T-01、T-02，扩展包绑定及多轮生成，实现 SD-02，V03，AC-02、AC-03。
- [x] T-04 work · 依赖 T-02、T-03，在 examples/cte、tests/cte 落实并执行 V02 至 V04，AC-01 至 AC-03。
- [x] T-05 work · 同步 SD-01 至 SD-03 和研究、路线，V05，AC-04。
- [x] T-06 review · 独立验证两仓候选及 V01 至 V05。
- [x] T-07 merge · 后续获授权合入、报告、归档、清理。

## 9. 复审记录

2026-12-29 · stage: new · PLAN-013 r1 · outcome: pass · next: work。以首个计划提交的 §1 至 §8 为批准快照。

### 2026-12-29 · stage: work · PLAN-013 r1

批准 e6a97eebe0bc81634532ce52988efd8feed8677d。Autustry 源基线 12b0260，候选 ea63f76d22e87c2473c5d06733093d6bb22204c3。auto-lang 基线 e812b0f32bf853cfad8e2c18517d60a70197bb48，候选 23112279a9820bd99f5f4ad8c9a4b8cce2344b32。专属树、分支与证据根见 §8。时间为 2026-12-29 +08:00，单位秒。用户允许隔离并行，各次预建、原生与 AV 探针、固定回归前在 occ-*.json 记录机器级占用，另有 cargo、rustc 和 Python，未操作其他任务，排队等待 0 秒。

#### T-01 · V01 · AC-01

13:25:41 至 13:27:03 只读调研。741f67495b4a37ec6c6f7f0abddae00b350ec769 的 docs/reports/java-method-rounds.md，SHA-256 6ae9505f8b6debe350d7b042a5c3e940a7672e06d4363ac694ca16a53a5ebeb0。对本地 40da0047a1 的 BaseProcessor、EntityProcess 和 LoadRegionProcessor 以 git show 比对工作树及关键行共 27 项，外层 0.133448，内部 0.088334。15 条链接与表格检查 0.107081。只读检查未编译 Java，三阶段为静态控制流，未计量 javac 回调数。

Windows x64、CPython 3.14.2、rustc 和 cargo 1.98.0。Cargo.lock 摘要 95D3482696657D4B1765097B9ACDE232ACB82606BAC400C739F704A893D90CF1。语言树 cargo build --offline --locked -p ace-av --bin av-worker -j 4，预建耗时 69.018777。baseline.json，worker 摘要 db4c4a7094b4614d5336eaa4580a850e0d11664078fc86c34b8df3ed481ed6f5。13:26:40 以 python -B front.py 调用现有 worker，临时目录从创建至清理共 0.580642。initial.log 旧 records 得 217，普通两文件 Pair 读 key 得 5。一个整数的 Temp 使用 ct_fields 和 ct_getters 后尝试调用，main.at 的 ct_getters 在 41–51 字节 bind/source.attribute-unknown。三文件在 a_wire.at 的 ct_from 同样拒绝，37–44。

#### T-02、T-03 · V02、V03 · AC-01 至 AC-03

7d8ace53cb 生成只读方法体。f9e314da36 投影参数和入口，4a746d638c 登记本地记录及导入规则。7fe70d2401 分阶段绑定包、输出记录和方法来源。382b382256 修正显式别名并拒绝仅在 provider 层出现的规则。23112279a9 包入口测试。原生与 AV 入口分开核验，未引入文本拼接、编译期 Java 调用或新运行时指令。

- 探索构建 local 55.471446，pkg1 39.558439，构建末尾的开发状态记录于对应 JSON，均不作为最终验证。localprobe.log 单文件 5 且调用 1 次，包导入 ReadingRow 时尚报 source.module-symbol。接入绑定后 try1 的九项均通过，最大 0.700454。bad.log 实测私有、缺失、循环、第九轮、方法冲突和错误使用。
- 同样的三文件例，将 a_wire 的 Input 别名换为 Iter 并同步 main 的输出名，首次在 a_wire.at 36–43 处误报 source.cte.record。原因为二次按文字查找使内建名优先。改用已校验导入的符号，methods-alias 得 227 和 4 次调用。没有修改原判断门槛。
- 最终一次显式预建 dev1 用时 36.197887。current/av-worker.exe SHA-256 c073c95f0767c7b7427e411687c925976fc4640ee5f9e6723921101d5593cec4。开发、测试、runtime-dev 均无发布构建。专属树内 target 复用已有依赖，禁用 RUSTC_WRAPPER，调试信息为 0。受 D 盘剩余空间、两份测试归档和工具副本约束，沿用 012 的关闭 rustc 增量文件配置，保留 Cargo 构建复用。

#### T-04 · V02 至 V04 · 独立 AV

a899b7e、d1e7c6e、a69e226。以 python -B tests/cte/脚本.py --worker <预建程序> --case <表中去掉脚本前缀的名称> 逐例启动。methods 为新增，records 与 probe 为兼容对照。共用 send 仅在传入 files 时附加 project，单文件请求不变。每次请求启用独立的 case-serve 进程，核对请求身份、返回类型和值或拒绝阶段、代码、路径、源位置，核对执行、缓存、运行调用次数和项目内容摘要。临时缓存仅同例复用，无隐式工具构建。

all1 91/91，最大 0.616921。同步说明文档后在最终提交重跑，13:37:34 开始，final/suite.json 摘要 02bd43aae165c6bd3ef74e868b86dedad7ca17dff13a1fc5c1ea11b6fb180f4d。探针与样例文件摘要同前。33 个新增用例 39 请求，共 7.089792 秒，最大 0.606939。37 个 records 共 43 请求，累计 6.586755，最大 0.451588。21 个 probe 共 28 请求，累计 5.115265，最大 0.397680。下表的外层含 Python 启停和清理。拒绝是预期断言，多次请求按顺序列出值。

| 用例 | 准备 | 请求与断言 | 清理 | 外层 | 返回值或指定诊断 |
| --- | ---: | ---: | ---: | ---: | --- |
| methods-sample | 0.035954 | 0.170189 | 0.001637 | 0.235799 | 227 |
| methods-single | 0.043028 | 0.067135 | 0.000185 | 0.140915 | 1482 |
| methods-values | 0.043202 | 0.168648 | 0.001906 | 0.242336 | 291 |
| methods-rename | 0.042692 | 0.176562 | 0.001922 | 0.251095 | 227 |
| methods-nested | 0.042452 | 0.156882 | 0.001397 | 0.228715 | 43 |
| methods-three | 0.038876 | 0.153549 | 0.001799 | 0.221611 | 272 |
| methods-changed | 0.041870 | 0.533558 | 0.002796 | 0.606939 | 2 → 2 → 3 → 2 |
| methods-meta-only | 0.037869 | 0.150314 | 0.001626 | 0.217300 | 227 |
| methods-plain | 0.038378 | 0.129800 | 0.001127 | 0.197357 | 31 |
| methods-alias | 0.036721 | 0.148892 | 0.001698 | 0.214887 | 227 |
| methods-private | 0.036082 | 0.105095 | 0.000173 | 0.168664 | a_wire.at source.module-private |
| methods-private-output | 0.038488 | 0.104885 | 0.000152 | 0.171063 | main.at source.module-private |
| methods-revoked | 0.038356 | 0.385725 | 0.001612 | 0.456203 | 227 → a_wire.at source.cte.meta-capability → 227 |
| methods-no-meta | 0.035992 | 0.056862 | 0.000142 | 0.121697 | main.at source.cte.meta-capability |
| methods-cycle | 0.044269 | 0.101945 | 0.000151 | 0.179072 | a_rule.at source.cte.cycle |
| methods-ninth | 0.042555 | 0.102250 | 0.000140 | 0.179754 | a_wire.at source.cte.budget |
| methods-readonly | 0.038141 | 0.109019 | 0.000128 | 0.178696 | main.at source.immutable-field |
| methods-unknown | 0.036854 | 0.134654 | 0.000681 | 0.202077 | main.at source.undefined |
| methods-wrong-type | 0.037969 | 0.142128 | 0.000652 | 0.213535 | main.at source.type-mismatch |
| methods-orphan | 0.042891 | 0.059844 | 0.000202 | 0.137387 | main.at source.cte.record |
| methods-standalone | 0.037016 | 0.059968 | 0.000152 | 0.133495 | main.at source.attribute-position |
| methods-no-getters | 0.036390 | 0.131367 | 0.000690 | 0.201429 | main.at source.undefined |
| methods-recovery | 0.038676 | 0.260968 | 0.001345 | 0.330353 | a_wire.at source.cte.record → 227 |
| methods-missing | 0.037365 | 0.109101 | 0.000141 | 0.177061 | a_wire.at source.module-symbol |
| methods-nonempty | 0.040944 | 0.113106 | 0.000175 | 0.186278 | a_wire.at source.cte.record |
| methods-duplicate | 0.038784 | 0.129748 | 0.000159 | 0.201998 | a_wire.at source.cte.duplicate |
| methods-same-method | 0.036958 | 0.110840 | 0.000217 | 0.182662 | a_wire.at source.cte.duplicate |
| methods-field-method | 0.044151 | 0.115182 | 0.000137 | 0.196024 | a_wire.at source.cte.duplicate |
| methods-keyword | 0.047091 | 0.105176 | 0.000206 | 0.191897 | a_wire.at source.cte.name |
| methods-bad-field | 0.040318 | 0.123334 | 0.000166 | 0.197389 | a_wire.at source.cte.name |
| methods-rule-type | 0.035955 | 0.101506 | 0.000141 | 0.171334 | a_wire.at source.attribute-argument |
| methods-getter-arity | 0.040081 | 0.105884 | 0.000217 | 0.178158 | a_wire.at source.attribute-argument |
| methods-two-rules | 0.038996 | 0.106487 | 0.000149 | 0.176611 | a_wire.at source.cte.duplicate |
| records-sample | 0.036339 | 0.101615 | 0.000982 | 0.174763 | 217 |
| records-three | 0.036512 | 0.078959 | 0.000178 | 0.146371 | 29 |
| records-order | 0.037476 | 0.104198 | 0.001227 | 0.179591 | 20 |
| records-rename | 0.042234 | 0.106161 | 0.001082 | 0.192252 | 20 |
| records-add | 0.045877 | 0.106537 | 0.001380 | 0.199881 | 31 |
| records-remove | 0.052535 | 0.120447 | 0.000982 | 0.212243 | 10 |
| records-changed | 0.040298 | 0.375588 | 0.001222 | 0.451588 | 21 → 20 → 31 → 10 |
| records-new-names | 0.043290 | 0.113943 | 0.001154 | 0.196676 | 217 |
| records-no-meta | 0.042284 | 0.075497 | 0.000151 | 0.154155 | main.at source.cte.meta-capability |
| records-revoked | 0.039080 | 0.246259 | 0.001292 | 0.317902 | 217 → main.at source.cte.meta-capability → 217 |
| records-no-scalar | 0.038479 | 0.070175 | 0.000145 | 0.144392 | main.at source.cte.capability |
| records-recovery | 0.035422 | 0.178683 | 0.001017 | 0.246217 | main.at source.cte.duplicate → 217 |
| records-wrong-type | 0.035591 | 0.104506 | 0.001281 | 0.174422 | main.at source.type-mismatch |
| records-unknown | 0.036932 | 0.104705 | 0.001027 | 0.179045 | main.at source.undefined |
| records-readonly | 0.038916 | 0.068163 | 0.000148 | 0.136881 | main.at source.immutable-field |
| records-eight | 0.036182 | 0.084370 | 0.000152 | 0.165392 | 13 |
| records-plain | 0.036133 | 0.067884 | 0.000146 | 0.140184 | 1 |
| records-nested | 0.038310 | 0.105393 | 0.000593 | 0.181357 | 218 |
| records-empty-input | 0.039138 | 0.106600 | 0.000571 | 0.181346 | 0 |
| records-position | 0.039956 | 0.087986 | 0.000208 | 0.167556 | main.at source.attribute-position |
| records-duplicate-rule | 0.038037 | 0.071688 | 0.000171 | 0.143164 | main.at source.attribute-duplicate |
| records-generic | 0.036149 | 0.062154 | 0.000148 | 0.132325 | main.at source.cte.record |
| records-generic-shadow | 0.039400 | 0.062051 | 0.000179 | 0.142468 | main.at source.cte.record |
| records-alias | 0.036321 | 0.065980 | 0.000155 | 0.139682 | main.at source.cte.duplicate |
| records-type-clash | 0.037225 | 0.070396 | 0.000148 | 0.138857 | main.at source.cte.duplicate |
| records-late-clash | 0.036959 | 0.073222 | 0.000159 | 0.146073 | main.at source.cte.duplicate |
| records-field-clash | 0.036158 | 0.067166 | 0.000166 | 0.135121 | main.at source.cte.duplicate |
| records-odd | 0.034892 | 0.067747 | 0.000150 | 0.134907 | main.at source.attribute-argument |
| records-named | 0.036186 | 0.064309 | 0.000168 | 0.129928 | main.at source.attribute-argument |
| records-non-string | 0.039570 | 0.073711 | 0.000223 | 0.155513 | main.at source.attribute-argument |
| records-empty | 0.061754 | 0.081925 | 0.000173 | 0.177076 | main.at source.cte.name |
| records-empty-record | 0.048327 | 0.069354 | 0.000156 | 0.193394 | main.at source.cte.name |
| records-bad-tag | 0.058038 | 0.081643 | 0.000163 | 0.175430 | main.at source.cte.name |
| records-keyword | 0.056669 | 0.067007 | 0.000163 | 0.190433 | main.at source.cte.name |
| records-invalid | 0.041859 | 0.070859 | 0.000131 | 0.158914 | main.at source.cte.name |
| records-long | 0.042838 | 0.086715 | 0.000144 | 0.175085 | main.at source.cte.budget |
| records-too-many | 0.047474 | 0.072217 | 0.000155 | 0.176172 | main.at source.cte.budget |
| probe-reading | 0.059073 | 0.127748 | 0.001103 | 0.248566 | 121 |
| probe-alternate | 0.042699 | 0.122665 | 0.001391 | 0.208777 | 210 |
| probe-rename | 0.053558 | 0.113303 | 0.001036 | 0.220190 | 120 |
| probe-add-field | 0.037630 | 0.133850 | 0.000982 | 0.232737 | 131 |
| probe-unselected | 0.047782 | 0.120665 | 0.000979 | 0.223791 | 121 |
| probe-runtime | 0.061398 | 0.079370 | 0.000166 | 0.194553 | 121 |
| probe-warm | 0.052248 | 0.206270 | 0.001320 | 0.301804 | 121 → 121 |
| probe-changed | 0.040515 | 0.305003 | 0.001177 | 0.397680 | 121 → 120 → 131 |
| probe-generic | 0.044517 | 0.130560 | 0.001066 | 0.232943 | 1021 |
| probe-generic-warm | 0.051759 | 0.209506 | 0.001198 | 0.318913 | 1021 → 1021 |
| probe-generic-rename | 0.061595 | 0.125963 | 0.001406 | 0.255976 | 1020 |
| probe-functions | 0.060319 | 0.078411 | 0.000169 | 0.198714 | 37 |
| probe-missing | 0.037972 | 0.074704 | 0.000157 | 0.174947 | main.at source.undefined |
| probe-duplicate | 0.062613 | 0.078404 | 0.000183 | 0.186703 | main.at source.duplicate |
| probe-no-meta | 0.042588 | 0.126558 | 0.000641 | 0.218503 | main.at source.cte.meta-capability |
| probe-no-scalar | 0.038301 | 0.079315 | 0.000205 | 0.154022 | main.at source.cte.capability |
| probe-unknown-type | 0.040844 | 0.093624 | 0.000608 | 0.164494 | main.at cte.meta/unknown-type |
| probe-bad-result | 0.045292 | 0.123285 | 0.001429 | 0.215163 | main.at source.type-mismatch |
| probe-recovery | 0.067588 | 0.223765 | 0.001344 | 0.352065 | main.at source.type-mismatch → 121 |
| probe-revoked | 0.048155 | 0.285952 | 0.001013 | 0.394849 | 121 → main.at source.cte.meta-capability → 121 |
| probe-local-query | 0.046232 | 0.099456 | 0.000671 | 0.219873 | 102 |

#### T-04 · V04 固定组与工作树位置

先在 D 盘专属组执行 cargo t --list 和 cargo t ace-source ace-comptime --select-only。显式开发档构建脚本包装器 0.440167，列表 0.421065，选择 0.355208。wrapper-selection.log 仅为清单。涉及 ace-source-ast 和 ace-core，沿用完整固定组 ace-source 与 ace-comptime，AV 为未改动的消费端，由实际 AV 入口另验。固定脚本 scripts/fixed-tests.py 即 scripts/full-regression-driver 的转发目标。

- 第一次 prepare 运行 698.065461 秒。先完成两组归档，13:42 从第一份归档的 nextest 清单取 ace-core lib，逐项 --exact，新增 8 项通过，合计 0.778609。工具准备期间，D 盘空间骤降到约 200 MB。仅停止本计划 case-parent 的 Cargo 子进程，prepare 返回 2，没有执行该次固定组。缓存管理只对编译中间件做透明压缩。之前保留的 011 临时 target 内 460 个文件压缩前后逐项 SHA-256 相同，未删除或更改注册持有。
- 13:48 工作位置例外。Git 的跨盘 worktree move 被文件系统拒绝，改为保留两个已提交分支，确认干净状态、忽略目录仅为生成物及 wt-guard 无链接后，在 E:/autostack/.wt/autustry-013/ 重新登记同一对专树，分支、提交、相对布局不变。语言仓开发缓存复制 10.293480，重建专树登记及就位 9.766363。无其他开发文件改动。**当前两棵专树均在 E 盘**，证据目录仍在 §8 的 D 盘路径。后续复审、合入需按 git worktree list 和实际位置核验。未在仓库内创建链接。
- 新位置 13:49:48 重跑全部 91 例，累计 18.102558，最长 0.772552。relocated/suite.json 摘要 aa2c09bd66653c999ca68701be6f64fffc44236359e58f2987a72a57342bed76。compare.py 0.008469 逐条比对 110 次请求的输入、能力、源码身份、值、诊断、执行计数，全部一致。

- 第二次在 E 盘语言树使用 python -B scripts/fixed-tests.py ace-source ace-comptime --prepare-only --debug-tools --out <证据根>/prep2。外层 703.906760，驱动 703.347。再以相同脚本与组别 --run-prepared <证据根>/prep2/prepared.json --out <证据根>/run2 --timings，外层 36.102620，驱动 35.098。按原条件复用 Cargo 依赖缓存，重建归档和 13 项工具。准备与运行的源码状态一致、debug_tools 与 gate_passed 为真。prep2/prepared.json 摘要 6abeb67e9d487eaf06dec67dab0b7572a3c515e0067c62dfeb6db2cf1ae0c49c，run2/results.json 为 b4194f20ab124cc5729f4374f353a3abdc54db419551a7a592937581514a8241。
- ace-source 1473/1473，归档发现 1.053，执行 13.171，组总计 14.310。原有忽略项 run_exe_60s_deadline_bounds_descendant_pipe_hold。ace-comptime 142/142，归档发现 3.390，执行 17.298，组总计 20.704。原有忽略项 resources_revision_cost_probe 和 resources_short_cost_probe。后一组 nextest 按原始过滤口径显示 19 skipped。未执行与排除不计入 1615。组准备和收尾开销在总时长中。gates.py 逐一核对 1615 个 ok 事件、选中数、子项验证和摘要，0.042191。选中未运行 0，错误 0。
- 13:53:03 在 E 盘重编后，用 python -B native.py native2 读取 prep2 首份归档的 ace-core lib 项，与实际程序对比 SHA-256 0fe631da63ee737e02c9d539ca3ce7a49a8d9ecad41f9cece449fb93fda580fe。对 source::record_expansion::getters::tests 和 source::packages::binding::record_rounds::tests 逐项 --exact --nocapture。含清单、摘要、列名与八次子进程 1.055702。下表每项从启动到退出。固定组中也已确认八例均成功，不重复计数。

| 原生用例 | 外层秒 | 结果 |
| --- | ---: | --- |
| imported_outputs_keep_their_field_identity_and_get_local_method_origins | 0.129665 | 通过 |
| imported_round_counts_towards_the_eight_round_limit | 0.121273 | 通过 |
| package_authorization_does_not_grant_field_metadata | 0.068674 | 通过 |
| private_transform_cannot_reexport_a_public_input | 0.114595 | 通过 |
| duplicate_member_does_not_publish_partial_methods | 0.058532 | 通过 |
| empty_input_still_checks_the_getter_template | 0.060422 | 通过 |
| generated_views_read_the_corresponding_output_fields | 0.067643 | 通过 |
| rendered_names_do_not_replace_qualified_owner_or_return_types | 0.065010 | 通过 |

#### T-05 · V05 · AC-04

156e07d5df 在语言规范 docs/specs/ace-migration/m2-metaprogramming.md 更新 SD-01、SD-02。ea63f76 在上层设计和路线登记 SD-03 与实测范围。另附 README、输入与命令以及两份研究报告。未改 AGE、WindRest、语言仓主检出 rust/ 或 specs.json。无图形兼容性结论。

verify.py 核对 git、批准快照、依赖、改动范围和 git diff --check，git merge-tree --write-tree 预览 0785dd0ef6cc542c89536f118384a2a3d23eab3d。候选及预览的 47 份 Markdown、444 条相对链接与 31 个 Python 文件均通过。旧位置 0.718406，新位置 0.970411，两次树身份相同。未实际合入。

stage: work · outcome: execution_done · next: review。AC-01 至 AC-03 的实施验证完成。AC-04 交由独立终审。T-06、T-07 待执行。

### 2026-12-29 · stage: review · PLAN-013 r1

review_scope: final · outcome: pass · next: merge。批准 e6a97eebe0bc81634532ce52988efd8feed8677d，执行交接 8cbc13a1e48fee49647e5b4d1889db9e7e2af213。独立终审见 plan-013-cte-methods 分支 docs/reviews/013-cte-methods.md，仅复审文档提交 f74d07eb948fd2f7bfa519ac42334f0501a168e7。冻结的实现为 Autustry ea63f76d22e87c2473c5d06733093d6bb22204c3 与 auto-lang 23112279a9820bd99f5f4ad8c9a4b8cce2344b32。AC-01 至 AC-04 通过。SD-01、SD-02 归 auto-lang，SD-03 及上层路线归 Autustry。仅覆盖普通 Auto AV 的受限访问器及显式导入生成。

当前专树位于 E:/autostack/.wt/autustry-013/。正式合入前核对两仓基线、编译器依赖与固定组覆盖，按真实入口处理新冲突和复测。本轮仅正式交付 PLAN-012。PLAN-013 进入 reviewed，T-07 待后续合入、交付和归档。

### 2026-12-29 · stage: merge · PLAN-013 r1

prepared · 批准方案核对通过。终审 Git 对象 822aba6c826136cc5ddad6bcd414fd85ea2846da。受审候选 ea63f76d22e87c2473c5d06733093d6bb22204c3 在主线对应 22f579c14a6ac5d5afc3ae4f8d1db42df197fe99。三组固定测试共通过 1664 项，原有忽略 3 项，已选未执行 0 项。统一准备 159.553019 秒，运行 86.001883 秒。复核 018 的 AV、账本、规模和帧共 455 项冻结记录，输入摘要一致。

landed · auto-lang master e812b0f32bf853cfad8e2c18517d60a70197bb48 → 23112279a9820bd99f5f4ad8c9a4b8cce2344b32。Autustry main 快进 667fcf1f0520d6e1ae01d8220df9becc7071b7e8 → 6c2c1339421df205945ff0638cc7b4bb9e1efaf1。range-diff 等价，741f67495b → ab9d0049d8，a899b7e214 → de0f6991e1，d1e7c6e52d → 2ad2c36c25，a69e2262fe → 1975968ef6，ea63f76d22 → 22f579c14a，f74d07eb94 → 6c2c133942。

canonical_verified · 交付树 0d4694b2eaf736fb72a9b606249b03ee6e0ee27c 与预览一致。规范对象、实际执行清单和限制见[联合核验](../../reports/013-020-integration.md)。

archived · 7/7，见[交付报告](../../reports/013-cte-methods.md)及[独立终审](../../reviews/013-cte-methods.md)。

cleaned · 归档提交 5af833658e5ca5fb79ea80dfc00c3aa0010e34ae。两仓各一棵开发树及对应分支已移除。登记目录 autustry-cte 下的 427 个文件已清理，共 223614300 字节。位置、祖先、状态及 wt-guard 均已验证。登记表已刷新。跨计划清理合计与批次检查见[联合核验](../../reports/013-020-integration.md)。

## 10. 待澄清事项

无阻断。用户可编程宏和 Java 代码兼容性另验。
