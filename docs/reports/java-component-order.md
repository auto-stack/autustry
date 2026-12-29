# PLAN-015 · EntityProcess 如何选择并组织组件方法

本次对照本地 [Mindustry 40da0047a1](https://github.com/Anuken/Mindustry/tree/40da0047a1b78bd11d384ca5ea82e5722b84e0b5)。关注一个同签名方法组从不同组件进入生成类的过程。上层背景见[生成物核对](java-outputs.md)和[处理器轮次](java-method-rounds.md)。

## 一个组可能有两个不同的结果

[收集阶段](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L404-L407)把方法放入按签名索引的集合。在多个候选中，[第 439–468 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L439-L468)先判断是否需要唯一胜者。

| 条件 | 处理 | 对照输入 |
| --- | --- | --- |
| 普通无返回值方法，无替换标记 | 保留多个实现，按优先级从低到高执行。同优先级按组件的原始简单名升序 | 即使把 Beta 重命名为 A、Alpha 重命名为 Z，仍先执行 Alpha。降低 Beta 的优先级会让它先执行 |
| 任一候选要求替换，或多个有返回值的具体实现 | 清理抽象项后，按优先级、替换标志、组件依赖数依次比较，保留最大项 | 优先级 1 的普通实现胜过 0 的替换实现。同优先级时替换实现胜过依赖更多的普通实现 |
| 最高项三项都相同 | 报歧义，不能用名字或行号打破平局 | 两个并列次高项不妨碍第三个更高项胜出 |

[优先级声明](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/Annotations.java#L71-L76)是 float，未标注时按 0 参与比较。本地对应版本 Arc 的 Structs 比较器先比较左项，平手时才继续右项。浮点比较区分负零和正零。Auto 验证限制在有限的 32 位浮点优先级。

[依赖计算](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L965-L989)从组件接口建立直接关系，去除自身接口，递归收集间接依赖，用集合去重。非基组件还加入基础组件。若两条路径经不同节点汇合到同一祖先，祖先只计一次。Auto 的输入显式声明这些边，可单独列出只参与依赖计算的类型。它没有从 Java 接口自动推导基组件。

## 提前返回的边界

[第 488–495 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L488-L495)判断是否有多份无返回值实现。[第 564–602 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L564-L602)跳过无实现和空体，将需要合并的实现放在各自带标签的语句块里。无值提前返回退出自己的块，后续组件仍会执行。若合并前已选出唯一的有返回值实现，则该方法需要真正向调用者返回结果。

Auto 在编译器内重建有独立词法范围的语句。直接写入保留顺序。可变组件各有一个执行一次的控制流块，提前退出只跳出当前块。只读实现保留值返回。分别验证正常路径、内部条件提前退出和两臂都退出，避免用一次成功运行推断全部控制流。

## 对应边界

1. [原组件字段收集](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L343-L349)会跳过导入字段并拒绝重复声明。此次 Auto 用显式布局定义共享状态，读写按字段名映射到布局，再定位实际投影字段。未实现自动字段所有权推断。
2. Auto 的一个规则只处理一组显式选定的方法签名。参数按位置重绑定。只接受具体实例方法。普通无返回值方法若优先级和原始简单名完全相同，Auto 会拒绝没有明确顺序的输入。Java 的名字比较在这里没有进一步排序键。
3. 原版处理器还插入生命周期、同步和序列化代码。PLAN-015 不覆盖这些插入点、任意方法调用或完整 Java 语法。此次只读比较源码与比较器，未重新编译 Java。
