---
plan_id: PLAN-005
status: executing
delivered: false
feature_name: production
author: [codex]
created_at: 2026-12-28
updated_at: 2026-12-28
plan_revision: 1
current_step: 0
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

- [ ] T-01 work · Auto 设施与物流、开局和空场，AC-01。
- [ ] T-02 work · AGE 运输方向、物料与 HUD，AC-02。
- [ ] T-03 work · V01、V02、场景入口和 SD-01，依赖前两项。
- [ ] T-04 work · V03、V04，AC-03。
- [ ] T-05 review · 独立复审 AC-01 至 AC-04。
- [ ] T-06 merge · 正式合入、归档与清理。

## 9. 复审记录

2026-12-28 · stage: new · PLAN-005 r1 · outcome: pass · next: work。按已授权的 §1–8 实施。

## 10. 待澄清事项

无阻塞。单矿参数和节拍属于首条生产线的可调整数值。
