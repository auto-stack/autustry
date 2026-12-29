# PLAN-014 · 既有方法体的重写、组合与写入交付

[归档计划](../plans/archived/014-cte-method-bodies.md) · [独立终审](../reviews/014-cte-method-bodies.md) · [实现与用例](cte-bodies.md) · [联合核验与逐项计时](013-020-integration.md)

投影已有方法体，按声明顺序组合调用并生成可写访问器。保留源位置和类型约束，限已验证的方法形态。

2026-12-29，Autustry main 依序快进至 8f2059cb91e1ea4eb60d3b6888b1886d60f549b8。本步 4 个补丁与原分支等价，交付树与预览一致。

auto-lang master 先合至 a41cf190a141a639324da0cf27a8a25a399881af。五步累计变更由 017 冻结版本统一验收。ace-source、ace-comptime 和 ace-lowering 共 1664 项通过，保留 3 项原有忽略，实际执行外层 86.001883 秒。

沿用 017 编译器的 AV，并核对 018 冻结的验证记录和输入。累计 359 个 AV 案例、28 个编号账本案例、50 个规模案例和 18 个帧案例通过。合入阶段复用这些结果。
