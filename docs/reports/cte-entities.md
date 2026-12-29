# PLAN-016 · 从一个根组件到可执行的 Auto 实体

[Java 处理器对照](java-entity-generation.md) · [示例复验步骤](../../examples/cte/README.md#自动生成实体) · [测试入口](../../tests/cte/entities.py)

## 只选一个根

[生成规则](../../examples/cte/entities/b_make.at)只导入 Bundle 并命名为 Root。它请求生成 Device 及访问器。应用没有另外编写 Device 的字段、依赖表或方法清单。

| 可达类型 | 如何找到 | 拥有的槽 | 借用 | 贡献的方法 |
| --- | --- | --- | --- | --- |
| [Bundle](../../examples/cte/entities/z_top.at) | 根组件 | 无 | amount、bias | score |
| [Alpha](../../examples/cte/entities/z_left.at) | Bundle 的 left 字段类型 | bias | amount、audit | step |
| [Beta](../../examples/cte/entities/z_right.at) | Bundle 的 right 字段类型 | 无 | audit、amount | step |
| [Reading](../../examples/cte/entities/z_state.at) | Alpha 和 Beta 的两个引用解析为同一符号 | amount | 无 | score |
| [Trace](../../examples/cte/entities/z_state.at) | 普通组件自动包含同包的基础组件 | audit | 无 | 无 |

最终只有 **3 个数据字段**。类型链接不进入实体。5 个组件归并出 2 个行为方法，另按声明生成 3 个 getter 与 3 个 setter。普通记录构造语法即可创建实例。第二个实体使用相同组件时有自己的存储。

## 一次完整调用

[main.at](../../examples/cte/entities/main.at)将 amount 设为 4，bias 为 3。调用 step(2) 时 Alpha 的优先级为 0，写入 4 + 2 + 3 = 9。Beta 的优先级为 1，读同一个字段并翻倍为 18。audit 的十位和个位分别为 1 和 2。两个组件内部都使用 value，重写时各自保留独立作用域。

score 必须选出一个实现。在相同优先级和替换标记下，Bundle 依赖四个其他组件，Reading 只依赖 Trace。胜出的 Bundle 返回 18 + 3 = 21。[下一轮规则](../../examples/cte/entities/a_next.at)直接导入生成的 Device，按字段名生成 Snapshot 的三个 p_ 字段和对应读方法。入口将实例数据写入 Snapshot，再读回。

| 观察值 | 得分 | 最终值 | 顺序 | 编码结果 |
| --- | ---: | ---: | ---: | ---: |
| 默认 | 21 | 18 | 12 | 211812 |
| Alpha 写入 audit 后提前退出 | 11 | 8 | 12 | 110812 |
| 将 Beta 优先级调为 −1 | 16 | 13 | 21 | 161321 |
| 只提高 Reading 的 score 优先级 | 68 | 18 | 12 | 681812 |
| 只选 Alpha 为根 | 59 | 9 | 01 | 590901 |

默认路径的 6 次运行调用是写入、合并后的 step、读取、胜出的 score 和快照的两次读取。Python 只提交源文件并断言返回结果、调用数、项目摘要与诊断。记录展开由包绑定器完成，不依赖运行时反射或宿主回调。

## 012 至 015 如何一起工作

- **012** 提供字段枚举、命名模板与多轮生成。all-rounds 还用 ct_fields 从 Seed 生成 SeedRow，取出它的初值。
- **013** 保留跨文件类型身份、生成顺序和访问器来源。all-rounds 在 Snapshot 后再投影一次 Envelope，读取相同的值和顺序。
- **014** 为可写字段生成 setter。project-method 将已选定的 score 重写到字段更名后的 Snapshot 上，仍得到 21。
- **015** 为每组方法检查签名、依赖数、优先级和冲突。step 中的提前返回仅退出当前组件。重复依赖路径不增加胜者的权重。

## 失败与恢复

缺少所有者和字段类型不符报 source.cte.ownership。重复所有者报 source.cte.duplicate。环、最高项并列、只读写入和预算分别有独立断言。修改 Beta 的倍率后同一工作目录依次返回 211812、302712、211812。移除默认基础组件会让 audit 失去所有者，恢复后同一输入得到初始结果。失败请求的运行调用数为零。

## 验证范围

使用 Windows x64 的普通 AV worker。可达组件最多 8 个，最多 32 个原名方法组。实体支持整数和布尔数据，合成行为沿用 015 的整数方法子集。唯一字段所有者按名称匹配。组件必须在 Auto 明确标记，依赖由类型引用表达。自动发现只覆盖当前绑定的同一包。普通类型注解中不宜把组件起名为 Iter 等内建类型名。未修改 AGE 或客户端，也未验证其他运行后端。
