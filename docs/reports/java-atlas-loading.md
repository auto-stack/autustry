# Java 客户端怎样把内容名绑定到图集区域

2026-12-29 · PLAN-020 · [原图候选检查](java-sprite-binding.md) · [桌面启动顺序](java-client-lifecycle.md)

The Onset 玩家核心参考格为 (276, 107)。按文件坐标取 X 259–294、Y 97–118，含两端共 792 格。下文核对这个窗口在地面、覆盖和方块层涉及的九类非空内容。**先选整套图集，再由内容类决定区域名，最后在该套索引里查页和矩形。** 例如，原图和两套图集都有 `rough-rhyolite4`，但当前内容只绑定前三项。

源码和原图取自 `E:/github/Mindustry`，生成的 Java 和图集取自 `E:/autustry-010-check/Mindustry`。两处均为 [Mindustry 40da0047](https://github.com/Anuken/Mindustry/tree/40da0047a1b78bd11d384ca5ea82e5722b84e0b5)。Java 路径默认相对 `core/src/mindustry/`。Arc 路径相对 `arc-core/src/arc/`，版本由 `gradle.properties:29` 指定为 [2f367c89](https://github.com/Anuken/Arc/tree/2f367c89060e89f743982012fba27c932736b050)，行号取自本机 JAR 的类文件行号表。

## 原图与打包结果

1. `tools/build.gradle:44–68,97–112` 的打包任务将 `core/assets-raw/sprites/` 复制到 `sprites_out/` 工作目录，运行 `ImagePacker`。根配置 `core/assets-raw/sprites/pack.json` 合并子目录并展开路径。普通包使用 4096 配置，工作目录的配置随后改为 2048，未设置 Gradle 属性 `args` 时再生成备用包。
2. `tools/src/mindustry/tools/ImagePacker.java:37–55,91–101` 创建并初始化基础内容，按 PNG 去掉扩展名后的文件名建立临时索引，调用内容加载和生成器。这个阶段使用工作目录里的图片。
3. 同目录 `Generators.java:316–345,406–413,796–847` 生成队伍专用区域和图标，处理并替换同名矿石变体，为符合条件的地面生成边缘。覆盖层和借用其他混合组的地面跳过边缘生成。因此 `core-bastion-team-sharded` 可由通用队标派生，矿石的同名原图也不能证明打包后像素相同。

## 客户端时序与 Arc 查找

| 阶段 | Java 行为与依据 |
| --- | --- |
| 选择索引 | `ClientLauncher.java:55,146–160` 从 GL 读取最大纹理边长，先设置空图集。边长达到 4096 时请求 `sprites/sprites.aatls`，否则请求 `sprites/fallback/sprites.aatls`，加载回调设置全局图集。这里没有按缺失名称跨包重试的分支。两个路径均相对 `core/assets/`。 |
| 加载页和区域 | Arc `assets/loaders/TextureAtlasLoader.java:27–54` 先由 `getDependencies` 解析索引并登记纹理页，待依赖就绪后由 `load` 组装图集。`graphics/g2d/TextureAtlas.java:304–367` 的 `TextureAtlasData` 校验 `AATLS` 文件头，读取版本字节，按页读取文件名、宽高、过滤与环绕设置、区域数。每个区域有名称和页内左、上、宽、高，可附偏移与原尺寸、分割和内边距。版本常量为 0，构造器跳过版本值。 |
| 建立名称映射 | `TextureAtlas.java:82–116,185–215` 逐项登记区域，同名键以后写入者为准。`has` 查键。单参数 `find` 缺名时返回已登记的 `error` 区域，普通名称和错误区域都缺失时抛异常。带默认值的查找在缺名或取到错误区域时返回默认值。 |
| 注册与绑定内容 | `ClientLauncher.java:166–175,184–189` 依次安排基础内容与颜色表、模组脚本与内容、模组资源和字体合并，随后安排内容初始化与加载。`core/ContentLoader.java:58–73,103–115` 通过 `Blocks.load` 注册方块，初始化阶段先 `init` 再 `postInit`，加载阶段先对内容执行 `loadIcon`，再执行 `load`。模组补丁排在内容加载之后。 |

## 哪些字段决定最终名称

`ctype/UnlockableContent.java:50,108–117` 与 `world/Block.java:1325–1326` 定义图标候选顺序。以 N 表示内容名，`fullIcon` 依次优先取覆盖名、`block-N-full`、`N-full`、`N`、`block-N`、`N1`。`uiIcon` 优先取 `block-N-ui`，缺失时用 `fullIcon`。图标与主区域各自绑定。

`world/Block.java:136,326,434–437,1522–1549` 的 `load` 先查 N，调用 `ContentRegions.loadRegions`，再填队伍和变体数组。有变体时直接在 N 后附加从 1 到声明数量的编号，最终 `region` 指向 `variantRegions[0]`。因此缺少同名区域的地面仍可绑定主区域。

注解处理器 `annotations/src/main/java/mindustry/annotations/misc/LoadRegionProcessor.java:37–53,112` 将字段注解转为查找调用。本机生成的 `core/build/generated/source/kapt/main/mindustry/gen/ContentRegions.java` 第 17 行为入口。各类判断可同时命中，核心和墙都会先获得通用字段。

| 生成代码行号 | 对象与字段 | 名称和回退 |
| --- | --- | --- |
| 39–42 | `Block.customShadowRegion`、`teamRegion` | 查 `N-shadow`、`N-team`。仅当通用队标存在且队伍有调色板时，`Block.load` 才查 `N-team-队名`，缺失时沿用通用队标。队伍 1 为 `sharded`，见 `game/Team.java:33–36,145–156`。 |
| 90–93 | `CoreBlock.thruster1`、`thruster2` | 各查 `N-thruster1`、`N-thruster2`，各自回退到 `clear-effect`。 |
| 269–271 | `StaticWall.large` | 查 `N-large`，与编号变体分开。 |

## 核心区九类内容

下表行号指 `content/Blocks.java`。环境类文件位于 `world/blocks/environment/`。按 Java 声明计数，表内主区域、编号变体、队标、推进器、大墙和混合组边缘的名称在本机主备两套索引中均可查到。

| 层 | 内容名 | 类型与实际字段 | 行号 |
| --- | --- | --- | --- |
| 方块 | `core-bastion` | `CoreBlock`，边长 4 格，主区域用原名。另有通用队标、专用队标与两个推进器字段。 | 3185–3205 |
| 覆盖 | `ore-wall-beryllium` | `OreBlock`，`wallOre=true`，变体 1–3。矿物为铍，独立于下方墙体。 | 1021–1023 |
| 地面 | `rhyolite`、`yellow-stone`、`rough-rhyolite` | `Floor`，各取变体 1–3，各用自己的 `-edge`。 | 417–419、435–437、426–429 |
| 地面 | `yellow-stone-vent` | `SteamVent`，变体 1–2，`parent` 和 `blendGroup` 都是 `yellow-stone`。 | 519–522 |
| 地面 | `rhyolite-crater` | `Floor`，变体 1–3，`blendGroup` 为 `rhyolite`。 | 421–424 |
| 方块 | `yellow-stone-wall`、`rhyolite-wall` | `StaticWall`，各取变体 1–2，另查各自的 `-large`。 | 626–634 |

`Floor.java:106–112,147–183,417–418` 与 `SteamVent.java:43–45` 给出变体数和边缘来源。仅当本名的 `-edge` 存在时才拆分，结果不符合 3×3 时填入错误区域。查询边缘时使用混合组的 `edges`，所以喷口和陨坑分别借用 `yellow-stone-edge` 和 `rhyolite-edge`。全局 `edgeRegion` 另查 `edge`。

`StaticWall.java:16–30,84–94` 单独拆分大墙区域。`OreBlock.java:15–27,45–50` 的旧矿物名回退出现在图标生成阶段。空位 `air` 的 `AirBlock.load` 为空，按需调用 `variantRegions()` 时才取 `clear`，见 `AirBlock.java:28,42–46`。以上只说明可用字段和名称，无法据此确定某一格在某一帧选中的变体或画面。
