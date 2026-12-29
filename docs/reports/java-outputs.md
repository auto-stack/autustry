# PLAN-014 · Mindustry 编译时生成了什么

**注解处理器主要写出 Java 源码。** 在这次保留的构建中，KAPT 生成了 291 份 Java 文件，编译后的类进入核心 JAR。另有独立的 `:tools:pack` 任务生成派生图片和纹理图集。两个步骤都会接触素材目录，产物和用途各不相同。

## 图集和查找代码分别来自哪里

[AssetsProcess 第 24–42、92–122 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/impl/AssetsProcess.java#L24-L122) 扫描 UI 文件和图标配置，生成 `Tex`、`Icon`、`Iconc` 等 Java 类型。生成的 `Tex.load` 按名字向图集请求可绘制对象。类似地，[LoadRegionProcessor](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/misc/LoadRegionProcessor.java#L18-L90) 根据字段标注生成 `ContentRegions`，产物第 19 行就有运行时图集查找。编译成功只能证明查找代码可用，无法保证对应区域存在。

[素材打包任务第 44–111 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/tools/build.gradle#L44-L111) 复制原图到工作目录，调用 [ImagePacker](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/tools/src/mindustry/tools/ImagePacker.java#L97-L135) 生成派生素材、维护图标映射，再用 TexturePacker 输出图集描述和 PNG。图标映射 `icons.properties` 也是 AssetsProcess 的输入。验证两条流水线时要记录该文件版本，不能假定本次编译已读到后续打包才写入的内容。[运行图集观察](onset-lifecycle.md#运行图集和画面)另有实际加载记录。

## 实体方法如何产生

[三轮处理概览](java-method-rounds.md)介绍接口、实现和基类的依赖。与 PLAN-014 直接相关的 Java 规则如下。

| 处理步骤 | 原处理器如何决定结果 |
| --- | --- |
| [采集实现](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L83-L91) | 跳过抽象和原生方法，从语法树取方法体文本，改写对接收者的引用等，再按所属组件和方法描述保存。 |
| [选择同签名实现](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L404-L468) | 多个候选中出现 `@Replace` 或存在多个有返回值的具体实现时，移除抽象项。依次比较 `MethodPriority` 数值、替换标记、组件依赖数量，取最大项。最高项仍并列就报歧义。 |
| [按序组合](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L468-L493) | 剩余多个无返回值实现按优先级升序、组件名排序。[写出时](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L564-L601)使用独立带标签的块，把提前返回改为退出当前块，让后续实现继续执行。生成的 `UnitEntity.java` 第 2277 行可见该类跳转。 |
| [补访问器声明](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L148-L168) | 排除静态、私有及导入字段，已有签名不重复声明，final 或只读字段不补写入方法。[补实现时](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L859-L895)保留已有实现，可在父类统一生成。产物 `Unit.java` 第 345、605 行分别是 health 读取和写入方法。 |

编译还要保留外部状态。[EntityProcess 第 748–777 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L748-L777) 读写实体编号 `classids.properties`，生成 `EntityMapping`。[EntityIO](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityIO.java#L45-L79) 在无历史版本或字段布局变化时追加修订 JSON。这些文件关系到编号和序列化兼容性。检出已有 205 份受版本控制的修订 JSON，不能把它们统计为本次新增文件。

## 与 Auto 的对应范围

[PLAN-013 的 AV 实测](cte-methods.md)已经证实，Auto 可以生成具体记录和只读实例方法，让下游模块继续生成。PLAN-014 选择验证带参数的字段写入、受限整数表达式和显式排序的写入组合。编译器直接构造 Auto 语法树，应用提供选择和排序规则。即使这几项都通过，还要单独验证自动竞争裁决、局部作用域及提前退出、实体映射与序列化、网络调用和资源索引生成。素材打包及 AGE 运行时加载另行验证。

## 复核记录

2026-12-29 +08:00 只读复核 [Mindustry 40da0047a1](https://github.com/Anuken/Mindustry/tree/40da0047a1b78bd11d384ca5ea82e5722b84e0b5)。原检出 `E:/github/Mindustry` 与隔离构建 `E:/autustry-010-check/Mindustry` 的 HEAD 相同。处理器和辅助类 9 份、打包脚本与 ImagePacker 共 11 份文件统一换行后均与该提交一致。本次复用 [PLAN-010 构建及 PLAN-011 观察](java-compile-time.md#真实构建证据)，未重新运行 Gradle。

| 从隔离构建根目录定位 | 此次复核 |
| --- | --- |
| 上级目录 `build-a.log` 第 40、43、58、128 行 | 依次记录核心 KAPT、Java 编译、打包任务和构建成功。 |
| `core/build/generated/source/kapt/main/mindustry/gen/` | 291 份 Java 源，包含上文类型，以及 `Unitc`、`Groups`、`Call`、`LogicIO`、`Sounds`、`Musics`。 |
| `core/build/libs/core-release.jar` | 逐个按文件名检查，291 份源码都有同包同名类。包中共有 305 个 class 文件。JAR 的 SHA-256 为 `a34ea9c2dc930111626e3013a56263cc1d5019c160fadd52e4219d676c3f23cb`。 |
| `core/assets/sprites/` 及其 `fallback/` | 各有一份 `sprites.aatls`。主目录包含 4 张 `sprites*.png`，后备目录包含 8 张。 |

用 Python 只读比对源码、枚举生成文件、查 JAR 条目和图集，含进程启动 0.701493 秒。复核修订文件清单、生成行、日志行及类路径另用 0.161493 秒。这里的类匹配统计不推断处理器的实际回调次数。
