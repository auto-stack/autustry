# PLAN-004 · Breakwater 建造与资源面板交付报告

2026-12-28 · [归档计划](../plans/archived/004-builder-hud.md) · [复审](../reviews/004-builder-hud.md) · [运行与验证](../designs/builder-hud.md)

建造工具、资源结算、逐格合法性预览与整座退款已交付。Windows 可运行 [launch-builder.cmd](../../launch-builder.cmd)。本关沿用本仓自绘 reef 图集，施工与物资运输分属不同计划。

## 交付身份

- Autustry 六个提交在主线 `c6d9b95` 上重放，range-diff 六项等价，快进至 `c1c2caf1f774ae2a0c71fc9737dd025c39446d7c`。相对原复审文档提交 `2aa1255`，合入时仅计划进度有变化。
- auto-ui 本地 master 快进到 `2fc5db3ce0c790ef4191737b5e23f9014eb5983f`。远端原有不同的提交历史，仅将两项已审变更移至 `33f6b8636` 之上，成为 [6381012db](https://github.com/auto-stack/auto-ui/commit/6381012db03104975e507daffbc0c26479ac4082)。两项 range-diff 等价，驱动目录和 AGP 队列实现相同。
- 本地 5 个文件有重叠。render.rs 保留在研的首领、草地标记和建造覆盖层，schema.rs 保留在研角色、装备、锻造等字段与可选 builder。交付时重新备份，按三方合并，反向核对合并前字节。全部 60 个已修改路径及 28,189 个未跟踪路径核验通过，未提交用户的在研代码。

## 验证

- [§9](../plans/archived/004-builder-hud.md#9-复审记录) 保存复审基线和逐例计时。两版各七张实机图相同，18 条命令在目录与包内重放一致。WindRest 51/51、窗口与 Studio 183/183 和 187/187、旧运行器 84/84、战斗 HUD 均通过。同输入 15 张画面逐字节相同。学派临时存档反例与后续通过的版本分别保留。
- 本轮重新生成临时编译副本，排除中断留下的全零文件。隔离的在研快照叠加建造面板，debug 构建 83.52 秒。复跑 frames、window、input、replay、rules 分别为 4.776、4.283、2.946、3.891 和 2.070 秒。合入时在研草地代码仍在更新，以上数字只对应编译快照。主检出试玩使用逐字节核验的独立播放器 `9f5ce5cc` 和五个场景文件。
- [当前设计](../designs/age-2d-rts.md) 已区分全量消费和只读队列。S2 仍有旋转和撤销工作，见[路线](../roadmaps/autustry.md)。
