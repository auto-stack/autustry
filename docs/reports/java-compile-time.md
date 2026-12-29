# Java 编译期代码生成的证据与边界

2026-12-29 · PLAN-011 · [首版对应原则](../designs/autustry-game.md#首版对应与后续重构) · [编译期职责](../designs/autustry-game.md#代码生成的归属) · [上一轮原版观察](onset-lifecycle.md)

**编译期间可以产生新声明，运行时仍要执行这些声明里的逻辑。** 同一份构建里，处理器能读到字段标注、方法体及先前生成的接口，还会使用外部编号文件。判断两套语言的能力是否相同，需要分别观察编译期能读什么、能写什么，以及调用方实际拿到了什么。

## 从 Gradle 到处理器

研究对象为 [Mindustry 40da0047](https://github.com/Anuken/Mindustry/tree/40da0047a1b78bd11d384ca5ea82e5722b84e0b5)。下列行号均指这个提交。原始检出与 PLAN-010 隔离构建检出的提交一致，所引九个文件逐一比对相同。

1. 根 [build.gradle 第 152–178 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/build.gradle#L152-L178) 扫描处理器模块的 Java 源文件，按继承声明的文本特征筛选，将源路径转换为类名，写入 `META-INF/services/javax.annotation.processing.Processor`。另一个服务文件用于编译器插件。二者分别登记。匹配依据是源文本，不能将这个列表视作完整的 Java 类型推断结果。
2. 同一文件第 291–297、375 行设置并关联 `preGen`。写服务文件的调用在任务配置块内，不能根据日志中的任务先后断言写文件发生在哪一秒。第 277–287、388–389、414–423 行显示核心模块应用 KAPT，默认将处理器项目接入 KAPT，同时把标注依赖限制在编译期。指定 `noKapt` 可省去这项 KAPT 依赖，本次未验证该选项。[KAPT 文档](https://kotlinlang.org/docs/kapt.html) 说明了注解处理器与构建工具的协作方式。
3. 第 216–238、483–490 行明确处理器的 JDK 17 编译配置、编译器内部包访问及 JavaPoet 依赖。注解的保留策略见 [Annotations.java 第 54–57、84–99、124–127 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/Annotations.java)。这些抽查项保留到源码层，运行程序使用编译结果，无须重新扫描它们。
4. [BaseProcessor.java 第 125–159、194–232 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/BaseProcessor.java) 从处理环境取得工具和文件写入接口，按轮次读取标注元素，整理生成声明并写出 Java 源文件。默认最多处理一轮，具体处理器可以修改上限。JDK 的 [Processor](https://docs.oracle.com/en/java/javase/17/docs/api/java.compiler/javax/annotation/processing/Processor.html) 与 [Filer](https://docs.oracle.com/en/java/javase/17/docs/api/java.compiler/javax/annotation/processing/Filer.html) 允许新产生的源文件进入后续轮次。处理器自己的工作轮数与编译器总回调次数应分开记录。

## 两类生成任务

### 多轮类型生成

[EntityProcess.java](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java) 将处理上限设为三轮。这是根据控制流得到的**静态结论**。

| 处理轮次 | 读取和产出 | 代码位置 |
| --- | --- | --- |
| 第一轮 | 收集带标注的类型和成员，保存初始化表达式、方法体等语法信息，写出接口 | 56–101、172 行 |
| 第二轮 | 使用累积的定义和接口，检查类型关联，组织后续声明，并写出分组和查找用的类型 | 231–261、746–825 行 |
| 第三轮 | 补齐接口所需的成员，写出实现类和基类 | 826–905 行 |

第二轮读写 `annotations/src/main/resources/classids.properties`。已有编号会影响后续产物。只记录源码版本可能漏掉额外输入，重建或评估缓存有效性时需要核实该文件的状态。本轮没有修改编号文件，也未测试增量重建。

### 由字段标注生成调用

[LoadRegionProcessor.java 第 14–90 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/misc/LoadRegionProcessor.java#L14-L90) 读取特定标注的字段，检查可见性与数组维度，将各所属类型的处理逻辑组织成一个辅助类中的方法。生成文件包含稍后才执行的查找和赋值。第 29–31、59–61 行可见非法输入的报错路径。本轮没有向原工程注入非法字段。

调用位置分别见 `core/src/mindustry/` 下的 `Vars.java` 第 312 行、`io/SaveVersion.java` 第 547 行、`world/Block.java` 第 1527 行。前两处使用多轮产出的类型，第三处在内容加载时使用辅助方法。构建产物能证明调用方引用了生成类型，资源是否存在、查找能否命中还要单独观察。前次运行结果见[原版运行图集](onset-lifecycle.md#运行图集和画面)。

## 真实构建证据

只读核对 PLAN-010 留下的隔离构建、构建日志及 JAR。本次未重新打包，也未启动原版客户端。

| 核验项 | 本次观测 | 证据边界 |
| --- | --- | --- |
| 构建日志 | 按日志顺序出现注解模块打包、核心 KAPT、核心 Java 编译和核心打包。构建成功。Kotlin 桩生成与 Kotlin 编译标为跳过 | 不据此推断每个处理器的实际回调次数 |
| 服务登记 | `annotations-release.jar` 中服务文件与构建资源目录逐字节相同，6 个不同的登记项均有对应类，包含上述两个处理器 | 已登记不能单独证明每个提供者都执行过 |
| 生成文件 | `core/build/generated/source/kapt/main/mindustry/gen/` 下 291 个 Java 源文件均能在 `core-release.jar` 的对应包找到同名类文件。该包共 305 个类文件。核心包未包含构建脚本排除的组件源包下的类 | 统计覆盖整个生成目录，未按处理器归因，也不能将类文件总数当成源文件数 |
| 消费关系 | JDK 17 的 `jdeps` 检查三个编译后的消费类，三条目标类型依赖均解析到上述核心 JAR | 类级静态依赖不能证明某次游戏运行已经走过该分支 |

另需注意，[core/build.gradle 第 1 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/build.gradle#L1) 列出了 Java 注解生成源目录。本次实际观察到的 291 个文件位于 KAPT 输出目录。仅凭源集配置猜测生成文件位置可能漏计。

## 对 Auto 验证的含义

固定分支中选择现有声明、读取字段数量和判断字段存在、执行编译期表达式、让普通函数消费结果，这四件事可以用独立样例分别核对。它们通过后，仍然缺少对任意新名称构造、遍历全部字段、读取方法体以及多轮生成的证明。一个普通函数返回相同整数，也无法单独证明发生过编译期执行。

本项研究没有证明 Auto 存在必须修复的缺陷。通用能力是否需要扩展，应由本轮自有样例的预期、真实编译器结果和拒绝对照共同判断。运行期资源服务和图形设备继续由 AGE 负责。没有在 AGE 引入 Java 编译器或注解处理依赖。

**后续验证。** 以上结论保留 PLAN-011 的原始版本和入口。[PLAN-012 记录生成](cte-records.md)用独立编译器分支补验按序读取字段、命名和连续产生记录。尚未覆盖方法体生成和跨文件处理。
