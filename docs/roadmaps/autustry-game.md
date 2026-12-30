# Autustry 上层路线 · 从内容目录到可玩场景

[上层设计](../designs/autustry-game.md) · [引擎依赖](age-2d-runtime.md) · [双层总路线](autustry.md)

近期顺序以[总路线](autustry.md#近期顺序)为准。[PLAN-011 的验证记录](../reports/cte-evidence.md)覆盖 G4 前的编译期边界调查。首版每批工作同时交付[符号对应与偏离记录](../designs/autustry-game.md#首版对应与后续重构)和可重复行为样本。尚未具备实现条件的模块单列，不计作已迁移。

每个阶段都要给出用户看得见的结果和可复核的状态。表中 G 表示 Autustry 的工作，E 指向[引擎路线](age-2d-runtime.md)中的依赖。编号仅用于交叉引用。G1 的目录实验已交付。[G2 桌面菜单](../reports/008-client-menu.md)已交付，[G3 可浏览世界](../reports/java-world-lifecycle.md)已在 [PLAN-009](../reports/009-browse-world.md) 交付。

| 阶段 | 用户可见结果 | 前置条件 | 完成时必须提供的证据 |
| --- | --- | --- | --- |
| G0 · 接口基线 | 已有自有色块、Auto 首步和启动样例。[PLAN-006](../reports/006-staged-startup.md) 已交付 Windows 分阶段演示 | [引擎 E0](age-2d-runtime.md#e0-窗口与首次呈现) | 已有目录与 PCK 的输入和录制对照、实窗交接。没有业务页面或在玩世界 |
| G1 · 内容目录与资源选择 | [验证样例](../../tests/catalog/README.md)可按内容 ID 选择，区分别名、回退与必需项错误 | [引擎 E1](age-2d-runtime.md#e1-多页区域和诊断) 的基础取图已有证据 | 两页多项、别名、可选占位和必需项失败样例。真实 Auto 回调留下选择记录，最终像素与记录一致 |
| G2 · 客户端菜单 | [PLAN-008 桌面菜单](../../tests/client/README.md)可切换晨光与夜景、预览两个区域、逐级取消。仍未加载可玩世界 | G1、E0 集成、E2 对菜单回调的验证 | 两轮菜单往返，缩放和键鼠操作可重放。菜单空闲期间无经济推进，弹窗点击不会进入世界 |
| G3 · 首个可浏览世界 | [两张自有地图](../../tests/client/README.md)均可进入，平移缩放、选择对象、查看信息并返回 | G2、E3、E4 的基础部分 | 同一地图连续进入两次，地形与对象位置一致，旧选择和命令不残留。可选图损坏时停在菜单的详情页说明原因，可退回并另选 |
| G4 · 建造和拆除 | 选择工具、预览、确认、撤销未提交操作和拆除（Stage C [PLAN-025](../reports/025-onset-build-economy.md) 已交付第一关垂直切片；源码级保真与 CTE 迁回排入 [Stage F–I](../designs/autustry-game.md#stage-be-垂直切片偏离登记与-stage-fi-演进设计)） | G3、E2 的命令和状态交换、E3 的输入隔离 | 正常放置、重叠、资源不足、同格竞争、拖动取消。核对规则结果、地块、库存和提示 |
| G5 · 第一条生产线 | 采集、运输和库存形成持续循环（Stage D [PLAN-026](../reports/026-onset-logistics-power.md) 已交付第一关垂直切片；完整保真由 Stage G/I 收口） | G4、已确定的时间模型 | 小地图记录每一步的产出、在途量和库存。满仓停止接收、拆开后无重复、恢复后继续。暂停和重放结果可解释 |
| G6 · 单位与局部战斗 | 选择单位、下达移动或交互指令、观察目标改变和结算（Stage E [PLAN-027](../reports/027-onset-combat-victory.md)、Stage F [PLAN-028](../reports/028-onset-audio-fx.md)、Stage G [PLAN-029](../reports/029-onset-weapons-buildings-ai.md)、Stage H [PLAN-030](../reports/030-onset-fog-minimap-pathfinder.md) 已交付音画/实弹/743 建筑 AI/迷雾/小地图/寻路/拉框） | G3、E2、E4 和已确定的会话规则 | 相同输入得到同一结果。含不可达、目标消失、暂停和恢复。视野外仍按约定推进 |
| G7 · 持久化与完整一局 | 新建、保存、退出、读回、结束并返回菜单（Stage I [PLAN-031](../reports/031-onset-cte-mlog-save.md) 已交付 CTE/MLog/建造光束/跨进程存读档；Stage J [PLAN-032](../reports/032-onset-menu-pause-hotkeys.md) 已交付真暂停/菜单/设置/3 槽存读档；Stage K [PLAN-033](../reports/033-onset-hud-config-hp.md) 已交付分类建造 HUD/造价卡/检查配置/射程圈/血条；Stage L [PLAN-034](../reports/034-onset-intro-guide-fx.md) 已交付核心空投/24 条原版 `onset.*` 引导/三段 `mapArea`/枪口焰与循环环境音；Stage M [PLAN-035](../reports/035-onset-techtree-forward-core.md) 已推送 12 节点 Erekir 科技树、4 处 `core-zone` 前线核心与 `Sector 88: Aegis` 解锁；Stage N [PLAN-036](../reports/036-aegis-sector-campaign.md) 已本地交付 `Sector 88: Aegis` `400×400` 完整可玩包与 `Sector 41: Lake` 解锁） | G5、G6、E5 | 新旧会话分离，读回后库存、设施和目标一致。缺失内容、版本不兼容或存档损坏时保留当前局 |

## G1 的最小交付

PLAN-007 在独立样本上验证了以下内容。记录仅适用于小目录及常规节点，不代表完整业务菜单已实现。

1. 以[双页图集实验](../reports/age-atlas-probe.md)为物理输入，定义两个稳定内容 ID 和一个可选图标。导出时检查重名、循环引用、页来源、声明尺寸和区域范围。记录原文件位置。
2. 把同一份输入分别以普通目录和移走源目录后的 PCK 运行。让 Auto 根据实际请求选定内容和回退结果，测试代码只生成输入、发送动作和核验结果。
3. 正常路径交换页面声明顺序，并把同一逻辑图标重排到另一页。业务 ID 保持稳定，选中目标的颜色和区域必须正确。两页使用不对称的校验色块，另测左右与上下翻转。
4. 异常路径至少包括同 ID 不同来源、缺少必需内容、可选图标不存在、回退成环和跨页越界。失败时旧目录仍可用，不能发布构建了一半的目录。
5. 若 Auto 能返回选择结果但 UI 无法显示，先形成不含业务规则的最小样例，转到 E1 或 E2。若错误仅与名称或选择策略有关，就在 G1 修复。

**边界**　这一步不要求制作完整业务菜单，也不把稳定 ID 的选择交给 Python 或 Rust。当前选择常规节点处理菜单。若世界模型采用固定步，后续还需对照已提交值和只读 HUD。

## G3 之后的源数据核查

[PLAN-010 已交付](../reports/010-msav-inspection.md)。先核查 [The Onset 的战役入口](../reports/onset-lifecycle.md)，再用 Aegis 验证同版文件的读法。此项沿用 G1 的名称检查和 G2 的脚本交互，保留 G3 现有两图及其验收。

1. 对照 [v11 实测](../reports/msav-v11.md)，核验文件身份、分段顺序、每层格数与建筑标记。损坏或越界的输入必须失败且没有部分统计。
2. 按实际引用的名称检查[原图与派生候选](../reports/java-sprite-binding.md)。文件统计、运行对象和原版画面分别取证，未确认的绑定单列。
3. 在[独立检查器](../../examples/inspection/README.md)切换两个样本和三个页签。对照目录与独立包的文字、数值和选中状态，确认运行时无需源仓库。

交付边界见[上层设计](../designs/autustry-game.md#plan-010-源数据检查)。检查结果不进入会话、地图选择或存档。G4 的可操作建造与库存变化仍需独立验收。

## 里程碑与并行条件

- **看到业务页面**以 G2 为准。**能浏览世界**以 G3 为准。**能操作生产线**以 G5 为准。阶段与实施计划并非一一对应。
- G1 的内容约束可与 E2 的独立脚本实验并行。双方交换输入样例时要固定字段含义和版本，避免同时改同一份测试。
- 先用 Copper Mesa 验证 G4 的建造、占用、资源和撤销，再以 Tidal Reach 排查坐标与地图绑定。战役需另建进度和存档。地图编辑器等地图读写、校验和试玩接口稳定后再引入。
- G3 之后可以在独立地图上验证单位选择与移动。生产与战斗共享库存、时间或队伍数据时，先统一读写顺序和存档版本。
- 每个阶段对照[模块验收记录](autustry.md#每个模块的交付记录)。若只有静态分析或单侧测试，记录为部分验证。联机、战役、模组、移动端和编辑器需要另行勘察。
