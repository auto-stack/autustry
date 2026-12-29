# PLAN-013 · 实例方法和跨文件生成实测

[Java 处理器逐轮对照](java-method-rounds.md) · [输入与命令](../../examples/cte/README.md#多文件与生成方法) · [测试源码](../../tests/cte/methods.py) · [前一轮基线](cte-records.md)

## 结论

在普通 Auto 的单文件和包编译入口，**编译器可以合成带返回语句的取值方法，后续模块也能导入前一轮生成的记录并继续生成**。本轮交付使用 auto-lang `23112279a9820bd99f5f4ad8c9a4b8cce2344b32`。只验证只读实例方法。没有让编译器接收任意源码片段，也没有把 Java 的实体处理器接入 AGE。

## 从输入到结果

| 所在文件 | 程序员写下的输入 | 编译器产生的内容 |
| --- | --- | --- |
| [z_measure.at](../../examples/cte/modules/z_measure.at) | Reading 的 low、high 两个整数和字段规则 | ReadingRow，字段 c0_low、c1_high 及各自的 get 方法 |
| [a_wire.at](../../examples/cte/modules/a_wire.at) | 导入 ReadingRow，别名 Input。空记录 WireRule 声明下一步变换 | InputWire，字段 w_c0_low、w_c1_high 及各自的 read 方法 |
| [main.at](../../examples/cte/modules/main.at) | 用 ReadingRow 传入 2 和 7。从两次调用的返回值构造 Packet，即 InputWire 的别名 | 编译期读取 Packet 的两个字段，运行时再从 Packet 实例读取 2 和 7，得到 227 |

取值方法由字段生成。例如 `read_w_c1_high()` 的返回类型是 int，函数体读取当前接收者的 w_c1_high。它在普通调用中执行。源文件没有声明 ReadingRow 或 InputWire，也没有手写这四个方法。Python 将模块按各自路径传入 AV worker 的 project 请求。入口源、模块源和各自的诊断路径都独立保留。

## 生成阶段

1. **局部记录。** 在 auto-lang 的 `crates/core/src/source/record_expansion.rs`，ct_fields 生成记录。可选的 ct_getters 把每个输出字段交给 `record_expansion/getters.rs`，由它直接构造 FnItem、只读接收者、字段访问与 return 节点。模板使用输出类型与字段名。未启用标注时不会产生方法。
2. **绑定导入。** `packages/binding.rs` 和 `packages/binding/record_rounds.rs` 在普通包声明清单建立前预留输出名，按规则记录的 pub 决定可见性。ct_from 必须引用显式导入的具体记录。先通过正常包规则检查导入，再读取已绑定符号。将 Input 换成 Iter 也能正确绑定，避免把导入别名二次解释成内建类型。
3. **后续轮次。** 各模块的类型取得唯一符号和文件位置后，按依赖就绪情况填充记录及方法，登记方法来源。在所有规则完成后继续既有的实例化、标量 CTE、类型检查和执行。入口先收到 a_wire，按路径排序也先于 z_measure，仍然能读取后者的生成物。模块清单登记输出名字，绑定完成的程序保存完整字段和方法。

## 如何排除偶然正确

| 对照 | 实际观察 |
| --- | --- |
| 旧版 e812b0f32b | 原单文件记录返回 217，普通包导入返回 5。新标注在 main.at 或 a_wire.at 被拒绝 |
| single、sample、values | 两个实例的同型字段读出 1、4、8、2，编码为 1482。包内只改传入值时 227 变成 291，两个版本都调用四次 |
| three | 第三个生成模块导入第二轮产物，生成 PacketLog，入口读出交换顺序的两字段，六次调用得到 272 |
| nested | 两个模块各自拥有不同的 Payload。返回的源记录仍可读取 grams，实际为 43，未绑定到另一模块的同名类型 |
| changed、rename | 不改下游规则，只改上游字段数，末轮计数依次为 2、2、3、2，项目摘要随内容变化并可恢复。改字段名并更新调用点后正常运行 |
| revoked、recovery | 同目录先成功再撤销字段权限会被拒绝，恢复后成功。无效规则不会污染后续合法请求 |
| 其他拒绝 | 包括私有输入和输出、缺失导入、循环、第九轮、命名冲突、写只读字段、调用不存在的方法、类型不符。均断言阶段、代码、文件及原始字节跨度 |

本轮 33 项探针全部通过，另复跑 012 的 37 项和 011 的 21 项。上表的项目摘要相同只说明相同输入有相同身份。直接字段查询没有启动标量计算函数，这些结果不证明方法体或整个模块有增量编译缓存命中。

## 对后续工作的约束

Java 侧可按编译器回调扫描新增标注，还能选择、整理已有方法实现。本次 Auto 的轮次来自显式声明依赖，能生成受限的读取方法。若要组合已有方法体，仍需单独规定冲突优先级、局部名字和返回路径。包内的 64 个记录、2048 个字段上限为所有规则合计，八轮上限沿每条依赖链计算。未验证 setter、用户过程宏、AGE 嵌入或其他后端。
