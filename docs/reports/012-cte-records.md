# PLAN-012 · 单文件编译期记录生成交付

[归档计划和逐项计时](../plans/archived/012-cte-records.md) · [独立终审](../reviews/012-cte-records.md) · [语义与边界](cte-records.md) · [运行样例](../../examples/cte/README.md)

2026-12-29，Autustry main 合入 3bfbe39，auto-lang master 合入 e812b0f32b。源记录通过 `ct_fields` 声明规则按字段顺序生成 1 至 8 轮记录，可在同一程序中构造、访问和查询。类型、只读性及源位置保留。方法体和跨文件调度留待另验。

两仓快进，无冲突。依赖源码和配置未变，复核 ace-source 1465/1465、ace-comptime 142/142 的实际执行记录，原生新增 8 项已包含在内。Autustry 在变基后再跑 37 个新探针与 21 个旧探针，全数通过。累计 10.608 秒，最慢一例 0.577 秒。未更动 AGE、WindRest 或 auto-lang 主检出的未跟踪文件。
