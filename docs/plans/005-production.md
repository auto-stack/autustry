---
plan_id: PLAN-005
status: reviewed
delivered: false
feature_name: production
author: [codex]
created_at: 2026-12-28
updated_at: 2026-12-28
plan_revision: 1
current_step: 5
total_steps: 6
depends_on: [PLAN-004]
affects: [autustry, auto-ui/autographics-auto-driver]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-005 · 矿脉、输送和仓储

## 0. 变更摘要

按用户授权实现 [S3](../roadmaps/autustry.md) 首条生产线，复测 WindRest。实施与验证在独立工作树进行。正式合入本计划另行登记。

## 1. 目标

打开场景即可看到钻机出矿，矿石沿带进入有限仓库。支持玩家自建、转向、拆线、出货与恢复。屏幕展示货物流动、余额和故障位置。

## 2. 架构方案

沿用 [建造命令](../designs/builder-hud.md) 与 fixed_v1 权威 Auto 脚本，AGE 读取整数快照，用图集绘制方向、货物与状态。仅生产场景启用扩展，建造和矿站旧入口保持行为。

## 3. 技术栈

Auto Script3、AGE 2D、Rust、Python、Windows x64 debug。建造菜单及地形使用本仓原创图集。

## 4. 需求分析与背景调查

[设计](../designs/age-2d-rts.md) 中物流要求按快照分配，满载后上游保留货物，拆除明确物料去向。[PLAN-004](archived/004-builder-hud.md) 已有双资源和四种工具，但 src/builder.at 的 on_fixed_tick 为空。tools/prepare_camera.py 中矿脉为 22。引擎 window2d/builder.rs 负责试算，world_display.rs 和 builder_hud.rs 负责画面。

基线 Autustry `455f60b`、auto-ui 本地 `2fc5db3ce`，远端 `6381012db` 的驱动一致。auto-lang `65a33ebc6a`，age-examples `c9a64b7`。隔离检出 D:/autostack/.wt/autustry-005/{autustry,auto-ui}，分支 plan-005-production，证据 D:/autostack/plan-artifacts/plan-005/autustry-production。另冻结在研 AGE、WindRest 和对照程序，保留其他并发开发。

## 5. 详细设计

- 一种矿石，无限矿源。2×2 钻机至少覆盖一格矿，2×2 仓库可从四周接收，传送带占一格。Q 顺时针切换新设施方向，F 出货，R 重置。保留建造、退款和相机控制。
- 每 12 个固定步推进一次物流。钻机按固定节拍生产，机内和每格带各容一份。每次推进最多移动一段，快照时已满的格子拒收，满环停转。争用目标轮转分配。无出口、断线与容量不足不丢货，重接或出货后自动恢复。
- 每仓容量 16，出货清空各仓并按每件 1 资金入账。拆除设施内的物料单列回收，建造成本按原规则退还。开采总量等于机内、在途、库存、累计出货和回收之和。预览不改变模拟，视口外照常运行。
- 默认项目放置可运行的示例线，另提供空场。范围仅为单矿、单向直带和手动出货。第二原料、过滤、拆分器、配方、蓝图及 S3 完整规模验收留待后续。

### 规范增量

SD-01 · 更新设计 E06、E07、物流和建造边界，说明数据键、节拍、退出路径、控制与可复现实例。保留 S2 剩余工作和 S3 未交付范围。

## 6. 测试设计

V01 在真实脚本上核对采矿拒绝与正例、逐段推进、争用、满仓、拆装及出货守恒。V02 检查窗口操作、绘制、暂停、重置、目录和隔离包重播。V03 保留旧场景和固定步门槛。V04 复测 WindRest 七区、十区与 51 项、战斗、学派、草地、两代原生和旧运行器。保留未修改版和历史断言。针对在研草地随机敌人，记录无本计划时的重现，另用相同随机输入核对截图和字段。只在隔离验证副本固定输入。

## 7. 验收标准

- AC-01 work · V01 真正消耗运力和仓容，不能瞬移、复制或静默丢货，可恢复。
- AC-02 work · V02 玩家可操作和观察，录制重播固定状态一致，含出货、暂停和重置。
- AC-03 work · V03、V04 不新增兼容性回归。新用例含准备清理最多 10 秒，保留既有长测试标准。
- AC-04 review / merge · 复核行为、SD-01、冻结版本和各项证据，交付阶段核对主线及归档。

## 8. 执行步骤

- [x] T-01 work · Auto 设施与物流、开局和空场，AC-01。
- [x] T-02 work · AGE 运输方向、物料与 HUD，AC-02。
- [x] T-03 work · V01、V02、场景入口和 SD-01，依赖前两项。
- [x] T-04 work · V03、V04，AC-03。
- [x] T-05 review · 独立复审 AC-01 至 AC-04。
- [ ] T-06 merge · 正式合入、归档与清理。

## 9. 复审记录

2026-12-28 · stage: new · PLAN-005 r1 · outcome: pass · next: work。按已授权的 §1–8 实施。

2026-12-28 · stage: work · PLAN-005 r1 · outcome: in_progress · next: V04。T-01 至 T-03 完成，覆盖 AC-01、AC-02、SD-01。契约 `0129afd:docs/plans/005-production.md` SHA-256 `413613a5e8902c3516ca40ed311f587c90df203bf3c45bb7a924d0fc4e117735`。范围限本计划工作和复审，尚未合入、归档或推送。

- 工作树见 §4，分支均为 plan-005-production。Autustry `0129afd` → `cf996c01ad4d1753f0500e3395a420bd430e06a9`，auto-ui `2fc5db3ce` → `e65f5b1d15d0f185a101b1b3e229226d15da9848`。auto-lang `65a33ebc6a268b282bf71817cfd798f08f6b1d2b`，age-examples `c9a64b7203fd454ca5ff6c983422494eaa0e5554`。并行在研文件只在验证副本冻结。用 Git 临时索引分别从本地和远端 PLAN-004 基线检查引擎补丁正反应用，六文件内容相同，0.681 秒。补丁 SHA-256 `b92fbfd3a02f4ca43360e2374146d7912294de9a7595b8c13b66e9e90e0d1b88`。
- 工作树内 docs/designs/production.md、age-2d-rts.md 的 E06、E07、物流、README 与实机图对应 SD-01。209 个相对链接和锚点可达。新开局与空场各 5 个文件逐字节匹配。运行 `launch-production.cmd` 和带 `--empty` 的命令，分别在 3.728、3.235 秒内找到自己的播放器窗口并正常关闭。第 282 步开采 8、在途 3、库存 5/16，实机图哈希 `30556215`，冻结开发版和干净版逐字节一致。
- §4 的证据根目录中，`build5.py` 从冻结源码单独准备 debug 程序。仅在编译副本改依赖路径，复用前逐文件核对相同依赖。干净版构建 54.385 秒。执行 `python -B wrapper5.py clean validation1`，工具入口见工作树的 production.md。V01 五场 467 步。V02 增加连续 1,020 步自然饱和、双仓局部阻塞。实窗试验初稿因步进积压后恢复和暂停同帧及一次负载超时失败，最终按顺序请求重绘并保留实际推进断言。双仓 16/32 误报已在 `895c0092e` 实机重现，修正后状态灯由黄色恢复为青色，容量条维持真实比例。
- V03 首轮原建造窗口最后命令在第 17 步提交并在同一步关窗，触发 `remove_at < stop` 断言。保留 `validation1/window.log`。负载下降后用同一程序、相同脚本和原断言连续通过，4.113 和 4.647 秒。V04 的长回归仍在执行。

2026-12-28 · stage: work · PLAN-005 r1 · outcome: in_progress · next: V04。Autustry `bfea515c5f36dae1dd5b62f3e7761b10d4cf7ac7`。V03 的第二次整轮复现同一窗口竞态，仍是第 17 步。AGE 播放器在 RedrawRequested 推进固定步，键鼠释放和退出若同批处理，最后提交没有对应的步。测试原有手势、等待、验收代码、退款及回放逐字节保留，仅在关闭子窗口前追加三次有序重绘请求。负载下三次均回放至第 29 步，随后整轮通过。

- `python -B wrapper5.py clean validation3` 及 `python -B attest5.py validation3`，18/18 通过，合计 65.058 秒，独立清单核验 0.369 秒。每项均为从外部进程开始到退出的墙钟秒数，含准备及收尾。证据 `validation3/receipt.json`、`autustry-acceptance.json`。调试播放器 SHA-256 `28363abac500098c4e331af95c94fa39b57521d2ab377cda2f3a976de8b82b1a`，Studio `4d7e49dadd15f096698e0ec53f48547ef0d8db62cd831b01110e6684d376dbc5`。
- V01 miner 2.570。V02 packets 5.543、saturation 1.267、partial 3.604、route 4.945、exchange 3.525、live 4.813。17 张画面断言，目录与隔离 PCK 双端录制和回放，真实子窗口含 Q、F、拖建和暂停单步。
- V03 原建造 rules 1.948、input 2.639、frames 4.188、replay 2.493、window 4.498。相机 camera 2.488、drag 2.822，地图 world 3.724，固定步 fixed 3.881、pack 4.033、fixed-window 6.076。使用上一阶段已编译的地图探针，未改判定。单独的 debug 构建、其他任务占用等待和历史长回归另计，见 `times.txt`。

2026-12-28 · stage: work · PLAN-005 r1 · outcome: pass · next: review。T-01 至 T-04，AC-01 至 AC-03 和 SD-01 完成。评审基线为 §4 的两棵 plan-005-production 工作树，Autustry `bfea515c5f36dae1dd5b62f3e7761b10d4cf7ac7`，auto-ui `e65f5b1d15d0f185a101b1b3e229226d15da9848`。依赖及合同与本节第一笔工作记录一致。主线在研文件未纳入提交。AC-04、T-05 交独立复审，T-06 合入、归档与清理待后续授权。

- V04 不新增 WindRest 回归。主证据为 §4 外部根下 `wind/final/{run-checks.json,audit-final.json,verdict.json}`。调试程序在干净树或带在研改动的隔离副本准备，编译与历史长测试分开计时。原版、叠加版构建 83.523、113.764 秒。初始参考副本因中断遗留文件失败，校验恢复后重建。原生三代分别构建 75.368、113.712、110.096 秒。驱动原生 184/184、218/218、231/231，执行 104.64、102.87、113.27 秒。旧运行器沿用已核验二进制，84/84，388.16 秒。三代单独执行新增的生产按钮测试，也在整套执行。七区和十区的场景验证各 33/33，另含角色战斗、剑术、草地和装备。两版十二分区原始输入各通过 5 组，572.819、574.099 秒。
- `python -B -u run5.py` 首批 61 个任务共 1465.79 秒，包含 51 主项和 10 个补充项。初跑主项 44/51，补充 9/10。十区冻结的 637 个文件中，官方生成器产出的 project.json 两个键顺序过时，导致 current-w2d_25、head-on-current、current-p11b、current-p7a、current-p7b、source 失败。原版可复现。只在隔离副本运行官方同步，差异仅 2673、2674 两行对调，JSON 值全等，六项原断言通过。
- current-p17c 原始 Web 包两版均为超限失败，原版 280,985,526 字节，上限 268,435,456。独立副本仅排除 9 张未引用的 authoring/badger-king/art 源图，官方运行时清单 176 项相同，移除前后 Web 包共同 297 项大小和哈希逐个相同。首次镜像在中途遇到上述过期键序。同步后包 263,054,345 字节，原链 30 项通过，751.461 秒。受控汇总 51/51，原始失败照录，未更改游戏项目、上限和测试脚本。
- 额外未固定的目录/包对照在两版的随机草地画面均有差异。固定随机输入仅由 `seed5.py`、`school5.py` 临时替换验证副本内的时间种子，构建后逐字节还原。最初单独固定草地，附加的 seed-school 比图 17/25 不同，原功能 5/5 通过。两边同时固定草地、掉落与锻造的种子为 42，七区 6、十区 9、剑术 25、草地 3、十二区 11 张图同输入合计 54/54 逐字节相同。原始西区 victory、gauntlets、equipped 随机结果另存。游戏与正式引擎未固定随机性。
- 已开始的七区与十区游戏回归沿用 `895c0092e` 对应的冻结版本。至 `e65f5b1d1` 仅一行改变可选生产侧栏的满仓提示。所有 WindRest 项目均未启用此分支，详见 `wind/final/production-reachability.json`。三代原生、十二分区、三种子比图和 Autustry 全量均覆盖最终实现。裁定限已冻结的输入，后续其他开发不在本次结果内。 最终审计退出码 0，audit-final.json 哈希前缀 `269da713c64d`，verdict.json 哈希前缀 `778f22af9ec0`。审计时活动开发目录与冻结的十区快照相差 57 项。

2026-12-28 · stage: review · PLAN-005 r1 · review_scope: final · outcome: pass · next: merge。独立复审者 `/root/production_review` 按交接 `619e660` 复核 Autustry `bfea515`、auto-ui `e65f5b1d1`，AC-01 至 AC-03、AC-04 的复审部分和 SD-01 通过，T-05 完成。复核 2,482 步、17 张生产线图和 54 张同输入兼容性图，独立重跑双仓反例和通过对照，外层 2.820 和 2.803 秒。实窗早期脚本一次 10.415 秒超限，修订后最终整轮该项 4.813 秒。复审未编译或重复跑长套。无阻断项。正式复审为实施树单文件文档提交 `126b24defa51ad63b869938cad1fd0cb8d1cdf47`，可用 `git show 126b24d:docs/reviews/005-production.md` 查看。实施树 224 个相对链接和锚点检查通过。T-06 待另行授权核对集成、正式合入、补齐仓内相对链接、归档、发布和清理。

## 10. 待澄清事项

无阻塞。单矿参数和节拍属于首条生产线的可调整数值。
