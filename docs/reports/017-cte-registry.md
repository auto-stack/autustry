# PLAN-017 · 实体类型注册、工厂和运行时生命周期交付

[归档计划](../plans/archived/017-cte-registry.md) · [独立终审](../reviews/017-cte-registry.md) · [实现与用例](cte-registry.md) · [联合核验与逐项计时](013-020-integration.md)

注册生成类型，以稳定编号查找工厂并分派生命周期事件。覆盖旧票号失效与账本冲突，实例管理限有界样例。

2026-12-29，Autustry main 依序快进至 d4967b137ff372e364ed5b12694f952dca974715。本步 8 个补丁与原分支等价，交付树与预览一致。

auto-lang master 先合至 7e18869d7f76c880dc0a887d02f8265f8ee996ee。五步累计变更由 017 冻结版本统一验收。ace-source、ace-comptime 和 ace-lowering 共 1664 项通过，保留 3 项原有忽略，实际执行外层 86.001883 秒。

沿用 017 编译器的 AV，并核对 018 冻结的验证记录和输入。累计 359 个 AV 案例、28 个编号账本案例、50 个规模案例和 18 个帧案例通过。合入阶段复用这些结果。
