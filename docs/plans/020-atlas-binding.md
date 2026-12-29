---
plan_id: PLAN-020
status: executing
delivered: false
feature_name: atlas-binding
author: [codex]
created_at: 2026-12-29
updated_at: 2026-12-29
plan_revision: 1
current_step: 0
total_steps: 6
depends_on: [PLAN-019]
affects: [autustry]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-020 · Auto 与 AGE 2D 本地图集绑定检查

## 0. 变更摘要

按用户要求核实本机原图与已有编译产物，研究 Java 的内容加载与区域绑定，将文件检查、Auto 名称解析和 AGE 绘制证据分开。首个对照取 The Onset 玩家核心周边。

## 1. 目标

建立可复跑的只读资源检查入口。用真实文件元数据证明内容、页及矩形的关系，用独立测试纹理证明 AGE 脚本实际选择和采样。保留 019 空间检查。无须再次上传本地文件做这些检查。

## 2. 架构方案

Python 复用 v11 读格和玩家核心选点，读取 AATLS 及 PNG 页，传入校验后的数据表。Auto 负责运行时主备选择、名称与字段查找、未命中处理和状态提交，AGE 负责加载、控件、图集采样和回放。原文件仅本地只读核查，不复制分发原图、重现游戏画面或引入音乐。

## 3. 技术栈

Windows，Python 与 Pillow，Auto，现有 dev AGE 2D 宿主。用户允许补充 AGE 通用能力，先实测现有接口。若必须修改引擎另立同组工作树、隔离并运行相应兼容性回归。当前未发现必须改动的接口。

## 4. 需求分析与背景调查

- 共享 main 88f3401。执行基线 fix/survey-player-focus 89dc4a43e3358cd6ee577c9184174758f3a709a0，含已审 019 及玩家选点修正。基线 docs/designs/autustry-game.md 后续资源与图层验证建议、docs/roadmaps/autustry.md 近期顺序、[既有资料](../reports/java-sprite-binding.md)、[原版观察](../reports/onset-lifecycle.md)、examples/survey、tools/catalog_auto.py、examples/catalog/selection.at、tests/inspection。共享计划只改本文件，其他树保留。
- 原始 E:/github/Mindustry 与 E:/autustry-010-check/Mindustry 均为 40da0047a1b78bd11d384ca5ea82e5722b84e0b5。前者提供原图和地图，后者 core/assets/sprites 有主备描述及页。原始图与打包成品是不同入口。旧检查器不解析 AATLS。
- 重点核查 ClientLauncher、ContentLoader、Block、ContentRegions、Floor 和 Arc 的实际格式。以 019 修正的玩家核心参考格 (276,107) 周围完整 36 × 22 格为范围，文件 X 259–294、Y 97–118，9 类非空内容。检查静态引用和可用区域，不外推游戏帧。

## 5. 详细设计

### 规范增量

SD-01 · docs/designs/autustry-game.md。由原图文件名统计扩展为独立的主备图集检查，保留页、矩形及可选字段。记录坏文件、缺页、越界、重复名与字段缺失，提供位置样本。代码入口新增 tools 和 examples/atlas。AC-01、AC-02。

SD-02 · docs/designs/age-2d-runtime.md。在既有 AGE 的脚本与控件接口上验证 Auto 绑定、页切换和诊断用裁切图。保留实际矩形和测试图矩形两套可核对坐标。落地后更新 README 与路线，区分内容加载证据、独立诊断绘制和未验证的分层场景。AC-02、AC-03。

## 6. 测试设计

work 执行，review 独立抽验，以下尚未运行。按已有用户授权隔离并行，先检查机器占用，测试复用预备的 dev 程序与项目，每个新增用例含清理不超过 10 秒。证据存 §8。未变更的 019 接口复用已绑定结果。

- V01 · Python 核对两套真实图集、边界数据和负例，交叉验证原始图片、原始地图和主备矩形。对照 Java 或独立读取结果。
- V02 · python -B examples/atlas/build.py 使用本地仓库与编译目录单独准备。python -B tests/inspection/test_atlas.py 按例核对 9 类内容、实际名称与矩形、空位、缺图和输入保护。
- V03 · 既有 age-2d-window.exe --project --script。验证 Auto 绑定及 AGE 实际裁切、主备、错误状态和恢复，检查帧与报告，不用静态表代替运行时行为。
- V04 · 文档链接、Python 语法、工作树、提交与非落地合并检查。复审核对每项边界。

## 7. 验收标准

- AC-01 · V01。两套真实图集可查到页与坐标，维度及矩形合法，错误样本按预期失败。保留来源与限制。
- AC-02 · V01 至 V03。玩家核心区域 792 格，各层全计，9 类均有查找结果和坐标样例，显式区分命中、派生、缺失和空格。对照具体 Java 类型与方法。
- AC-03 · V03、V04。Auto 参与主备与字段选择，诊断图出现相应裁切，失败时清除旧结果，实测无脚本错误。无原素材入库，记录证据、实现偏离和独立终审。

## 8. 执行步骤

共享计划单写。D:/autostack/.wt/autustry-020/autustry，plan-020-atlas-binding。证据 D:/autostack/plan-artifacts/plan-020/autustry-atlas。

- [ ] T-01 work · Java/Arc 走读及 AATLS 检查模块，tools 与 docs/reports 新文件，V01、AC-01。
- [ ] T-02 work · 依赖 T-01。核心区样本、角色和 Auto 绑定，examples/atlas，V02、AC-02。
- [ ] T-03 work · 依赖 T-02。AGE 入口和 tests/inspection 回放、负例与校验，V01 至 V03、AC-01 至 AC-03。
- [ ] T-04 work · 依赖 T-03。设计、路线、操作说明及证据，V04、AC-03。
- [ ] T-05 review · 独立终审 AC-01 至 AC-03、SD-01、SD-02。
- [ ] T-06 merge · 后续交付时复核依赖与合并，不在本轮推送。

## 9. 复审记录

2026-12-29 · stage: new · PLAN-020 r1 · outcome: pass · next: work。用户授权制定并执行。语义基线为首次计划提交 §1 至 §8。

## 10. 待澄清事项

无阻断。对照的对象是资源绑定与诊断采样，完整场景的视觉等价未列为本轮验收。
