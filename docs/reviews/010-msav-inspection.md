---
plan_id: PLAN-010
plan_revision: 1
review_scope: final
reviewer: Codex /root/review10
reviewed_at: 2026-12-29
outcome: pass
reviewed_commit: c42ea0214b58c8c9963a7fb8274aea858d184eb5
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-010 r1 · 战役来源与统计检查器终审

**T-06 通过。** 范围为读取和核对两个 v11 文件、原版运行观测、在 AGE 显示统计及约定的兼容性检查。未验收在 AGE 中加载原版关卡、复现画面或运行原版规则。G4 和正式交付仍待后续工作。

## 批准与候选

本次为单独指派的终审，审查者未参与实现。主检出 `D:/autostack/autustry` 的 [PLAN-010](../plans/archived/010-msav-inspection.md) 工作交接提交为 `2e8aa866842b1d2f6aaf850fbeca1fcc6549cbe1`，状态 execution_done，5/7。批准快照 `345bb4e7484b1f61957ad51ff22bec14ff1ca5bd` 的父提交是 PLAN-009 交付 `25d32fd8da08763d20b5c3b1a441fab72885aecb`。归一化状态、日期、进度和勾选后，§9 之前的内容一致。

候选位于 `D:/autostack/.wt/autustry-010/autustry`，分支 `plan-010-msav-inspection`，实现树 `0f8014fb855b115f8a08b1a04e744511a0994166`。审前及记录结论前复核干净状态与版本。独立终审只提交本文件，工作区维护者另记 §9。未在主检出执行合并。

- Mindustry `40da0047a1b78bd11d384ca5ea82e5722b84e0b5`，原图树 `1feada7e8786c2ec87379f2693c260f352889011`。两份输入 SHA-256 及逐层分布摘要由 [格式测试](../../tests/inspection/test_msav.py) 固定。复核原版目录和独立构建目录身份、观测日志与图集文件摘要。
- Windows x64，CPython 3.14.2，auto-ui `5cec996173d676316ce24de030890a3f7cb00897`，auto-lang `b41693a6f91d94e2f07c27c485dc9b5b0084fc8f`。dev 播放器 SHA-256 `3ac9a23d98689a8c419d92800ee336bc68930be8ab81feeb99e99d3c2fde8114`，Studio `d88db1afe71aaa870de4a3b05febfb666456c411ea0c5fd25a20de1c99e84281`。目录与包已预制，测试没有触发工具构建。原版独立编译和人工观察的耗时不计入新增每日用例。

## 验收核查

| 验收项 | 实际核验 | 结果与限制 |
| --- | --- | --- |
| AC-01 · V01、V02 | 核对 [战役入口](../reports/onset-lifecycle.md)、Save11.read 方法体、SaveVersion 的数据及建筑标记、[读取器](../../tools/msav_inspect.py) 和两个真实文件。复测错误段序、解压超额、越界编号和带不透明载荷的有效对照 | 先 content 后 patches。两图 262,144 与 160,000 格，逐层计数及段长一致。末三段只验边界，补丁和建筑正文不解释 |
| AC-02 · V02、V03 | 核对 [原图候选](../../tools/sprite_audit.py)、[组件与绘制关系](../reports/java-sprite-binding.md) 和 [分类测试](../../tests/inspection/test_sprites.py)。重名、部分、编号、共享回退和缺项各有区分 | 45 与 41 个不同引用。原版载入 5,200 个区域，两个导管类的根区域查询均未命中，顶部和底部各五槽都可用。候选不等同 UV。普通检出无打包图集。没有输出格序或坐标 |
| AC-03 · V03、V04 | 对照 [构建器](../../examples/inspection/build.py)、[Auto 回调](../../examples/inspection/viewer.at)、[脚本帧](../../tests/inspection/probe.py) 与 [实窗检查](../../tests/inspection/live.py)。核对 11 项 AGE 图集既有正反例、五项包段与独立项目逐字节一致，目录及包各六个路径共 19 对帧一致，另核对两次同窗交接日志 | 包 SHA-256 `70ee371fe59a4ddf8935c5c9d35cc39174da11f925ad982bde95ff3bad4dc9c6`。移走导出源后复跑 switch，五帧、四个动作及 Auto 终态正确。包内只含汇总界面、脚本与透明单格占位场景 |
| AC-04 · V05 | 核对 WindRest 13 份记录及相应摘要。重读七区同窗、目录和包、冻结七区和十区、十二区 west5-school 的结果。默认客户端、旧测试、目录工具及驱动实现未因本计划变更 | 本轮对应任务 5.9736660、15.9956810、94.0904981、518.0077667 秒。十二区 5 项行为和 11 张截图通过。未发现新增回归，未重跑开发中的十二区实窗 |
| AC-05 · V06 | 核对批准快照、两条分支、差异、设计及三份路线、入口、文档链接和语法。预合并树 `c66d6328812c07d999074fcdc85f357e0022851b` 与实现仅差权威计划 | 31 份 Markdown，296 条相对链接，28 份 Python。此数为加入本终审文档前。未改引擎 API 或 G3 入口 |

原版观察的前两轮各为 248,780 个非空格。第二轮逐名称对比显示三类装饰合计增加 190 格。复审期间又查看独立启动记录 `check-20261229-100541/out.log`，第 180、550 个观察帧均为 248,781 格，比文件多 191 格。这三轮均为 743 个建筑中心和 1,044 个建筑占格。第三轮没有逐名称明细，不能据此确定新增的一格属于哪一类。检查器显示存储量 248,590，未把某次运行的增量固化为读图规则。

兼容性判定沿用 009 的发布客户端 86 项及原生 133 项，后者另有 54 项未选。冻结组 72 项中 70 项沿用记录，保留原始任务 44/51 和受控 7/7 的区别，生成顺序、包体上限与草地随机差异仍按工作回执列明。三代原生 684 项和独立运行器 84 项为先前证据，各代另有 54 项未选。复审没有再次执行整组 WindRest。

## 复审执行和异常

10:04:55 核对占用，见其他工作树 Python 测试、Cargo 及 rustc 编译进程，含 PID 19080、37744、30420、37468。依用户授权隔离并行，额外等待 0 秒。只做定向复核，无统一构建。复算 38 项格式、13 项素材与 9 项构建输入的用例数、退出值、日志和输入摘要，最长各 0.1934447、0.1541606、0.2854972 秒。12 项帧回归及 2 项实窗最长 3.6242580 秒。各例完整记录见计划 §9。复审的快照与文档检查 0.3722985 秒，包与运行证据核对 0.1387635 秒，用例和兼容性摘要核对两轮 0.0660727、0.0593678 秒。

以下复跑从候选根目录使用 `python -B tests/inspection/<脚本> --case <用例>`，各数字为含准备、子进程、断言和清理的外层秒数，顺序与用例对应。输入参数参见[检查器操作说明](../../examples/inspection/README.md)。格式参考另加 `--maps E:/github/Mindustry/core/assets/maps/erekir`，素材实测加 `--repo E:/github/Mindustry`。

| 脚本 | 用例顺序 | 通过用时 |
| --- | --- | --- |
| test_msav.py | onset、aegis、wrong-order、inflate-budget、opaque、block-ref | 0.1325103、0.1412262、0.0668010、0.0851164、0.0700328、0.0735665 |
| test_sprites.py | groups、parts、onset、aegis | 0.0747734、0.0667790、0.1392200、0.1264682 |
| test_viewer.py | onset、aegis、unsafe-summary、wrong-title | 0.2910602、0.2606527、0.2452014、0.2655718 |
| probe.py | switch，独立 PCK | 2.5889693 |

**首次复审的 onset 子进程触发 7 秒超时**，外层 7.9174280 秒，无有效结果。保持命令、限时、输入和程序不变后完成上表复跑，又单独复测该用例两次，用时 0.1400025、0.1585934 秒。三次都通过内容校验。原因未确定，保留首次失败，不把它记作通过。未发现超过 10 秒的新增用例。

## 设计冻结与交接

SD-01、SD-03 对应 [Autustry 设计](../designs/autustry-game.md#plan-010-源数据检查)，限定版本、输入预算、错误终止、非空间统计及选择状态。SD-02 对应 [AGE 设计](../designs/age-2d-runtime.md#sd-02-源素材与绘制证据)，区分候选、组件、区域与绘制。核对[总路线](../roadmaps/autustry.md)、[上层](../roadmaps/autustry-game.md)及[引擎](../roadmaps/age-2d-runtime.md)，均未把研究结论提前标为 G4 或已交付。沿用既有设计文档，无独立规范组件或目标 ID 变更。

没有阻断发现。下一步由维护者更新权威计划的 §9 和 T-06。T-07 待获授权后核对最终合入树、受影响依赖和门禁，处理计划归档、链接更新、推送及暂存清理。实现或批准语义变化时需复核受影响项。
