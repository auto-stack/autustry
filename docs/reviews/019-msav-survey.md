---
plan_id: PLAN-019
plan_revision: 1
review_scope: final
reviewer: Codex /root/review19
reviewed_at: 2026-12-29
outcome: pass
approved_plan: 919a3d0932c5c9de8d1f016eaf43dae155976465
work_handoff: 83f3e777827b48364c8d1946d6cd8e807912c280
base_commit: 9e1c4327508fccc90f2b747db57b49af8c7c8bf1
tested_commit: c055a0645ceca9f16fec01f7d9bd8c6ef86b516d
reviewed_commit: 59063cad179345b2078b951e1e0a9f43f90e85c4
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-019 r1 · 本机 MSAV 首图独立终审

**通过。** 本次抽验 12 项全部通过。The Onset 的 262,144 格中有 743 个建筑中心、674 个非空覆盖格。AGE 回放能点选 E4、打开全图并返回、按指针缩放和中键平移。实窗仅验打开，交互证据来自 AGE 脚本回放。未发现阻断项。

## 审查基线

独立审查者未参与实现。首次终审，使用 auto-plan-review，SKILL.md 的 SHA-256 为 190740984be43036d887bb2523db015300aa80517506b59ea3aa1d992fcf3489。共享计划为 D:/autostack/autustry 的 main 分支 docs/plans/019-msav-survey.md。将任务勾选还原为空后，批准稿与交接稿自 §1 标题起至 §9 标题前的 UTF-8 SHA-256 同为 a50caba7d324c8ccf6732876b6683276406c390eb87a70f4f7a1494c339cad95。

开发树 D:/autostack/.wt/autustry-019/autustry，分支 plan-019-msav-survey。已核对 [010](010-msav-inspection.md) 的归档提交 c14c06c 为祖先，[018](018-entity-scheduler.md) 的已审分支头为页首基线。候选树 8174426670ef45622069c954c68670fb7d2c91a3。实测提交之后只改动 4 份 Markdown。此次只单独提交本报告。

证据根目录为 D:/autostack/plan-artifacts/plan-019/autustry-survey，独立复核记录在 review 下。两批核对输入、播放器、final/project 全部 11 个文件和 final/metrics.json 的散列，执行前后一致。完整清单在 review/read/releases/identity.json 和 review/view/releases/identity.json。

| 依赖 | 版本或 SHA-256 |
| --- | --- |
| Windows 11 x64 | CPython 3.14.2，Pillow 12.3.0 |
| AGE 2D dev，沿用 009 与 010 的程序 | auto-ui 5cec996173d676316ce24de030890a3f7cb00897 |
| bin/age-2d-window.exe | 3ac9a23d98689a8c419d92800ee336bc68930be8ab81feeb99e99d3c2fde8114 |
| E:/github/Mindustry | 40da0047a1b78bd11d384ca5ea82e5722b84e0b5 |
| core/assets/maps/erekir/onset.msav | 9a24aece5659ca6a1bd1c537b2897e9204803ad9145ab553362e4725e3a2d3d7 |
| core/assets/maps/erekir/aegis.msav | 6d22c625c5d5768e2dc221ecde75349799e293ce686940b345d65a9ae08ec623 |

## 验收与文档

- **AC-01 · V01 通过。** [解析器](../../tools/msav_inspect.py)从同一有界字节流取摘要和三层数据，按文件顺序展开两轮独立游程。占位和中心分别标 1 与 2。原 inspect_map 和命令行保持仅统计，未给既有[统计视图](../../examples/inspection/build.py)和素材检查增加格序分配。核对 3 × 2 跨行数据、长度 256 的游程和编号 256、29 个错误诊断、两图各层直方图与实测计数。旧组代码未改，核对实施方 grid.json 的 38 项及新增 grid 均返回 0，最长 0.4711392 秒。
- **AC-02 · V02 通过。** [制图器](../../examples/survey/chart.py)按 height − 1 − y 转为屏幕行。[项目生成器](../../examples/survey/build.py)每边 64 格分区，每页 4 × 4 块。[Auto](../../examples/survey/survey.at)响应点击、切换模态全图和控制四条选框边。初始核心文件坐标 (293,288)，初始相机 [213.5,178.5,160,90]。实测点选 E4 显示 X、Y 均为 256 至 319，294 中心、4 覆盖。全图的另两核心对应 (276,107)、(287,197)。交互后相机 [225.5,194,128,72]，脚本错误、固定步数和经济模拟日数均为零。目视核对 render-final 下的 picked.png 和 overview.png，选框、地形分带、管线、建筑与矿物图例可辨。[打开说明](../../examples/survey/README.md)和证据根下的 Open-The-Onset.cmd 可复开。
- **AC-03 · V03 通过。** 输入只读，坏输入不建输出，重复目录拒绝覆盖。候选只改十个源文件和文档，未带地图、图像、原游戏脚本或播放程序。两工作树初始干净，祖先、差异、git diff --check 及未落地合并预览共 0.557252 秒，预览树 c7a8fda406ce334d757a5c13b0aa0f042eb858a6 与 verify-handoff.log 一致。两树文档和 Python 语法检查共 0.296803 秒，main 51 份文档、431 条链接、30 个 Python 文件，候选 64、621、44。复核实施记录与 7 张回放帧散列 0.043728 秒，合计 0.897799 秒，见 review/baseline.log。

SD-01 冻结在[本机 MSAV 空间检查](../designs/autustry-game.md#sd-01--本机-msav-空间检查)。[根说明](../../README.md)和[路线](../roadmaps/autustry.md#近期顺序)已标注独立检查入口、优先首图和优化后移。默认客户端与宿主接口未变，未写 specs.json。结论仅覆盖静态文件数据，不推断阵营、出生点、新局过滤、模拟或游戏运行画面。

## 终审抽验

17:56 至 17:57（UTC+8）核对进程、创建时间、父链和命令行三次，分别为 0.276321、0.291664、0.381765 秒。另有 PLAN-1526 与 musk-169 作业，按已授权隔离并行执行单项，未占用其构建目录，未切换或关闭用户窗口。等待 0 秒，无构建、独立发现阶段或新增常设用例。入口均为 python -B，固定参数沿用[回归说明](../../examples/survey/README.md#回归)，播放项目为 final/project。程序缺失时无隐式编译路径。

| 模块 | 通过 | 未抽 | 准备秒 | 检查秒 | 清理秒 | 逐项外层合计秒 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [test_msav.py](../../tests/inspection/test_msav.py) | 8 | 30 | 0.3428159 | 0.2580389 | 0.0022980 | 0.8352993 |
| [test_grid.py](../../tests/inspection/test_grid.py) | 1 | 0 | 0.1985656 | 0.2083249 | 0.0003560 | 0.4425339 |
| [test_survey.py](../../tests/inspection/test_survey.py) | 3 | 0 | 0.3003383 | 8.6628795 | 0.0035366 | 9.0831744 |

旧例 --case 依次为 onset、aegis、cli-failure、cut-chunk、data-only、opaque、block-run、inflate-budget。余项沿用实测提交的原组结果。逐例含解释器、准备、子进程、断言与清理的外层和为 10.3610076 秒，两批计时分别 2.2228632、8.1435711 秒。批次计时含记录写入，不含外部归档。全部选中项均执行，未跳过。完整记录见 review/read/releases/tests.json 和 review/view/releases/tests.json。

| 新增用例 | 可观察断言 | 终审外层秒 | 10 秒门槛 |
| --- | --- | ---: | --- |
| test_grid.py · grid | 行交叉、长游程、两图直方图和 29 个拒绝样本 | 0.4425339 | 通过 |
| test_survey.py · build | 两图分区、边块、页索引、拒绝坏文件与已有目录 | 0.9410637 | 通过 |
| test_survey.py · view | 四页像素对照、选框、模态遮挡、核心与返回 | 4.6848704 | 通过 |
| test_survey.py · camera | 指针缩放、中键平移、点选后的视口与中心像素 | 3.4572403 | 通过 |

复用实施方 suite-2.log 的 build、view、camera 分别 0.850454、4.690939、2.919722 秒。open.json 记录实窗 1920 × 1200、ready、100%、3.111006 秒。window-1 至 7 受焦点及取样限制，不能证明完整桌面操作。补充 scaled1 误用 16:9 相机预期，scaled2 依照物理宽高比检查 160 × 100 相机和 [0,60,1920,1080] UI 区域，按像素中心取样，5.990775 秒通过。未将补充回放计作独立重跑。未跑无关全量回归。

## 归档与交接

两次独立检查均由 age_artifacts.py run 收尾，另行 verify 回读通过。以下本地路径相对证据根，归档路径相对 E:/autostack/AGE-archives/experiments。每包各 1 条检查日志，无遗留清理项。

| 恢复清单 | 归档清单 | 逻辑字节 | ZIP 字节 |
| --- | --- | ---: | ---: |
| review/read/recovery.json | 2026-12-29-survey019-review-read-78282372a4b046409fc1887195162202/manifest.json | 4161 | 1133 |
| review/view/recovery.json | 2026-12-29-survey019-review-view-e76d8a519ab54ee58f1efce3b2fff11d/manifest.json | 1050 | 558 |

T-04 通过，计划维护者负责在共享 §9 回填审查结果和本文链接。T-05 留给后续交付，届时核对依赖顺序、主线变化和合并后验证。本次未合入、推送或清理开发树。
