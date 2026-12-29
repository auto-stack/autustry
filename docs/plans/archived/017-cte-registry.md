---
plan_id: PLAN-017
status: archived
delivered: true
feature_name: cte-registry
author: [codex]
created_at: 2026-12-29
updated_at: 2026-12-29
plan_revision: 1
current_step: 7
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

- [x] T-01 work · 处理器研究、旧编译器及表示对照。V01，AC-01。
- [x] T-02 work · 依赖 T-01。登记、稳定清单和包调度。V02，AC-01、AC-03。
- [x] T-03 work · 依赖 T-02。工厂和生命周期生成及 Auto 管理器。V02、V03，AC-02。
- [x] T-04 work · 依赖 T-02、T-03。新增 examples/cte/registry 与 tests/cte/registry.py，完成 V02 至 V04，AC-01 至 AC-03。
- [x] T-05 work · 完成 SD-01 至 SD-03、报告与路线，V05，AC-04。
- [x] T-06 review · 独立终审核对两仓候选、V01 至 V05。
- [x] T-07 merge · 待后续合入、归档与交付。

## 9. 复审记录

2026-12-29 · stage: new · PLAN-017 r1 · outcome: pass · next: work。批准快照为本计划首次提交 §1 至 §8。

### 2026-12-29 · stage: work · PLAN-017 r1

批准 af6cd7e828c27ee1b03578c39841d88d659843d1。用户指定制定并执行，授权补足 auto-lang 能力并允许隔离并行，不合入或发布。共享计划在 D:/autostack/autustry 的 main。实施树 D:/autostack/.wt/autustry-017/ 下 autustry 的 plan-017-cte-registry 从 059166f54c293e5136fd3b3cb6cd8c348f9eeed1 到 9429ca8b72bc3c80c14fc6b46c84236c8558b023，auto-lang 的 autustry-017-cte 从 1395e53b930e71b9bee890b41b3b1552b8db2abb 到 7e18869d7f76c880dc0a887d02f8265f8ee996ee，实测代码 78c320c09e69748ca66ff3473f99ced066502346。依赖 016 的两个已审候选。检查占用后隔离预建和执行，不动其他作业。下文 $s 为 D:/autostack/plan-artifacts/plan-017/autustry-cte，时间为本地 UTC+8，时长均以秒计。预建与单项分离。

#### T-01 · V01 · AC-01

- 只读 E:/github/Mindustry 40da0047a1b78bd11d384ca5ea82e5722b84e0b5。16:36:41 用 python -B java.py 对照 git show 和实际文件，验证 docs/reports/java-entity-registry.md 的 15 处源码引用、关键词和 50 个历史键的 0 至 49 编号，0.270338。EntityProcess 294–324 合并别名、748–825 保留旧号并生成两种查找、640–646 工厂与池化、499–514 入组保护。对照 EntityComp、EntityGroup、NetClient、SaveVersion 和 Logic.updateEntities 区分类型、实例与组索引。未执行 Java 或读取游戏资源。
- 016 代码 1fdf128fdcf278ce6010f2f0fe0b45cb87ab9d35 预建 dev AV，SHA-256 001d7c2006a6c1a1dc194c9eb84c59aec11ab23bf3158d9ab83bbdebaa02911e。python -B baseline.py 共 2.292926。原七文件入口 211812 和 6 次调用，2.022512。增加导入 Device 的空规则 ct_registry("Slot","4=pulse","Device","pulse") 报 register.at 的 source.attribute-unknown，0 次，0.152624。
- python -B shape.py 共 0.858986，静态记录工厂、名称匹配、列表写回、跨文件调用分别返回 75、75、54、75，耗时 0.157051、0.162793、0.124700、0.231951。shape2.py 共 0.510900。mut 列表参数报 source.type-mismatch 0.069303，固定记录数组报 source.array-element 0.062793，均未执行运行时。World 持有 List、跨文件管理、局部取出再写回分别返回 55、55、75，0.080301、0.137340、0.067198。沿用已验证的普通记录和列表。

#### T-02、T-03 · V02、V03 · AC-01、AC-02、AC-03

Rust 1.98.0 x86_64-pc-windows-msvc，Cargo.lock SHA-256 95D3482696657D4B1765097B9ACDE232ACB82606BAC400C739F704A893D90CF1。变更为标注、包绑定和记录展开，无新运行时指令。8918bc2f12、401a5e6dd5、aae7952ce9 分别实现参数、按真实符号调度与编号校验、按值工厂和分派。cargo build --locked --offline -p ace-av --bin av-worker -j 6 首次 56.663895，加入七个原生测试后 16:33:31 重建 0.652589。worker4/av-worker.exe SHA-256 7762418036871dd0ce619aecb2374c665d9b108a6ad0dd264e2966a53a4291fe。首次构建与正式 worker 内容一致。初查 26/26，最长 0.788066。补拒绝及边界样例后专项 58/58，最长 0.963594。

- 五个 Auto 文件从组件依赖、字段归属、跨组件优先级与提前退出生成两种实体及统一 Slot。World 按票号管理三个位置。sample 实测 670117，52 次调用，位置值依次为 67、1、17。对照 priority 为 370117，changed 为 670117 → 1330117 → 670117。旧票号无法误删复用位置，类型 ID 与实例票号分别校验。注册记录按值持有全部活动类型的载荷，仅提供静态注册。没有池化、网络协议、多组调度或帧循环。
- 16:40:26 额外边界探针 python -B edges.py。在原样例基础上由同一 Buzzer 根另生成 Extra2 至 Extra7，以 250 至 255 登记并填满 256 个历史键，新增项各八个名称。初版漏写显式导入，0.134872 在注册处报 source.cte.registry，零调用，外层 0.230162。补齐六个导入，按 extra-7 查找，创建 255，加入、更新、移除后返回 15，9 次调用，0.250690，外层 0.314661。
- python -B tests/cte/ledger.py --case 名称 28/28，含子进程和清理，外层合计 4.047007，最长 0.234948。另跑无参数全套 5.007881。校验锁文件等于实际声明、排序增量追加、空洞、退役、耗尽及失败不写文件。旧清单与候选由调用者显式提供。编号在单个编译输入内受校验，历史防回退需运行离线检查。

| 清单用例 | 准备 | 检查 | 清理 | 外层 |
| --- | ---: | ---: | ---: | ---: |
| source | 0.033543 | 0.050147 | 0.000188 | 0.107434 |
| empty | 0.033755 | 0.048902 | 0.000153 | 0.105535 |
| append | 0.033339 | 0.051057 | 0.000178 | 0.107174 |
| history-order | 0.033796 | 0.059430 | 0.000236 | 0.115702 |
| unchanged | 0.035667 | 0.049629 | 0.001127 | 0.109043 |
| batch | 0.032057 | 0.051759 | 0.000276 | 0.107105 |
| next-batch | 0.032507 | 0.050315 | 0.000184 | 0.105653 |
| limit | 0.035169 | 0.054704 | 0.000156 | 0.112500 |
| last | 0.032817 | 0.049865 | 0.000188 | 0.105616 |
| drop-retired | 0.032166 | 0.049406 | 0.000218 | 0.104134 |
| rename | 0.033097 | 0.050985 | 0.000274 | 0.106901 |
| rebind | 0.032492 | 0.049771 | 0.000265 | 0.104945 |
| hole | 0.036970 | 0.050476 | 0.000206 | 0.109440 |
| gap | 0.032621 | 0.049546 | 0.000183 | 0.105056 |
| order | 0.057519 | 0.087888 | 0.000367 | 0.180223 |
| id-conflict | 0.060055 | 0.083335 | 0.000373 | 0.183114 |
| key-conflict | 0.062128 | 0.094901 | 0.000336 | 0.195372 |
| broken-history | 0.055190 | 0.121848 | 0.000308 | 0.234948 |
| existing | 0.071905 | 0.092794 | 0.000230 | 0.210565 |
| repeat | 0.041941 | 0.087244 | 0.000165 | 0.168361 |
| exhausted | 0.048785 | 0.084711 | 0.000297 | 0.199391 |
| overflow | 0.054927 | 0.080288 | 0.000174 | 0.179651 |
| id-bound | 0.036958 | 0.068544 | 0.000214 | 0.164141 |
| leading-zero | 0.036733 | 0.072887 | 0.000195 | 0.146411 |
| alias | 0.041874 | 0.088707 | 0.000162 | 0.172809 |
| key-bound | 0.031383 | 0.064257 | 0.001292 | 0.136190 |
| invalid-first | 0.052359 | 0.089785 | 0.000219 | 0.208223 |
| oversize | 0.039810 | 0.075719 | 0.000288 | 0.161369 |

#### T-04 · V03、V04 · 全量验证

执行 python -B tests/cte/文件.py --worker $s/worker4/av-worker.exe --case 名称，表中首个连字符分隔文件和名称。每项独立进程，10 秒外层限制不变。初次 all1 和第二次 all2 均 339/340，通过项目不拼接计数。保留首次失败与重跑证据。

- all1 的 registry-overflow 外层 17.552055，all2 的已有 components-free-call 外层 16.730083，两项均触发进程超时，无子进程结果，无法拆分内部时间。两次均与归档构建等重叠，不能仅据此确认原因。分别单独复测 0.314190 和 0.186781。前者验证实例票号达 2147483647 时拒绝分配，返回 1、7 次调用。后者验证普通自由调用拒绝，a_join.at 的 source.cte.method，零调用。另一轮对应项分别为 0.437327、0.764199。保留原样例、启动与清理断言。待本计划预建和固定组结束后串行全量重测。
- 16:51:14 至 16:52:28 最终一次全量独立运行 340/340，共 395 次请求，无超限、跳过或未执行，外层逐项合计 73.112512，最长 0.744693。其中 registry 58，原有 entities 56、components 82、bodies 53、methods 33、records 37、probe 21。逐项校验全部输出和指定诊断，并以 stats.py 对照前两次已有响应和各自单独复测的输入、值、诊断及调用数。最终证据 final2/suite.json SHA-256 db7444e505a8335e0dad77dcdecae5bf3d6137946786c3885388606ab76380a5。下表列单次准备、请求和断言、清理、进程外层和各请求返回值或指定诊断。None 表示无值通道。

| 用例 | 准备 | 请求与断言 | 清理 | 外层 | 返回值或指定诊断 |
| --- | ---: | ---: | ---: | ---: | --- |
| registry-id-negative | 0.044243 | 0.123850 | 0.000160 | 0.194350 | a_registry.at source.cte.registry |
| registry-id-large | 0.046027 | 0.114257 | 0.000154 | 0.188213 | a_registry.at source.cte.registry |
| registry-id-noncanonical | 0.037042 | 0.135002 | 0.000179 | 0.197916 | a_registry.at source.cte.registry |
| registry-id-missing | 0.039559 | 0.117368 | 0.000160 | 0.183904 | a_registry.at source.cte.registry |
| registry-id-empty | 0.037253 | 0.120016 | 0.000138 | 0.185777 | a_registry.at source.cte.registry |
| registry-id-conflict | 0.041109 | 0.136073 | 0.000245 | 0.204450 | a_registry.at source.cte.duplicate |
| registry-key-conflict | 0.042836 | 0.125777 | 0.000157 | 0.200775 | a_registry.at source.cte.duplicate |
| registry-key-syntax | 0.038038 | 0.122037 | 0.000230 | 0.187881 | a_registry.at source.cte.registry |
| registry-key-empty | 0.040077 | 0.142508 | 0.000180 | 0.208656 | a_registry.at source.cte.registry |
| registry-alias-conflict | 0.047436 | 0.117593 | 0.000161 | 0.194417 | a_registry.at source.cte.duplicate |
| registry-alias-retired | 0.037187 | 0.113646 | 0.000163 | 0.177130 | a_registry.at source.cte.duplicate |
| registry-alias-primary | 0.038627 | 0.119365 | 0.000181 | 0.185173 | a_registry.at source.cte.duplicate |
| registry-alias-illegal | 0.040249 | 0.132479 | 0.000186 | 0.199110 | a_registry.at source.cte.registry |
| registry-alias-budget | 0.048147 | 0.118030 | 0.000158 | 0.200902 | a_registry.at source.cte.budget |
| registry-name-budget | 0.038614 | 0.116734 | 0.000179 | 0.181352 | a_registry.at source.cte.budget |
| registry-same-type | 0.039138 | 0.117293 | 0.000162 | 0.183740 | a_registry.at source.cte.duplicate |
| registry-missing-import | 0.040237 | 0.118859 | 0.000219 | 0.185930 | a_registry.at source.cte.registry |
| registry-wrong-arity | 0.044383 | 0.092464 | 0.000185 | 0.166573 | a_registry.at source.attribute-argument |
| registry-non-literal | 0.039720 | 0.097733 | 0.000138 | 0.166788 | a_registry.at source.attribute-argument |
| registry-type-budget | 0.043423 | 0.093259 | 0.000196 | 0.165135 | a_registry.at source.cte.budget |
| registry-not-empty | 0.037244 | 0.117795 | 0.000154 | 0.186203 | a_registry.at source.cte.record |
| registry-mixed | 0.041249 | 0.141413 | 0.000176 | 0.215279 | a_registry.at source.cte.record |
| registry-nominal | 0.038748 | 0.133860 | 0.000156 | 0.202673 | a_registry.at source.cte.registry |
| registry-projection | 0.043898 | 0.127212 | 0.000144 | 0.203914 | a_registry.at source.cte.registry |
| registry-hook-signature | 0.038284 | 0.125870 | 0.000155 | 0.194872 | a_registry.at source.cte.method |
| registry-field-auth | 0.038562 | 0.129973 | 0.000142 | 0.202475 | a_registry.at source.cte.meta-capability |
| registry-method-auth | 0.038348 | 0.136867 | 0.000168 | 0.216600 | a_registry.at source.cte.method-capability |
| registry-name-bound | 0.038657 | 0.207483 | 0.003258 | 0.280595 | 4 |
| registry-bool-initial | 0.038954 | 0.196927 | 0.003314 | 0.273047 | 1 |
| registry-extended | 0.038258 | 0.197181 | 0.003580 | 0.273003 | 721 |
| registry-reg-recovery | 0.039605 | 0.538485 | 0.003893 | 0.619859 | 670117 → a_registry.at source.cte.duplicate → 670117 |
| registry-two-aliases | 0.038592 | 0.134870 | 0.000154 | 0.206869 | a_registry.at source.cte.duplicate |
| registry-sample | 0.037889 | 0.180259 | 0.003353 | 0.249330 | 670117 |
| registry-order | 0.041899 | 0.388379 | 0.003527 | 0.475666 | 670117 → 670117 |
| registry-reorder | 0.039370 | 0.192714 | 0.003597 | 0.270355 | 670117 |
| registry-aliases | 0.046183 | 0.182733 | 0.003327 | 0.266532 | 670117 |
| registry-lookup | 0.038043 | 0.195498 | 0.003298 | 0.270936 | 1 |
| registry-unknown | 0.037969 | 0.174206 | 0.003429 | 0.245650 | 1 |
| registry-retire | 0.045610 | 0.354884 | 0.010691 | 0.440954 | 4 → 670117 |
| registry-bounds | 0.038395 | 0.176440 | 0.003577 | 0.246287 | 255 |
| registry-invalid | 0.042424 | 0.648884 | 0.011552 | 0.730562 | 1 → 1 → 1 → 1 |
| registry-factory | 0.039043 | 0.183642 | 0.003449 | 0.254118 | 19 |
| registry-inactive | 0.039041 | 0.166259 | 0.003644 | 0.237448 | 1 |
| registry-repeat | 0.042193 | 0.180965 | 0.004253 | 0.256434 | 1111 |
| registry-reenter | 0.051676 | 0.186751 | 0.004004 | 0.270570 | 2123 |
| registry-dispatch | 0.042578 | 0.189121 | 0.003498 | 0.263747 | 15 |
| registry-no-hooks | 0.038174 | 0.179864 | 0.002974 | 0.249752 | 1 |
| registry-early | 0.046124 | 0.215566 | 0.004408 | 0.297537 | 123 |
| registry-priority | 0.037759 | 0.177242 | 0.003478 | 0.245617 | 370117 |
| registry-changed | 0.037450 | 0.504481 | 0.003532 | 0.572582 | 670117 → 1330117 → 670117 |
| registry-tickets | 0.035827 | 0.164965 | 0.003304 | 0.229443 | 123 |
| registry-full | 0.036201 | 0.170910 | 0.003584 | 0.236094 | 37 |
| registry-rejected | 0.048456 | 0.175558 | 0.003411 | 0.254509 | 11 |
| registry-overflow | 0.039351 | 0.166852 | 0.003393 | 0.235486 | 1 |
| registry-middle | 0.037928 | 0.165077 | 0.003356 | 0.232324 | 11 |
| registry-reuse | 0.039995 | 0.176606 | 0.003511 | 0.246888 | 27 |
| registry-clear | 0.039678 | 0.175277 | 0.003572 | 0.247320 | 31 |
| registry-recovery | 0.039774 | 0.673904 | 0.003371 | 0.744693 | 670117 → y_types.at source.cte.duplicate → 670117 |
| entities-sample | 0.044069 | 0.162102 | 0.002987 | 0.235878 | 211812 |
| entities-early | 0.039454 | 0.164147 | 0.003793 | 0.234450 | 110812 |
| entities-priority | 0.045401 | 0.218115 | 0.002298 | 0.292986 | 161321 |
| entities-equal-priority | 0.045726 | 0.165547 | 0.002383 | 0.240745 | 211812 |
| entities-replace | 0.038951 | 0.149092 | 0.002815 | 0.217335 | 110802 |
| entities-higher | 0.044032 | 0.163750 | 0.002384 | 0.236739 | 120901 |
| entities-value-priority | 0.043366 | 0.154410 | 0.002701 | 0.228183 | 681812 |
| entities-diamond-tie | 0.038202 | 0.113354 | 0.000146 | 0.179971 | b_make.at source.cte.ambiguous |
| entities-two-roots | 0.038789 | 0.157502 | 0.002457 | 0.226454 | 681812 |
| entities-repeated-path | 0.038709 | 0.184586 | 0.002295 | 0.253667 | 211812 |
| entities-root-subset | 0.038552 | 0.169680 | 0.002535 | 0.238297 | 590901 |
| entities-two-entities | 0.038429 | 0.159344 | 0.002421 | 0.226478 | 141812 |
| entities-aliases | 0.043621 | 0.157169 | 0.002293 | 0.228837 | 211812 |
| entities-unrelated | 0.038892 | 0.160260 | 0.002281 | 0.228118 | 211812 |
| entities-separate-base | 0.037742 | 0.155146 | 0.002239 | 0.221325 | 211812 |
| entities-template | 0.040631 | 0.163222 | 0.002296 | 0.233236 | 211812 |
| entities-changed | 0.037486 | 0.456227 | 0.002464 | 0.522494 | 211812 → 302712 → 211812 |
| entities-expanded | 0.038061 | 0.158977 | 0.002608 | 0.227827 | 211812 |
| entities-order | 0.040119 | 0.328808 | 0.002356 | 0.397840 | 211812 → 211812 |
| entities-borrow-type | 0.043271 | 0.114874 | 0.000156 | 0.184472 | b_make.at source.cte.ownership |
| entities-readonly | 0.042653 | 0.152593 | 0.002217 | 0.224341 | 211812 |
| entities-bool | 0.038442 | 0.152661 | 0.002553 | 0.220509 | 211812 |
| entities-project-method | 0.039841 | 0.178413 | 0.002540 | 0.247259 | 211812 |
| entities-all-rounds | 0.038884 | 0.170888 | 0.002630 | 0.239692 | 211812 |
| entities-eight | 0.038764 | 0.171846 | 0.002399 | 0.241142 | 211812 |
| entities-nine | 0.039381 | 0.114225 | 0.000186 | 0.182918 | b_make.at source.cte.budget |
| entities-method-limit | 0.039176 | 0.310858 | 0.017014 | 0.394893 | 211812 → b_make.at source.cte.budget |
| entities-alias-duplicate | 0.038188 | 0.121730 | 0.000161 | 0.188985 | b_make.at source.cte.duplicate |
| entities-overlap | 0.038772 | 0.113807 | 0.000171 | 0.181877 | b_make.at source.cte.duplicate |
| entities-fields-denied | 0.047365 | 0.109033 | 0.000150 | 0.187094 | b_make.at source.cte.meta-capability |
| entities-methods-denied | 0.043336 | 0.111881 | 0.000161 | 0.192390 | b_make.at source.cte.method-capability |
| entities-recovery | 0.040831 | 0.402210 | 0.002374 | 0.477540 | 211812 → b_make.at source.cte.ownership → 211812 |
| entities-root-not-imported | 0.038561 | 0.112308 | 0.000160 | 0.181837 | b_make.at source.cte.component |
| entities-duplicate-root | 0.038594 | 0.112353 | 0.000165 | 0.181032 | b_make.at source.cte.duplicate |
| entities-unmarked-root | 0.045639 | 0.111649 | 0.000159 | 0.186178 | b_make.at source.cte.component |
| entities-unmarked-link | 0.039678 | 0.120373 | 0.000173 | 0.192810 | b_make.at source.cte.component |
| entities-missing-owner | 0.041399 | 0.116138 | 0.000154 | 0.189079 | b_make.at source.cte.ownership |
| entities-two-owners | 0.041508 | 0.116562 | 0.000155 | 0.192735 | b_make.at source.cte.duplicate |
| entities-missing-local-field | 0.040402 | 0.128176 | 0.000217 | 0.199073 | b_make.at source.cte.component |
| entities-missing-method | 0.045095 | 0.120742 | 0.000142 | 0.196240 | b_make.at source.cte.component |
| entities-readonly-owner | 0.042194 | 0.122437 | 0.000139 | 0.197562 | b_make.at source.cte.method |
| entities-bad-signature | 0.061446 | 0.136315 | 0.000147 | 0.232490 | b_make.at source.cte.method |
| entities-out-of-scope | 0.040533 | 0.126875 | 0.000140 | 0.203145 | b_make.at source.cte.method |
| entities-method-field-clash | 0.041210 | 0.144932 | 0.000152 | 0.220811 | b_make.at source.cte.duplicate |
| entities-path-to-self | 0.057051 | 0.143857 | 0.000233 | 0.241048 | b_make.at source.cte.cycle |
| entities-member-clash | 0.040573 | 0.132560 | 0.000162 | 0.217797 | b_make.at source.cte.duplicate |
| entities-invalid-role | 0.039557 | 0.121055 | 0.000167 | 0.190180 | z_right.at source.cte.component |
| entities-invalid-mode | 0.051359 | 0.118856 | 0.000205 | 0.210443 | z_right.at source.cte.component |
| entities-invalid-priority | 0.044340 | 0.129521 | 0.000182 | 0.208487 | z_right.at source.cte.component |
| entities-duplicate-borrow | 0.041873 | 0.142741 | 0.000165 | 0.219238 | z_right.at source.cte.duplicate |
| entities-duplicate-policy | 0.046615 | 0.123671 | 0.001145 | 0.204219 | z_right.at source.cte.duplicate |
| entities-component-arity | 0.038892 | 0.113127 | 0.321458 | 0.501493 | z_right.at source.attribute-argument |
| entities-entity-arity | 0.043023 | 0.105639 | 0.000158 | 0.179432 | b_make.at source.attribute-argument |
| entities-non-string | 0.042303 | 0.108171 | 0.000140 | 0.182128 | b_make.at source.attribute-argument |
| entities-root-limit | 0.039405 | 0.102455 | 0.000154 | 0.170493 | b_make.at source.cte.budget |
| entities-bad-name | 0.038132 | 0.110482 | 0.000225 | 0.176538 | b_make.at source.cte.name |
| components-plain-method | 0.040486 | 0.066650 | 0.000171 | 0.135989 | 6 |
| components-plain-else | 0.043862 | 0.059706 | 0.000170 | 0.130811 | 7 |
| components-fallthrough | 0.038774 | 0.059602 | 0.000172 | 0.127515 | 7 |
| components-plain-nested | 0.039503 | 0.059853 | 0.000156 | 0.127706 | 42 |
| components-plain-loop | 0.042015 | 0.056900 | 0.000163 | 0.127759 | 42 |
| components-plain-loop-break | 0.042247 | 0.058148 | 0.000165 | 0.128626 | 12 |
| components-plain-loop-nested | 0.043612 | 0.057215 | 0.000175 | 0.129172 | 42 |
| components-break-bypasses-return | 0.040708 | 0.058832 | 0.000181 | 0.136695 | 42 |
| components-break-before-arms | 0.039977 | 0.060642 | 0.000169 | 0.131089 | 42 |
| components-break-inner | 0.040708 | 0.058677 | 0.000174 | 0.133661 | 42 |
| components-continue-only | 0.041382 | 0.061004 | 0.000166 | 0.133767 | 42 |
| components-script-return | 0.043819 | 0.060198 | 0.000169 | 0.136645 | None |
| components-script-fallthrough | 0.042838 | 0.063134 | 0.000188 | 0.137553 | None |
| components-explicit-dead | 0.037950 | 0.064579 | 0.000165 | 0.136168 | main.at verify.block-structure |
| components-sample | 0.038926 | 0.163467 | 0.001478 | 0.237344 | 1812 |
| components-order | 0.038950 | 0.404481 | 0.001491 | 0.474456 | 1812 → 1812 → 1812 |
| components-priority | 0.037380 | 0.154203 | 0.001418 | 0.226006 | 1321 |
| components-negative-zero | 0.038291 | 0.143514 | 0.001477 | 0.214544 | 1321 |
| components-early | 0.037812 | 0.278015 | 0.001975 | 0.352034 | 812 → 612 |
| components-early-last | 0.039718 | 0.158440 | 0.001384 | 0.236345 | 912 |
| components-both-branches | 0.038036 | 0.289691 | 0.001597 | 0.364473 | 812 → 1012 |
| components-inner | 0.037880 | 0.322397 | 0.001599 | 0.397995 | 1812 → 1012 |
| components-rebind | 0.047885 | 0.163481 | 0.001640 | 0.251043 | 2012 |
| components-component-local | 0.041891 | 0.166676 | 0.002141 | 0.245406 | 1812 |
| components-no-argument | 0.041011 | 0.180159 | 0.001520 | 0.262084 | 1812 |
| components-changed | 0.038456 | 0.435942 | 0.001749 | 0.505391 | 1812 → 2712 → 1812 |
| components-replace | 0.038807 | 0.153272 | 0.001453 | 0.231429 | 802 |
| components-higher | 0.038600 | 0.169441 | 0.001474 | 0.242636 | 901 |
| components-tie | 0.038228 | 0.128260 | 0.000196 | 0.210870 | a_join.at source.cte.ambiguous |
| components-value | 0.038007 | 0.188036 | 0.001481 | 0.262870 | 38 |
| components-value-else | 0.043073 | 0.328225 | 0.001590 | 0.409921 | 3 → 6 |
| components-specific | 0.038460 | 0.167079 | 0.001499 | 0.242328 | 6 |
| components-diamond | 0.039035 | 0.128861 | 0.000168 | 0.203364 | a_join.at source.cte.ambiguous |
| components-duplicate-path | 0.038150 | 0.123249 | 0.000185 | 0.196903 | a_join.at source.cte.ambiguous |
| components-support-cycle | 0.038355 | 0.125062 | 0.000155 | 0.195617 | a_join.at source.cte.cycle |
| components-replace-over-deps | 0.037514 | 0.162768 | 0.001518 | 0.251765 | 38 |
| components-lower-tie | 0.037897 | 0.169902 | 0.001509 | 0.256560 | 82 |
| components-loser-signature | 0.043773 | 0.122812 | 0.000166 | 0.203012 | a_join.at source.cte.method |
| components-two-aliases | 0.038293 | 0.125033 | 0.000168 | 0.199055 | a_join.at source.cte.duplicate |
| components-same-name | 0.044723 | 0.125423 | 0.000223 | 0.249755 | a_join.at source.cte.ambiguous |
| components-getter | 0.044460 | 0.154895 | 0.001771 | 0.270545 | 1812 |
| components-conflict | 0.044756 | 0.131641 | 0.000172 | 0.214286 | a_join.at source.cte.record |
| components-orphan | 0.042470 | 0.119245 | 0.000158 | 0.204004 | a_join.at source.cte.record |
| components-standalone | 0.043269 | 0.061248 | 0.000154 | 0.143877 | main.at source.attribute-position |
| components-private | 0.038931 | 0.120501 | 0.000162 | 0.206835 | a_join.at source.module-private |
| components-denied | 0.038209 | 0.420077 | 0.001463 | 0.505215 | 1812 → a_join.at source.cte.method-capability → 1812 |
| components-fields-denied | 0.038617 | 0.124074 | 0.000169 | 0.202556 | a_join.at source.cte.meta-capability |
| components-recovery | 0.038977 | 0.423451 | 0.001599 | 0.504480 | 1812 → a_join.at source.cte.ambiguous → 1812 |
| components-no-implicit | 0.039960 | 0.118209 | 0.000194 | 0.191684 | main.at source.undefined |
| components-component-round | 0.038013 | 0.173920 | 0.001819 | 0.252368 | 4 |
| components-eight | 0.038391 | 0.159426 | 0.001441 | 0.235363 | 1812 |
| components-fits | 0.038535 | 0.175540 | 0.001457 | 0.256842 | 12600 |
| components-over-budget | 0.039817 | 0.125812 | 0.000202 | 0.199123 | a_join.at source.cte.budget |
| components-full-depth | 0.038816 | 0.159219 | 0.001577 | 0.234838 | 4012 |
| components-no-import | 0.045420 | 0.133969 | 0.000192 | 0.215647 | a_join.at source.cte.component |
| components-duplicate | 0.039857 | 0.126910 | 0.000194 | 0.201860 | a_join.at source.cte.duplicate |
| components-nan | 0.041629 | 0.115265 | 0.000158 | 0.190353 | a_join.at source.cte.component |
| components-overflow | 0.040386 | 0.114896 | 0.000180 | 0.188087 | a_join.at source.cte.component |
| components-bad-mode | 0.043044 | 0.112653 | 0.000167 | 0.193110 | a_join.at source.cte.component |
| components-bad-dep | 0.039746 | 0.116207 | 0.000163 | 0.189377 | a_join.at source.cte.component |
| components-cycle | 0.040845 | 0.116916 | 0.000167 | 0.192535 | a_join.at source.cte.cycle |
| components-self-cycle | 0.039132 | 0.117765 | 0.000153 | 0.193586 | a_join.at source.cte.cycle |
| components-only-support | 0.041432 | 0.113832 | 0.000182 | 0.196244 | a_join.at source.cte.component |
| components-two-replacements | 0.038438 | 0.115089 | 0.000159 | 0.194318 | a_join.at source.cte.ambiguous |
| components-missing-method | 0.038428 | 0.115352 | 0.000169 | 0.187407 | a_join.at source.cte.method |
| components-name | 0.039889 | 0.114195 | 0.000184 | 0.190135 | a_join.at source.cte.name |
| components-field-clash | 0.039232 | 0.119570 | 0.000163 | 0.197112 | a_join.at source.cte.duplicate |
| components-arity | 0.039037 | 0.093817 | 0.000160 | 0.166635 | a_join.at source.attribute-argument |
| components-non-string | 0.038446 | 0.101677 | 0.000166 | 0.181715 | a_join.at source.attribute-argument |
| components-too-many | 0.051103 | 0.103328 | 0.000165 | 0.195921 | a_join.at source.cte.budget |
| components-edge-budget | 0.040354 | 0.111743 | 0.000172 | 0.184006 | a_join.at source.cte.budget |
| components-readonly-layout | 0.039571 | 0.114027 | 0.000172 | 0.189524 | a_join.at source.cte.method |
| components-wrong-layout | 0.039787 | 0.121547 | 0.000148 | 0.197492 | a_join.at source.cte.method |
| components-no-layout | 0.045549 | 0.130123 | 0.000185 | 0.219397 | a_join.at source.cte.method |
| components-arity-mismatch | 0.038634 | 0.117171 | 0.000155 | 0.188640 | a_join.at source.cte.method |
| components-local-leak | 0.038894 | 0.118375 | 0.000157 | 0.189454 | a_join.at source.cte.method |
| components-mutating-let | 0.038470 | 0.129341 | 0.000169 | 0.199858 | a_join.at source.cte.method |
| components-free-call | 0.040425 | 0.127207 | 0.000225 | 0.207347 | a_join.at source.cte.method |
| components-loop | 0.039243 | 0.113145 | 0.000177 | 0.185594 | a_join.at source.cte.method |
| components-branch-leak | 0.043005 | 0.124700 | 0.000164 | 0.200523 | a_join.at source.cte.method |
| components-bad-return | 0.038276 | 0.113695 | 0.000166 | 0.187706 | a_join.at source.cte.method |
| components-over-depth | 0.039430 | 0.115508 | 0.000173 | 0.187696 | a_join.at source.cte.budget |
| bodies-sample | 0.037700 | 0.141249 | 0.001736 | 0.217652 | 209 |
| bodies-reverse | 0.036640 | 0.140377 | 0.001657 | 0.210639 | 159 |
| bodies-changed | 0.037663 | 0.466003 | 0.002079 | 0.538024 | 209 → 89 → 209 |
| bodies-renamed | 0.038486 | 0.144050 | 0.001707 | 0.222286 | 209 |
| bodies-single | 0.038552 | 0.065928 | 0.000207 | 0.140029 | 148 |
| bodies-select | 0.046075 | 0.069080 | 0.000180 | 0.154059 | 34 |
| bodies-nested | 0.039176 | 0.072510 | 0.000253 | 0.147828 | 34 |
| bodies-local | 0.039739 | 0.067491 | 0.000190 | 0.138918 | 714 |
| bodies-view | 0.040321 | 0.072738 | 0.000260 | 0.146876 | 57 |
| bodies-readonly | 0.041034 | 0.066938 | 0.000230 | 0.143502 | main.at source.undefined |
| bodies-immutable | 0.047146 | 0.065419 | 0.000188 | 0.150953 | main.at verify.immutable-write |
| bodies-wrong-value | 0.043761 | 0.194776 | 0.000184 | 0.271691 | main.at verify.type-mismatch → 4 → main.at verify.type-mismatch |
| bodies-no-setters | 0.039780 | 0.065711 | 0.000195 | 0.140858 | main.at source.undefined |
| bodies-setter-only | 0.045503 | 0.066959 | 0.000175 | 0.145493 | 148 |
| bodies-no-body | 0.045140 | 0.119558 | 0.000164 | 0.200466 | main.at source.undefined |
| bodies-no-fields | 0.047998 | 0.073160 | 0.000174 | 0.153313 | main.at source.cte.meta-capability |
| bodies-denied | 0.046680 | 0.057528 | 0.000215 | 0.139491 | main.at source.cte.method-capability |
| bodies-restore | 0.043464 | 0.405537 | 0.001866 | 0.484935 | 209 → a_output.at source.cte.method-capability → 209 |
| bodies-retry | 0.044920 | 0.242508 | 0.001833 | 0.323400 | z_counter.at source.cte.method → 209 |
| bodies-bad-signature | 0.045577 | 0.111744 | 0.000216 | 0.191837 | z_counter.at source.cte.method |
| bodies-mixed | 0.039582 | 0.057660 | 0.000177 | 0.131390 | main.at source.cte.method |
| bodies-readonly-input | 0.044948 | 0.058063 | 0.000197 | 0.133281 | main.at source.cte.method |
| bodies-depth | 0.042287 | 0.063443 | 0.000164 | 0.136583 | 37 |
| bodies-local-missing | 0.039091 | 0.060247 | 0.000259 | 0.130749 | main.at source.cte.method |
| bodies-eight | 0.043200 | 0.074014 | 0.000226 | 0.149477 | 3805 |
| bodies-arg-alias | 0.040708 | 0.063875 | 0.000188 | 0.134455 | 57 |
| bodies-view-no-arg | 0.047795 | 0.065506 | 0.000220 | 0.146210 | 53 |
| bodies-boolean | 0.043437 | 0.077021 | 0.000203 | 0.152797 | 8 |
| bodies-setter-denied | 0.041557 | 0.065415 | 0.000214 | 0.138456 | main.at source.cte.meta-capability |
| bodies-setter-import-readonly | 0.042337 | 0.104063 | 0.000219 | 0.180488 | main.at source.undefined |
| bodies-literal | 0.041912 | 0.057237 | 0.000181 | 0.131260 | main.at source.cte.name |
| bodies-missing | 0.044578 | 0.058212 | 0.000211 | 0.138224 | main.at source.cte.method |
| bodies-repeat | 0.043833 | 0.070134 | 0.000353 | 0.153332 | main.at source.cte.duplicate |
| bodies-competing | 0.051207 | 0.065862 | 0.000186 | 0.151711 | main.at source.cte.method |
| bodies-field-clash | 0.040105 | 0.058281 | 0.000201 | 0.128355 | main.at source.cte.duplicate |
| bodies-wrong-argument | 0.040436 | 0.062549 | 0.000235 | 0.135675 | main.at source.attribute-argument |
| bodies-empty-list | 0.041890 | 0.065217 | 0.000221 | 0.138490 | main.at source.attribute-argument |
| bodies-too-many | 0.042178 | 0.057747 | 0.000246 | 0.137000 | main.at source.cte.budget |
| bodies-over-depth | 0.039954 | 0.058410 | 0.000215 | 0.131221 | main.at source.cte.budget |
| bodies-call | 0.041011 | 0.058807 | 0.000211 | 0.134172 | main.at source.cte.method |
| bodies-control | 0.042974 | 0.060271 | 0.000202 | 0.141742 | main.at source.cte.method |
| bodies-two-args | 0.050856 | 0.061179 | 0.000218 | 0.152600 | main.at source.cte.method |
| bodies-orphan | 0.042764 | 0.065322 | 0.000220 | 0.143519 | main.at source.cte.record |
| bodies-foreign | 0.043094 | 0.060292 | 0.000237 | 0.137245 | main.at source.cte.method |
| bodies-setter-name | 0.043570 | 0.058363 | 0.000203 | 0.134364 | main.at source.cte.name |
| bodies-setter-arity | 0.042802 | 0.057443 | 0.000176 | 0.135448 | main.at source.attribute-argument |
| bodies-setter-field | 0.044141 | 0.059827 | 0.000171 | 0.137021 | main.at source.cte.duplicate |
| bodies-setter-getter | 0.041019 | 0.057342 | 0.000258 | 0.130612 | main.at source.cte.duplicate |
| bodies-setter-same | 0.040803 | 0.068227 | 0.000315 | 0.145451 | main.at source.cte.duplicate |
| bodies-missing-import-method | 0.054108 | 0.112026 | 0.000262 | 0.209158 | a_output.at source.cte.method |
| bodies-setter-method | 0.044841 | 0.128680 | 0.000234 | 0.213778 | a_output.at source.cte.duplicate |
| bodies-getter-method | 0.045063 | 0.118889 | 0.000221 | 0.211371 | a_output.at source.cte.duplicate |
| bodies-setter-import | 0.050025 | 0.125303 | 0.000310 | 0.217840 | a_output.at source.cte.duplicate |
| methods-sample | 0.050558 | 0.162216 | 0.002420 | 0.255727 | 227 |
| methods-single | 0.038401 | 0.082118 | 0.000270 | 0.162299 | 1482 |
| methods-values | 0.065385 | 0.216026 | 0.002799 | 0.324142 | 291 |
| methods-rename | 0.079893 | 0.173273 | 0.002543 | 0.299658 | 227 |
| methods-nested | 0.042256 | 0.158736 | 0.002313 | 0.234064 | 43 |
| methods-three | 0.035979 | 0.163032 | 0.001606 | 0.229835 | 272 |
| methods-changed | 0.040495 | 0.621307 | 0.004736 | 0.698171 | 2 → 2 → 3 → 2 |
| methods-meta-only | 0.053613 | 0.221623 | 0.002564 | 0.311559 | 227 |
| methods-plain | 0.041975 | 0.148117 | 0.001099 | 0.227134 | 31 |
| methods-alias | 0.039966 | 0.152143 | 0.001527 | 0.225726 | 227 |
| methods-private | 0.038540 | 0.107481 | 0.000246 | 0.177794 | a_wire.at source.module-private |
| methods-private-output | 0.040686 | 0.103515 | 0.000215 | 0.181111 | main.at source.module-private |
| methods-revoked | 0.041648 | 0.383300 | 0.001739 | 0.458188 | 227 → a_wire.at source.cte.meta-capability → 227 |
| methods-no-meta | 0.044943 | 0.057853 | 0.000242 | 0.133008 | main.at source.cte.meta-capability |
| methods-cycle | 0.038084 | 0.107125 | 0.000225 | 0.176059 | a_rule.at source.cte.cycle |
| methods-ninth | 0.038929 | 0.107246 | 0.000141 | 0.176296 | a_wire.at source.cte.budget |
| methods-readonly | 0.038733 | 0.107386 | 0.000154 | 0.175406 | main.at source.immutable-field |
| methods-unknown | 0.039082 | 0.139275 | 0.000741 | 0.207879 | main.at source.undefined |
| methods-wrong-type | 0.041933 | 0.142567 | 0.000703 | 0.216087 | main.at source.type-mismatch |
| methods-orphan | 0.048591 | 0.060772 | 0.000230 | 0.140300 | main.at source.cte.record |
| methods-standalone | 0.043543 | 0.058858 | 0.000207 | 0.133938 | main.at source.attribute-position |
| methods-no-getters | 0.045701 | 0.148054 | 0.000629 | 0.224807 | main.at source.undefined |
| methods-recovery | 0.039626 | 0.260751 | 0.001505 | 0.334483 | a_wire.at source.cte.record → 227 |
| methods-missing | 0.039390 | 0.112520 | 0.000154 | 0.184083 | a_wire.at source.module-symbol |
| methods-nonempty | 0.042682 | 0.115089 | 0.000191 | 0.191450 | a_wire.at source.cte.record |
| methods-duplicate | 0.050631 | 0.106143 | 0.000189 | 0.194270 | a_wire.at source.cte.duplicate |
| methods-same-method | 0.039735 | 0.108814 | 0.000231 | 0.182562 | a_wire.at source.cte.duplicate |
| methods-field-method | 0.039653 | 0.107496 | 0.000298 | 0.188927 | a_wire.at source.cte.duplicate |
| methods-keyword | 0.038257 | 0.101782 | 0.000223 | 0.171079 | a_wire.at source.cte.name |
| methods-bad-field | 0.038116 | 0.101154 | 0.000193 | 0.168614 | a_wire.at source.cte.name |
| methods-rule-type | 0.037251 | 0.093553 | 0.000171 | 0.159263 | a_wire.at source.attribute-argument |
| methods-getter-arity | 0.039905 | 0.092994 | 0.000178 | 0.163863 | a_wire.at source.attribute-argument |
| methods-two-rules | 0.037556 | 0.104373 | 0.000184 | 0.169799 | a_wire.at source.cte.duplicate |
| records-sample | 0.036335 | 0.099861 | 0.000982 | 0.166349 | 217 |
| records-three | 0.037062 | 0.062495 | 0.000181 | 0.131930 | 29 |
| records-order | 0.038206 | 0.092409 | 0.001096 | 0.166378 | 20 |
| records-rename | 0.036793 | 0.097697 | 0.001000 | 0.169856 | 20 |
| records-add | 0.037275 | 0.124866 | 0.001246 | 0.193938 | 31 |
| records-remove | 0.038242 | 0.104914 | 0.000999 | 0.174898 | 10 |
| records-changed | 0.036410 | 0.427012 | 0.001331 | 0.498227 | 21 → 20 → 31 → 10 |
| records-new-names | 0.041345 | 0.094232 | 0.000993 | 0.167373 | 217 |
| records-no-meta | 0.035535 | 0.053470 | 0.000153 | 0.116507 | main.at source.cte.meta-capability |
| records-revoked | 0.039009 | 0.517454 | 0.001326 | 0.587773 | 217 → main.at source.cte.meta-capability → 217 |
| records-no-scalar | 0.035889 | 0.064056 | 0.000173 | 0.128275 | main.at source.cte.capability |
| records-recovery | 0.036657 | 0.156458 | 0.001030 | 0.224645 | main.at source.cte.duplicate → 217 |
| records-wrong-type | 0.040180 | 0.092508 | 0.001253 | 0.166797 | main.at source.type-mismatch |
| records-unknown | 0.037550 | 0.092865 | 0.001256 | 0.160578 | main.at source.undefined |
| records-readonly | 0.039354 | 0.059673 | 0.000164 | 0.133096 | main.at source.immutable-field |
| records-eight | 0.036479 | 0.062863 | 0.000229 | 0.128903 | 13 |
| records-plain | 0.037192 | 0.061430 | 0.000186 | 0.133963 | 1 |
| records-nested | 0.039027 | 0.091031 | 0.000632 | 0.163173 | 218 |
| records-empty-input | 0.036366 | 0.084356 | 0.000602 | 0.156356 | 0 |
| records-position | 0.040475 | 0.066652 | 0.000160 | 0.142524 | main.at source.attribute-position |
| records-duplicate-rule | 0.045157 | 0.056987 | 0.000172 | 0.133629 | main.at source.attribute-duplicate |
| records-generic | 0.038192 | 0.055330 | 0.000176 | 0.125945 | main.at source.cte.record |
| records-generic-shadow | 0.036379 | 0.058371 | 0.000167 | 0.126194 | main.at source.cte.record |
| records-alias | 0.036855 | 0.061856 | 0.000173 | 0.130673 | main.at source.cte.duplicate |
| records-type-clash | 0.038850 | 0.057797 | 0.000175 | 0.127208 | main.at source.cte.duplicate |
| records-late-clash | 0.036644 | 0.061441 | 0.000170 | 0.131664 | main.at source.cte.duplicate |
| records-field-clash | 0.036021 | 0.063780 | 0.000165 | 0.131933 | main.at source.cte.duplicate |
| records-odd | 0.039562 | 0.060719 | 0.000163 | 0.132463 | main.at source.attribute-argument |
| records-named | 0.039767 | 0.064031 | 0.000191 | 0.134924 | main.at source.attribute-argument |
| records-non-string | 0.036638 | 0.060229 | 0.000190 | 0.133923 | main.at source.attribute-argument |
| records-empty | 0.036880 | 0.060059 | 0.000184 | 0.129217 | main.at source.cte.name |
| records-empty-record | 0.036418 | 0.061183 | 0.000168 | 0.134649 | main.at source.cte.name |
| records-bad-tag | 0.035925 | 0.065474 | 0.000188 | 0.132598 | main.at source.cte.name |
| records-keyword | 0.035776 | 0.070369 | 0.000164 | 0.141859 | main.at source.cte.name |
| records-invalid | 0.044021 | 0.059622 | 0.000168 | 0.145748 | main.at source.cte.name |
| records-long | 0.036712 | 0.066464 | 0.000207 | 0.136195 | main.at source.cte.budget |
| records-too-many | 0.037599 | 0.069588 | 0.000171 | 0.148117 | main.at source.cte.budget |
| probe-reading | 0.038170 | 0.095448 | 0.001033 | 0.170593 | 121 |
| probe-alternate | 0.037113 | 0.104942 | 0.001513 | 0.182765 | 210 |
| probe-rename | 0.038115 | 0.102183 | 0.001045 | 0.172655 | 120 |
| probe-add-field | 0.037004 | 0.108641 | 0.000982 | 0.177756 | 131 |
| probe-unselected | 0.036850 | 0.104914 | 0.001023 | 0.171367 | 121 |
| probe-runtime | 0.040535 | 0.073005 | 0.000167 | 0.147528 | 121 |
| probe-warm | 0.037097 | 0.168502 | 0.001105 | 0.242299 | 121 → 121 |
| probe-changed | 0.036427 | 0.290865 | 0.001236 | 0.370076 | 121 → 120 → 131 |
| probe-generic | 0.038056 | 0.102766 | 0.001114 | 0.173778 | 1021 |
| probe-generic-warm | 0.036180 | 0.173810 | 0.001644 | 0.243546 | 1021 → 1021 |
| probe-generic-rename | 0.036292 | 0.100813 | 0.001076 | 0.167355 | 1020 |
| probe-functions | 0.037069 | 0.070013 | 0.000171 | 0.136584 | 37 |
| probe-missing | 0.040293 | 0.060685 | 0.000165 | 0.129779 | main.at source.undefined |
| probe-duplicate | 0.035632 | 0.069162 | 0.000169 | 0.135918 | main.at source.duplicate |
| probe-no-meta | 0.043675 | 0.093125 | 0.000608 | 0.168692 | main.at source.cte.meta-capability |
| probe-no-scalar | 0.044004 | 0.070629 | 0.000182 | 0.152293 | main.at source.cte.capability |
| probe-unknown-type | 0.037991 | 0.119802 | 0.000599 | 0.192305 | main.at cte.meta/unknown-type |
| probe-bad-result | 0.039560 | 0.090675 | 0.001269 | 0.160910 | main.at source.type-mismatch |
| probe-recovery | 0.037026 | 0.187594 | 0.001148 | 0.256772 | main.at source.type-mismatch → 121 |
| probe-revoked | 0.037323 | 0.247990 | 0.001368 | 0.318046 | 121 → main.at source.cte.meta-capability → 121 |
| probe-local-query | 0.036623 | 0.095780 | 0.000631 | 0.167206 | 102 |

首轮固定组基于同一预建清单执行 run4，外层 53.281386。ace-source 1510/1510，ace-comptime 141/142。已选未执行 0。原有 x86_64 Windows dev 的 ace-comptime::conformance 下 cte_resources_tests::cte_resources_request_wall_real_ten_seconds 25.057520，32 次查询请求按时被中断，4 次查询的合法对照在 crates/comptime/tests/cases/cte_resources_tests.rs 第 504 行得到 cte.resource.deadline，13227.9415 毫秒超过 10000。run4/results.json SHA-256 a012aac4a4f5eabc9b7de524bb53b73ac31531e119906f49c174df7125dbbf49。未修改测试、规模、限时或源码。第二次用相同命令改输出目录为 run5，外层 63.125000。ace-source 1510/1510，ace-comptime 137/142，已选未执行 0。run5/results.json SHA-256 232637ee54e6f4c3a59ec2293dbce3590538dbae69888142758dbc3199de3abd。旧组 ace-comptime::conformance 出现下列异常，不能从空值单独确定原因。

| 用例 | 秒 | 实际 |
| --- | ---: | --- |
| cte_first_tests::cte_first_store_restore_new_process | 23.197047 | Null，期望 42 |
| cte_first_tests::cte_first_sum42_real_av_and_backfill | 23.584064 | 请求 23513 毫秒，deadline |
| cte_first_tests::cte_first_bool_branch_flips_native_exit | 23.695003 | 请求 23650 毫秒，deadline |
| cte_adapter_tests::cte_adapter_restart_chunks_share_store_across_processes | 23.779259 | Null，期望 42 |
| cte_resources_tests::cte_resources_request_wall_real_ten_seconds | 35.093116 | 四次查询对照 14362.6691 毫秒，deadline |

16:54:12 测得机器负载 99%，其他构建仍在进行。相同预建清单，最终仅降低本轮 nextest 并发数至 4，保留完整组与全部阈值。核对三轮选中项及源码状态一致。复测上述截止用例总时长含故意触发的 10 秒截止，为 15.850629。

cargo build --locked --offline --manifest-path scripts/full-regression-driver/Cargo.toml 用时 0.361385。cargo t --list 为 1.361829。cargo t ace-source ace-comptime --select-only 为 0.146803。实际执行使用固定驱动，两组未裁减。

- python -B scripts/fixed-tests.py ace-source ace-comptime --prepare-only --debug-tools --out "$s/prep4"。外层 915.699949，驱动 914.541950。prep4/prepared.json SHA-256 4bc92293188674eb6f8290cce50c4876af4ba7f9c6925dcb394e70945a9aca72。
- $env:NEXTEST_TEST_THREADS="4";python -B scripts/fixed-tests.py ace-source ace-comptime --run-prepared "$s/prep4/prepared.json" --out "$s/run6" --timings。外层 78.504935，驱动 76.376055。run6/results.json SHA-256 d0182ee697164ff92df6c7ee293815a22e5574f539b28c61ce09971b3aa64fab。源码状态一致，debug_tools、gate_passed 和子进程核验通过。gatesok.py 在 0.049285 内核对 1652 个成功事件。已选未执行 0。nextest 跳过含配置筛除与显式忽略，不叠加、不计成功。未另计的准备与清理包含在外层。
- ace-source 通过 1510/1510。制备归档 254.833243，发现 0.703580，执行 49.739772，组计 50.510150。nextest 跳过 1。显式忽略项为 link::tests::run_exe_60s_deadline_bounds_descendant_pipe_hold。
- ace-comptime 通过 142/142。制备归档 226.486595，发现 3.530607，执行 22.283858，组计 25.828623。nextest 跳过 19。显式忽略项为 cte_resources_tests::resources_revision_cost_probe、cte_resources_tests::resources_short_cost_probe。

16:39:18 运行 python -B native4.py native4，核对归档中 ace-core lib 二进制与实测程序 SHA-256 c6f72e9621f176459dffbd04d3e8ea43b276f398dfd1248769fc0444d664ccd6。列名 0.131639，含归档核对、列名和逐项 --exact --nocapture 合计 1.595043。下列 7 个新增原生测试均已计入固定组通过数。

| 原生用例 | 外层秒 | 结果 |
| --- | ---: | --- |
| a_matching_record_is_not_an_entity | 0.189836 | 通过 |
| a_repeated_target_cannot_get_a_second_id | 0.184934 | 通过 |
| alias_count_and_prefixed_name_budgets_are_checked_before_emission | 0.157965 | 通过 |
| duplicate_ids_retired_keys_and_aliases_are_reserved | 0.177021 | 通过 |
| invalid_history_and_absent_primary_report_the_registry_site | 0.167406 | 通过 |
| method_policy_checks_the_resolved_entity | 0.171776 | 通过 |
| reversed_aliases_use_id_order_and_nominal_generated_payloads | 0.148727 | 通过 |

#### T-05 · V05 · AC-04

SD-01 与 SD-02 见 auto-lang 7e18869d7f76c880dc0a887d02f8265f8ee996ee，相对实测 78c320c09e69748ca66ff3473f99ced066502346 仅 docs/specs/ace-migration/m2-metaprogramming.md 有改动。SD-03、路线、README、对照和实测见 Autustry 9429ca8b72bc3c80c14fc6b46c84236c8558b023。未修改 AGE、WindRest、共享 rust/ 或 specs.json，未运行图形回归、其他后端或全仓周期性批次。

verify.py 核实依赖、分支、批准快照、git diff --check、文档和 Python 语法、两仓未落地合并预览。应用预览树 a2073e928e218cc959b7faecaef48e83fd13f819，核验耗时 1.369825。计划在共享 main，预览文档检查 63 574 37 errors [] wall 0.08133289999386761。后续合入须处理 013 至 016 依赖并复核实际合入结果。

stage: work · outcome: execution_done · next: review。T-01 至 T-05、AC-01 至 AC-03 实施验证完成，AC-04 交独立终审。

### 2026-12-29 · stage: work · PLAN-017 r1 · 文档复核

终审指出实测报告中“所有字段为零值”可能将 kind 误读为零。暂停终审提交，仅在 docs/reports/cte-registry.md 澄清载荷字段为零值，kind 初始为活动类型编号或 -1，active 为 false。Autustry 最终候选 e0ba4bf8f531c1b1db6234f095c48abf7fb5b960，相对实测 9429ca8b72bc3c80c14fc6b46c84236c8558b023 仅此一处文档差异。auto-lang 仍为 7e18869d7f76c880dc0a887d02f8265f8ee996ee。复用输入不变的 V01 至 V04。16:59:05 运行 verify.py 0.999070，核对唯一文档差异与 V05，预览树 d95f074a73bb4d21bd5dc33c88344a3beb2ca9a1，63 份 Markdown、574 条链接和 37 个 Python 文件无错误。原批准范围和 AC、SD 不变。outcome: execution_done · next: review。

### 2026-12-29 · stage: review · PLAN-017 r1

review_scope: final · outcome: pass · next: merge。批准 af6cd7e828c27ee1b03578c39841d88d659843d1，执行交接 91a50e48f3c1f77e2226883d7da15df9ea3d4030。独立终审见 plan-017-cte-registry 分支 docs/reviews/017-cte-registry.md，仅复审文档提交 eaa88bf81bb133b26d1b352430a7642d78f7ceae。Autustry 候选 e0ba4bf8f531c1b1db6234f095c48abf7fb5b960。auto-lang 候选 7e18869d7f76c880dc0a887d02f8265f8ee996ee，相对实测 78c320c09e69748ca66ff3473f99ced066502346 仅补充规范。AC-01 至 AC-04 通过，SD-01 与 SD-02 属于 auto-lang，SD-03 属于 Autustry。

本轮验证普通 Auto AV 中的稳定编号、注册绑定、类型工厂、生命周期钩子和实际实例调度。保留 013 至 017 开发分支。T-07 尚未执行，交付时先处理依赖，再核对两仓合并结果、固定组并集和实际消费入口。

### 2026-12-29 · stage: merge · PLAN-017 r1

prepared · 批准方案核对通过。终审 Git 对象 980fe46981fba96d020a4f58ca85e75008603143。受审候选 e0ba4bf8f531c1b1db6234f095c48abf7fb5b960 在主线对应 d52c1e44f9c015033382fc93140e3fe4e92553c3。三组固定测试共通过 1664 项，原有忽略 3 项，已选未执行 0 项。统一准备 159.553019 秒，运行 86.001883 秒。复核 018 的 AV、账本、规模和帧共 455 项冻结记录，输入摘要一致。

landed · auto-lang master 1395e53b930e71b9bee890b41b3b1552b8db2abb → 7e18869d7f76c880dc0a887d02f8265f8ee996ee。Autustry main 快进 216d00fc45e1beccb61839df1a4a2e991412178b → d4967b137ff372e364ed5b12694f952dca974715。range-diff 等价，0c546090e1 → b795c6356a，691d8ae76f → d018b18210，c9f796d0be → 994147f9b7，711ad4ecf0 → 0bfdc4e3f0，d7d088f205 → 8fda98cb71，9429ca8b72 → 07d140efc7，e0ba4bf8f5 → d52c1e44f9，eaa88bf81b → d4967b137f。

canonical_verified · 交付树 b89b3bec9479f08fd9224c3c782d16884a9f97d9 与预览一致。规范对象、实际执行清单和限制见[联合核验](../../reports/013-020-integration.md)。

archived · 7/7，见[交付报告](../../reports/017-cte-registry.md)及[独立终审](../../reviews/017-cte-registry.md)。

cleaned · 归档提交 5af833658e5ca5fb79ea80dfc00c3aa0010e34ae。两仓各一棵开发树及对应分支已移除。登记目录 autustry-cte 下的 1500 个文件已清理，共 283642975 字节。位置、祖先、状态及 wt-guard 均已验证。登记表已刷新。跨计划清理合计与批次检查见[联合核验](../../reports/013-020-integration.md)。

## 10. 待澄清事项

无阻断。运行入口为普通 Auto AV，图形回归与其他后端不在此计划。
