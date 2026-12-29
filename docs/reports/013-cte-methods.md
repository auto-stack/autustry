# PLAN-013 · 编译期方法体与跨文件记录生成交付

[归档计划](../plans/archived/013-cte-methods.md) · [独立终审](../reviews/013-cte-methods.md) · [实现与用例](cte-methods.md) · [联合核验与逐项计时](013-020-integration.md)

按跨文件依赖次序生成记录和只读取值方法。独立 AV 可调用生成的方法。覆盖依赖深度、可见性和名称冲突。通用方法改写不在本步范围。

2026-12-29，Autustry main 依序快进至 6c2c1339421df205945ff0638cc7b4bb9e1efaf1。本步 6 个补丁与原分支等价，交付树与预览一致。

auto-lang master 先合至 23112279a9820bd99f5f4ad8c9a4b8cce2344b32。五步累计变更由 017 冻结版本统一验收。ace-source、ace-comptime 和 ace-lowering 共 1664 项通过，保留 3 项原有忽略，实际执行外层 86.001883 秒。

沿用 017 编译器的 AV，并核对 018 冻结的验证记录和输入。累计 359 个 AV 案例、28 个编号账本案例、50 个规模案例和 18 个帧案例通过。合入阶段复用这些结果。
