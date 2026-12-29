---
plan_id: PLAN-017
plan_revision: 1
review_scope: final
reviewer: Codex /root/final17
reviewed_at: 2026-12-29
outcome: pass
reviewed_commit: e0ba4bf8f531c1b1db6234f095c48abf7fb5b960
tested_commit: 9429ca8b72bc3c80c14fc6b46c84236c8558b023
language_commit: 7e18869d7f76c880dc0a887d02f8265f8ee996ee
language_tested_commit: 78c320c09e69748ca66ff3473f99ced066502346
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-017 r1 · 实体注册、工厂与生命周期独立终审

**通过。** 016 生成的两种实体经包绑定登记，普通 Auto 的 World 同时持有两个 Pulse 和一个 Alarm。移除实例 2 并在原位分配实例 4 后，再次用票号 2 删除无效。第三次更新后，三个位置的值分别为 67、1、17。调换两个组件更新方法的优先级，入口返回值由 670117 变为 370117。两次均有 52 次运行时调用。

## 基线与职责

独立审查者未参与实现，只在应用候选树单独提交本文。共享计划在 D:/autostack/autustry 的 docs/plans/017-cte-registry.md，批准 af6cd7e828c27ee1b03578c39841d88d659843d1，首次交接 1fc6244a48274dc04e9f5e37a0135c7ce70d8d8c，澄清后交接 91a50e48f3c1f77e2226883d7da15df9ea3d4030。§1 标题起至 §9 标题前还原任务勾选后，批准与交接内容相同，UTF-8 SHA-256 为 aeadd8084fbc48a58c4f1a7a1f55fbedba84b0132730c31b50551b3a5587eb08。

两棵实施树位于 D:/autostack/.wt/autustry-017/。检查登记路径、分支、016 祖先和审查前干净状态。实测提交到候选仅有文档差异。

| 仓与分支 | PLAN-016 基线 | PLAN-017 候选 | 候选树 |
| --- | --- | --- | --- |
| autustry · plan-017-cte-registry | 059166f54c293e5136fd3b3cb6cd8c348f9eeed1 | e0ba4bf8f531c1b1db6234f095c48abf7fb5b960 | 064a2a1a4a30bf504b7efbd60fd487a323c5bef4 |
| auto-lang · autustry-017-cte | 1395e53b930e71b9bee890b41b3b1552b8db2abb | 7e18869d7f76c880dc0a887d02f8265f8ee996ee | e9e0c5197494069611cae4e8653c55a8d08e2678 |

## 验收与文档

- **AC-01 · V01 至 V03 通过。** 核对[处理器报告](../reports/java-entity-registry.md)引用的本地 Mindustry 40da0047a1b78bd11d384ca5ea82e5722b84e0b5 的 15 处源文件区段和 50 个历史编号。EntityProcess.java 第 294–324、748–825 行处理额外名称、沿用旧编号、按历史最大值追加并生成两种查找。640–646、499–514 行区分工厂与入组保护。旧 worker 可以运行 016，遇到新标注报 source.attribute-unknown。[离线工具](../../tools/cte/entity_ids.py)按上一版清单校验一批新增键，保留空洞与退役键，拒绝改号。编译器 record_expansion/registry.rs 检查当前声明的规范十进制、键和别名。另以符号去重，按 ID 排序。重排声明后值和调用数不变，退役项及同一实体的两个导入别名均不能抢占另一项。
- **AC-02 · V02、V03 通过。** packages/binding/record_rounds.rs 先记下 ct_entity 输出身份，再按轮次等待所有输入。原生 component_tests/registry.rs 检查真实类型、字段次序、八个方法的接收者、来源和绑定记录。record_expansion/registry_emit.rs 生成普通记录和方法。create 设置只读 kind 和未入组状态。生命周期按活动位和类型分派，在局部副本调用一次合并后的方法并写回。[管理器](../../examples/cte/registry/manager.at)使用票号识别实例，单独复用存储位置。重复操作、移除中间项、异类复用、清空再分配及无钩子类型均符合预期。
- **AC-03 · V02 至 V04 通过。** cst/project.rs 限定普通包标注和参数。record_expansion.rs 检查空规则、两项权限及方法冲突。沿用包的总字段、类型、轮数预算。[运行用例](../../tests/cte/registry.py)核对输入摘要、值、调用数及错误阶段和跨度。手写同形记录与投影均不能注册。错误钩子、别名占用历史键等拒绝路径无运行调用。恢复合法输入后得到原结果。[probe.send](../../tests/cte/probe.py)只启动显式提供的预建 worker 的 case-serve，缺失程序时失败。[清单用例](../../tests/cte/ledger.py)只调用 Python 工具并核对没有改写文件。未发现按需构建分支。
- **AC-04 · V05 通过。** 两仓 git diff --check 通过，基线、批准快照与 Java 来源核对 0.750368 秒。应用候选检查 59 份 Markdown、570 条相对链接和 37 个 Python 文件，0.066784 秒。复用实施阶段合并预览 d95f074a73bb4d21bd5dc33c88344a3beb2ca9a1，后续共享仓只补充交接。初次交接的[实测报告](../reports/cte-registry.md)将初始值表述为所有字段为零。实施者已澄清零值仅指载荷，kind 为活动类型编号或 -1，active 为 false。核对唯一改行与 factory、invalid 的观察结果相符。

SD-01、SD-02 冻结在 auto-lang 的 docs/specs/ace-migration/m2-metaprogramming.md「包内实体注册与生命周期」。SD-03 冻结在[首版对应与后续重构](../designs/autustry-game.md#首版对应与后续重构)。[路线](../roadmaps/autustry.md)、README 和[五文件样例](../../examples/cte/README.md#实体注册与调度)范围一致。未写旧 specs.json。

## 终审抽验

2026-12-29 16:57（UTC+8）检查全机编译及测试进程、命令、创建时间与父链。另有 PLAN-1526、168 和桌面应用构建。按用户隔离并行授权运行独立单例，等待 0 秒。Windows x64，CPython 3.14.2，Rust 1.98.0 dev 预建 worker。未构建、未重跑统一组、未新增常设测试。

在应用树运行 `python -B tests/cte/registry.py --worker PATH --case NAME` 与 `python -B tests/cte/ledger.py --case NAME`。每项单独进程，包括子进程、断言和清理。公共准备与二进制核对 0.058656 秒，无独立发现阶段。抽验总墙钟 10.348390 秒，最长单项 1.541285 秒。其余项目复用已冻结的实施证据。

| 模块 | 执行通过 | 本次未抽 | 准备秒 | 测试秒 | 清理秒 | 逐项外层合计秒 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| registry，24 次 AV 请求 | 18 | 40 | 1.256384 | 7.200755 | 0.422374 | 9.533677 |
| ledger | 5 | 23 | 0.361421 | 0.271599 | 0.001741 | 0.754393 |

前 18 项末列为值或诊断及运行时调用数。绑定诊断定位到 a_registry.at 的 ct_registry。后 5 项为离线工具的断言。

| 用例 | 准备秒 | 检查秒 | 清理秒 | 外层秒 | 观察 |
| --- | ---: | ---: | ---: | ---: | --- |
| sample | 0.061559 | 0.436019 | 0.010935 | 0.552669 | 670117/52 |
| reorder | 0.044128 | 0.335761 | 0.007677 | 0.418765 | 670117/52 |
| alias-retired | 0.047001 | 0.129493 | 0.000310 | 0.202461 | source.cte.duplicate/0 |
| two-aliases | 0.039547 | 0.133781 | 0.032962 | 0.233900 | source.cte.duplicate/0 |
| projection | 0.049442 | 0.123308 | 0.000216 | 0.201463 | source.cte.registry/0 |
| hook-signature | 0.042687 | 0.118980 | 0.160310 | 0.347320 | source.cte.method/0 |
| method-auth | 0.038689 | 0.116475 | 0.000275 | 0.182832 | source.cte.method-capability/0 |
| name-bound | 0.229046 | 0.246383 | 0.016325 | 0.523408 | 4/2 |
| retire | 0.153178 | 0.535210 | 0.020464 | 0.741276 | 4/4, 670117/52 |
| invalid | 0.043605 | 1.407411 | 0.053861 | 1.541285 | 1/6, 1/6, 1/6, 1/6 |
| repeat | 0.069485 | 0.351348 | 0.018407 | 0.495664 | 1111/12 |
| no-hooks | 0.070398 | 0.429639 | 0.010618 | 0.552507 | 1/6 |
| priority | 0.059415 | 0.394049 | 0.021830 | 0.520266 | 370117/52 |
| middle | 0.085811 | 0.454562 | 0.013805 | 0.603469 | 11/28 |
| reuse | 0.069192 | 0.498891 | 0.017149 | 0.630138 | 27/24 |
| clear | 0.061256 | 0.482258 | 0.013958 | 0.599288 | 31/34 |
| overflow | 0.046883 | 0.430168 | 0.014028 | 0.524248 | 1/7 |
| reg-recovery | 0.045060 | 0.577021 | 0.009243 | 0.662718 | 670117/52, source.cte.duplicate/0, 670117/52 |
| source | 0.043437 | 0.056035 | 0.000357 | 0.125122 | 与声明一致 |
| append | 0.036896 | 0.059448 | 0.000263 | 0.120794 | 20=echo 21=zeta |
| rebind | 0.212384 | 0.052016 | 0.000318 | 0.288949 | 拒绝改号 |
| drop-retired | 0.035844 | 0.050399 | 0.000320 | 0.108552 | 拒绝删除退役键 |
| exhausted | 0.032860 | 0.053701 | 0.000484 | 0.110976 | 拒绝继续分配 |

## 复用的实施证据

证据目录 D:/autostack/plan-artifacts/plan-017/autustry-cte/。独立核对输入、用例清单、日志、散列、执行事件与计时共 0.320681 秒。应用实测 9429ca8b72bc3c80c14fc6b46c84236c8558b023，语言实测 78c320c09e69748ca66ff3473f99ced066502346。清单实测 711ad4ecf06842181738a161bbe8bc53d679cb87 至应用候选的脚本、工具、锁文件与声明完全一致。

| 输入或证据 | SHA-256 |
| --- | --- |
| auto-lang Cargo.lock | 95d3482696657d4b1765097b9acde232acb82606bac400c739f704a893d90cf1 |
| worker4/av-worker.exe | 7762418036871dd0ce619aecb2374c665d9b108a6ad0dd264e2966a53a4291fe |
| final2/suite.json | db7444e505a8335e0dad77dcdecae5bf3d6137946786c3885388606ab76380a5 |
| ledger1/suite.json | 9e0b4c7d4ee445ea4f269a5fa7c91d0da7d41d478e72ed5ce6f02e74ba236a67 |
| native4.json | 3a4cc8fded6a90485fd00bc9a195db7bb6daa1af5c1c922e2c6bd8183f40ea1b |
| prep4/prepared.json | 4bc92293188674eb6f8290cce50c4876af4ba7f9c6925dcb394e70945a9aca72 |
| run6/results.json | d0182ee697164ff92df6c7ee293815a22e5574f539b28c61ce09971b3aa64fab |

- AV 首次预建 56.663895 秒，实测提交重建 0.652589 秒。all1 的 registry-overflow 超时 17.552055 秒，all2 的原有 components-free-call 超时 16.730083 秒。分开重测 0.314190 和 0.186781 秒。相同 worker、脚本及阈值的 final2 单轮完整通过 340/340，共 395 次请求，逐项外层合计 73.112512 秒，无跳过。新增 registry 58 项、69 次请求，逐项合计 15.104397 秒，最长 0.744693 秒。终审再次抽验 overflow 通过。早期超时原因未能单独确定。
- 清单 28/28，逐项合计 4.047007 秒，最长 0.234948 秒。无参整套 5.007881 秒。新增原生单测 7/7，核验、列名与执行合计 1.595043 秒，最长单项 0.189836 秒，已计入 ace-source。逐项记录见共享计划 §9。
- 固定组预建与三轮执行的源码状态 9c2f0607d0ad49c7f8130539fe5b34cf35bb1858969f9d0bb1f4e5411477ace0，配置摘要 2f9da79214a3ce067cbb3fb9e83559b7d4288b28cecb0d87813bddc824190eba。run4 和 run5 的 ace-comptime 分别有 1 和 5 项旧例失败。run6 仅调低 nextest 并发至 4，三轮选中集相同。按二进制及用例全名逐一比对最终 1652 个选中项及成功事件，未执行 0，子进程核验和 gate_passed 均通过。debug 预建外层 915.699949 秒，执行外层 78.504935 秒，清理未单列。nextest 跳过含配置筛除及显式忽略，不重复计数。

| 固定组 | 通过 | 发现秒 | 执行秒 | 组总秒 | nextest 跳过 | 显式忽略 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ace-source | 1510 | 0.703580 | 49.739772 | 50.510150 | 1 | 1 |
| ace-comptime | 142 | 3.530607 | 22.283858 | 25.828623 | 19 | 2 |

## 交付边界

无剩余阻断。结论限于普通 Auto 包与 AV 的静态登记。跨版本校验依赖调用方提供真实旧清单。一个槽按值持有全部活动类型的载荷，示例管理三个位置，调用方须经生成方法维护活动状态。未验证池化、多组筛选、网络与存档、宿主接入、其他后端或图形性能。

共享计划收据由计划维护者回填。T-07 留待后续合入两仓时处理 013 至 016 依赖、主线变化与实际合入验证，按实际差异复核 ace-source、ace-comptime、前序 ace-lowering 等受影响组的并集和 AV 消费端。未合入、推送、归档、清理或运行周期全批。
