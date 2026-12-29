# Java 客户端如何分层绘制地形与核心区域

2026-12-29 · PLAN-021 · [图集绑定走读](java-atlas-loading.md) · [空间检查](019-msav-survey.md)

本文核对 `E:/github/Mindustry`（`40da0047a1b78bd11d384ca5ea82e5722b84e0b5`）与 `arc-core`（`2f367c89060e89f743982012fba27c932736b050`）中，与 The Onset 玩家核心 36×22 窗口（文件 X 259–294、Y 97–118；参考格 `(276, 107)`）直接相关的地形变体、边缘混合、喷口、阴影、静态墙与 2×2 大墙、墙矿覆盖层、核心建筑的绘制顺序和确定性随机规则。

## 渲染层次与绘制顺序

`core/src/mindustry/graphics/Layer.java` 定义全局 Z 序常量（每层间隔 10），`FloorRenderer` 与 `BlockRenderer` 依次提交各层：

| 层顺序 | Java 来源与方法 | AGE 2D 映射（`examples/terrain/`） | 职责与规则 |
| --- | --- | --- | --- |
| 1. 地面 (`Layer.floor = 0`) | `FloorRenderer.cacheChunk` → `Floor.drawBase` → `Floor.drawMain` | `floor` (`Ground`, `order: 0`) | 按 `Mathf.randomSeed(tile.pos(), 0, variants - 1)` 选取变体；`yellow-stone-vent` 先绘制 `parent`（`yellow-stone`）地面 |
| 2. 边缘混合 (`Layer.floor`) | `Floor.drawEdges` → `drawBlended` | `edge_0`, `edge_1`, `edge_2` (`Ground`, `order: 10..12`) | 沿 `Geometry.d8` 查 8 邻格；仅当 `other.realBlendId > self.realBlendId`（或自身无 `edges`）时，取 `other.blendGroup.edges[1 - dx][2 - (1 - dy)]`；按 `blendId` 升序分 3 子层，避免同层按纹理排序打乱叠放 |
| 3. 喷口 (`Layer.floor`) | `SteamVent.drawMain` | `vents` (`Ground`, `order: 20`) | 仅当 `checkAdjacent(tile)` 为 3×3 同类喷口右上角 `(tx, ty)` 时，在 `(tx - 1, ty - 1)` 中心以 3×3 世界尺寸绘制 2 变体之一。本窗口 3×3 喷口位于 X 288–290、Y 115–117，触发点 `(290, 117)`，视觉中心 `(289, 116)` ↔ AGE `(289, 395)` |
| 4. 阴影 (`BlockRenderer.drawShadows`) | `BlockRenderer.reload/drawShadows` | `shadows` (`Overlay`, `order: 30`) | 在 `Layer.floor` 之上、墙体/建筑之下绘制半透明阴影。Java 使用 `shadows` FBO（`shadowColor = (0,0,0,0.71)`）和 `Shaders.darkness` 对 `displayShadow(tile)` 格铺底并线性滤波；本验证层采用原创半透明偏移投影精灵（alpha `0.71`）验证阴影层级顺序与混合 |
| 5. 静态墙 (`CacheLayer.walls`) | `StaticWall.drawBase` | `walls` (`Overlay`, `order: 40`) | 若 2×2 偶数对齐块 `(rx, ry) = (x/2*2, y/2*2)` 四格全为同一 `StaticWall` 且 `Mathf.randomSeed(Point2.pack(rx, ry)) < 0.5f`，取 `large` 拆分象限 `split[x % 2][1 - y % 2]`；否则按 `Mathf.randomSeed(tile.pos(), 0, variants - 1)` 取单格变体 |
| 6. 墙矿覆盖层 (`ore-wall-beryllium`) | `StaticWall.drawBase` 末尾 → `tile.overlay().drawBase(tile)` | `overlays` (`Overlay`, `order: 50`) | 当 `tile.overlay().wallOre` 为真时绘制在静态墙之上，使用 `OverlayFloor.drawBase` 的 `Mathf.randomSeed(tile.pos(), 0, variants - 1)` 变体。本窗口 6 格墙铍全部压在 `yellow-stone-wall` 上 |
| 7. 核心建筑 (`Layer.block = 30`) | `CoreBlock` / `Block.drawBase` + `teamRegion` + `thruster1/2` | `bldg_base`, `bldg_team`, `bldg_thruster1`, `bldg_thruster2` (`Canopy`, `order: 60..63`) | 4×4 `core-bastion` 位于参考格 `(276, 107)`，AGE 占地中心 `(277, 404)`。按本体 → 队标（支持通用队标回退） → 推进器 1/2 严格分 4 子层叠放，避免同格覆盖与同层按图集 ID 排序破坏遮挡 |

## 混合组优先级（`Blocks.java` 注册顺序）

`Blocks.java` 中三种地面的注册顺序决定 `blendId` 大小：

1. `rhyolite`（line 417，含 `blendGroup = rhyolite` 的 `rhyolite-crater` line 421）— 最低 `blendId`；
2. `rough-rhyolite`（line 426）— 中间 `blendId`；
3. `yellow-stone`（line 435，含 `parent = blendGroup = yellow-stone` 的 `yellow-stone-vent` line 519）— 最高 `blendId`。

因此 `rough-rhyolite` 的边缘叠在 `rhyolite` 之上，`yellow-stone` 的边缘叠在两者之上。`edges(x, y)` 取 `blendGroup.asFloor().edges`，故 `rhyolite-crater` 借用 `rhyolite-edge`，`yellow-stone-vent` 借用 `yellow-stone-edge`。

`Geometry.d8` 索引顺序为 `(1,0), (1,1), (0,1), (-1,1), (-1,0), (-1,-1), (0,-1), (1,-1)`。`Floor.edge(x, y, rx, ry)` 读取 `edges[rx][2 - ry]`，其中 `rx = 1 - dx`、`ry = 1 - dy`（对应 Java `Point2` 的 Y 向上坐标系）。

## 确定性随机规则（Arc `2f367c89` 字节码核对）

`arc.math.geom.Point2.pack(x, y)` 将两个 16 位有符号坐标打包为 `int`：

```java
((x & 0xFFFF) << 16) | (y & 0xFFFF) // 先经 i2s 截断为 short
```

`arc.math.Rand` 采用 Xorshift128+（`RandomXS128`）并经 `murmurHash3` 混洗种子（种子 0 映射为 `Long.MIN_VALUE = -9223372036854775808L`）：

- `Mathf.randomSeed(long seed, int min, int max)`：`seedr.setSeed(seed)`；**若 `isPowerOfTwo(max)` 为真，先丢弃一次 `seedr.nextInt()`**（对 `variants = 2` 即 `max = 1`，`isPowerOfTwo(1)` 为真，必须丢弃一次！）；随后返回 `seedr.nextInt(max - min + 1) + min`。
- `Mathf.randomSeed(long seed)`：`seedr.setSeed(seed * 99999L)`；返回 `seedr.nextFloat()`（`(nextLong() >>> 40) * 5.9604644775390625e-8`）。

`tests/inspection/TerrainOracle.java` 直接调用本机 `arc-core` JAR 对窗口内全部 792 格计算上述种子值并输出 SHA-256。`examples/terrain/rules.py` 的纯 Python 实现经独立核对逐格一致。

## 已知边界与有意差异

- 本验证工程使用 **100% 原创程序生成 RGBA8 测试纹理**，不含任何原版受保护图像，仅对照坐标、层级顺序、变体/大墙随机种子和透明混合行为。
- Java `BlockRenderer.drawShadows` 使用全图 FBO + `Shaders.darkness`；当前 AGE 2D 验证工程用独立 `shadows` 图层与半透明阴影精灵检验层级遮挡顺序。
- 未实现液体/着色器动画、单位与灯光泛光、墙体暗化（`getWallDarkness` / `dark` FBO）和实时建造修改。
- `TileMapV2Renderer` 对非 `YSort` 层内部会按纹理 ID 排序以合并批次，因此需要严格透明叠放顺序的 `edges`（3 个 `blendId` 子层）和 `buildings`（本体、队标、推进器 1/2 共 4 个子层）显式拆分为独立有序 `TileLayerV2`。
