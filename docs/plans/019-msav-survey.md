---
plan_id: PLAN-019
status: executing
delivered: false
feature_name: msav-survey
author: [codex]
created_at: 2026-12-29
updated_at: 2026-12-29
plan_revision: 1
current_step: 0
total_steps: 5
depends_on: [PLAN-010, PLAN-018]
affects: [autustry]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-019 · 通过 AGE 浏览首张本地地图

## 0. 变更摘要

按用户要求将实体性能优化后移，优先在 AGE 读图和核对实际画面。沿 018 已审候选实施独立只读可视化，不改默认客户端、不合入或推送。

## 1. 目标

打开指定的 Erekir 首张地图 The Onset，查看真实格序、地形、资源与建筑空间分布，支持缩放和平移。

## 2. 架构方案

复用 010 的 MSAV v11 校验，按需保留地面、覆盖、方块和建筑标志。将本地输入转换为 AGE 可浏览的专题地图。Auto 控制浏览交互，AGE 负责渲染与相机。使用独立图例符号，不引入原游戏图像、音乐、关卡逻辑或脚本。

## 3. 技术栈

Windows、Python、Auto、既有 AGE 2D dev 播放器。输入只读，输出保留在本机独立目录。

## 4. 需求分析与背景调查

- 共享 main 5304c81，候选 9e1c4327508fccc90f2b747db57b49af8c7c8bf1 的 docs/roadmaps/autustry.md 近期顺序、docs/designs/autustry-game.md、[010 交付](../reports/010-msav-inspection.md)、[v11](../reports/msav-v11.md)、tools/msav_inspect.py、examples/inspection 与 tests/inspection。原工具只计数，首图 512 × 512。
- client/world.py、client/menu.at、tests/client/world_probe.py 和 [009 浏览入口](../reports/009-browse-world.md) 已支持方格、浏览区域、指针缩放和中键平移。沿用发布程序 auto-ui 5cec99617。共享引擎树有其他开发工作。
- 用户指定 E:/github/Mindustry，40da0047a1 的 core/assets/maps/erekir/onset.msav。对照 [原版启动记录](../reports/onset-lifecycle.md)。仅检查文件层，不推算新局滤镜。

## 5. 详细设计

### 规范增量

SD-01 · docs/designs/autustry-game.md。另设本地检查入口和可选格序读取，保留统计接口、预算和失败判据。按文件坐标转换到 AGE 坐标，用独立图例区分地面、岩墙、矿物和建筑，提供初始视点、地图范围和浏览操作。AC-01、AC-02。同步 README 及路线顺序。

## 6. 测试设计

work 负责 V01 至 V03，review 独立抽验。初始均未执行。遵从既有隔离并行授权，检查占用，使用已绑定播放器。新增每例含准备清理不超过 10 秒。

- V01 · python -B tests/inspection/test_msav.py 的全组和独立格序用例，校验尺寸、行方向、边界、直方图一致和坏文件。不得把摘要当空间数据。
- V02 · 实际生成并在 AGE --project 上检查画面、相机、交互与脚本错误。打开可见窗口供用户查看。区分文件、显示和原局状态。
- V03 · 提交身份、文档链接和语法、git diff --check、未落地合并预览及保护开发中工作。

## 7. 验收标准

- AC-01 · V01。读入本地 v11 文件，262144 格，中心 743、覆盖非空 674，旧测试不变且通过。
- AC-02 · V02。实际 AGE 画面可辨、可浏览，使用真实空间分布，无脚本错误。提供本机复开方法。
- AC-03 · V03。只读输入、独立输出，文档和终审通过。

## 8. 执行步骤

共享计划单写。D:/autostack/.wt/autustry-019/autustry，plan-019-msav-survey。证据 D:/autostack/plan-artifacts/plan-019/autustry-survey。

- [ ] T-01 work · tools/msav_inspect.py 和 tests/inspection，逐格读取及兼容性。V01、AC-01。
- [ ] T-02 work · 依赖 T-01。新增 examples/survey 和验证，在 AGE 显示及操作。V02、AC-02。
- [ ] T-03 work · 证据、设计与路线更新。V03、AC-03。
- [ ] T-04 review · 终审 AC-01 至 AC-03 和 SD-01。
- [ ] T-05 merge · 留待后续交付。

## 9. 复审记录

2026-12-29 · stage: new · PLAN-019 r1 · outcome: pass · next: work。批准快照为本计划首次提交 §1 至 §8。

## 10. 待澄清事项

无阻断。当前仅验证静态文件数据在 AGE 的空间呈现。
