# PLAN-017 · 从实体类型到运行时实例

只读核对本地 Mindustry `40da0047a1b78bd11d384ca5ea82e5722b84e0b5`。沿用 [016 的组件与实体合成分析](java-entity-generation.md)。下文依据源码说明调用关系，未构建或运行 Java 客户端。

## 处理器如何确定稳定编号

1. [整理生成类名与别名](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L294-L324)。多个定义若对应同一个生成类名，处理器只生成一次，把后续名称并入该类的额外名称集合。
2. [读取和更新历史清单](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L748-L774)。处理器按定义的命名对象字符串排序，以 `def.naming.fullName()` 查历史编号。旧键沿用，新键从历史最大值加一递增，空清单从零开始。输出按键排序，保留本轮缺席的历史项。[该版本清单](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/resources/classids.properties#L1-L52) 有 50 个键，编号覆盖 0 至 49。清单行号和当前活动类型数量都不能替代历史编号。
3. [生成 EntityMapping 和 classId()](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L776-L825)。256 项的 ID 表与名称表分别按编号和名称提供构造器，名称还包括适用的短横线形式。实体的 `classId()` 返回编译期确定的值。动态 `register` 在当前表中找空位，另存自定义名称，无法靠调用顺序保证跨版本稳定。
4. [生成每种实体的 create()](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L640-L646)。这个静态入口可按注解从池中取对象。上一步映射表中的构造器直接新建对象。两条路径都把加入运行时组的时机留给调用方。

## 运行时如何接管

[NetClient.readSyncEntity](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/core/NetClient.java#L523-L556) 展示了两个 ID 各自的用途。它先用实例 ID 在同步组中查找。需要新对象时，用按无符号字节解释的类型 ID 选择构造器，再赋实例 ID、读取状态，最后按条件调用 `add()`。另一路径中，[存档读取](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/io/SaveVersion.java#L537-L550) 复制当前映射表，按存档里的名称调整局部映射。

- [组选择](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L234-L274) 发生在编译期，依据组件集合、必需项和排除项。[生成的入组与离组逻辑](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L499-L514) 先检查是否已处于目标状态，再维护各组的索引。[EntityComp](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/entities/comp/EntityComp.java#L10-L28) 提供活动标志和实例 ID 的默认初始化。
- [EntityGroup](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/entities/EntityGroup.java#L258-L339) 可按实例 ID 维护映射。按索引移除时，用尾项补位，修正被移动对象的索引和遍历游标。索引只标识组内当前位置。[更新循环](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/entities/EntityGroup.java#L88-L99) 遍历成员，可附带过滤条件。
- 池化实体离组时[排队回收](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L604-L638)。处理器生成[池处理与按组更新入口](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L693-L746)，实际帧内顺序还由 [Logic.updateEntities](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/core/Logic.java#L464-L500) 显式编排，包含池处理、物理、分组更新、编辑器条件和碰撞。

## 本次 Auto 验证的边界

| 职责 | 017 的对应实现 | 差异 |
| --- | --- | --- |
| 类型登记 | [注册声明](../../examples/cte/registry/a_registry.at) 引用 [016 生成的两种实体](../../examples/cte/registry/y_types.at)。编译器按导入符号查实体，以显式键查编号。 | 历史清单由应用在编译前维护。别名明确列出，退役键保留。未实现动态注册或存档映射。 |
| 工厂与钩子 | 编译器生成 `Slot.id_for`、`registered`、`create` 及实例方法。创建后未入组，生命周期方法按类型和活动状态调用已合并的钩子并写回。 | 每个槽为全部活动类型各留一份零值数据。未知编号得到类型为 -1 的无效槽。无对象池与 Java 构造器表。 |
| 管理与更新 | [World](../../examples/cte/registry/manager.at) 使用三个固定位置和单调递增的实例票号。移除后位置可复用，旧票号失效。[运行入口](../../examples/cte/registry/main.at) 展示同型与异型实例同时更新。 | 一个管理器按位置扫描，未实现多组筛选、尾项搬移、帧内多阶段调度或网络同步。 |

该样例验证生成类型可以由普通 Auto 代码创建、持有、更新和移除。示例编号只服务于本地清单，不提供 Java 存档、协议或组调度兼容性。
