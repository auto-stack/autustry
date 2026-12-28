# PLAN-005 r1 · Breakwater 铜矿生产线最终复审

2026-12-28 · review_scope: final · verdict: pass · 第 1 轮

独立复审者为 Codex 子代理 `/root/production_review`，未参与实施。AC-01 至 AC-03、AC-04 的复审部分及 SD-01 通过。未发现需退回实施的阻断项。结论限定于下列冻结输入，WindRest 的原始失败和受控重试分别记录。T-05 完成，T-06 尚未授权执行。

## 契约和提交

[PLAN-005](../plans/005-production.md) 的批准快照为 `0129afd1d2449b506e094c4a4032a7c1b2f78b7d`，文件 SHA-256 为 `413613a5e8902c3516ca40ed311f587c90df203bf3c45bb7a924d0fc4e117735`。主检出交接为 `619e660e2684e66020035d9a49077e7d340775e2`，§1–8 仅 T-01 至 T-04 勾选变化。前置 [PLAN-004](../plans/archived/004-builder-hud.md) 已归档。使用 `auto-plan-review/SKILL.md`，SHA-256 前缀 `190740984be4`。

实施树在 `D:/autostack/.wt/autustry-005/`，分支均为 `plan-005-production`。已核实工作树归属和祖先关系，入场与记录裁定前两树均干净。本文档单独提交，以下 reviewed_commit 固定。

| 工作树 | base | reviewed_commit |
| --- | --- | --- |
| autustry | `0129afd1d2449b506e094c4a4032a7c1b2f78b7d` | `bfea515c5f36dae1dd5b62f3e7761b10d4cf7ac7` |
| auto-ui | `2fc5db3ce0c790ef4191737b5e23f9014eb5983f` | `e65f5b1d15d0f185a101b1b3e229226d15da9848` |

auto-lang `65a33ebc6a268b282bf71817cfd798f08f6b1d2b`，age-examples `c9a64b7203fd454ca5ff6c983422494eaa0e5554`。证据根为 `D:/autostack/plan-artifacts/plan-005/autustry-production/`。Windows x64 debug 播放器 SHA-256 为 `28363abac500098c4e331af95c94fa39b57521d2ab377cda2f3a976de8b82b1a`，Studio 为 `4d7e49dadd15f096698e0ec53f48547ef0d8db62cd831b01110e6684d376dbc5`。在研文件以 `wind/final` 的各代引擎及项目清单和 `wind/west` 冻结输入为准。

## 本轮独立核验

本轮未新增用例。复演仅选 V02 的同一项 `partial`，在证据根分别执行 `python -B wrapper5.py integration review5-before partial` 和 `python -B wrapper5.py clean review5 partial`。复用已准备的调试程序，未编译，未重跑其余 17 项或 WindRest 长套。下表为墙钟秒数，含进程启动、准备和退出。准备、发现及清理没有独立计时。其余为对原始文件的只读核验。

| 本轮范围 | 观察结果 | 总秒数 |
| --- | --- | ---: |
| 合同、补丁、调试副本与验证清单 | 6 个驱动文件、2 套各 5 个项目文件、18 条脚本与记录一致 | 0.7706259 |
| V01、V02 独立复算 | 15 份报告共 2,482 步，含重播，17 张图散列一致 | 0.3641518 |
| WindRest 执行记录、分发清单及原生日志 | 核对 61 个首轮任务、51 主项各次执行及 4 套原生实跑集合 | 0.8508348 |
| WindRest 同输入比图及版本差异 | 54 张逐一匹配，复核旧画面差异、种子和唯一 HUD 改动 | 0.7592191 |
| 旧版 `review5-before` | 1/1 命中预期失败，子用例进程 2.5462842 | 2.8197385 |
| 当前版 `review5` | 1/1 通过，子用例进程 2.5016980 | 2.8025407 |
| 窗口计时和两个版本的双仓轨迹 | 核对历史脚本、定稿时长和两边第 1、13 步状态 | 0.1227239 |
| PLAN-004 原生范围及双仓全轨迹 | 4 组旧用例集合均保留，13 步轨迹与 validation3 相等 | 0.1247437 |
| 复审文档 | 15 个相对链接、裁定和范围标记、行末空白检查通过 | 0.1253745 |

04:40:03 至 04:43:04 的 181 秒观察及等待与只读复核重叠，不计入用例。查过机器进程和父链，有 auto-musk 的 PLAN-151 单测与 PLAN-152 源检查（PID 2404、26424）。复查 CPU 约 4%，仅串行做两次单例对照，未启动统一回归或准备构建。

## AC-01 · 物料与运力

沿[场景生成器](../../tools/prepare_production.py)进入 [builder.at](../../src/builder.at) 的地形、占地、资金与退款检查，再查 [production.at](../../src/production.at) 的 `edit_site`、`offer`、`accept`、`ship` 和固定步钩子。独立复算采用报告中的设施变动与上步库存，重建占地和出料目标，按上次胜者之后的格号选取候选，再核对每个位置的实际载货、余款、合金、库存与回收。每步满足开采等于在途、库存、出货及回收之和。

- [V01](../../tools/verify_production_rules.py) 五场共 467 步。空场钻机前三次分别因无矿、越界、岩石返回 9、2、4，仅东南格含矿成功。默认线第 12 步出矿，第 24 步上带，第 108 步入仓。带货拆除至第 129 步，开采与回收均为 4，余额恢复 100/24。
- 合流刻意先放右钻机，24、72、96 步按左、右、左成交。收货前已满的格子即使本次送出也不接收。满环四格在 12、24、36 步游标不动，拆一格后回收 1，补回后运转。双仓连续两次出货只入账 32。
- [自然饱和](../../tools/verify_production.py) 连续 1,020 步。648 步仓满，852 至 900 步上游八处各存 1，阻塞码为七个 2 和一个 3。901 步卖出 16，资金 85。912 步恢复入仓，1,020 步累计开采 25。

## AC-02 · 操作、可见性和重播

沿 `window2d/world_input.rs` 的侧栏命中和 `fixed.rs::local` 追到命令队列。`builder.rs` 在状态副本上试算，预览方向计入待执行的转向。已安装设施使用各自朝向。`world_display.rs` 读取快照绘制货物、出口、阻塞和容量，`builder_hud.rs` 只在配置启用后进入 `production_hud.rs`。

- 独立查看了[实机图](../production-line.png)、双仓图和断线图。第 282 步画面显示 8 件开采、3 件在途、库存 5/16。折向南的断带为红色，上游阻塞为黄色。拆带后回收数增加，重铺后提示消退。
- 双仓反例来自 `verify_production.py::check_partial`。钻机 (1,3) 直连 (3,3) 的满仓，(10,3) 的仓为空。两版均为 16/32，第一步阻塞码 3。旧版调试播放器 `1090cbf617a7…` 在 (768,592) 读到青色 (105,227,218)，当前版为黄色 (255,191,69)，244 像素容量条只填 122。出货后两图字节相同，直连仓再次收到 1，另一仓为 0。原始失败和通过记录分别在 `review5-before/partial.log`、`review5/partial.log`。
- `validation3/exchange` 的 input、packed-input、replay、pck 各 132 步。两会话分别为 12、120 步，重置清除待发转向，镜头移走后照常出矿。目录和隔离 PCK 的命令、整数轨迹、录制、最终状态与生产面板一致。[真实子窗口](../../tools/verify_production_window.py) 暂停点为 7、15、0，验证 Q 重复键过滤、拖建、拒绝、非锚点拆除、重置、单步与 F，第二会话第 109 步出货 1，回放一致。

## AC-03 · 复用实施期证据

`validation3/receipt.json` 与 `autustry-acceptance.json` 的 18 项均通过，逐项外层计时之和为 65.057858 秒。下列为本计划新增用例，含准备及退出，冻结版本均在 10.000 秒内。驱动原生程序采用普通测试配置。其余使用 debug 播放器，未见测试内隐式调用编译器。脚本只调用指定程序，隔离 PCK 由现成 Studio 的 `export_pck` 生成并逐文件核对。调试构建另计，见 `build5.py` 和 `times.txt`，干净版 54.385 秒。

| 新增用例 | 核验对象 | 实施秒数 |
| --- | --- | ---: |
| verify_production_rules.py | V01 开局、空场、合流、双仓和环线 | 2.5702248 |
| verify_production.py frames | 货物位置、暂停冻结、出货及进度条 | 5.5432988 |
| verify_production.py saturation | 自然堵塞、出货和恢复 | 1.2669003 |
| verify_production.py partial | 局部满仓及真实总容量 | 3.6037802 |
| verify_production.py route | 转弯、断线、回收、修复和拒绝 | 4.9454382 |
| verify_production.py replay | 两会话、离屏、目录和包的输入与重播 | 3.5245366 |
| verify_production_window.py | 实窗输入、退还、出货与回放 | 4.8133781 |
| window2d::builder_hud::production::tests::construction_and_logistics_buttons_use_disjoint_physical_pixels | 三种尺寸的按钮互斥、边界和暂停切换 | 0.0746686、0.0765821、0.0787644 |

V01 内层 default、build、merge、capacity、loop 分别为 0.5285078、0.4286179、0.4639735、0.4696390、0.4704764 秒。两种启动方式在 `starter.log` 为 3.7279322、3.2350064 秒。

保留 `show5/trial1–3` 三次窗口初稿失败，分别为 5.1242096、**10.4154291**、4.8171002 秒。第二次脚本 `c3234f32…` 等待退出及清理超时，外层超限。另两次恢复后未推进。当前脚本 `16f892f7…` 在恢复、暂停间投递三次重绘，仍要求实际推进和完整回放。trial4、trial5、validation1、validation2、validation3 同脚本依次通过，分别为 6.6862915、6.3984500、4.2531171、4.9619807、4.8133781 秒。

V03 复用原断言。旧建造窗口在 validation1、validation2 的第 17 步提交并退出，两次均失败。[修订](../../tools/verify_builder_window.py)只在关闭前增加有序重绘，保留所有手势和退款检查。validation3 回放至第 31 步，保留四条带。rules、input、frames、replay、window 分别为 1.948、2.639、4.188、2.493、4.498 秒。camera、drag 为 2.488、2.822 秒，漂移 0 像素。world 9 项 3.724 秒，fixed 14 项 3.881 秒，pack 6 项加原版对照 4.033 秒，fixed-window 两项 6.076 秒，故障冻结于第 2 步。

### V04 · WindRest 兼容性

`wind/final/run-checks.json`、`audit-final.json`、`verdict.json` 的散列前缀为 `aeb2dc89490c`、`269da713c64d`、`778f22af9ec0`。首轮四个工作进程共 1,465.790 秒，主项 44/51、补充 9/10，受控重试后主项 51/51。原始分发包和随机画面仍有下列限制。

1. current-w2d_25、head-on-current、current-p11b、current-p7a、current-p7b、source 的原日志均报 project.json 过期。官方同步仅交换 2673、2674 行的 battle_hud 和 sword_school，解析结果相等。重试脚本散列及参数一致。首次镜像缺运行器的中间失败保留在 `sync-rest.log`，补齐后六项通过。
2. current-p17c 和未带本计划的对照均触发 MAX_PCK_BYTES。对照原包 280,985,526 字节，上限 268,435,456。核对 `p17-evidence` 的 control、retry、sync 清单，镜像仅排除 9 个未被运行时清单引用的源 PNG，原 176 项运行时资源保留，剩余 297 项大小和散列逐一一致。首次镜像仍因上述键序失败，随后仅 project.json 散列改变，包为 263,054,345 字节，原链 30 项通过，751.461 秒。此结论不证明含全部创作素材的 Web 包可发布。
3. 未固定输入时，两版目录与包均仅草地第 9 张图不同，原 pair 子进程均退出 1。只固定草地的 seed-school 功能 5/5，17/25 图不同。十二区原始对照另有 equipped、gauntlets、victory 三图变化。检查验证副本的 `seed5.py`、`school5.py` 和还原散列，草地用种子 42，学派和十二区同时固定草地、掉落、锻造。按同输入逐图重算，七区 6、十区 9、剑术 25、草地 3、十二区 11，共 54/54 一致。七区和十区各 33 项，目录和包的 201、331 条命令及 15、20 字段除跨版本播放器身份外相符。战斗 HUD 两组通过，179.048 秒。十二区原始输入两版各 5 组通过，572.819、574.099 秒。
4. 原生日志实际执行并保留前代集合。gate-native、native、west5-unit、runner-unit 分别通过 184/184、218/218、231/231、84/84，范围外 54、54、54、0，耗时 104.639、102.870、113.272、388.160 秒。前三组新增按钮测试分别单独及随整组运行。历史长套维持原规模。
5. 七、十区先行任务使用 `895c0092e82416909fa2ec8b771eb1c07b2f0e36` 对应的叠加版。复核 `production-reachability.json` 与两份引擎清单，最终差异仅 `production_hud.rs` 一行局部满仓提示。七、十、十二区均未配置 production，无法进入该绘制分支。最终版另覆盖三代原生、十二区、三种子比图和 Autustry 测试。实施期审计记录活动项目与十区冻结输入已相差 57 项，结论不外推到这些变动。

## AC-04 与 SD-01 · 冻结范围和后续

[生产线设计](../designs/production.md)、[E06、E07 及物流](../designs/age-2d-rts.md)、[操作入口](../../README.md)与实机图对应了固定步、状态键、故障、回收和重播。[引擎补丁](../../engine/age-2d-production.patch) SHA-256 为 `b92fbfd3a02f4ca43360e2374146d7912294de9a7595b8c13b66e9e90e0d1b88`，逐字节等于冻结驱动的 `git diff --full-index`，已核对两种 PLAN-004 基线的原文件内容。未修改旧规范数据库。`supersedes_spec_components: []`、`new_spec_components: []`、`touched_goals: []` 保持不变。

[路线](../roadmaps/autustry.md)仍有 S2 余项。Q 仅转向新设施，未交付通用撤销、第二原料、拆分过滤、配方、蓝图或 S3 的 60,000 步规模验收。合入者在 T-06 负责重新核对主线、在研差异、两仓集成、受影响回归、正式交付、链接及归档清理。若代码、契约或冻结输入改变，应重验受影响部分。本次未合入、推送或修改主检出。
