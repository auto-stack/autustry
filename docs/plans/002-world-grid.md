---
plan_id: PLAN-002
status: drafting
delivered: false
feature_name: world-grid
author: [codex]
created_at: 2026-12-27
updated_at: 2026-12-27
plan_revision: 1
current_step: 0
total_steps: 6
depends_on: [PLAN-001]
affects: [autustry]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-002 · 世界定义与跨分块占地

## 0. 变更摘要

[路线 S2](../roadmaps/autustry.md#s2) 从世界定义开始。交付一个可独立运行的方格地图、Auto 权威占地规则和 AGE 回放验证。沿用 [PLAN-001](archived/001-fixed-step-replay.md) 的时序。

## 1. 目标

同一格在地图、脚本、录制和打包后含义一致。2×2 设施横跨四个 16×16 分块时，成功只扣一次，失败连最后一格也不改。施工预览可取消，业务拒绝后可继续下令。

## 2. 架构方案

地图源声明范围、地表例外、矿脉与一个设施规格。准备工具检查并同时产生 AGE 图层和固定步初值。Auto 接收格坐标命令，先查完整足迹再提交。引擎维护步序、原子发布和录制。无角色移动依赖。

## 3. 技术栈

Windows x64，Auto Script3，AGE 2D 的 TileMapV2、fixed_v1 与 Studio PCK，Python 3 标准库，Rust 仅作 AGE 地图读回测试。使用预构建的 debug 工具。

## 4. 需求分析与背景调查

- 用户授权启动 PLAN-002。Autustry 本地与远端 main 均为 `cbe7b5d`，没有同号文件或分支。按[技术设计 §3–4](../designs/age-2d-rts.md)落实 S2 世界定义及 E06 的游戏侧占地。保留旧样例和所有既有测试。
- [固定步契约](../designs/fixed-step-replay.md)来自 auto-ui 本地 `9c8769f87`。驱动 `window2d/fixed.rs` 绑定项目与脚本，外部 tilemap 不进入指纹。`fixed_vm.rs` 允许本节点整数状态，禁止即时更改世界。复用 [验证器](../../tools/verify_fixed.py) 的真实播放器入口。
- 新代码在 `D:/autostack/.wt/autustry-002/autustry` 的 `plan-002-world-grid`，计划在主检出单写。证据归 `D:/autostack/plan-artifacts/plan-002/autustry-world/`。本次不改引擎仓，不推送 Autustry。

## 5. 详细设计

- 新增 `tests/world/map.json` 和 `tools/prepare_world.py`。方格边长 1，左上含、右下不含。负坐标按向下取整切块。源文件声明空洞、岩石、矿脉、2×2 成本及东侧输出端。拒绝错误版本、重叠、越界、非法尺寸与端口。基础地图复用本仓图集。
- 新增 `src/world.at`。固定步命令 inspect、preview、cancel、place、remove 使用 arg = (y+128)×256+x+128，两轴范围 −128 至 127。越界先拒绝，不允许行尾绕回。preview 只保留候选。place 总是重新校验。任意占地格可找到唯一锚点，拆除整座并返还成本。状态保留所有者、库存、设施数、变更版本和结果码。只在成功建拆时增加版本。
- 只验证地面一层和一个设施类型。可见施工、鼠标捕获、视口缩放、旋转拖建、导航失效和跨层批量写回仍属后续 S2 范围。

### 规范增量

SD-01 · `docs/designs/age-2d-rts.md` §4 现有世界规则仅为设计，补充首个可执行地图、坐标、命令和结果契约，关联 AC-01 至 AC-03。路线图仅更新本切片及链接，S2 整体验收继续保留。

## 6. 测试设计

准备命令为 `python tools/prepare_world.py --out <project>`，测试命令为 `python tools/verify_world.py --player <window> --studio <studio> --project <project> --map-probe <probe> --out <run>`。地图读回工具从 `tests/world/map_probe.rs` 显式预编译。初始状态均为待执行。

| 用例 | 实际入口及区分性断言 |
| --- | --- |
| V01 | 准备器拒绝畸形地图。真实 TileMapV2 读回地表与矿层、格心正反投影、负数分块、空洞和边界。与独立坐标预期对照。 |
| V02 | AGE --script 调用 Auto。逐步检查负坐标、空洞、岩石、矿脉、越界与非法参数，正常预览及取消没有占地或扣款。 |
| V03 | 在 (−1,−1) 与 (15,15) 跨四块放置。第四格非法、重叠、钱不足均保持账本。检查同一步两条命令、拆除与再次建造。故意注入残格，证明断言可检测。 |
| V04 | 比较目录原始轨迹、录制重播与隔离 PCK 的每步命令和完整状态。更换模拟地形后旧录制必须在第 0 步拒绝。复跑既有固定步探针。 |

## 7. 验收标准

- AC-01 · work。V01 的输入检查与 AGE 读回都通过。
- AC-02 · work。V02、V03 的每步可观察字段和失败前后账本通过独立预期，异常对照确实触发。
- AC-03 · work。V04 一致且错误内容拒绝生效。新用例各自含准备与清理不超过 10 秒，记录实测和依赖。
- AC-04 · review / merge。独立复审锁定实现提交，合入后检查链接、计数和清理。保留全部未覆盖项。

## 8. 执行步骤

- [ ] T-01 work · 基于 PLAN-001 新增地图、准备器与真实 AGE 读回。V01 / AC-01。
- [ ] T-02 work · 依赖 T-01。实现 Auto 查询、预览、取消及 V02 / AC-02。
- [ ] T-03 work · 依赖 T-02。建拆事务、同步冲突、拒绝恢复及 V03 / AC-02。
- [ ] T-04 work · 依赖 T-03。隔离包、录制、反例、旧探针、SD-01 文档及 V04 / AC-03。
- [ ] T-05 review · 依赖 T-04。独立复审 AC-01 至 AC-04。
- [ ] T-06 merge · 依赖 T-05。合入、报告、归档和受保护清理。AC-04。

## 9. 复审记录

- 2026-12-27 · stage: new · PLAN-002 r1 · outcome: pass · next: work。授权依据为本轮启动指令及 `cbe7b5d` 路线 §3 首行。§5–8 为执行边界。

## 10. 待澄清事项

本切片暂无阻塞。将 E04、E05 及引擎地图与导航同步留给后续计划，不能由本次模拟结果推断它们已经完成。
