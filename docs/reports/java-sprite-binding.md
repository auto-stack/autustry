# 从 MSAV 内容名到画面的资源绑定

2026-12-29 · PLAN-010 · [桌面加载顺序](java-client-lifecycle.md) · [区域与图集实验](age-atlas-probe.md) · [AGE 设计](../designs/age-2d-runtime.md) · [检查工具](../../tools/sprite_audit.py)

**The Onset 引用的 45 个不同名称中，有 18 个同名原图候选，24 个连续编号候选，2 个需要看组件，另有 1 个空内容。** 只搜索同名文件会遗漏一半以上的名称。反过来，文件名匹配也不能证明运行时绑定成功。对照使用本地 [Mindustry 40da0047](https://github.com/Anuken/Mindustry/tree/40da0047a1b78bd11d384ca5ea82e5722b84e0b5)。Java 路径默认相对 `core/src/mindustry/`。本节的静态检查在未打包的检出上完成，不读取地图布局用于绘制。随后在同一提交的独立工作树编译并运行了原版，见[运行时对照](onset-lifecycle.md)。

## 1. 三种标识各自解决的问题

| 标识 | 源码入口与行为 | 检查器可验证的范围 |
| --- | --- | --- |
| 文件中的内容编号 | [Save11.java:25–37](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/io/versions/Save11.java#L25-L37) 先读内容表，再读补丁和地图，退出时清除临时映射。SaveVersion.java:636–653 读取各类型的名称并建立查找表 | [v11 检查器](../../tools/msav_inspect.py)给出三个数据层实际使用的名字及次数。未用到的内容表项不计入 |
| 运行中的内容对象 | [ContentLoader.java:58–73、228–258](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/core/ContentLoader.java#L228-L258) 初始化已注册的对象，按类型和名称解析。临时映射存在时，负 ID、缺失条目和成功映射各有分支。SaveFileReader.java:10–83 另有旧方块名回退表 | 保留文件中的名称，没有运行模组、补丁或旧名重映射。例如 `steam-vent` 会指向 `rhyolite-vent`，两图已经使用后一个名字 |
| 图集中的区域 | [Block.java:1522–1543](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/world/Block.java#L1522-L1543) 查找基础区，调用生成的 ContentRegions 绑定附加字段，也可能加载编号变体。UnlockableContent.java:108–117 单独查找 fullIcon 和 uiIcon，按候选顺序回退 | 对照原始名称、组件和 PNG 头部尺寸。没有得到运行时页号、裁切框、翻转、采样范围或最终像素 |

**装载顺序的影响。** [ClientLauncher.java:147–188](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/ClientLauncher.java#L147-L188) 先有空图集，按设备最大纹理边长是否达到 4096 选择普通或后备图集，另排入内容创建、模组、字体和内容初始化等工作。ContentLoader.java:103–117 将初始化和加载分开，在加载时先处理图标，再处理各内容的具体区域。存档的内容编号无法直接充当纹理编号。图集绑定主要在内容加载阶段完成，地图读取时再把内容编号解析到对象。

## 2. 原图怎样变成可查找的区域

1. [tools/build.gradle:44–112](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/tools/build.gradle#L44-L112) 复制原图目录到工作目录，运行 ImagePacker，整理 UI，按配置抗锯齿并打包。常规图集采用 4096 配置。未传入调试参数时还会按 2048 配置制作后备图集。
2. `tools/src/mindustry/tools/ImagePacker.java:38–101` 在工作目录按去掉扩展名的文件名缓存区域，然后调用内容加载和生成器。`core/assets-raw/sprites/pack.json` 启用扁平路径和合并子目录。工具在整个原图根目录检查同名冲突，即使两份文件位于不同子目录，也不擅自选择其中一个。
3. [Generators.java](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/tools/src/mindustry/tools/Generators.java) 包含自动拼接图块（73–103）、方块图标、描边、队伍颜色与颜色表（316–451）、浅液体（455–469）、矿石派生图和地面边缘（797–850）。有些输出由多张原图合成，还有些会替换已存在的图。原图尺寸和画面中的覆盖面积没有固定换算关系。
4. 本地检出有 2,208 个原始 PNG。普通 `core/assets/sprites/sprites.aatls` 与后备 `core/assets/sprites/fallback/sprites.aatls` 都未找到。检查器分别报告存在性，即使文件存在也不据此断言其版本、完整性或内容。未执行会写入来源仓库的任务。

## 3. 两图的实测结果

三个层的键取并集。重复出现的同名内容只记一次。下表计量的是不同名字，和覆盖多少格、多少个文件、调用多少次绘制无关。

| 数据源 | 地面名 | 覆盖名 | 方块名 | 去重 | 同名 | 编号 | 仅部分 | 没有候选 | 歧义 | 排除 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| The Onset | 15 | 3 | 28 | 45 | 18 | 24 | 2 | 0 | 0 | 1 |
| Aegis | 14 | 3 | 25 | 41 | 18 | 20 | 2 | 0 | 0 | 1 |

检查方式按以下优先级分类。范围是 `core/assets-raw/sprites/` 内文件名以小写 `.png` 结尾的文件。大小写比较与名称完全一致。仅对命中的候选和核对过的组件读取前 33 字节，验证 PNG 签名、IHDR 长度、校验和与宽高。未读入图片内容以重建画面。

- `excluded` 排除 air。AirBlock.java:24–28 的普通绘制和加载为空。两张地图的覆盖和方块层都含 air。
- `ambiguous` 命中的同名、编号或检查范围内的部件有重复文件名。
- `exact` 有同名原图。还存在其他文件时，仍需核对具体类使用哪个字段。
- `variant` 仅靠从 1 开始的连续编号找到候选。编号连续不能证明与 Java 要求的数量一致。
- `partial` 仅有不连续编号或已识别的附加组件。组件后缀限定为 top、bottom、cap、edge、base、team、tile、autotile、mid 及其数字形式，不把另一个同前缀的方块当作部件。
- `missing` 上述规则未找到候选。还可能有改名、派生、默认值、共享图或自定义绘制路径。

### 用实际名称核对 Java 的配置

| 内容 | 原图实测 | 来源和解释 |
| --- | --- | --- |
| rhyolite | 三个 32×32 编号候选 | content/Blocks.java:417–425，Floor.java:106–113、147–154、249–301。普通地面默认三种，绘制会在变体中选择，还可能叠加边界和覆盖层 |
| arkycite-floor | 同名 32×32 | Blocks.java:486–498 指定变体数为零，并指定液体缓存层。单张原图不足以说明液体效果 |
| ore-tungsten | 三个 32×32 编号候选 | Blocks.java:1013 通过物品创建矿石，OreBlock.java:17–34 组合名称并采用三个变体。生成器还会处理矿图 |
| yellow-stone-wall | 两个 32×32 编号候选 | Blocks.java:626–629，StaticWall.java:30、40–72。墙体绘制有多条分支，墙面矿物还有附加绘制 |
| core-bastion | 同名 128×128 | Blocks.java:3185–3195 指定占地边长为 4 格。Block.java:453–464 有建筑时转交建筑绘制，原图尺寸无法单独决定方向、层次或建筑状态 |
| duct、reinforced-conduit | 都找不到同名根图 | 两者有独立的组件检查，详见下表 |

[LoadRegionProcessor.java](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/misc/LoadRegionProcessor.java#L37-L84) 从注解生成数组和带回退的区域查找。针对 [Duct.java:30–32、141–196](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/world/blocks/distribution/Duct.java#L30-L32) 和 [Conduit.java:34–36、162–220](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/world/blocks/liquid/Conduit.java#L34-L36)，额外核对两组各五个零起始槽位和端盖。这项核查只计各类命中数，未选择地块朝向或模拟连接关系。

| 名称 | 顶面五槽 | 底面五槽 | 端盖 |
| --- | --- | --- | --- |
| duct | 5 个直接候选 | 5 个直接候选 | 原图目录无同名端盖，绘制侧会检查区域是否存在 |
| reinforced-conduit | 5 个直接候选 | 5 个匹配共用的 conduit 底面回退名 | 有 50×32 候选 |

**两个计数口径需分开。** duct 有 11 个后缀候选，包含一个不带编号的底面名字。五个顶面和五个底面槽位只占其中十个。reinforced-conduit 的 6 个后缀候选不含另一名称下的共享底面，回退另记。任何一级匹配发生重名都要报告歧义。

## 4. 从缓存到屏幕

- graphics/FloorRenderer.java:105–155、207–239、264–325 按相机可见范围、分块和缓存层决定哪些网格需重建，哪些可以复用。墙体、可见地面与其他层的边界有独立条件。地面缓存脏标记和逻辑地图变化需分别观测。
- [core/Renderer.java:336–340、431](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/core/Renderer.java#L336-L340) 将地面、阴影和墙体缓存层安排到不同绘制阶段。graphics/BlockRenderer.java:94、124、667–727 另有世界装载、格子变化监听和方块绘制。仅从存储层次数推算绘制调用数会忽略遮挡、重用、更新和建筑的分派。
- Autustry 在构建期保留统计和核查结果。Auto 选择展示内容。AGE 处理文本、输入、窗口和绘制。已有目录支持显式的图集页和矩形，[多页实验](age-atlas-probe.md)能验证自有样本。它没有核实外部图集格式、裁边偏移、拼接、液体着色、墙体缓存或与 Java 画面逐像素一致。不能把未经测量的宽高、偏移或页号填入区域描述。

## 5. 复核

在 Autustry 根目录运行。Python 3.12 以上，已在 3.14 验证。实际文件检查绑定上述 Git 版本，若本地目录中包含另外生成的原图，索引总数可能不同。

```powershell
$repo = 'E:/github/Mindustry'
python -B tools/sprite_audit.py --repo $repo --map "$repo/core/assets/maps/erekir/onset.msav"
python -B tools/sprite_audit.py --repo $repo --map "$repo/core/assets/maps/erekir/aegis.msav"
python -B tests/inspection/test_sprites.py --case onset --repo $repo
python -B tests/inspection/test_sprites.py --case groups
```

[逐项检查](../../tests/inspection/test_sprites.py)接受 groups、parts、presence、empty、crc、size、layers、count、name、onset 和 aegis。后两项需指定 --repo。其余使用独立临时目录与自造的 PNG 头，无需解压任何像素。
