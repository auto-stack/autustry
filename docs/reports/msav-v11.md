# MSAV v11 的存储统计与 Java 读取路径

2026-12-28 · [Java 世界生命周期](java-world-lifecycle.md) · [格式检查器](../../tools/msav_inspect.py) · [逐例验证](../../tests/inspection/test_msav.py)

本次静态走读和两个参考输入均锁定到 [Anuken/Mindustry 的 40da0047](https://github.com/Anuken/Mindustry/tree/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry)。检查器在文件的存储层统计名称引用次数。读取时直接累计每段重复值的长度，无须建立格子数组。结果不含格序、位置、图像、规则、建筑正文和脚本。

## 版本与职责

| 原端位置 | 观察 | 本次处理 |
| --- | --- | --- |
| core/World.java 第 265–278 行，maps/generators/FileMapGenerator.java 第 26–84 行 | 有预设的扇区可使用磁盘文件，读入上下文后还有滤镜、规则和事件 | 用户显式指定只读文件，不触发生成器或地图修正。输入缺失时不尝试其他文件 |
| [SaveIO.java](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/io/SaveIO.java#L147-L198) | 文件入口处理解压与备份，流入口按文件头、版本选择读取实现 | 只接受一条完整的 zlib 流、正确的 MSAV 标识和版本 11。版本号决定解释方式 |
| [Save11.java](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/io/versions/Save11.java#L16-L55)，io/SaveVersion.java 第 67–78 行 | Save11 的类注释和实际调用顺序有出入。v11 实现先读 content，随后读 patches。通用读取器对 v12 及更新格式先读 patches | 按 v11 方法体和实际文件交叉确认顺序。校验补丁的数量及边界，不执行补丁 |
| io/SaveFileReader.java 第 87–98、132–170、183–190 行，io/SaveVersion.java 第 156–158 行 | 每个外层段单独计长。元数据是字符串表 | 独立限定每段读取范围。名称、宽高按 Java 修改版 UTF-8 读取。其他元数据仅按长度跳过。只核对 entities、markers、custom 的外层边界 |
| [SaveVersion.java](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/io/SaveVersion.java#L636-L653)，ctype/ContentType.java 第 10–31 行，core/ContentLoader.java 第 242–252 行 | 文件包含多个类型的临时内容映射。地表、覆盖层和方块都引用 block 类型的表。Java 还处理旧名和缺失内容回退 | 使用当前文件内 block 表中的原始名称。拒绝越界引用和歧义，不执行运行时别名或默认值替换。重新编号后的同一组名称应得到相同统计 |
| [SaveVersion.readMap](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/io/SaveVersion.java#L295-L398) | 先处理地表与覆盖层组合，再读方块。带额外数据或建筑的记录使用独立分支，多格建筑只在中心存放正文 | 分别检查两轮覆盖的总面积。独立计数带建筑标记的格数及中心标记数，跳过正文。成功需准确消费整个 map 段 |

## 两份输入的实测

| 观察项 | The Onset | Aegis |
| --- | ---: | ---: |
| 文件 | onset.msav | aegis.msav |
| 压缩与解压字节 | 47,020 / 180,340 | 43,467 / 172,363 |
| 尺寸与每层格数 | 512 × 512 / 262,144 | 400 × 400 / 160,000 |
| 文件声明的 block 名称总数 | 446 | 446 |
| 实际引用名称种数，地表 / 覆盖层 / 方块 | 15 / 3 / 28 | 14 / 3 / 25 |
| 带建筑标记的格数 / 中心标记数 | 1,044 / 743 | 879 / 576 |
| 覆盖层的非 air 格数 | 674 | 229 |
| 补丁数 | 0 | 0 |

| 段名，按文件顺序 | The Onset 字节 | Aegis 字节 |
| --- | ---: | ---: |
| meta | 8,587 | 6,506 |
| content | 9,828 | 9,828 |
| patches | 1 | 1 |
| map | 161,856 | 153,218 |
| entities | 26 | 26 |
| markers | 2 | 2 |
| custom | 4 | 2,746 |

段长之和再加 8 字节文件头与 7 个 4 字节长度字段，必须等于解压字节总数。地表、覆盖层、方块三份统计分别含全部格子，不能相加推导地图面积。非 air 覆盖层未必可开采。建筑中心计数也未核对运行期建造对象的有效性、阵营或存活状态。资源名称仍需结合 Java 内容定义及图集查找再解释。

## 使用与边界

在 Autustry 根目录运行，输入目录指向本机自行持有的源仓库。

```powershell
$maps = 'E:/github/Mindustry/core/assets/maps/erekir'
python -B tools/msav_inspect.py "$maps/onset.msav"
python -B tests/inspection/test_msav.py --case onset --maps $maps
python -B tests/inspection/test_msav.py --case aegis --maps $maps
python -B tests/inspection/test_msav.py --case reorder
python -B tests/inspection/test_msav.py --case wrong-order
```

读取单个文件输出一份 JSON。程序接口 `inspect_map(path)` 返回字典，`counts` 下的 `floor`、`overlay`、`block` 分别按名称排序。读取失败或格式超出范围时命令返回 2，标准输出不发布部分结果。测试脚本的 `--help` 列出全部单例。两个官方输入先验证文件 SHA-256，再核对尺寸、分段长度、引用统计的摘要和建筑标记数量。其余用例使用测试现场创建的最小记录。

- 本工具限制压缩文件 2 MiB、解压 8 MiB、总格数 1,048,576、单轴 8,192。前三项是检查器自身预算。单轴上限参考 SaveVersion.java 第 33、299 行。只接受本次核实的标志位，要求维度元数据和内容声明明确。超出范围不代表文件在原游戏中必然无效。
- 没有运行 Java 游戏。未解析自定义数据、建筑正文、实体和标记的内部格式，未做全文件兼容性认证。汇总结果不能反推出原地图，也不证明游戏载入后的实际可见画面。
