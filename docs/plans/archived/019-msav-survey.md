---
plan_id: PLAN-019
status: archived
delivered: true
feature_name: msav-survey
author: [codex]
created_at: 2026-12-29
updated_at: 2026-12-29
plan_revision: 1
current_step: 5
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

- 共享 main 5304c81，候选 9e1c4327508fccc90f2b747db57b49af8c7c8bf1 的 docs/roadmaps/autustry.md 近期顺序、docs/designs/autustry-game.md、[010 交付](../../reports/010-msav-inspection.md)、[v11](../../reports/msav-v11.md)、tools/msav_inspect.py、examples/inspection 与 tests/inspection。原工具只计数，首图 512 × 512。
- client/world.py、client/menu.at、tests/client/world_probe.py 和 [009 浏览入口](../../reports/009-browse-world.md) 已支持方格、浏览区域、指针缩放和中键平移。沿用发布程序 auto-ui 5cec99617。共享引擎树有其他开发工作。
- 用户指定 E:/github/Mindustry，40da0047a1 的 core/assets/maps/erekir/onset.msav。对照 [原版启动记录](../../reports/onset-lifecycle.md)。仅检查文件层，不推算新局滤镜。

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

- [x] T-01 work · tools/msav_inspect.py 和 tests/inspection，逐格读取及兼容性。V01、AC-01。
- [x] T-02 work · 依赖 T-01。新增 examples/survey 和验证，在 AGE 显示及操作。V02、AC-02。
- [x] T-03 work · 证据、设计与路线更新。V03、AC-03。
- [x] T-04 review · 终审 AC-01 至 AC-03 和 SD-01。
- [x] T-05 merge · 留待后续交付。

## 9. 复审记录

2026-12-29 · stage: new · PLAN-019 r1 · outcome: pass · next: work。批准快照为本计划首次提交 §1 至 §8。

### 2026-12-29 · stage: work · PLAN-019 r1

批准 919a3d0932c5c9de8d1f016eaf43dae155976465。基线 plan-018-entity-scheduler 9e1c4327508fccc90f2b747db57b49af8c7c8bf1。实现提交均在 §8 开发树的 plan-019-msav-survey，逐格读取 0e7e02d，实测代码 c055a0645ceca9f16fec01f7d9bd8c6ef86b516d，只补文档后的候选 59063cad179345b2078b951e1e0a9f43f90e85c4。不改默认客户端、原始输入、AGE 或编译器。SD-01 见候选 docs/designs/autustry-game.md、路线、README 和 examples/survey/README.md。

证据在 §8 独立目录。沿用用户授权的隔离并行，每轮先检查占用，见 occ-*.json，其他树有 cargo、rustc、python 等任务，新增项目独立。一次探查仅 pythonw 时 PowerShell 单项拼接报错，已修正并重查。播放器为 009 交付、010 验证的 dev Windows x64 age-2d-window.exe 副本，auto-ui 5cec996173d676316ce24de030890a3f7cb00897，SHA-256 3ac9a23d98689a8c419d92800ee336bc68930be8ab81feeb99e99d3c2fde8114。未构建或更换引擎。以下单位为秒。各固定用例含准备、检查和清理，预算 10 秒。

- V01 · AC-01。17:40 试读首图 0.08836，两图累计 0.142556。python -B grid.py 逐例运行 tests/inspection/test_msav.py 的全部 38 项及 test_grid.py，参数 --maps E:/github/Mindustry/core/assets/maps/erekir。首轮 grid-run.log 共 39 通过，最长 0.450825。将摘要绑定到同一份有界读取后，17:53:30 重跑 39 通过，最长 0.471140，逐例起止差和内部阶段在 grid-final.log 和 grid.json。格序用例另核对全部 29 个坏样本、行交叉、边界和两图统计。旧组未改。
- V02 · AC-02。python -B probe.py 加目录名，调用 examples/survey/build.py --map 指定的 onset.msav --out 新目录，再由 AGE --project 生成三帧。初版 case0 总 5.153146，选框默认取 16 像素导致边过粗、提示换行。改四条细边和缩短提示后 case1 总 4.968143。修正管线纵向相邻标记与文本位置，final 生成 0.933319，总 6.982599。证据为 probe-*.log、final/metrics.json、render-final 的 report.json 和 focus、picked、overview 三张 PNG。源文件 9a24aece5659ca6a1bd1c537b2897e9204803ad9145ab553362e4725e3a2d3d7。三核心文件坐标 (276,107)、(287,197)、(293,288)。初始相机 [213.5,178.5,160,90]，E4 选区 294 中心、4 覆盖。仅作文件层专题图，未执行战役、原图绘制或动态模拟。
- V02 固定组。python -B suite.py 执行 tests/inspection/test_survey.py，逐例见 suite-1.log 和 suite-2.log。首轮 build 0.846166、view 4.008246、camera 2.903108。加强跨四页像素核对后 17:53:16 复跑分别 0.850454、4.690939、2.919722，通过。两图导出、边界分区、现有目录和坏输入保护、点击选择、全图遮挡和返回、指针缩放和平移均有断言，脚本错误为零。缩放拖动后相机 [225.5,194,128,72]。
- V02 桌面补充检查。live_survey.py 复用现有窗口探针，window-1 至 7 日志只作诊断，非通过证据。1、2 约 9 秒内选区探针超时。3、4 确认不在前台，约 4 秒中止。5 获前台，2.705 秒显示选框，全图单像素检查约 9 秒内超时。6 后台测试焦点消息不能替代真实焦点，约 9 秒内中止。7 失焦主动停止。桌面工具初始化另报 os error 3。保留实窗完整操作未证实的限制，以 AGE 固定回放和图片逐像素验证交互。17:52:51 独立可见窗口 --window --staged-loading --project final/project 已打开，open.json 验证 1920 × 1200、ready、100%、3.111006 秒，标题正确且进程响应。Open-The-Onset.cmd 可复开。
- V03 · AC-03。17:54:35 python -B verify.py 0.839883，身份、祖先、状态、git diff --check、链接、语法和无落地合并预览通过。verify-candidate.log 预览树 29f299ac2e40fedb8e212ab805d387ece9036e87，70 文档、630 链接、44 Python。未改共享引擎，未跑 WindRest Haven 全量回归。

stage: work · outcome: execution_done · next: review。T-01 至 T-03 完成，T-04 独立复审，T-05 留待后续。

### 2026-12-29 · stage: review · PLAN-019 r1

review_scope: final · outcome: pass · next: merge。批准 919a3d0932c5c9de8d1f016eaf43dae155976465，执行交接 83f3e777827b48364c8d1946d6cd8e807912c280。独立报告见 §8 的 plan-019-msav-survey 开发树 docs/reviews/019-msav-survey.md，审查候选 59063cad179345b2078b951e1e0a9f43f90e85c4，报告提交 cfba024cf3acaf893feca96df92d0568a0c3ec4f 只增报告。AC-01 至 AC-03、SD-01 通过。12 项独立抽验全过，新增 grid 0.442534、build 0.941064、view 4.684871、camera 3.457241 秒。两份核查日志共 5211 字节，归档 ZIP 共 1691 字节，回读通过。恢复清单在 §8 的 review/read/recovery.json 与 review/view/recovery.json，无悬置清理项。

附加 1920 × 1200 AGE 脚本检查见 scaled.py、scaled1.log、scaled2.log。第一轮回放的相机断言误按基准窗口取 160 × 90，实际按物理比例为 160 × 100，UI 在 [0,60,1920,1080]。原先的全图探针以像素左边缘换算，取到 (760,550)，偏离实际图标。按像素中心核对 (761,551)、(752,687)、(735,822) 和平移后的选框，第二轮耗时 5.990775 秒通过。候选和原有测试未变。实窗完整手势仍未独立验证。

T-05 留待后续按依赖顺序交付，保留开发树。实体性能优化后移。

### 2026-12-29 · stage: merge · PLAN-019 r1

prepared · 批准方案核对通过。终审 Git 对象 9331481f29d049583aa648f1ae10dfc67fdebc6b。受审候选 59063cad179345b2078b951e1e0a9f43f90e85c4 在主线对应 4f44d3a836185ee4edf9e2ed152220d5f4d9fc2b。本次独立复跑 43/43 通过。逐项准备、检查、清理合计分别为 4.744498、16.598176、0.017087 秒，含解释器的逐项外层合计 23.371971 秒，最长 5.765721 秒。连同归档回读共 23.933306 秒。

landed · 沿用 auto-lang master 7e18869d7f76c880dc0a887d02f8265f8ee996ee。随后一并合入玩家核心定位修正 89dc4a43e3358cd6ee577c9184174758f3a709a0 → 019d028e823cbb32aea08ad1ef7d7977942b48d0。Autustry main 快进 cb0673694d0ec4000d6bf2438761155d1a6c41e3 → b4cd3b0325ff6fdbc74ecdfa503bde160722d2c1。range-diff 等价，0e7e02dc6d → 0a76768e24，c055a0645c → deca96cf5a，59063cad17 → 4f44d3a836，cfba024cf3 → b4cd3b0325。

canonical_verified · 交付树 34f4c48f1868185cfeb05a42b2d4f5b0d2bc4ac6 与预览一致。规范对象、实际执行清单和限制见[联合核验](../../reports/013-020-integration.md)。

archived · 5/5，见[交付报告](../../reports/019-msav-survey.md)及[独立终审](../../reviews/019-msav-survey.md)。

cleaned · 归档提交 5af833658e5ca5fb79ea80dfc00c3aa0010e34ae。两棵开发树（含玩家定位修正）和对应分支已移除。Autustry / AGE Survey 具名保留 §8 的实窗项目、回放和失败记录，供 PLAN-021 交接。已回读 6 份恢复清单，7 项共 26179 字节，ZIP 8291 字节。待窗口关闭、迁移交接资料、核对失败记录和恢复清单后清理。位置、祖先、状态及 wt-guard 均已验证。登记表已刷新。跨计划清理合计与批次检查见[联合核验](../../reports/013-020-integration.md)。

## 10. 待澄清事项

无阻断。当前仅验证静态文件数据在 AGE 的空间呈现。
