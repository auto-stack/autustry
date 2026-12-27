---
plan_id: PLAN-003
status: executing
delivered: false
feature_name: world-camera
author: [codex]
created_at: 2026-12-27
updated_at: 2026-12-27
plan_revision: 1
current_step: 0
total_steps: 6
depends_on: [PLAN-002]
affects: [autustry, auto-ui/autographics-auto-driver]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-003 · 自由相机、锚定缩放与拖建

## 0. 变更摘要

按本轮指令启动[路线 S2](../roadmaps/autustry.md#s2) 的 E04、E05 与 E09 输入隔离。延续 [PLAN-002](archived/002-world-grid.md) 的世界坐标与建拆规则。

## 1. 目标

在可启动的 Windows 地图窗口内，玩家能用中键平移、滚轮缩放、左键点建或拖建，右键取消。屏幕输入转换为世界格命令，回放独立于镜头。旧版游戏保持当前操作。

## 2. 架构方案

在 AGE 2D 驱动 fixed_v1 模式下增加可选 world_input 配置和会话指针状态。使用物理视口与现有相机正反投影，UI 优先。拖动期间只更新局部预览，释放后把去重的格子发往下一开放步。Auto 仍掌握占地、余额和每座设施的成败。

## 3. 技术栈

Windows x64，winit、Rust、AGE TileMapV2、Auto Script3，Python 标准库验证。使用 debug 产物。避免接入新的第三方内容。

## 4. 需求分析与背景调查

- 基线 Autustry `7ba07c2`，[设计 §3–4](../designs/age-2d-rts.md)。[旧探针](../../tools/verify_world.py)依赖五文件目录和完整初值。采用独立可选场景，保留原始探针。
- auto-ui 本地 `4f4f61818` 含 PLAN-001。bin/age-2d-window.rs 的固定步鼠标仅触发 UI，window2d/mod.rs 的 clicked_tile 以物理视口映射世界，UI 留黑只作裁剪，fixed.rs 只把按键或按钮转入本地队列。旧滚轮、背包和手柄输入需保持。
- age-examples `c9a64b7`、auto-lang `65a33ebc6a`。开发中的窗口、角色渲染与样例在独立副本叠加核对。此次授权实施和验证，不直接改写这些主检出。工作树在 `D:/autostack/.wt/autustry-003/{autustry,auto-ui}`，分支均为 `plan-003-world-camera`。证据目录 `D:/autostack/plan-artifacts/plan-003/autustry-camera/`。

## 5. 详细设计

- 只在显式启用时使用新路由。缩放保持鼠标下世界点，缩放上下限及世界边界可配置。边界截断时优先保持地图可见。窗口与脚本测试共用输入实现。焦点丢失、取消、离窗、重设和视口变化应清空未提交的拖建。无有效指针时不发令。
- 只允许世界内开始拖建。UI、模态、文本焦点和留黑优先。按配置格距沿指针路径补齐稀疏事件，重复格只提交一次。拖建期间不扣款。提交时按顺序发送带原整数坐标的命令，保留每座 2×2 事务的独立校验。移动与缩放本身不写录制。
- 用本仓图集展示地表、矿脉及施工反馈。暂不涉及生产物流、多选指挥、旋转、触屏或完整 HUD。

### 规范增量

SD-01 · 在 `docs/designs/age-2d-rts.md` §3 更新 E04、E05 的接口、启用和兼容边界（AC-01 至 AC-03），另写场景操作与验证说明。路线图继续保留未完成的 S2 功能。

## 6. 测试设计

| 项目 | 入口及预期 |
| --- | --- |
| V01 | 新增驱动单元测试，从实际项目加载。检查中键方向、非中心锚点、不同物理尺寸、边界夹取、最小和最大缩放。 |
| V02 | 驱动真实 UI 与脚本队列，含模态或控件、留黑、失焦、离开、取消、重置、反向拖动与插值。比较完整录制事件及状态。 |
| V03 | 新场景经 age-2d-window 窗口投递鼠标消息，检查画面与状态、取消无命令，重放同轨迹。原 verify_world.py 与 verify_fixed.py 保留原始断言。 |
| V04 | 对照上次兼容集，复跑 WindRest Haven 已提交七区、在研十区，保留全部原始脚本与窗口、Studio、runner 检查。报告版本差异、失败或缺测，不缩减分母。 |

## 7. 验收标准

- AC-01 work · V01 无边界截断时锚点漂移 ≤ 1 物理像素，缩放或换视口后拾取正确。
- AC-02 work · V02、V03 只在释放时提交，格子、序号、所属步可复查，取消和 UI 捕获无泄漏。原始回放与实际世界状态一致。
- AC-03 work · V04 无新增回归，明确基线和在研状态。保留原验收条件与测试规模。新增用例含子进程 ≤ 10 秒，独立记录时间。
- AC-04 review / merge · 复核版本与文档，后续合入、报告与清理分开登记。

## 8. 执行步骤

- [ ] T-01 work · 建立 world_input 配置，通用相机与 V01。AC-01。
- [ ] T-02 work · 依赖 T-01。接入指针、UI、拖建与队列，补 V02。AC-02。
- [ ] T-03 work · 依赖 T-02。接入场景及可视反馈，验证 V03，准备 SD-01。AC-02。
- [ ] T-04 work · 依赖 T-02。引擎集成与 V04 兼容复测。AC-03。
- [ ] T-05 review · 依赖 T-03、T-04。独立复审 AC-01 至 AC-04。
- [ ] T-06 merge · 依赖 T-05。合入与归档。AC-04。

## 9. 复审记录

2026-12-27 · stage: new · PLAN-003 r1 · outcome: pass · next: work。按用户指令进入执行。§5–8 为首轮执行边界，V01 至 V04 待实测。

## 10. 待澄清事项

当前无阻塞。大地图性能和多层建造另行验证。
