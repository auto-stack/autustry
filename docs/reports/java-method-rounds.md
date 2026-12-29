# 方法体从哪里来，下一轮怎样找到生成的类型

[Java 处理器与构建证据](java-compile-time.md) · [PLAN-012 单文件记录生成](cte-records.md) · [上层设计](../designs/autustry-game.md#首版对应与后续重构)

**PLAN-013 选取两个可独立验证的行为。** 第一，根据字段合成读取当前实例的方法。第二，后续模块读取前一轮生成的类型并继续生成。两者都能通过独立记录和真实调用验证。

## Java 的处理轮次

[BaseProcessor.process 第 210–227 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/BaseProcessor.java#L210-L227) 在编译器每次回调时递增计数，达到上限后跳过处理。子类 EntityProcess 将工作上限设为三轮。[BaseProcessor.write 第 125–156 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/BaseProcessor.java#L125-L156) 通过 Filer 创建具名源文件并关闭输出。编译器后续回调可以提供这些新声明。这里的三轮指处理器代码中的三个阶段，无法据此确定 javac 的总回调次数。

| 阶段 | 本轮可见的输入与产生的依赖 |
| --- | --- |
| 第一轮 | [第 56–110 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L56-L110) 读取组件、字段初值及有实现的方法体，创建带 EntityInterface 标注的接口。[第 145–172 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L145-L172) 根据已有签名补充访问器声明并写出接口。此时还没有对应的访问器实现。 |
| 第二轮 | [第 231–261 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L231-L261) 检查组件关联并写出辅助接口。[第 565–611 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L565-L611) 使用上一轮保存的方法体构造方法。[第 746–825 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L746-L825) 写出其他类型，编号还依赖 classids.properties。 |
| 第三轮 | 每次回调开始时[第 60–63 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L60-L63) 都累积带标注的接口。[第 826–905 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L826-L905) 按名称查找先前生成的接口，缺失时报错。对照接口方法、实际字段和已有实现补齐访问器，最后写出具体类和基类。 |

## 合成方法与复用已有方法

第三轮可以从字段推导读取方法的返回类型和实例访问表达式。已有对应方法时跳过，带只读标注的字段不会因此补出写入方法。另一个例子是 [LoadRegionProcessor.process 第 18–90 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/misc/LoadRegionProcessor.java#L18-L90)，它按字段信息生成稍后才会执行的调用和赋值语句。两条路径都说明，生成时可以确定方法结构，具体运行值仍由调用时的对象和环境决定。

第二轮复用已有方法还涉及[同签名实现的选择和冲突诊断](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L438-L464)，以及方法体内容的重写。首批 Auto 实验只覆盖由字段生成读取方法，未承诺搬运源码方法体、合并多个实现、生成写入方法或复现完整 Java 注解处理协议。

## Auto 对照如何验收

- **方法体。** 对同一类型构造两个值不同的实例，再放入两个同类型但值不同的字段。核对接收者、字段顺序、返回类型和实际调用数。拼错方法名或与字段重名必须被诊断。
- **跨文件依赖。** A 生成记录，B 显式导入该产物后生成下一份记录，C 分别构造并调用。反向排列输入文件、使用导入别名和改变上游字段，检查下游是否随之变化。移除公开性、断开导入或制造循环时要在相关源文件定位错误。Auto 可以按显式依赖求解，无须模拟 javac 回调次数。

## 核对范围

2026-12-29 13:26:21 +08:00 对本地 Mindustry 提交 40da0047a1 做只读复核。用 git rev-parse 核验版本，git show 取三份源文件，与工作树统一换行后逐字节对比，27 个关键行检查全部通过。脚本内部耗时 0.088334 秒，含 Python 启停的外层耗时 0.133448 秒。以上 Java 流程来自静态阅读。[已有构建观察](java-compile-time.md#真实构建证据)可确认产物与消费关系，本轮未重编 Java 或跟踪处理器回调。Auto 部分列出验收条件，执行结果以单独测试记录为准。
