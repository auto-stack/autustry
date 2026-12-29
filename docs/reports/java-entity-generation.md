# PLAN-016 · 从组件声明到实体类型

本次只读核对 Mindustry 提交 `40da0047a1b78bd11d384ca5ea82e5722b84e0b5` 中的 EntityProcess 和注解定义。[上次的方法选择核对](java-component-order.md)解释同组内的选择规则。[本次独立样例](cte-entities.md)验证如何找到候选和唯一的字段存储位置。

## 处理器知道哪些事

1. [第一轮登记](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L55-L69)收集定义与基础组件。[组件接口生成](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L95-L128)遍历组件，识别相关接口及依赖。[依赖计算](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L931-L994)把声明中的根接口映射到组件，沿接口关系递归收集，去除直接自身接口并去重，非基础组件另加入基础组件。两条路径都指向同一组件时，依赖数只增加一次。
2. [注解定义](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/Annotations.java#L43-L82)区分了字段导入、组件、方法优先级和默认基础组件。自动加入的 BaseComponent 与 Component 的 base 选项作用不同。后者涉及[生成 Java 超类](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L174-L211)和[为实体选择基类](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L280-L292)。在 Auto 的扁平记录中无须增加 Java 超类。
3. [第二轮处理定义](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L231-L274)还要处理实体所属的组。[字段收集](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L338-L383)跳过导入字段，拒绝名称重复的所有者。已经由基类提供的存储不重复声明。字段是否需要持久化与它是否占用一个实例字段是两个问题。
4. [方法收集](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L404-L407)按签名建立集合。[方法裁决](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L436-L493)决定保留唯一实现或有序执行多个实现。一个组件即使没有这个方法，它也能影响其他候选的依赖数。
5. [构造与创建入口](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L640-L660)、[持久类型编号和映射](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L748-L825)以及[第三轮输出实体与访问器](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L827-L905)有不同职责。Java 处理器产出源码并更新持久化元数据。本文没有重新构建游戏。

## Auto 的对应与偏离

| 问题 | 采用的表示 | 可观察差异 |
| --- | --- | --- |
| 从哪里开始 | ct_entity 指明导入的根组件，ct_component 标注具体记录 | 不扫描 Java 接口名。组件之间的类型字段提供实际绑定的边，实体无需再列依赖表 |
| 默认成员 | 普通组件加入同包公开 base 组件，所有依赖沿同一规则递归 | 以包为边界。显式循环和经隐式基础形成的循环均拒绝。Java 的直接自身接口规则不能用于表示 Auto 的自引用字段 |
| 存储 | 借用名标在使用组件。其余标量字段各自拥有一个槽 | 校验借用声明、所有者存在性与类型。只读约束也应用于写入。布局按绑定符号排序后保留各组件内部声明顺序，不宣称与 Java 二进制布局兼容 |
| 方法 | 按原名收集全部组并检查 015 的兼容签名，再以真实依赖裁决 | 不支持同名重载。显式启用访问器，若名称已占用就诊断。不会覆盖源方法 |
| 交付物 | 创建普通 Auto 类型，直接构造并调用，可进入下一轮投影 | 未提供 Java 接口实现、继承链、持久 ID、工厂映射、对象池、同步或序列化逻辑。没有运行时组件查表 |

以上分工让应用声明组合关系与行为。auto-lang 处理符号、依赖、字段和合成方法，AGE 无需理解这些编译期规则。
