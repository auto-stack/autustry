---
plan_id: PLAN-016
plan_revision: 1
review_scope: final
reviewer: Codex /root/final16
reviewed_at: 2026-12-29
outcome: pass
reviewed_commit: 11589c12ebdf7e20d9b55710d4b7b2947b9b41b1
language_commit: 1395e53b930e71b9bee890b41b3b1552b8db2abb
language_tested_commit: 1fdf128fdcf278ce6010f2f0fe0b45cb87ab9d35
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-016 r1 · 自动实体生成独立终审

**通过。** 仅导入 Bundle 一个根，包绑定器发现含隐式基础的五个组件，合成三个数据字段、六个访问器和两个行为方法。普通 AV 实例先经两个组件读写同一字段，再把结果投影到下一轮生成的快照。默认返回 211812，改变参与顺序后返回 161321。缺少所有者时在绑定阶段失败，恢复后结果回到 211812。

## 审查基线

独立审查者未参与实现。只在应用候选树单独提交本文。共享计划位于 D:/autostack/autustry 的 docs/plans/016-cte-entities.md。批准 1160299d4cb9ebbdf91fc17bbe37f71b372cc56a，初次交接 65eea39e6abd5cce6cbf515347ad2111dff220a7，规范澄清后交接 9ed07d1f51431b1ff57cf1a78344e5f5b8a000b5。将 §1 起至 §9 标题前的任务勾选还原后，批准与交接内容相同，UTF-8 SHA-256 为 013f105adba566ef0b15b728c4d0544262c5398a2e092ec855579a22f880c85a。

两仓均在 D:/autostack/.wt/autustry-016/。核对工作树登记、独立分支、015 终审祖先和提交前干净状态。语言实测提交到最终候选仅改规范。

| 仓与分支 | 015 基线 | 016 候选 | 候选树 |
| --- | --- | --- | --- |
| autustry · plan-016-cte-entities | c5e94541dbdd46c59f9394fac68d0bfd1722b2e4 | 11589c12ebdf7e20d9b55710d4b7b2947b9b41b1 | 31df199094ca65391c4a978e29554dcbeb3bb48d |
| auto-lang · autustry-016-cte | d2edf85323913168efc50c0d0030e7cccfed6488 | 1395e53b930e71b9bee890b41b3b1552b8db2abb | 11d9fa12f77ca858d229c942e6ffff70e6f05b30 |

## 验收结论

- **AC-01 · V01、V02、V03 通过。** 本地只读核对 Mindustry 40da0047a1b78bd11d384ca5ea82e5722b84e0b5 的 EntityProcess.java 55–69、338–356、437–470、931–994 行，确认基础组件、导入字段与重复拥有者、方法选择以及依赖去重。与[处理器对照](../reports/java-entity-generation.md)相符。旧版 AV 对 015 样例返回 1812，两个新标注分别报 source.attribute-unknown。新入口在 source/cst/project.rs 解析标注，packages/binding/record_rounds.rs 按显式导入和包内符号登记组件，record_expansion/entities.rs 沿已解析的记录字段和同包基础组件查环、去重。原生测试互换两个同名根的顺序，断言生成的字段下标不变，另包同名基础字段不进入布局。
- **AC-02 · V02、V03 通过。** collect_fields 按实际身份保留所有者的类型和只读标志，并核对借用名及标量类型。链接不占数据槽。方法按原名收集，缺少本组实现的节点仍参与传递依赖计数。复用 selection.rs 的签名、顺序与唯一胜者规则，merge_bodies.rs 检查源字段和实际槽的写权限，保留组件间的写入和组件内的提前返回。所有方法成功后才发布实体。原生测试检查含只读字段的实际布局、方法集合、来源与两个独立循环。[七文件样例](../../examples/cte/README.md#自动生成实体)与 project-method、all-rounds 贯通字段枚举、跨文件投影、访问器、方法重写和多组件裁决。
- **AC-03 · V02 至 V04 通过。** [验收脚本](../../tests/cte/entities.py)核对项目摘要、结果、运行调用数、失败阶段、文件及标注跨度。实测拒绝缺任一权限、重复绑定、环、只读写入、成员冲突和超预算。八个可达节点、三十二个行为组和八轮可用，分别再增一项失败。失败请求无运行调用。旧有 226 个 AV 用例未修改。脚本要求已存在的 worker，[probe.send](../../tests/cte/probe.py)只启动 case-serve，未见失败、缓存未命中或恢复时的构建分支。
- **AC-04 · V05 通过。** 两仓 git diff --check 通过。核对设计、路线、README、测试和示例。应用预览树 aea688d9e541e069354f7dcb3475ae313a167a82 后共享仓只改计划。应用候选独立检查 56 份 Markdown、537 条相对链接及 34 个 Python 文件，0.127238 秒。九份 Rust 文件及预建警告只读检查 7.242205 秒，八份通过 rustfmt，project.rs 存在原有格式差异。再按行比对 1.038919 秒，格式差异与构建警告均未指向本次改行。

## 终审实测

2026-12-29 16:13、16:15（+08:00）核对机器上编译及测试进程的命令、PID、创建时间和父链。另有 1526、168、206 及其他图形和构建任务。按用户隔离并行授权运行单例，等待 0 秒。使用 D:/autostack/plan-artifacts/plan-016/autustry-cte/ 下的 worker4/av-worker.exe，Windows x64、CPython 3.14.2、Rust 1.98.0 dev。未构建、未重跑统一组。

运行 `python -B tests/cte/entities.py --worker PATH --case NAME`，19 项、22 次请求均符合预期，无跳过。公共准备与二进制校验 0.072370 秒，合计 10.016523 秒。每项单独进程，最长 1.146902 秒。表中秒数包含启动、准备、请求、断言和清理。成功值均为六次运行调用，诊断均指向 b_make.at 的 ct_entity，运行调用数为零。

| 用例 | 准备 | 请求与断言 | 清理 | 外层 | 观察结果 |
| --- | ---: | ---: | ---: | ---: | --- |
| sample | 0.074238 | 0.282250 | 0.007170 | 0.411461 | 211812 |
| early | 0.067974 | 0.350704 | 0.007833 | 0.472208 | 110812 |
| priority | 0.066723 | 0.257497 | 0.007986 | 0.376966 | 161321 |
| higher | 0.062950 | 0.247101 | 0.007267 | 0.361972 | 120901 |
| diamond-tie | 0.064419 | 0.184846 | 0.000335 | 0.292890 | source.cte.ambiguous |
| two-roots | 0.065968 | 0.422566 | 0.007742 | 0.541651 | 681812 |
| repeated-path | 0.071955 | 0.265752 | 0.009528 | 0.389480 | 211812 |
| separate-base | 0.074297 | 0.281001 | 0.008324 | 0.422971 | 211812 |
| project-method | 0.084574 | 0.359375 | 0.008338 | 0.519183 | 211812 |
| all-rounds | 0.072325 | 0.451375 | 0.009243 | 0.617056 | 211812 |
| nine | 0.092100 | 0.273073 | 0.000451 | 0.466812 | source.cte.budget |
| method-limit | 0.116323 | 0.892365 | 0.040638 | 1.146902 | 211812 → source.cte.budget |
| alias-duplicate | 0.086202 | 0.266246 | 0.000413 | 0.441149 | source.cte.duplicate |
| fields-denied | 0.084559 | 0.261416 | 0.000331 | 0.446530 | source.cte.meta-capability |
| methods-denied | 0.098372 | 0.349336 | 0.000516 | 0.531127 | source.cte.method-capability |
| readonly-owner | 0.081628 | 0.329779 | 0.000403 | 0.495862 | source.cte.method |
| member-clash | 0.087522 | 0.291880 | 0.000411 | 0.456371 | source.cte.duplicate |
| path-to-self | 0.078439 | 0.320831 | 0.000467 | 0.482100 | source.cte.cycle |
| recovery | 0.084625 | 0.900253 | 0.007721 | 1.070866 | 211812 → source.cte.ownership → 211812 |

### 已解决的 SD-02 说明问题

初次交接的规范 9d039fc95b 把源方法名和标注名的限制写在一起。独立用 probe.send 创建三文件输入，在 parts.at 的 normal 组件 Root 声明 n 和返回 self.n 的方法，在 make.at 导入 Root 生成 Device，入口把 n 设为 4 并调用该方法。用 128 或 129 个 ASCII 字母 m 作为方法名，分别省略或显式声明优先级 0 的 normal 策略。字段对照只声明同长度字段并直接读值。每次使用独立临时目录。公共准备 0.082192 秒，含请求与清理共 1.323337 秒，未另计阶段。未新增常设测试。

| 变体 | 128 字节结果及耗时 | 129 字节结果及耗时 |
| --- | --- | --- |
| 无策略方法 | 返回 4，一次调用，0.347205 秒 | 返回 4，一次调用，0.169784 秒 |
| 字段 | 返回 4，零调用，0.190724 秒 | ct_entity 报 source.cte.budget，零调用，0.110805 秒 |
| 显式策略方法 | 返回 4，一次调用，0.193804 秒 | ct_component 报 source.cte.budget，零调用，0.228652 秒 |

实施者复现后仅澄清规范。1395e53b93 明确标注标识符和模板生成名称的上限，无策略方法仍按原名收集。六项与修订后的说明一致，符合批准的 SD-02。未更改行为或验收判据。

## 复用的实施证据

独立核实提交、实测版本、输入、程序散列、计时与逐项记录，完整复核 0.962379 秒。按二进制和用例全名比对两个固定组的选中项与成功事件。预建与执行源码摘要同为 6fc9702dd00f87c5aeaf02bd92aa484617e2e523caeff4e4e7e2ac3ddd151e95，配置摘要同为 2f9da79214a3ce067cbb3fb9e83559b7d4288b28cecb0d87813bddc824190eba。

| 输入或记录 | SHA-256 |
| --- | --- |
| auto-lang Cargo.lock | 95d3482696657d4b1765097b9acde232acb82606bac400c739f704a893d90cf1 |
| worker4/av-worker.exe | 001d7c2006a6c1a1dc194c9eb84c59aec11ab23bf3158d9ab83bbdebaa02911e |
| final2/suite.json | 074beafe71e286c68368ea81c4bc238e1080a2cd210f55695dac17303c087dbb |
| native4.json | f29581e0e03e7f6c57272d67494b46a086b7aebd43a0d5aa4343adb0f3ab897a |
| prep4/prepared.json | 495a2c6ad3c30194b9b444f88d3d526f7cede75ba22e445bcaeacc3e52a11a38 |
| run4/results.json | 5d128441d982d480509d89d59d174ea69d81aecf8a3a6e0b4f834b8d8bc81f18 |

AV 预建 3.879785 秒。282/282 项、326 次请求，无跳过。逐项外层累计 58.242870 秒，最长 0.606008 秒。新增实体 56 项、62 次请求，逐项累计 11.880222 秒，最长 0.506978 秒。首版原生夹具使用 shared 导致四例解析失败，换为 link 后重测并增加跨包隔离。最终七项原生单测均通过，最长 0.110640 秒，已计入 ace-source。首次失败与逐项耗时见共享计划 §9。三文件规范示例返回 71，运行调用两次，外层 0.193068 秒。

固定组 debug 预建外层 31.224891 秒，执行外层 33.779728 秒。gate_passed 与子进程核验通过。选中且执行成功 1645，选中未执行 0。收尾含在外层。nextest 跳过含配置筛除与显式忽略，不重复计数。

| 固定组 | 通过 | 发现秒 | 执行秒 | 组总秒 | nextest 跳过 | 显式忽略 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ace-source | 1503 | 0.614691 | 12.686889 | 13.335997 | 1 | 1 |
| ace-comptime | 142 | 1.964609 | 17.665055 | 19.644043 | 19 | 2 |

## 冻结文档与交付边界

SD-01、SD-02 对应 auto-lang docs/specs/ace-migration/m2-metaprogramming.md 的「按组件类型自动生成实体」。SD-03 对应[首版对应与后续重构](../designs/autustry-game.md#首版对应与后续重构)、[路线](../roadmaps/autustry.md)、[实测](../reports/cte-entities.md)及示例。未写旧 specs.json。结论限于普通 Auto 包和 AV 支持的字段及方法子集。Java 接口扫描、继承、持久编号、工厂、网络、序列化、宿主与其他后端未纳入。

无剩余阻断。T-07 留待后续合入两仓时处理 013 至 015 依赖、主线变化和实际合并结果，复核 ace-source、ace-comptime 和前序 ace-lowering 等受影响组的并集及 AV 消费端。此次未合入、推送、归档、清理或运行周期全批与图形回归。
