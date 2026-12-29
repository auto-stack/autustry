---
plan_id: PLAN-018
plan_revision: 1
review_scope: final
reviewer: Codex /root/review18
reviewed_at: 2026-12-29
outcome: pass
approved_plan: 7bb2cfd67b45ff479ad3509bbb3fdebc8bc55577
work_handoff: ea80a2c52baeb2cbe44f7e37cf256cb8efef643d
base_commit: eaa88bf81bb133b26d1b352430a7642d78f7ceae
reviewed_commit: 42334ee58bb16e0b2d53feb68deb68adfce9716d
av_tested_commit: 5fe82ebaea6617013e20c5c3916212147b22b513
scale_tested_commit: 71b72224918a0e911c47739fd56aa690b37b6a20
language_commit: 7e18869d7f76c880dc0a887d02f8265f8ee996ee
worker_source_commit: 78c320c09e69748ca66ff3473f99ced066502346
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-018 r1 · 实体分组、对象池与批量调度独立终审

**通过。** 独立抽验 15 项全部通过。帧中重复请求移除同一成员仅触发一次移除钩子，未访问的选中成员仍完成本轮更新。万级样例一次访问 10,000 个真实生成实例，共 158 批。复用对照在 4,096 个位置中替换 2,048 个实例，槽位数保持不变。

## 基线与职责

独立审查者未参与实现。本次只在 D:/autostack/.wt/autustry-018/autustry 的 plan-018-entity-scheduler 分支单独提交本文。共享计划在 D:/autostack/autustry 的 main 分支 docs/plans/018-entity-scheduler.md。批准、交接、017 基线与候选提交见页首。将勾选状态还原为空后，从 §1 标题到 §9 标题前的批准文本与交接文本相同，UTF-8 SHA-256 为 ca5566ae45b2da52ea5ae5bd099c0586a39de3ac22a671167fc684a9497a0d6f。

候选树 d4644e00d3484bfb27aa8f0ce97e2891b862d06e。语言树 D:/autostack/.wt/autustry-017/auto-lang 的 autustry-017-cte 分支相对预建 worker 的源提交仅改动 m2-metaprogramming.md。核对三树分支、祖先、干净状态、批准范围和 git diff --check 共 0.431587 秒。AV 实测到规模实测只改 tests/cte/scale.py，后者到候选只改说明文档。预建工具自 0d33d5ceef9cebaf030b7a8c39431b8cde458eca 后未变。

## 验收与文档

- **AC-01 · V01、V02 通过。** 只读核实本地 Mindustry 40da0047a1b78bd11d384ca5ea82e5722b84e0b5 与[源码报告](../reports/java-entity-scheduler.md)的 17 个区段，0.135763 秒。EntityProcess 第 233–274、499–514、604–720 行负责选组、组内位置和延迟归还。EntityGroup 第 88–99、258–327 行使用实时游标，B 在自己的更新中移除前面的 A 时，尾项补到首位，B 可能重复访问。Logic 第 464–500 行明确了回收、物理、组更新及碰撞的顺序。[应用实现](../../examples/cte/scheduler/world.at)引用 017 生成的 Slot，复用前从工厂模板重置载荷，每项执行 add。总表与子组的尾项独立补位。两项不同的尾成员移位后都能按原票号再次移除。跨类型复用后拒绝旧票，末代票号用完后永久退役。
- **AC-02 · V02、V03 通过。** begin 固定选择与批宽，advance 保留组和组内游标。帧中 despawn 去重排队，提交时再次校验票号。帧末才脱组并执行 remove，下一次有效 begin 或帧外 updatePooling 后才能复用。实测 mutation 在第一批后请求移除已访问和未访问的成员，且同时尝试创建、清空、回收和提前提交。最终访问 6、移除 4、存活 2。clear 重复调用再补满，5 个槽均复用。修改 017 的 Alarm 更新量会改变[示例](../../examples/cte/scheduler/main.at)结果，重复别名则在绑定期失败。
- **AC-03 · V04 通过。** [规模程序](../../tests/cte/scale.py)逐项检查存活载荷、类型、双向位置、批数、访问、回收和复用量，外层另核对输入摘要、返回值和调用次数。实测 4,096 位置稀疏场景连续四帧每帧只访问 512 项，满载与筛选均符合预期。独立重算[报告](../reports/entity-scheduler.md)的 15 组单帧统计与 3 组连续帧差分，结果一致。
- **AC-04 · V01 至 V05 通过。** 候选检查 62 份 Markdown、599 条相对链接和 40 个 Python 文件，0.095173 秒，无错误。复用实施方未落地合并预览树 9aa0279d333b047590a51cbcbc3e2c8191acf6f4，后续共享提交仅更新计划交接。完整旧例证据见下。未发现影响验收的遗漏。

SD-01、SD-02 冻结在[首版对应与后续重构](../designs/autustry-game.md#首版对应与后续重构)。[路线](../roadmaps/autustry.md)、[根说明](../../README.md)、[复验步骤](../../examples/cte/README.md#实体分组与批量调度)及两份报告均区分普通 AV 行为验证和独立宿主规模测量。没有语言或 AGE 接口变化，未写旧 specs.json。

## 终审抽验

2026-12-29 17:31（UTC+8）两次检查机器进程、创建时间、父链和命令行，分别 0.321833、0.362441 秒。另有 PLAN-1526、musk-169 测试及图形构建。按用户隔离并行授权运行单例，各自使用新临时目录，等待 0 秒。Windows x64、CPython 3.14.2、Rust 1.98.0 dev 预建程序。二进制、宿主源码和语言锁文件核对 0.042581 秒。无独立发现阶段，无构建，未新增常设用例。

运行 `python -B tests/cte/scheduler.py --worker W --case NAME` 与 `python -B tests/cte/scale.py --host H --size N --mode M --frames F`。批宽 64，规模 64 加 `--compare-worker W`。串行墙钟 11.245016 秒，单项最长 2.099374 秒，均含子进程、断言与清理。模块各列按下表单例秒数累加，外层还含解释器启动与退出。选中项目未跳过，余项复用实施证据。

| 模块 | 通过 | 本次未抽 | 准备秒 | 检查秒 | 清理秒 | 逐项外层合计秒 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| scheduler.py | 10 | 9 | 0.456140 | 3.250321 | 0.124043 | 4.142342 |
| scale.py 含重复轮次 | 5 | 63 | 0.251367 | 6.587613 | 0.090224 | 7.101329 |

前十项末列为值或诊断及调用数。规模项名称为初始数、模式及帧数，末列为访问数、批次及 AV 步数。

| 用例 | 准备秒 | 检查秒 | 清理秒 | 外层秒 | 观察 |
| --- | ---: | ---: | ---: | ---: | --- |
| sample | 0.043625 | 0.322334 | 0.013975 | 0.407902 | 52122 / 60 |
| upstream | 0.041246 | 0.338588 | 0.014645 | 0.420792 | 52142 / 60 |
| bad-registry | 0.045892 | 0.199686 | 0.000251 | 0.277367 | source.cte.duplicate / 0 |
| separate-tails | 0.058612 | 0.337776 | 0.012989 | 0.450051 | 33 / 48 |
| deferred | 0.044181 | 0.320597 | 0.013993 | 0.405379 | 42 / 32 |
| exhausted | 0.051483 | 0.326698 | 0.013419 | 0.420084 | 1 / 29 |
| clear | 0.040818 | 0.319912 | 0.013761 | 0.402472 | 55 / 65 |
| resume | 0.041746 | 0.310680 | 0.013810 | 0.400936 | 7127 / 45 |
| mutation | 0.040697 | 0.352837 | 0.013831 | 0.436287 | 642 / 63 |
| stale | 0.047840 | 0.421213 | 0.013369 | 0.521072 | 131 / 205 |
| 64-dense-1 | 0.043913 | 0.694696 | 0.030040 | 0.799872 | 64 / 2 / 144757 |
| 1024-filter-1 | 0.053751 | 0.546606 | 0.014650 | 0.655911 | 512 / 8 / 2056391 |
| 4096-refill-1 | 0.051763 | 1.516348 | 0.012217 | 1.616693 | 4096 / 64 / 15234481 |
| 4096-sparse-4 | 0.047476 | 1.830824 | 0.020461 | 1.929479 | 512 / 8 / 24636268 |
| 10000-dense-1 | 0.054464 | 1.999139 | 0.012856 | 2.099374 | 10000 / 158 / 21900121 |

## 复用的实施证据

目录 D:/autostack/plan-artifacts/plan-018/autustry-cte/。独立核查四套输入、用例清单、逐项日志、摘要、计时及规模统计共 0.366340 秒。原 340 项 AV 和 28 项清单均通过。AV 含新增 19 项调度，合计 415 次请求。规模 64 的五个模式均与普通 worker 对照。全部用例有外层计时，无跳过。明细见共享计划 §9。

| 实施记录 | 通过 | 外层累计秒 | 最长秒 | suite.json SHA-256 |
| --- | ---: | ---: | ---: | --- |
| av1 | 359 | 87.564762 | 0.977754 | c6f640b529e67c1ba054dbe6f06cc4a5795690375cfea14e012953c0d1f2b092 |
| ledger1 | 28 | 8.076653 | 1.644187 | 1ad4fbae7731e1e7279fdc9c4f9ec636dc22f5ba77b8479da5ca5e58d5b6ec6a |
| scale2 | 50 | 86.135614 | 8.523320 | 731d335f1e2c9df35af46c28408d0234dea8950ee1f3ac5dc1564f1ddaf6c27d |
| frames1 | 18 | 28.730835 | 2.343289 | ef588c5122280819314ba79993c7fc176fb63ed5046dc867b6ade2abf1bec530 |

| 输入 | SHA-256 |
| --- | --- |
| W · worker/av-worker.exe | 7762418036871dd0ce619aecb2374c665d9b108a6ad0dd264e2966a53a4291fe |
| H · host/target/debug/scheduler-host.exe | 6d719f87fb7fca9ab204532bc36bf0a3332819d8beba5632d8f82a25dbc851e8 |
| tools/cte/scheduler_host.rs | 0fa6589512f7c1e6d265ee7bbbda6a0212eb6a44b030c0ee590b836d7bca4253 |
| auto-lang Cargo.lock | 95d3482696657d4b1765097b9acde232acb82606bac400c739f704a893d90cf1 |

[准备入口](../../tools/cte/prepare_scheduler.py)仅在测试前显式离线构建，实施阶段耗时 50.228796 秒。审查 [scheduler.py](../../tests/cte/scheduler.py)、[probe.send](../../tests/cte/probe.py)、scale.py 与[测量宿主](../../tools/cte/scheduler_host.rs)的调用路径，缺失二进制即失败，无隐式构建。普通 worker 默认 100 万步，早期 4,096 和万级探针超预算。H 通过现有 AV API 单独配置 3,000 万步、64 MiB 槽计量和 6 秒执行上限。独立万级实测执行 1712.5946 毫秒、40,012 次调用、峰值计费 22,881,496 字节，包含创建和逐项断言。耗时不能外推到游戏帧率，槽计量不能换算成进程内存。

## 后续交付

无阻断项。结论限单线程 Auto 样例、同一 World 内的票号和两个显式分组。未验证图形宿主帧循环、空间索引、网络、持久化或其他后端。语言代码未改，未重跑语言固定组。共享计划 §9 由计划维护者回填。T-07 后续按 013 至 017 依赖顺序核对主线变化、合并后实际回归及归档。本次未合入、推送或清理。
