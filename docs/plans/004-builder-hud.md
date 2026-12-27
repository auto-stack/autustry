---
plan_id: PLAN-004
status: executing
delivered: false
feature_name: builder-hud
author: [codex]
created_at: 2026-12-27
updated_at: 2026-12-27
plan_revision: 1
current_step: 0
total_steps: 6
depends_on: [PLAN-003]
affects: [autustry, auto-ui/autographics-auto-driver]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-004 · 建造菜单、资源 HUD、拆除与合法性提示

## 0. 变更摘要

按用户授权执行[路线 S2](../roadmaps/autustry.md#s2) 的建造界面与施工反馈，依赖[相机与拖建](archived/003-world-camera.md)。本轮实施和验证。合入本计划另行处理。

## 1. 目标

在原有 Breakwater 地形上能选择设施、读取实时资源、看到当前位置或整条拖建中各锚点能否施工及原因，能从任一占用格拆除并取回原消耗。

## 2. 架构方案

AGE 在 fixed_v1 的 world_input 上增加可选建造工具和 HUD。选择、指针、悬浮提示和缩放为会话表现。释放只提交有序的世界命令。Auto 权威脚本决定每座的地形、占用、两种成本、计数和退还。预览复用同一逻辑，对临时状态依次判定，不写正式状态、序号或录制。

## 3. 技术栈

Auto Script3、AGE TileMapV2、Rust、winit、Python。沿用现有原创图集和地图生成器。Windows x64 debug 验证。

## 4. 需求分析与背景调查

- [设计 E04、E05、E09](../designs/age-2d-rts.md) 与 [PLAN-003 接口](../designs/world-camera.md)。Autustry `a611f39` 中 tools/prepare_camera.py 仅用单一 2×2 设施，src/world.at 已支持占地回查，未在窗口暴露拆除。保留旧入口和基线。
- auto-ui 本地 `70454d075`，远端 `33f6b8636`，驱动目录一致。window2d/world_input.rs 负责指针与释放，fixed.rs 负责命令和回放，world_display.rs 和 render.rs 负责画面。仅扩展新配置。在研 WindRest HUD、剑术与角色动画仍在主检出开发，隔离验证两版样例。age-examples `c9a64b7`，auto-lang `65a33ebc6a`。
- 两棵工作树 D:/autostack/.wt/autustry-004/{autustry,auto-ui} 在 plan-004-builder-hud。证据 D:/autostack/plan-artifacts/plan-004/autustry-hud/。沿用 PLAN-003 具名保留的测试工具与 debug 缓存。

## 5. 详细设计

初始方案为 100 资金、24 合金。钻机 2×2 消耗 5 和 2，传送带 1×1 消耗 2 和 0，仓库 2×2 消耗 12 和 4。选择工具后单击或拖动施工。侧栏显示资源、设施数、工具和成本。水面、岩石、越界、占用、资金或合金不足时给出区分提示。拆除在整座设施范围内提示目标，空地不退费，重复拆除不增发。预览与结算按同一顺序处理，允许同批中合法项成功、不合法项拒绝。侧栏与地图输入互斥，取消和失焦不发令。沿用回放和 PCK。物流、采矿产出、旋转、撤销暂不属于本轮。

### 规范增量

SD-01 · 在实施分支更新设计 E04/E09、新样例操作、数据结构、可验证行为和余额语义。旧场景合同保持。S2 继续保留未交付范围。

## 6. 测试设计

| 项目 | 覆盖 |
| --- | --- |
| V01 | 在真实脚本和驱动上验证 1×1 与 2×2、重叠、水面、岩石、边界、资源不足、单次拆除退费和重置。 |
| V02 | 窗口和可重放脚本共用输入。测试侧栏拦截、切换、悬停或拖动、预览不扣费、取消和同批先后次序。实机图、目录与 PCK 同轨迹重播。 |
| V03 | 保留旧固定步、地图与相机测试，按原条件复测。 |
| V04 | 对照 PLAN-003 的 WindRest Haven 冻结集。保留七区、十区的 51 项、原窗口与 Studio 170 项及 9 项相机、旧运行器 84 项。另跑在研战斗 HUD。相同游戏内容下比对目录、包和未叠加本计划的渲染结果。记录在研变动，原断言与失败记录不删除。 |

## 7. 验收标准

- AC-01 work · V01 工具各自成本与占地正确，拆除整座退款一次，失败无残留。
- AC-02 work · V02 菜单可操作，HUD 可读且与实际余额一致。合法与非法可区分，UI 无穿透，预览不污染正式状态，回放状态和逐步命令一致。
- AC-03 work · V03、V04 不新增回归。新增用例连准备和清理不超过 10 秒，原有长验证独立计时。
- AC-04 review / merge · 复核交付范围与 SD-01，合入与归档另行登记。

## 8. 执行步骤

- [ ] T-01 work · 场景、工具配置、Auto 判定及 V01，AC-01。
- [ ] T-02 work · 依赖 T-01 接线。指针、试算与资源 HUD，AC-02。
- [ ] T-03 work · 依赖 T-01、T-02。窗口、截图、包回放与 SD-01，AC-02。
- [ ] T-04 work · 依赖上述实现。兼容性和 V03、V04，AC-03。
- [ ] T-05 review · 依赖 T-03、T-04。独立复审 AC-01 至 AC-04。
- [ ] T-06 merge · 依赖 T-05。合入、归档与清理。

## 9. 复审记录

2026-12-27 · stage: new · PLAN-004 r1 · outcome: pass · next: work。用户已授权实施，按 §1–8 执行。验收待实测。

## 10. 待澄清事项

当前无阻塞。数值属于局部建造样例，后续经济平衡另议。
