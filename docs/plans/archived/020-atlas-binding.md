---
plan_id: PLAN-020
status: archived
delivered: true
feature_name: atlas-binding
author: [codex]
created_at: 2026-12-29
updated_at: 2026-12-29
plan_revision: 1
current_step: 6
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

- 共享 main 88f3401。执行基线 fix/survey-player-focus 89dc4a43e3358cd6ee577c9184174758f3a709a0，含已审 019 及玩家选点修正。基线 docs/designs/autustry-game.md 后续资源与图层验证建议、docs/roadmaps/autustry.md 近期顺序、[既有资料](../../reports/java-sprite-binding.md)、[原版观察](../../reports/onset-lifecycle.md)、examples/survey、tools/catalog_auto.py、examples/catalog/selection.at、tests/inspection。共享计划只改本文件，其他树保留。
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

- [x] T-01 work · Java/Arc 走读及 AATLS 检查模块，tools 与 docs/reports 新文件，V01、AC-01。
- [x] T-02 work · 依赖 T-01。核心区样本、角色和 Auto 绑定，examples/atlas，V02、AC-02。
- [x] T-03 work · 依赖 T-02。AGE 入口和 tests/inspection 回放、负例与校验，V01 至 V03、AC-01 至 AC-03。
- [x] T-04 work · 依赖 T-03。设计、路线、操作说明及证据，V04、AC-03。
- [x] T-05 review · 独立终审 AC-01 至 AC-03、SD-01、SD-02。
- [x] T-06 merge · 后续交付时复核依赖与合并，不在本轮推送。

## 9. 复审记录

2026-12-29 · stage: new · PLAN-020 r1 · outcome: pass · next: work。用户授权制定并执行。语义基线为首次计划提交 §1 至 §8。

### 2026-12-29 · stage: work · PLAN-020 r1

批准 1e7aec5c64a140f441696d0b30932c25a278f5de。§8 计划分支从 fix/survey-player-focus 89dc4a43e3358cd6ee577c9184174758f3a709a0 继续。读取器与来源核对 057c87526d0471476003ebff8c52ad07f710fd88，实测 83323336ce3fc58d0e64df66e7fa4748e63de667，只补文档后的候选 ba84a4e46c3a344f8fd42cecb1154ff3dd0f3df2。更改限 Autustry。SD-01、SD-02、路线和复现方式见候选 docs/designs、docs/roadmaps/autustry.md、examples/atlas/README.md。保留并行开发、019 工作树和共享库。auto-ui 有其他工作，未改动引擎和默认客户端，未跑 WindRest Haven 和固定语言回归。

以下单位为秒。§8 目录内按用户既有授权隔离并行，逐轮检查占用（occ-*.json），无额外等待。播放器复用 019 核验的 auto-ui 5cec99617 dev x64 副本，SHA-256 3ac9a23d98689a8c419d92800ee336bc68930be8ab81feeb99e99d3c2fde8114。依赖、prepared 项目和日常检查分开。用 age_artifacts.py run 分别包裹准备和记录，成功后 verify。每项新增回归各有 10 秒上限，checks.py 仅按名逐项发起单独进程、测时并收集日志。

- V01、AC-01。独立 Oracle 使用本地 JDK 17，javac -proc:none -g 0.581893，预建类 3388ca93b5cdfaacbd0bdf4e9bc311053ea7cba9ab2e0cbe4972cdab430ec50d。Arc 2f367c89，JAR a6eae757ee8b600fe646a08e7b14796619650b59b840f9409b819355b9d7188e。java -cp 加 AtlasOracle 与两描述 0.220044，见 oracle.txt。主 4 页、备 8 页，各 5200 条、5161 唯一名、39 重名。原序字段全摘要与 tests/inspection/test_aatls.py 冻结值吻合，初测 0.537195，含负例。measure 0.620369、delta 0.856634，原图 2208，样本每套 32 个候选中 5 个原始摘要不同，仅涉及 501 个全透明像素，未见非透明差异。
- V02、V03、AC-02、AC-03。prepare.py 执行 examples/atlas/build.py --repo E:/github/Mindustry --compiled E:/autustry-010-check/Mindustry，构建三个入口，已生成项目见 published/releases/default、compact、calibration。文件主备与 019 玩家样本哈希见 metrics.json。build1 5.578183，改为 Auto AtlasRegion 后 typed 因 view 关键字失败，改名后 typed2 5.383315。candidate 含坐标校准准备与首轮回放 6.354103。初轮 profile.log 的 manifest 0.105279、main 3.455199、fallback 3.442660、switch 3.755413、uv 3.074850 通过。missing 3.096874、recover 3.670883 初检用颜色总数误判文字抗锯齿，empty.log 单测 2.977080，改验全部非提示区及状态。新增队标前置条件后重新准备，published.log 准备 1.982055，含演示回放合计 5.854297。
- 18:30:49 最终 finalchecks.log 共 8/8。复现命令与入口见 examples/atlas/README.md。逐例外层时间 aatls 0.419082，manifest 0.108837，main 3.530603，fallback 3.553632，switch 3.814321，missing 3.134471，recover 3.708489，uv 3.118863。各例 setup、checks 和 cleanup 见日志。真实 AGE 脚本执行 9 类内容各 32 项字段，主备两次全覆盖。实测 4095 与 4096，按键切换、同包回退、缺失清空和恢复、校准核对核心与墙铍三组角点和中心。使用本机原图、真实图集元数据与页内像素核对，AGE 显示独立占用图和测试图。未验证原版图页上传或合成游戏画面。
- V04、AC-03。18:32:39 verify.py 0.814605，candidate-check.log 记录工作树、祖先、批准内容、差异、语法、链接和无落地预览通过，树 f1fa14e30542fd08117f7df6b6cee380e9dfb7f0，74 文档、666 链接、50 Python。

stage: work · outcome: execution_done · next: review。T-01 至 T-04 完成。保留 T-05 独立终审和 T-06 后续交付。

### 2026-12-29 · stage: review · PLAN-020 r1

review_scope: final · outcome: pass · next: merge。批准 1e7aec5c64a140f441696d0b30932c25a278f5de，执行交接 98800c293c3a4021b8b89131a4f0b41020964b5d。独立终审报告见 §8 开发树 docs/reviews/020-atlas-binding.md，候选 ba84a4e46c3a344f8fd42cecb1154ff3dd0f3df2，提交 5930c2193edb6063b2ffe5fc4f2f1f87117ccb23 只增报告。AC-01 至 AC-03、SD-01、SD-02 通过。实测提交后未改执行代码。

- 独立复跑 V01 至 V03 共 8/8，读取器 1 项 0.4153429 秒，检查器 7 项 21.0583305 秒，最长单例 3.8446691 秒，六次 AGE 回放无脚本错误。V04 复核 0.4042739 秒。报告加入后复查 68 份文档、669 条链接、50 个 Python 文件。实窗 1920 × 1200，2.827290 秒就绪。
- §8 证据目录 Binding-Report.md 列出主备 32 对字段和全部恢复清单。12 份归档共 12 项，原 38022 字节，ZIP 9911 字节，已回读验证。保留 typed、profile 初次失败现场。review 下三份独立记录及用时见终审报告。
- 结论限两套本地文件与独立诊断图采样。两套均有通用队标。若后续支持仅有专用队标的包，需对齐静态候选与 Auto 对通用队标的前置检查。未在地图显示原始像素。T-06 按依赖次序留待后续交付。

### 2026-12-29 · stage: merge · PLAN-020 r1

prepared · 批准方案核对通过。终审 Git 对象 d04ce93da5d92219abf221600a2c9699d4853159。受审候选 ba84a4e46c3a344f8fd42cecb1154ff3dd0f3df2 在主线对应 4e5b691c6002ea3ce4db5e7702e67f01e9c83b18。本次独立复跑 8/8 通过。逐项准备、检查、清理合计分别为 0.841026、28.298398、0.005713 秒，含解释器的逐项外层合计 29.481385 秒，最长 5.398809 秒。连同归档回读共 29.858259 秒。 前两轮 main 超时，保留现场。第三轮完全通过。

landed · 沿用 auto-lang master 7e18869d7f76c880dc0a887d02f8265f8ee996ee。Autustry main 快进 019d028e823cbb32aea08ad1ef7d7977942b48d0 → ec16abb1d1170820e2d77d1e6740f8f3065405d8。range-diff 等价，057c87526d → 9ce3eb89f6，83323336ce → 90f236a3e4，ba84a4e46c → 4e5b691c60，5930c2193e → ec16abb1d1。

canonical_verified · 交付树 bd917bced458346a41955a054dc861b8a07fd1d3 与预览一致。规范对象、实际执行清单和限制见[联合核验](../../reports/013-020-integration.md)。

archived · 6/6，见[交付报告](../../reports/020-atlas-binding.md)及[独立终审](../../reviews/020-atlas-binding.md)。

cleaned · 归档提交 5af833658e5ca5fb79ea80dfc00c3aa0010e34ae。一棵开发树和对应分支已移除。Autustry / AGE Atlas 具名保留 §8 的实窗项目、回放和失败记录，供 PLAN-021 交接。已回读 13 份恢复清单，13 项共 40030 字节，ZIP 10777 字节。待窗口关闭、迁移交接资料、核对失败记录和恢复清单后清理。位置、祖先、状态及 wt-guard 均已验证。登记表已刷新。跨计划清理合计与批次检查见[联合核验](../../reports/013-020-integration.md)。

## 10. 待澄清事项

无阻断。对照的对象是资源绑定与诊断采样，完整场景的视觉等价未列为本轮验收。
