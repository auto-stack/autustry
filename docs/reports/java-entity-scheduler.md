# PLAN-018 · 实体分组与帧内调度

只读核对本地 Mindustry `40da0047a1b78bd11d384ca5ea82e5722b84e0b5`。下文由源码推导，未运行 Java 客户端。类型 ID 的分配与工厂入口见 [017 注册报告](java-entity-registry.md)。

## 组、实例与位置

- [GroupDefs.java 第 7–16 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/entities/GroupDefs.java#L7-L16) 定义十组。`all` 排除单位、供电图更新器、子弹、特效和玩家，[建筑定义第 52 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/entities/comp/BuildingComp.java#L52) 另行排除 `all`。玩家、单位、同步组启用实例 ID 映射，子弹和单位组启用空间索引，子弹组启用碰撞。
- [EntityProcess.java 第 233–274 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L233-L274) 按组件集合选组，要求全部必需组件存在、排除组件均缺席，且实体未排除该组。[第 499–514 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L499-L514) 在组件钩子前检查活动状态、逐组加入或移除。每组有[独立位置及补位回调，第 650–675 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L650-L675)，离组后位置为 -1。
- [EntityComp.java 第 10–28 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/entities/comp/EntityComp.java#L10-L28) 保存活动标志，默认用 [EntityGroup.nextId 第 36–44 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/entities/EntityGroup.java#L36-L44) 分配实例 ID，计数接近上限可回绕。类型 ID 选工厂，实例 ID 供[启用映射的组查询，第 184–199 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/entities/EntityGroup.java#L184-L199)，组内位置随补位变化。

## 更新期间删除的风险

[EntityGroup.java 第 88–99 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/entities/EntityGroup.java#L88-L99) 每次循环读取当前长度，追加成员可能在同轮被访问。[第 258–327 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/entities/EntityGroup.java#L258-L327) 立即用尾项填补删除位置，修正尾项的反向索引并移除旧 ID 映射。删除位置小于或等于当前游标时，游标回退一格。

以组 `[A,B,C,D]` 为例，仅在首次访问 B 时删除一次。若 B 删除自身，访问顺序为 A、B、D、C。若 B 删除 A，D 补到首位，游标回退后再递增，访问顺序变为 A、B、B、C。此时 B 重复更新，D 漏更。只延迟对象回收仍会遇到这种情况。

## 池与实际帧顺序

[EntityProcess.java 第 604–646 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L604-L646) 仅对池化实体生成重置逻辑，在移除钩子结束后排队，创建时可从池中取对象。[第 681–720 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L681-L720) 的 `updatePooling` 逐项归还再清队。全局清空设有独立标志，[单组清空第 329–339 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/entities/EntityGroup.java#L329-L339) 调用成员的移除方法，并防止当前组在遍历中被再次缩短。

[生成的通用更新入口，第 720–740 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/annotations/src/main/java/mindustry/annotations/entity/EntityProcess.java#L720-L740) 按组标志安排阶段。游戏未暂停时，[Logic.java 第 519–525 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/core/Logic.java#L519-L525)、[第 603–610 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/core/Logic.java#L603-L610) 走显式的 [updateEntities，第 464–500 行](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/core/Logic.java#L464-L500)。

- 普通帧依次执行回收、子弹和单位的物理准备、玩家、特效、`all`、单位、供电图、建筑、子弹更新，最后处理子弹碰撞。该轮更新中新入队的对象留到下一次回收。
- 编辑器保留回收、物理准备、玩家和特效阶段，单位仅更新玩家控制或由核心生成的成员，跳过其余阶段。

## 018 的取舍

[017 管理器](../../examples/cte/registry/manager.at) 扫描三个位置，删除后立即允许复用。018 显式维护覆盖全部活动实例的总索引及 Pulse、Alarm 两个互斥子组。每个实例同时占总组和一个子组的位置，两组分别维护反向索引。按选中子组分批更新，总索引用于管理，避免再更新一遍。

更新期间只登记移除请求，帧末统一提交。帧内批次边界保持成员表不变，已选中的实例本轮仍更新一次。提交时调用移除钩子，分别补位并作废句柄，到回收阶段才允许复用槽位。新实例重置载荷，拒绝旧句柄和重复移除，代际耗尽时禁止回绕。该设计只验证自有实体的生命周期与批量调度，不涉及空间索引、碰撞、网络或存档。
