# PLAN-015 · 跨组件方法合并与控制流交付

[归档计划](../plans/archived/015-cte-components.md) · [独立终审](../reviews/015-cte-components.md) · [实现与用例](cte-components.md) · [联合核验与逐项计时](013-020-integration.md)

验证多个组件共享方法时的局部作用域、优先级、提前返回和歧义拒绝。此步仍需显式依赖与布局。

2026-12-29，Autustry main 依序快进至 3685e91b111290401cbdc6cfdf202e6aec7b3afa。本步 4 个补丁与原分支等价，交付树与预览一致。

auto-lang master 先合至 d2edf85323913168efc50c0d0030e7cccfed6488。五步累计变更由 017 冻结版本统一验收。ace-source、ace-comptime 和 ace-lowering 共 1664 项通过，保留 3 项原有忽略，实际执行外层 86.001883 秒。

沿用 017 编译器的 AV，并核对 018 冻结的验证记录和输入。累计 359 个 AV 案例、28 个编号账本案例、50 个规模案例和 18 个帧案例通过。合入阶段复用这些结果。
