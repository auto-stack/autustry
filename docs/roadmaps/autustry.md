# Autustry · SourcePorting 路线

[技术设计](../designs/age-2d-rts.md) · [Java 客户端走读](../reports/java-client-lifecycle.md) · [启动试验](../../tests/age_boot/README.md)

## 当前进度

### 近期顺序

1. **先用 AGE 打开首图。** [PLAN-019 的只读浏览入口](../../examples/survey/README.md)先核对真实文件格序、图层方向、相机与选区。实体紧凑存储和调度性能优化后移，等实际场景有测量结果再排期。
2. **保留编译期与实体基线。** PLAN-011 对照 Java 的编译期处理阶段，以独立 Auto 样例验证字段事实、声明选择、结果消费与错误诊断，明确是否需要 auto-lang 扩展。PLAN-012 验证单文件动态字段名和记录生成。PLAN-013 验证生成取值方法和跨文件依赖。PLAN-014 验证受限方法体重写、组合与写入。PLAN-015 验证跨组件方法选择、局部作用域和提前退出。PLAN-016 从根组件自动生成可执行实体。PLAN-017 验证稳定类型 ID、工厂、生命周期及实例管理。PLAN-018 验证分组、回收与批量调度。结论按编译器版本和实测入口标记。
3. **首版按符号对照。** 对具备源材料的模块按[上层设计](../designs/autustry-game.md#首版对应与后续重构)登记类型、函数、偏离项和行为证据。先验证语言与宿主之间的接口，模块验收时同时检查失败分支、状态和调用顺序。G4 仍是后续候选。
4. **候选的显示验证。** 020 已验证小块数据的字段和图集区域绑定。后续单独验证地表、覆盖层和建筑的合成。见[分层验证建议](../designs/autustry-game.md#后续资源与图层验证建议)。
5. **行为稳定后单独重构。** 保存首版的参考结果和偏离项，独立复核重构前后等价性，随后再更新维护接口和阶段状态。

| 层次 | 设计 | 路线与验收 |
| --- | --- | --- |
| 上层 · Autustry | [Auto 模块、数据归属与交互](../designs/autustry-game.md) | [G0–G7 从启动验证到完整一局](autustry-game.md) |
| 底层 · AGE 2D | [宿主、资源和脚本接口](../designs/age-2d-runtime.md) | [E0–E5 复用、验证与扩展条件](age-2d-runtime.md) |

G 和 E 是跨文档的阶段编号。实施计划另行立项。独立实现 PLAN-001 至 PLAN-005 保留在 `independent`，不计入下表。

| 进度 | Autustry 可见结果 | AGE 2D 依赖 |
| --- | --- | --- |
| 已有实测 | G0 自有样本能启动并执行 Auto 首步。当时尚无业务菜单 | E0 分阶段窗口在 [PLAN-006](../plans/archived/006-staged-startup.md) 已交付，见[两仓集成和回归记录](../reports/006-staged-startup.md) |
| [PLAN-007 已交付](../reports/007-catalog.md) | [G1 内容目录](autustry-game.md#g1-的最小交付)由 Auto 选择和回退，导出时拦截冲突。[运行样例](../../tests/catalog/README.md) | [E1](age-2d-runtime.md#e1-多页区域和诊断)已验证三条跨页绘制路径。[E2](../designs/age-2d-runtime.md#e2-脚本到标签的实测)明确常规回调可用，当时未覆盖固定状态到 HUD |
| [PLAN-008 已交付](../reports/008-client-menu.md) | [G2 客户端](../../tests/client/README.md)可切换设置、键鼠选图及取消。[Java 模块边界](../reports/java-menu-lifecycle.md) | E1 验证按比例显示、拉伸与显式错误。E2 验证固定状态只读标签和 KV 隔离 |
| [PLAN-009 已交付](../reports/009-browse-world.md) | [G3 普通地图入口](../reports/java-world-lifecycle.md)可进入两个世界、平移缩放、选择对象并返回。[操作和验证](../../tests/client/README.md) | [E3 浏览相机、E4 分区切换](../designs/age-2d-runtime.md#e3-与-e4-的浏览基线)，含可选坏图恢复 |
| [PLAN-010 已交付](../reports/010-msav-inspection.md) | [The Onset 战役入口](../reports/onset-lifecycle.md)与 [MSAV v11](../reports/msav-v11.md) 对照，Aegis 复核。[独立检查器](../../examples/inspection/README.md)显示分层、分段和素材统计，G3 入口保持原样 | [E1 区分名称候选、图集区域和实际绘制](../designs/age-2d-runtime.md#sd-02-源素材与绘制证据)，E2、E3 复用现有回调和控件 |
| [PLAN-011 已交付](../reports/011-cte-boundaries.md) | [Java 生成机制](../reports/java-compile-time.md)与[自有 Java 和 Auto 样例](../../examples/cte/README.md)已实测。字段数、名称存在性与条件声明通过，任意成员枚举及多轮声明生成未验证 | [证据范围](../reports/cte-evidence.md)仅限独立 AV。没有改动 AGE 或默认客户端 |
| [PLAN-012 已交付](../reports/012-cte-records.md) | [Auto 示例](../../examples/cte/records.at)按声明顺序枚举字段，构造并读取不同轮次生成的记录 | 依赖 auto-lang e812b0f32b。AGE 宿主、包和方法生成另验 |
| [PLAN-013 已交付](../reports/013-cte-methods.md) | [独立模块](../../examples/cte/README.md#多文件与生成方法)逐轮导入和生成类型，真实调用只读方法。任意已有方法组合未验证 | auto-lang 普通 AV，未更改 AGE 或默认客户端 |
| [PLAN-014 已交付](../reports/014-cte-method-bodies.md) | [三个源文件](../../examples/cte/README.md#已有方法与写入)演示两轮改名、按序组合和 setter。详见[Java 与素材生成边界](../reports/java-outputs.md) | 普通 AV。此阶段尚未覆盖跨组件裁决与提前返回 |
| [PLAN-015 已交付](../reports/015-cte-components.md) | [五个源文件](../../examples/cte/README.md#跨组件方法)验证两个组件的同名方法、独立局部变量、提前退出和[冲突裁决](../reports/java-component-order.md) | 普通 AV。该阶段须显式提供依赖表和布局 |
| [PLAN-016 已交付](../reports/016-cte-entities.md) | [七文件样例](../../examples/cte/README.md#自动生成实体)将五个组件合成一个可构造的 Auto 类型，再投影出快照。详见[处理器对照](../reports/java-entity-generation.md) | 普通 AV。自动遍历 Auto 组件类型字段。该阶段未做运行时管理 |
| [PLAN-017 已交付](../reports/017-cte-registry.md) | [五文件样例](../../examples/cte/README.md#实体注册与调度)用两个生成实体验证注册、稳定编号、按值工厂、生命周期分派和旧票号失效。详见[处理器对照](../reports/java-entity-registry.md) | 普通 AV 的有界实例管理。该阶段用三位置样例验证生命周期 |
| [PLAN-018 已交付](../reports/018-entity-scheduler.md) | [调度示例](../../examples/cte/README.md#实体分组与批量调度)复用生成实体，按组分批更新，帧末移除，下次回收。详见[源码对照](../reports/java-entity-scheduler.md) | 普通 AV 验证行为，独立测量宿主验证万级同时驻留。实时帧预算、类型紧凑存储、空间索引、同步和宿主接入仍待验证 |
| [PLAN-019 已交付](../reports/019-msav-survey.md) | G3 单独打开本机 v11 首图，保留分层格序，按分区选择和核对文件坐标。后续修正支持按阵营定位玩家核心，保留宽视野 | E1 分页图层、E2 Auto 回调、E3 浏览相机复用既有 AGE 接口。静态文件视图尚未接入新局 |
| [PLAN-020 已交付](../reports/020-atlas-binding.md) | [Java 走读](../reports/java-atlas-loading.md)与 9 类内容的主备图集索引、字段和可见像素摘要对照 | Auto 在 AGE 中选包和绑定。用占用图、测试纹理验证回放及采样，原始整页和场景合成待验 |
| [PLAN-021 已交付](../reports/021-layered-terrain.md) | [可浏览分层地形渲染](../../examples/terrain/README.md)与 [Java 分层走读](../reports/java-terrain-rendering.md)，用原创 4096/2048 双页测试纹理验证 7 组图层、变体、边缘、喷口、阴影、墙体、墙矿与核心 | E1 opt-in `max_atlas_edge: 4096` 与 `gpu_max_texture_dimension_2d` 观测；E3 `set_layer_visible` 运行时图层开关。默认 2048 保持不变 |
| [PLAN-022 已交付](../reports/022-mindustry-assets-terrain.md) | [导入 Mindustry GPL-3.0 原始图集与地图](../../assets/ATTRIBUTION.md)，`examples/terrain/` 默认直接绑定并渲染真实 AATLS 贴图（3×3 `-edge`、2×2 `-large`、3×3 喷口、双线性 `shadow_map.png`、静止 `core-bastion` + Sharded 队标），保留 `--mode synthetic` | 零改动，直接复用 PLAN-021 已交付的 AGE 2D 播放器 |
| [PLAN-023 已交付](../reports/023-onset-full-map.md) | [Stage A · The Onset 512×512 全图完整静态复刻](../../examples/onset/README.md)：15 地表、2 矿石、8 静态墙、2 水晶、16 类常规建筑 + `world-processor` / 743 中心、3 基地跳转、双线性阴影与深层暗化（`darkRadius = 4`）。后续 Stage 1 路线：B（飞船/玩家操控）→ C（建造/采集/运输/生产）→ D（炮塔/波次/AI）→ E（HUD/技能/胜负） | E1 `grid`/`rle` + 16 MiB + 懒分块；E3 `rot90`（`SpriteQuad`）与 `camera_focus|<x>|<y>` |
| [PLAN-024 已交付](../reports/024-onset-unit-control.md) | [Stage B · The Onset 可操控玩家飞船 `evoke`](../../examples/onset_play/README.md)：WASD/方向键全向飞行（9.0 格/秒）、360° 鼠标/航向旋转、12 发循环对象池双联 Sharded 等离子射击、`Follow Ship [F]` 与自由侦察模式（Malis 基地快速跳转）、实时 HUD 与 4096/2048 切包重建。后续 Stage 1 路线：C（建造/采集/运输/生产）→ D（炮塔/波次/AI）→ E（HUD/技能/胜负） | E2 `step_fixed` `on_update` 派发；E3 虚拟 `"Cursor"` 节点与 `camera_focus\|player` |
| [PLAN-025 已交付](../reports/025-onset-build-economy.md) | [Stage C · The Onset 建造、采集、导管运输与发电入库](../../examples/onset_play/README.md)：顶部资源栏（`Be`/`Gr`/`Pwr`/`Mined`）、右侧 `1–6` 建造栏与 `R` 旋转、绿/红吸附虚影、`onset.msav` 校验、`plasma-bore` 激光采矿、`duct` 运矿入 `core-bastion`、`turbine-condenser` 喷口发电（`+60`/2× 加速）、子格拆除全额退款与 4096/2048 切包状态保留 | 零改动，复用 PLAN-024 播放器（单入口 `dispatch` 统一分发 5 回调） |
| [PLAN-026 已交付](../reports/026-onset-logistics-power.md) | [Stage D · 物流、光束电网、硅冶炼生产链与飞船采矿光束](../../examples/onset_play/README.md)：28 个原版 AATLS 区域、`beam-node` 四向正交光束电网、`duct-router` 轮询分流、`duct-bridge` 跨墙桥梁、`cliff-crusher` 产砂、`plasma-bore` 采石墨、`silicon-arc-furnace` 通电炼硅、`Q/E/R` 旋转、右键拆除/取消与 `evoke` `Mine Beam [M]` | 零改动，直接复用 PLAN-024 播放器 |
| [PLAN-027 已交付](../reports/027-onset-combat-victory.md) | [Stage E · 单位制造、RTS 指挥、炮塔攻防与第一关通关胜利](../../examples/onset_play/README.md)：43 个原版 AATLS 区域、`tank-fabricator` 造 `stell` 坦克、RTS 选队与移动/进攻指挥、`breach` 重炮塔与子弹伤害、Malis 守卫反击、摧毁两座 Malis 敌方核心达成 `VICTORY — THE ONSET CAPTURED!`（**Stage A–E 第一关可玩垂直切片交付**；音画特效、源码级实弹/743 建筑实体化、迷雾/真寻路及 CTE/MLog 迁回排入 Stage F–I） | 零改动，直接复用 PLAN-024 播放器 |
| [PLAN-028 已交付](../reports/028-onset-audio-fx.md) | [Stage F · 原版 GPL-3.0 音频、分层 BGM 与 Fx 粒子/爆炸特效](../../examples/onset_play/README.md)：17 个原版 `.ogg`（3 音乐 + 14 SFX）、`ambient`/`combat` 分层 BGM、空间 2D 音效、`fx_dust`/`fx_spark`/`fx_explode` 突发粒子与 4 槽位膨胀冲击波环（震屏因 `camera_fx_enabled` 覆写 `browse_camera` 暂缓） | 零源码改动，基于 `f88589b27` + `7e18869d7f` 独立构建 `--release` `age-2d-window.exe`（提速约 6 倍） |
| [PLAN-029 已交付](../reports/029-onset-weapons-buildings-ai.md) | [Stage G · 源码级武器/实弹碰撞、护甲穿透与 `onset.msav` 预设敌方建筑/AI](../../examples/onset_play/README.md)：`apply_armor`/`scale_bldg_dmg`/`pierceCap=2`、12 槽位飞行实弹 4 子步碰撞、743 预设清单/16 座 Malis 战术建筑实体化、透明 `__empty` 瓦片真实擦除与切包保持、敌炮塔还击/敌工厂造兵/核心连锁爆破、`breach` 弹药缓冲与 `evoke` 修复光束 | 零改动，直接复用 PLAN-028 `--release` `age-2d-window.exe` |
| [PLAN-030 已交付](../reports/030-onset-fog-minimap-pathfinder.md) | [Stage H · 战争迷雾、实时小地图、网格寻路避障与拉框 RTS 指挥](../../examples/onset_play/README.md)：`4×4` `fog` 图层动态揭雾与切包重放、AGE `Minimap2dConfig` + 烘焙 `minimap_onset.png` 实时小地图、全峡谷通行图 + 受界 `32×32` Grid BFS 绕障寻路（修复 PLAN-029 `N-02`）与两角拉框子集多选 | 零改动，复用 PLAN-028 `--release` `age-2d-window.exe`（记录 `N-01`：`find_occupied_bounds` 仅扫描 `[-64..128]`） |
| [PLAN-031 已交付](../reports/031-onset-cte-mlog-save.md) | [Stage I · CTE 注册/调度、原版 MLog 目标、`evoke` 建造光束与 G7/E5 存读档](../../examples/onset_play/README.md)：票号实体注册/槽位回收与 4 组调度器（多文件编译期生成仍保持独立 `ac-av`）、4 段 `onset.msav` MLog 目标与突袭兵、金色建造光束、跨进程落盘存读档与无存档负例；修复按钮默认 `min_size` 重叠（**Stage F–I 全部本地交付**） | 零改动，复用 PLAN-028 `--release` `age-2d-window.exe`（复用既有 `kv_save` / `kv_load` / `save_dir`） |
| [PLAN-032 已交付](../reports/032-onset-menu-pause-hotkeys.md) | [Stage J · 系统菜单、真暂停、3 槽存读档、设置面板与完整快捷键](../../examples/onset_play/README.md)：`GameState` 三态机真暂停冻结、`MenuFragment` 全屏覆层（无 HUD 穿透）、`PausedDialog`、`SettingsMenuDialog`（真实 `audio_bus_vol`）、`Sector Objective` 与完整 `Binding` 键位映射 | 零改动，复用 PLAN-028 `--release` `age-2d-window.exe`（诚实标注 `Space`/`E` 共用 `interact`） |
| [PLAN-033 已交付](../reports/033-onset-hud-config-hp.md) | [Stage K · 分类图标建造 HUD、造价卡、建筑检查/配置面板、射程圈与血条](../../examples/onset_play/README.md)：`Build HUD [Z]` 7 分类图标面板（`icons_hud.png`）、实时可负担造价卡、点击建筑检查/配置（`breach` 射程圈、`tank-fabricator` 启停、`duct-bridge` 旋转重连）与动态世界空间血条 | 零改动，复用 PLAN-028 `--release` `age-2d-window.exe`（`KeyZ -> trade_use` 常开路由） |
| [PLAN-034 已交付](../reports/034-onset-intro-guide-fx.md) | [Stage L · 核心空投演出、24 条原版启示引导、分阶段 `mapArea` 解锁与光效/环境音](../../examples/onset_play/README.md)：`CoreBlock` 空投着陆 + `Skip Intro`、`Guide [L]` 24 条原版 `onset.*` 翻页/自动推进提示条、精确三段 `mapArea` 边界幕帘、枪口焰与 4 个循环环境音（**Stage J–L 全部交付并推送**） | 零改动，复用 PLAN-028 `--release` `age-2d-window.exe`（`KeyL -> key_descend`；共 22 条原版 `.ogg`） |
| [PLAN-035 已交付](../reports/035-onset-techtree-forward-core.md) | [Stage M · Erekir 科技树、前线核心建造与 `Sector 88: Aegis` 解锁](../../examples/onset_play/README.md)：12 节点前置 DAG + 可选 `Tech Lock` 门控、`onset.msav` 4 处 `4×4` `core-zone` 前线核心（双守卫）与 `victory && router && bridge` 解锁 `aegis`（本地已合入 `c28ffae`，未推送） | 零改动，复用 PLAN-028 `--release` `age-2d-window.exe` |
| [PLAN-036 已交付](../reports/036-aegis-sector-campaign.md) | [Stage N · Sector 88 `aegis.msav` 完整可玩接入](../../examples/aegis_play/README.md)：`400×400` 全图 + `vent-condenser` 产水 + 液体导管/分流器/跨桥 BFS + `impact-drill` 电/水/矿三门控采钨 + `tungsten-wall` + `radar` 34 格揭雾 + 3 处 `core-zone` 前线核心 + **`Sector 41: Lake` 解锁**（本地已合入 `8e6e274`，未推送） | 零改动，复用 PLAN-028 `--release` `age-2d-window.exe` |
| Stage O（候选 · PLAN-037） | AGE 2D 底层 UX 专项增强：左键持续拖拽框选/铺管、`Space` 暂停键拆分、`Minimap2dConfig` 512×512 边界修复、`camera_shake` 与 `browse_camera` 共存 | 修改 AGE 2D 时必跑 WindRest Haven 全量回归 |
| 后续玩法 | G4 在 G3 的两张自有地图上验证建造、拆除与资源变化 | E2 连接提交后的状态，E3 验证 UI 和世界命令互斥 |
| 规则与持久化 | G4 建造和拆除，G5 生产线，G6 单位与战斗，G7 保存和恢复 | 复用 E2、E3，按 E4 测量规模和瓶颈，按 E5 验证存档与恢复 |

**跨层判断**　同一声明在目录和 PCK 中都能正确绘制时，先排查内容绑定与选择策略。若最小工程在某条宿主路径仍失败，再将失败用例交给 AGE。新增引擎能力时保留默认路径和 WindRest Haven 的验收标准。

<details>
<summary>首轮启动调研与立项记录（下列状态和“下一项”均指当时的调查顺序）</summary>

主线以源码证据、模块责任和可重复验证为单位。独立实现 PLAN-001 至 PLAN-005 在 `independent` 保留。旧场景可用于比较方案与复测通用引擎功能，旧进度不计入本表。

| 工作 | 状态 | 前提 | 完成依据 |
| --- | --- | --- | --- |
| 桌面入口与资源生命周期 | 完成静态调查 | 固定客户端和框架源码版本 | 明确窗口、资源任务、内容注册、菜单与模拟的边界，列出未运行的路径 |
| AGE 2D 入口验证 | 完成最小试验 | 已编译的 AGE 播放器与 Studio | 目录与隔离包可读，首步命令有应答，变更和缺图被拒，离屏帧可比较，Windows 窗口能运行与关闭 |
| 分阶段窗口启动 | PLAN-006 实现 | Windows 交互桌面、配套 AGE 驱动 | 同窗先呈现、后台读取、分批上传、首帧交接、实窗故障及取消记录，见[测试说明](../../tests/age_boot/README.md#分阶段窗口) |
| 资源表达能力 | 候选，可与加载调查并行 | 入口验证 | 自有多页样例覆盖同名冲突、越界、缺页、尺寸限制、裁切及回退。目录与包产出一致诊断 |
| 时间和脚本边界 | 候选，可与资源调查并行 | 入口验证 | 相同总时长下比较均匀帧、长帧、暂停和恢复。核实正常脚本与固定步模式各自可用的事件和状态 |
| 模块接入 | 待确定输入 | 模块源文件、可用数据、对照样例，相关引擎约束已验证 | 每项行为能追溯到源版本、Auto 或 AGE 的责任点、正常样例与能区分错误的反例。未验证项单列 |

## PLAN-006 的验证边界

优先回答**窗口首次可响应用户输入时，哪些资源已经完成加载**。

- 在相同播放器、设备和桌面环境下比较小项目与受控的大项目。先复用现有报告和系统时间观测，区分冷启动与重复加载。
- 使用自有资源覆盖正常完成、缺页、解码失败和用户请求关闭。记录能否退出、有无遗留线程或半加载会话。不能观测的阶段明确记为未知。
- 旧入口在创建窗口前同步读取资源。新增入口由 AGE 负责窗口、线程、设备、阶段通知和首次呈现。Autustry 用自有样例验证接管和异常。默认入口和 WindRest Haven 继续独立回归。
- 后续优先调查资源表达能力。多页索引、区域裁切和业务菜单仍待设计。

</details>

## 每个模块的交付记录

| 核对项 | 需要留下的证据 |
| --- | --- |
| 来源及范围 | 源文件版本、行为入口、触发条件、依赖、允许使用的输入材料和明确排除项 |
| 分层 | 游戏状态归属、可直接调用的 AGE API、参数转换、仍缺少的通用能力 |
| 行为 | 初态、输入序列、观测时刻、输出、失败表现、暂停与重入行为 |
| 复核 | 源端和目标端分别使用的程序版本、实际差异、通过与未通过项。截图、状态、时间和交互分别核对 |

行为迁移的结论需要来源和目标两端的证据。仅完成文档、成功加载一个资源或运行一个旧样例时，分别登记相应结果。
