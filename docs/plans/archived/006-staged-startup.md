---
plan_id: PLAN-006
status: archived
delivered: true
feature_name: staged-startup
author: [codex]
created_at: 2026-12-28
updated_at: 2026-12-28
plan_revision: 1
current_step: 6
total_steps: 6
depends_on: []
affects: [autustry, auto-ui/autographics-auto-driver]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-006 · SourcePorting 首项 · 窗口启动与资源加载

## 0. 变更摘要

按用户授权制定、执行及复审本计划。在 AGE 2D 提供通用桌面分阶段启动入口，在 Autustry 用独立数据验证。保留既有默认路径和在研改动。此前三条分支已推送。本计划的合入和发布另行办理。

## 1. 目标

项目读取前呈现可见窗口。按真实装载进展显示阶段和进度，加载期间响应关闭和缩放，让完整的项目接管同一窗口。失败不宣告成功，不提前推进模拟。

## 2. 架构方案

用可选窗口参数进入启动状态。事件线程持有窗口、GPU 和启动画面，后台通过原有文件源读取项目、地图和图集等数据，主线程接收结果并完成设备资源准备。沿用 Window2dSession、AssetSource、现有绘制及运行循环。Auto 侧只提供验证样例。引擎不依赖业务名称、原型 HUD 和外部游戏资产。

## 3. 技术栈

Windows x64、Rust、winit、wgpu、AGE 2D、Auto 与 Python。显式准备 debug 增量程序，测试不得触发编译。

## 4. 需求分析与背景调查

[设计中的装载差异与优先验证项](../../designs/age-2d-rts.md)、[路线](../../roadmaps/autustry.md)、[启动测试](../../../tests/age_boot/README.md)。Autustry b280f5b，独立历史编号至 005，auto-ui 本地 master 2fc5db3ce，auto-lang 65a33ebc6a，age-examples c9a64b7。共享引擎及兼容项目有在研改动，使用独立工作树、已提交基线和附带哈希的冻结副本。

驱动 src/bin/age-2d-window.rs 中 main 在事件循环前解析项目。src/window2d/mod.rs 的 load_from_source 先读项目、地图和图集，src/window2d/render.rs 首次创建 GPU 渲染器仍会校验当前地图纹理尺寸。现有测试证明 2×2 纹理声明 4×2 时不绘制不会触发该检查。主窗口必须把首次项目绘制的实际结果纳入接管条件。

## 5. 详细设计

- 使用 --window --staged-loading 搭配显式 --project 或 --pck。错误组合在读项目之前拒绝。未启用、无窗、旧录制及旧窗口保持原有入口。
- 同一窗口先呈现不依赖项目素材的启动画面，随后开始资源工作。进度由已完成工作或里程碑决定，阶段及百分比可读、单调，禁止用计时器冒充进度。支持可选 --loading-report 输出观测记录，不能破坏原 --report。记录顺序、相对时刻、进度、首个项目帧和成功、关闭或错误。
- 在后台执行可跨线程的 CPU 准备。若会话包含线程绑定对象，仅传递安全的中间数据，设备、输入、平台音频和渲染留在窗口线程。不重复实现整套加载器。加载期间消费关闭、重绘和尺寸事件，隔离业务输入，退出能终止后续资源调度，无等待整张资源表的阻塞。就绪前不得运行游戏步进。应用窗口尺寸，成功呈现后重置计时基准。
- 错误能追溯到阶段和资源。失败退出非零，取消可正常退出。保留原数据格式和资源限制。首轮限 Windows 桌面目录和 PCK，排除内嵌 EXE、移动端、业务 UI 及游戏逻辑。

### 规范增量

SD-01 · docs/designs/age-2d-rts.md 的“已有 API 与边界”和“优先验证的通用能力”补充原有同步入口之外的分阶段生命周期、参数、进度定义、失败与兼容范围，对应 AC-01 至 AC-03。README、tests/age_boot/README.md 增加运行方法与证据。docs/roadmaps/autustry.md 单独更新装载调查状态。

## 6. 测试设计

均待执行。先显式 cargo build --locked --bin age-2d-window --bin age-2d-studio，及 cargo test --lib --no-run。测试使用绑定的已构建程序。新增用例含准备、断言和清理均 ≤10.000 秒。既有长套按原标准计时。

- V01 · Windows 实际窗口，目录与独立 PCK 各自运行。核验启动首帧、项目读取顺序、单调进度、同窗接管、固定步、正常关闭。检查真实加载画面。
- V02 · 加载期调整尺寸和关闭。错误输入覆盖缺图、尺寸不匹配、无效项目或包、参数冲突。失败无就绪帧。检查进度不会因等待而前进。
- V03 · 保留原 check.py 的目录、打包、GPU、异常与 window.py。适用引擎单测和未启用路径。记录每项时间。
- V04 · WindRest Haven 使用既有七、十、十二区冻结输入、51 项原套与适用原生、运行器和画面对照，新增路径至少一次实窗实测。复用完全未变组件的已验证证据，记录未改原始输入和受控输入的差异。保留原来所有断言与包体上限，不改开发中的 age-examples。

## 7. 验收标准

- AC-01 work · V01 能在资源读取前显示窗口，实际完成阶段驱动可见进度，目录与包均能安全进入项目。
- AC-02 work · V02 关闭、尺寸和失败正确，成功帧前不启动模拟、无假成功。
- AC-03 work · V03、V04 既有项目与 WindRest 不新增回归，证据注明范围和版本。
- AC-04 review / merge · 独立复核 SD-01、AC-01 至 AC-03、冻结输入、时限和变更边界。集成时再对齐主线。

## 8. 执行步骤

工作树 D:/autostack/.wt/autustry-006/{autustry,auto-ui}，分支 plan-006-staged-startup。证据 D:/autostack/plan-artifacts/plan-006/autustry-startup。权威计划由 Autustry 主检出维护。

- [x] T-01 work · AGE 装载阶段、后台准备、进度与退出协议，AC-01、AC-02。
- [x] T-02 work · AGE 桌面窗口、加载画面、首帧接管与诊断，依赖 T-01，AC-01、AC-02。
- [x] T-03 work · 真实窗口验证、示例入口、V01/V02、SD-01 和路线，依赖 T-02。
- [x] T-04 work · V03、V04，依赖 T-01、T-02，AC-03。
- [x] T-05 review · 独立复审及证据核对，AC-04。
- [x] T-06 merge · 主线集成、发布及归档交付。

## 9. 复审记录

2026-12-28 · stage: new · PLAN-006 r1 · outcome: pass · next: work。以首笔计划提交 §1–8 为执行合同。

### 2026-12-28 · T-01 至 T-03 · 桌面实测

基于 Autustry `fe868b91ae24c9afa9a3a8877f03b585d2f5b89e` 的 r1 合同，在 §8 两个工作树上验证了 Autustry `5904406515f551ae99c3d55f4845081d5e06643b` 和 auto-ui `ad81eb24a78ecdf4b786a3665cd1bb83e3c9aafb`。后者基线为 `2fc5db3ce0c790ef4191737b5e23f9014eb5983f`。SD-01 及路线修订在前者的设计、路线、首页及测试说明。主线发布由 T-06 负责。

Windows x64，rustc 1.98.0，debug 增量，使用 `cargo build --offline --locked -j 6 --config profile.dev.package.wgpu-core.codegen-units=4 --bin age-2d-window --bin age-2d-studio`，库单测同参数改 `cargo test --lib --no-run`。临时副本仅调整依赖路径和兼容版本的三方合并。按 `python -B tests/age_boot/<下表命令> --player <播放器>` 复现，用例 pck 和要求 Studio 的脚本传入 `--studio <Studio>`。七区实窗另用 integration 程序与 wind-desktop 副本。命令、哈希和外层墙钟在证据目录的 cases6.jsonl，标准输出在 acceptance。无单独发现阶段，外层时间含 Python、检查和退出。旧脚本未拆出的阶段合并计时。

| 用例 | 核验 | 准备 s | 执行 s | 清理 s | 完整命令 s | 结果 |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `staged.py --case directory` | 目录打开机会锁、同窗、固定步与录制 | 0.044586600 | 1.781676500 | 0.001396400 | 1.857820100 | 通过 |
| `staged.py --case pck` | 删除源目录后锁住独立包、同窗与固定步 | 0.580670800 | 1.411466700 | 0.000520400 | 2.036390600 | 通过 |
| `staged.py --case resize` | 第二张纹理等待期间两次缩放，保留最终尺寸 | 0.045853800 | 2.182762700 | 0.001258900 | 2.263081900 | 通过 |
| `staged.py --case cancel` | 不释放文件锁即关闭，无项目首帧或模拟报告 | 0.047850000 | 1.710557600 | 0.000610200 | 1.807561800 | 通过 |
| `staged.py --case bad-project` | 项目 JSON 损坏 | 0.048322000 | 0.764155400 | 0.001181700 | 0.852100500 | 通过 |
| `staged.py --case bad-pck` | 独立包头无效 | 0.044201000 | 0.684653100 | 0.000492800 | 0.765213400 | 通过 |
| `staged.py --case missing` | 纹理文件缺失 | 0.045024100 | 0.881764600 | 0.000406700 | 0.958085700 | 通过 |
| `staged.py --case corrupt` | 摘要正确但 PNG 无法解码 | 0.039557800 | 0.866560300 | 0.000444400 | 0.934292100 | 通过 |
| `staged.py --case dimensions` | 纹理声明宽度 4、实际 2，上传前拒绝 | 0.041301500 | 0.938871900 | 0.000447800 | 1.008639800 | 通过 |
| `staged.py --case no-window` | 未启用窗口 | 0.041769600 | 0.063143100 | 0.000227400 | 0.136545000 | 通过 |
| `staged.py --case no-source` | 无明确资源源 | 0.039047500 | 0.069106100 | 0.000127000 | 0.135018900 | 通过 |
| `staged.py --case both` | 同时指定目录与包 | 0.041187800 | 0.070603300 | 0.000225100 | 0.138592800 | 通过 |
| `staged.py --case script` | 混用批处理 | 0.039759300 | 0.072135400 | 0.000172400 | 0.138455900 | 通过 |
| `staged.py --case replay` | 混用回放 | 0.041962300 | 0.070931300 | 0.000135700 | 0.139275500 | 通过 |
| `staged.py --case no-staged` | 未启用分阶段入口即请求诊断 | 0.038664100 | 0.058936200 | 0.000164000 | 0.123633300 | 通过 |
| `staged.py --case same-report` | 诊断与报告重名 | 0.040580300 | 0.074113300 | 0.000232000 | 0.141856100 | 通过 |
| `staged.py --case alias-record` | Windows 同名录制路径含大小写差异 | 0.046248500 | 0.064532700 | 0.000240400 | 0.139485100 | 通过 |
| `check.py` | 原始目录及异常 | 含总计 | 含总计 | 含总计 | 0.823667500 | 通过 |
| `check.py --capture` | 原始目录与像素 | 含总计 | 含总计 | 含总计 | 1.664193100 | 通过 |
| `check.py --studio` | 原始打包隔离加载 | 含总计 | 含总计 | 含总计 | 1.395352000 | 通过 |
| `check.py --capture --studio` | 原始打包与像素对齐 | 含总计 | 含总计 | 含总计 | 2.470918400 | 通过 |
| `window.py` | 原同步窗口 | 含总计 | 含总计 | 含总计 | 1.490744800 | 通过 |
| `staged.py --external-project` | 七区 WindRest 同窗交接并正常退出 | 0.064146700 | 5.055024000 | 0.000419200 | 5.163354500 | 通过 |

17 项新增共 13.5760485 s，5 项同步入口共 7.8448758 s。新增七区实窗 5.1633545 s。均未触发构建，新增每项 ≤10 s。原离屏基准帧 SHA-256 仍为 `c6668ef1375c31ea869a1bd738e98a269f65da4638881f398d7475c0414f987f`。固定步目录样例交接时 tick 0，关闭时 tick 17。resize 在 1,194,474 和 1,449,542 μs 均为 52%。cancel 在第二张图集仍被文件机会锁阻塞时退出。引擎测试 `window2d::prepare::cancellation_stops_before_next_read` 用中止和继续两种输入比较下一次嵌套文件读取次数，integration 初检 0.6740616 s。

| Windows 实测 | 窗口首次呈现 μs | 允许 I/O μs | 项目首帧 μs | 就绪 μs | 含准备清理 s |
| --- | ---: | ---: | ---: | ---: | ---: |
| demo.py，0 张附加图集 | 989252 | 989264 | 1444147 | 1452009 | 2.1837028 |
| demo.py，24 张附加图集 | 658008 | 658021 | 1272028 | 1278197 | 2.0155099 |
| 24 张附加图集，中途暂停读取以取图 | 577142 | 577150 | 1807456 | 1814353 | 2.4982920 |
| WindRest 七区 | 690208 | 690216 | 4176137 | 4190938 | 5.1633545 |

用 demo.sample 生成目录，以上每次启动独立播放器。后台图集区间在无额外贴图时为 937 μs，在 24 张附加图集时为 98,940 μs，25 张合计分 7 批上传。并行负载和系统缓存不可控，不能据此比较冷启动性能。自有示例在同一 HWND 显示 53% 加载页和 READY 项目帧。窗口截图第一次受窗口遮挡影响，2.7382026 s 的图像作废并删除。切换到 PrintWindow 时一次变量遮蔽导致探针退出，1.7032506 s。修正探针后上述两图由客户区直接取得，保留在 `inspect24-1798440628708028300-*.png`。示例启动器 `Autustry-Startup.cmd` 另测 2.8139090 s，观察两次标题并关闭。均见 sample-times.jsonl、demo-outer.txt 和 demo-start.log。

### 2026-12-28 · V03 与独立运行器

机器占用从 14:01:11 观察到 14:48:36 空闲，约 2845 s，涉及 PLAN-044 的两轮性能测量及其他构建和测试。占用快照在 occupancy.jsonl、wind/final/occupancy。原来已完成的独立库预热 248.3294187 s。统一准备的实际区间为 14:48:36 至 15:01:05。各进程墙钟部分重叠，不能相加当作总时长。

| 目标 | 构建 s | 准备和发现 s | 测试 s | 清理与范围 |
| --- | ---: | --- | --- | --- |
| 纯计划窗口、Studio | 34.4156171 | 见逐项表 | 见逐项表 | 临时输入由用例清理 |
| 纯计划驱动库 | 48.6445069 | 0.2492784 + 0.4650546 | 原 116 项 30.0602467，新增 1 项 0.0774230 | 外层共 30.8540603，含测试内清理 |
| WindRest 旧运行器重新链接本次 AGP | 144.8781038 | 0.3053096 + 0.1439824 | 原 84 项 451.0861235 | 外层共 451.5362858，含测试内清理 |
| integration / seed / school | 78.1113166 / 21.0271350 / 39.1349517 | 见 V04 | 见 V04 | 仅临时副本 |
| west5 / school | 92.7934633 / 156.8343032 | 见 V04 | 见 V04 | 后一项含等待 Cargo 共享目标锁 |
| gate5 / integration / west5 库单测 | 136.6432217 / 50.6830986 / 81.6696555 | 见 V04 | 见 V04 | 原验收集逐名核对 |

- `nativebase6.py` 对 clean-unit 先 `--list`，再 `--exact window2d::prepare::cancellation_stops_before_next_read`，余下 `--test-threads=2 window2d:: studio2d:: --skip window2d::prepare::cancellation_stops_before_next_read`。合并清单相等。77 个 window2d 和 40 个 studio2d 全部通过，54 个其他模块未选。见 unit-*/result.json。
- `runner6.py prep` 将同一份 legacy/games/windrest-haven 的依赖改指本轮 integration 的 AGP，以 `cargo test --offline --locked --no-run` 显式准备。第一次预检发现兼容版本保留了原有 Mailbox 回落，整文件不等，未启动构建。核对了该段与历史版本相同且呈现接口与计划提交相同后继续。`runner6.py run` 对照 PLAN-005 的 84 个测试名后以 `--test-threads=1` 全选重跑。84 通过，0 过滤，0 忽略。见 runner6/results.json，程序 SHA-256 `e98537a2294825eb1a61844e17a674dd5cd5e5dede05a42db501a793cb577789`。历史校验和本轮执行计一次。
- `entry-deps.json`、`exit-deps.json` 以 rustc 依赖清单核对 auto-lang `65a33ebc6a268b282bf71817cfd798f08f6b1d2b` 的 781 项输入，差异 0。首次 0.7645333 s，末次 1.5351065 s。clean 的 546 项输入、Rust 源码与程序绑定校验 0.7069315 s。播放器 SHA-256 `b5b3a49e970e83a2eed09c25a3a424956ebfc432c148f46c4e41cce456db8a55`，Studio `55f0980b8c3b795ab8df7c8f6dac6d22082752124a37d24fd6b38f5913f4eb60`。

### 2026-12-28 · V04 · WindRest Haven

以 PLAN-005 三代清单为基准。age-examples `c9a64b7203fd454ca5ff6c983422494eaa0e5554` 及当时封存的开发版本分别有 400、637、363 个文件。预检覆盖 2,323 个输入。实测时共享目录与十区快照有 103 个路径差异，未以本次结果宣称共享目录的全部在研内容通过。未写入 age-examples 或共享 auto-ui。兼容构建将分阶段变更应用到原测试版本，保留既有字段、农田精灵读取和呈现模式的回退。

工作目录为 §8 证据目录下的 wind/final。用 `python -B -u run6.py` 调度预构建程序，随后 `python -B audit6.py` 和 `python -B summary6.py` 核对原始失败、受控结果、运行器与截图。清单与哈希见 summary6.json，每项命令、日志及耗时在 jobs、run-checks.json，audit-final.json 的 SHA-256 为 `640d8d974d0efaf3810e6ff51fd929ec244c9eed7d5d53a3b2b4e95d74032b89`。

| 实际范围 | 结果 | 准备 s | 发现 s | 测试 s | 清理 s | 总计 s |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 四路并行，共 72 次调度 | 63 次直接成功，9 次原始失败保留 | 2.6057976 | 0.0581033 | 1611.1583549 | 0.0000069 | 1613.8222925 |
| gate-native | 185 通过，54 未选 | 0.8797938 | 0.7501208 | 100.8573825 | 0.1401629 | 102.6282801 |
| native | 219 通过，54 未选 | 0.7310183 | 0.5392758 | 124.0127276 | 0.1187090 | 125.4027202 |
| west5-unit | 232 通过，54 未选 | 0.6592141 | 0.5443847 | 102.4598068 | 0.1318947 | 103.7958321 |

三代库包含在四路总计内，原 184、218、231 项全保留。新增 `window2d::prepare::cancellation_stops_before_next_read` 在三代分别为 0.0770272、0.0796878、0.0951556 s。另计复制 17.7195945 s，前置核验 13.2088638 s，独立核对 8 组程序 5.129256 s，测试后审计 35.2536481 s，汇总 0.0143861 s。

- 原 51 项首次通过 44 项，另外 7 项和 PLAN-005 的原始失败相同。`current-p11b`、`current-p7a`、`current-p7b`、`current-w2d_25`、`head-on-current` 和 `source` 检测到 project.json 第 2673、2674 行与生成顺序不同。按原工具生成的副本解析值相等。这六项在该副本均通过。
- `current-p17c` 的原包为 280,985,526 字节，超过 268,435,456 字节上限。单独去掉九张创作原图的对照 `runtime-current-p17c` 为 263,054,345 字节，仍在链内报相同的生成顺序错误。按历史流程同时使用运行时文件和生成顺序后，297 个包内条目、30 项链全部通过，耗时 842.8732511 s。原始 51 项跨度 1521.732 s，7 项受控复查跨度 1568.029 s，两者交叠。
- 另一失败是只固定草地种子的 `seed-school`，仍有 4 张技能图不同。未固定种子的目录和包还会产生一张草地差异，西区有三张随机差异。按原有受控实验只在兼容副本固定草地、掉落和锻造的种子为 42，未改生产代码、测试或比较要求。相同输入下七区 6、十区 9、草地 3、技能 25、十二区 11，共 54 张逐字节一致。受控结果覆盖 51/51，原始输入仍有上述问题。

### 2026-12-28 · stage: work · PLAN-006 r1

outcome: pass · next: review。T-01 至 T-04 及 AC-01 至 AC-03 完成本轮验证，SD-01 见上。冻结 §8 两个 plan-006-staged-startup 工作树的上述提交。交给独立复审检查 AC-04。仍未执行合入、发布或归档。

### 2026-12-28 · stage: review · PLAN-006 r1

review_scope: final · outcome: pass · next: merge。独立复审人 Codex /root/review6 核对 T-01 至 T-04、AC-01 至 AC-04 和 SD-01，T-05 完成。工作交接为 `63a68ee0cc33eb2cf0d6e6bc28789ee0e52ab890`，受审基线保持 Autustry `5904406515f551ae99c3d55f4845081d5e06643b`、auto-ui `ad81eb24a78ecdf4b786a3665cd1bb83e3c9aafb`。正式报告 [006-staged-startup.md](../../reviews/006-staged-startup.md) 由计划工作树单独提交 `0b1ebc12bf90a47a9b09b4547d8fdad73b9c3600`，合入前可用 `git show 0b1ebc1:docs/reviews/006-staged-startup.md` 查看。

复审共 320.676767 s，含阅读与提交，复用本轮实测，未追加运行产品或编译。独立检查中，基线与用例 1.3871849 s，冻结输入、任务和图像 2.7446881 s，路径、旧运行器及随机差异 0.5497898 s，6 个链接、23 份记录、格式和最终基线 0.8633963 s。未注入 GPU 设备故障，首帧编码出错时丢弃帧的分支通过代码检查。103 项开发目录差异不在验收范围内。T-06 尚待主线集成、复核及授权发布。

### 2026-12-28 · stage: merge · PLAN-006 r1

prepared · T-06 经用户授权，独立复审为 pass。已对照 r1、两个复审提交、SD-01 和四项验收。机器繁忙时按用户授权用隔离目录并行。原生 185 + 219 + 232、运行器 84、固定条件截图 54 均通过。原始 44/51，受控覆盖 51/51。额外在研十二区未满足窗口时限。原始结果、输入、命令、程序身份和本次逐项时间见[交付报告](../../reports/006-staged-startup.md)。

landed · Autustry main `517bf9d → cf56f6e`，auto-ui 本地 master `2fc5db3ce → ad81eb24a`，远端 master `1eef1fb31 → c5e6d2a30`。保留现有开发内容，未强推。

canonical_verified · 在 `cf56f6e` 核对 SD-01 设计、启动说明、路线和测试文件。Git 对象分别为 `7a161b836f`、`9ca62a224f`、`6726394974`、`600e771c6f`。首页和新分层文档共存。归档时调整状态和相对链接。

archived · 6/6 完成，记录 [T-05 复审](../../reviews/006-staged-startup.md)。保留原始未通过项，不放宽包体、生成顺序或计时要求。

cleaned · 归档提交 `07bcd189cd2e721db17b869ed542fd673338a153`。三个工作树均通过 wt-guard、提交归属和清洁检查后移除，两个计划分支和空组已清理。自动审查阻止直接递归删除构建缓存，改用通过路径核验的 Cargo clean，清除 29.7 GiB。保留登记 `autustry-006` 的 WindRest 原始失败、时限问题与对照证据，待原始输入问题解决且十二区性能有后续可复现基线时释放。本次启动回执汇总 SHA-256 为 `ab13ca047d9126035dfdb0d1931266b9167ea18c5d5eca95b68874e9a4ff2f7c`。归档检查 13 份 Markdown、89 处链接与 5 份 Python，0.0132893 秒。outcome: pass。

## 10. 待澄清事项

无用户决策阻塞。Windows 构建验证了待激活会话可安全传递。设备上传前校验尺寸，项目首帧绘制失败时丢弃该帧。
