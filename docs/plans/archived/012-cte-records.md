---
plan_id: PLAN-012
status: archived
delivered: true
feature_name: cte-records
author: [codex]
created_at: 2026-12-29
updated_at: 2026-12-29
plan_revision: 1
current_step: 7
total_steps: 7
depends_on: [PLAN-011]
affects: [autustry, auto-lang]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-012 · 编译期字段枚举、动态命名与多轮记录生成

## 0. 变更摘要

用户授权在独立 auto-lang 依赖树验证并补齐通用编译能力。沿用独立的非游戏记录，针对既有查询无法取得的字段序列和新声明做真实编译验证。本轮正式合入与推送只覆盖 PLAN-011。

## 1. 目标

给定未预知的记录字段集合，编译器按声明顺序读取全部字段，按源记录名、字段名、零起始序号产生新标识符。让下一轮读取上一轮的声明，在同一 Auto 程序中构造、访问并对生成类型执行 CTE。失败时在源输入上给出诊断。

## 2. 架构方案

在语法投影和声明处理阶段实现有界记录变换，普通绑定、类型检查、泛型和标量 CTE 使用现有管线。保留原始输入和中间记录。测试驱动只提供独立样例与预期，不生成待验证的类型。运行时无新反射或 Java 依赖。

## 3. 技术栈

Windows x64、Python 3.14、Rust、RACE 普通单文件 Auto 入口、dev AV worker。无图形、游戏或宿主修改。固定测试工具与开发构建分离。

## 4. 需求分析与背景调查

- Autustry 106043a。[首版对应](../../designs/autustry-game.md#首版对应与后续重构)、[近期顺序](../../roadmaps/autustry.md#近期顺序)、[已交付边界](../../reports/011-cte-boundaries.md)、[字段实验](../../reports/cte-evidence.md)、[现有探针](../../../tests/cte/probe.py)。
- auto-lang 1982bdcfc9 相对 b41693a6f 仅 docs 发生变化。crates/core/src/source/mod.rs 的 meta_intrinsic 仅有计数与存在性查询。source/cst/project.rs 已解析记录标注，source/adapter.rs 负责普通 Auto 编译，ace-source-ast 中保留有序字段与位置。现有 #for 可选择预先写出的声明。单看标量结果不能验收动态生成。
- 先用 011 绑定的独立程序对照新语法，再用新依赖构建。用户允许在隔离目录并行，保留原分组、时限和验收标准。其他语言计划和 auto-ui 在开发，不改主检出或他人产物。

## 5. 详细设计

### 规范增量

- SD-01 · auto-lang 的 docs/specs/ace-migration/m2-metaprogramming.md。为普通单文件 Auto 增加 opt-in 记录标注 #[ct_fields("类型模板", "字段模板", ...)]，每一对模板为一轮。类型标记 {type} 表示当轮输入名，字段可引用 {field}、{index} 和 {type}。保留已解析的字段类型、顺序与只读属性。只生成新的数据记录，不复制方法。AC-01、AC-02。
- SD-02 · 同一规范记录权限与失败语义。要求现有 cte.meta.fields/v1。限定具体记录、合法标识符、非空模板对、有界轮次和总产物，冲突、非法参数和无权请求拒绝。生成后使用既有类型检查，不承诺项目包、所有后端、运行期反射、任意代码执行或开放式宏。AC-02、AC-03。
- SD-03 · docs/designs/autustry-game.md 中代码生成的归属。用实际构造、读取和编译期消费证明可用范围，结合 011 的未覆盖项更新状态，不外推到 AGE。AC-04。

另更新 README、总路线、Java 与 CTE 研究的交叉引用，记录运行入口和复验步骤，保留历史报告时点。

## 6. 测试设计

下列检查初始均待执行。work 负责实现与验证，review 独立核查。新增用例含准备、进程、断言、清理各限 10 秒。单独显式构建工具。既有测试保持原条件。

| ID | 命令与观察点 |
| --- | --- |
| V01 | 核对 git、worker 摘要、既有源码、投影与生成边界。以旧 worker 运行新标注得到拒绝，普通输入为成功对照 |
| V02 | 以 cargo build --offline --locked -p ace-av --bin av-worker 预建。用 python -B tests/cte/records.py --worker PATH --case NAME 执行独立 Auto 输入，验证枚举、换序、增删改名、声明真实可用、不同字段类型、二轮以上、首轮和末轮同时可见、生成类型的标量求值 |
| V03 | 对无权限、错误位置、坏参数、非法命名、重复输出、超限、错误成员或类型、缓存与恢复进行对照。检查诊断阶段、位置、实际消费和旧值不可误用。加入语言仓原生测试 |
| V04 | 用同一候选执行原 21 项 tests/cte/probe.py。核对 cargo t --list 与实际受影响组，使用固定组驱动的 dev/test 准备和运行，保留已有失败、未选与排除，不把选择等同执行 |
| V05 | 对照提交、依赖、文档、相对链接、回执与工作树。独立终审同时绑定两个候选提交 |

## 7. 验收标准

- AC-01 · V01、V02 证明编译器读取字段，在不知道列表的变换规则下，输入变化会改变生成声明和结果。
- AC-02 · V02、V03 验证至少两轮新类型和动态名称，访问中间结果，保留字段语义与来源。真实编译即可消费，无手写目标声明、预生成器或仅模拟输出。
- AC-03 · V03、V04 验证负例、权限、预算、旧用例及受影响语言分组。发现回归时修复重测，保留首轮失败。
- AC-04 · V05 证实文档与实测相符，无越界修改，独立终审通过。

## 8. 执行步骤

Autustry 共享主检出单写计划。专属组 D:/autostack/.wt/autustry-012/，autustry 分支 plan-012-cte-records，auto-lang 分支 autustry-012-cte。日志 D:/autostack/plan-artifacts/plan-012/autustry-cte/。无单独任务登记入口，进度以本文件为准。

- [x] T-01 work · V01 查清基线及原始失败。AC-01。
- [x] T-02 work · 依赖 T-01，补齐通用 auto-lang 声明变换和诊断、原生测试。V02、V03，AC-01 至 AC-03。
- [x] T-03 work · 依赖 T-01、T-02，在 examples/cte 与 tests/cte 增加独立正反例并执行 V02、V03。AC-01 至 AC-03。
- [x] T-04 work · 在候选上执行 V04 回归并记录工具和实际覆盖。AC-03。
- [x] T-05 work · 同步 SD-01 至 SD-03、路线和实测记录，V05，AC-04。
- [x] T-06 review · 独立终审 V01 至 V05、两仓实现和交付范围。
- [x] T-07 merge · 已获授权，合入、报告、归档和清理回执见 §9。

## 9. 复审记录

2026-12-29 · stage: new · PLAN-012 r1 · outcome: pass · next: work。以本计划首次提交的 §1 至 §8 为批准快照。

### 2026-12-29 · stage: work · PLAN-012 r1

批准 3d797d009de04f2ba6b1ab60571432900e9b4cbd。Autustry 候选 fd58c001f22f3f1d7b36b4e35864f4e82c05996e。auto-lang 基线 1982bdcfc9494929f8a15719f7919023f9d80f09，候选 e812b0f32bf853cfad8e2c18517d60a70197bb48。本轮不合入或推送这两个候选。时间为 2026-12-29 +08:00，耗时单位秒。目录及分支见 §8，证据路径相对此计划的日志目录。未改 auto-ui、AGE、WindRest 或 auto-lang 主检出。

#### T-01 · V01 · AC-01

12:41，python -B base.py 对照 b41693a6f 的预建 av-worker.exe，SHA-256 0797d099897ba1d9193d22d5bfba5780e0f74d397eeb9ec1e0a9ad8ca681d92a。与本轮依赖基线差异限 docs。base.log 内 reading 通过，records 拒绝，源字节 78–87 对应 ct_fields，bind/source.attribute-unknown。合计 0.485412，含临时目录清理。基线只能查询数目和存在性，无法按此声明规则产出类型。

#### T-02 · V02、V03 · AC-01 至 AC-03

提交 1ee1394757 加入标注，09d72d3ec6 与 91e3dbc28a 增加测试、类型构造及首轮语言规范。3a6efe7748 修复同名模板。SD-01、SD-02 在 auto-lang docs/specs/ace-migration/m2-metaprogramming.md 新增单文件 Auto 的有界记录生成一节。新标注在普通单文件投影后、标准库分析和标量求值前产生真实声明，不含用户自编过程宏、包或 AGE 后端承诺。模板在投影移除前按声明所属跨度拒绝。每轮只能读取上一轮或初始记录。首个错误会撤销本次所有新增声明。

- 预建命令 cargo build --offline --locked -p ace-av --bin av-worker -j 4。Windows x64、rustc 与 cargo 1.98.0，Python 3.14.2。Cargo.lock 摘要 95D3482696657D4B1765097B9ACDE232ACB82606BAC400C739F704A893D90CF1。目标在专属树 target。使用 dev/test、调试工具及 runtime-dev，无 release。RUSTC_WRAPPER 为空，开发、测试、运行时调试信息为 0。先开增量，缓存约 1661 MiB，D 盘需留出固定组 2 GiB 门槛、归档与工具副本空间。经绝对路径和 wt-guard 核对后仅 cargo clean 此树自产 target，关掉 rustc 增量缓存，后续复用 Cargo 依赖。
- 保留首轮失败。prebuild、prebuild2 错设空字符串的 CARGO_TARGET_DIR，0.139377、0.154334，移除该设置后 prebuild3 成功 97.023183。dev1 23.702730 因旧词法器仅限测试而失败。切换正式 Auto 语法表校验保留字后 dev2 成功 51.575961。dev3 111.547316 绑定 91e3dbc28a，trial 55/55，additional 2/2。
- 调查发现投影移除泛型后，带标注的泛型可误选未标注的同名具体记录。shadow-before 的批量驱动在代码有改动时主动拒绝，因此直接用该旧候选运行新增的 generic-shadow。before.log 错误成功返回 1，修复后 shadow.log 在原 2–11 字节 bind/source.cte.record 拒绝。同一输入摘要 1f22e56036d237e0ee79487e5d3d9d6df1b756afdf63f9899c06e052a119ef95。dev4 显式预建 65.525112，独立保存 checked/av-worker.exe，SHA-256 61c962c3e4f6f284c94cd540cb32502a3d4b4b6bc907057ef026dc453754e5a6。
- oldcond.log、cond.log 对照旧版和 91e3dbc28a。声明级 #if 内的带标注记录均报 text/source.syntax，仅去除标注成功返回 8。该组合留作既有限制，不计入成功用例。

- 首轮原生测试选择器假定只有一个同名程序，因 lib 与 bin 同时存在，在运行前拒绝。改为读取 nextest 归档清单指定的 lib 并比对二进制 SHA-256。nativeC.json 在 3a6efe7748 上运行 7/8，外层共 0.716442。source_budgets_are_inclusive_and_shared_by_annotations 0.08719 报 text/source.unsupported。boundary.log 对照发现第三组的第 33 个字段名 f32 是关键字。1×32 通过，1×33 在解析阶段失败。改为 column32 后，1×33 和 64×32 通过，65×1 与 64×33 均按规则报 source.cte.budget。e812b0f32b 只更正测试前缀及对应源码跨度断言，未改产物或验收规模。fd58c00 同步候选引用。
- dev5 再次显式构建 3.555008，最终 current/av-worker.exe 的 SHA-256 为 a2e02171e83cd87872fa4c933bab355fea59ccd1ca07771b8ca795f581295ea8。运行时和样例内容与上轮一致，结果按新提交独立重测。

#### T-03 · V02、V03 与 T-04 的 V04 独立入口对照

提交 e82143c、9149e88、be4ca3c。先前的 3a6efe7748 与 14458e0 已经通过 58/58，最大 0.453387。只修正原生测试字段名和依赖版本后，13:10:15 起用 python -B run12.py current-run 顺序执行。每例从 Autustry 专属树运行 python -B tests/cte/records.py 或 probe.py --worker <预建程序> --case <表中去掉脚本前缀的名称>。每次请求在独立进程中用 av-worker.exe case-serve。多步例共用该例的临时缓存，校验请求身份、执行和命中次数、普通调用数、错误阶段、代码、位置及返回值。无动态编译测试工具或外部预生成声明。current-run/suite.json 绑定两仓 HEAD 和逐文件摘要，单例日志见 current-run/用例.log。

37/37 记录探针共 43 次请求，累计外层 6.250146，最大 0.397756。21/21 原探针共 28 次请求，累计外层 4.067971，最大 0.356736。表中前三列分别计时，外层另含 Python 启动退出。均未越过 10 秒。拒绝结果为期望诊断，值的连续变化来自同例的不同请求。

| 用例 | 准备 | 请求与断言 | 清理 | 外层 | 实际返回或拒绝 |
| --- | ---: | ---: | ---: | ---: | --- |
| records-sample | 0.034391 | 0.269095 | 0.001099 | 0.331248 | 217 |
| records-three | 0.034906 | 0.064574 | 0.000496 | 0.125293 | 29 |
| records-order | 0.034909 | 0.083733 | 0.001061 | 0.146455 | 20 |
| records-rename | 0.033661 | 0.084742 | 0.001114 | 0.144099 | 20 |
| records-add | 0.034367 | 0.084414 | 0.001197 | 0.144857 | 31 |
| records-remove | 0.033835 | 0.103296 | 0.001886 | 0.163915 | 10 |
| records-changed | 0.035915 | 0.333865 | 0.002261 | 0.397756 | 21 → 20 → 31 → 10 |
| records-new-names | 0.036159 | 0.109151 | 0.002516 | 0.173815 | 217 |
| records-no-meta | 0.041321 | 0.054891 | 0.000212 | 0.126172 | source.cte.meta-capability |
| records-revoked | 0.044624 | 0.283656 | 0.002017 | 0.366029 | 217 → source.cte.meta-capability → 217 |
| records-no-scalar | 0.037497 | 0.091730 | 0.000277 | 0.163726 | source.cte.capability |
| records-recovery | 0.043377 | 0.193631 | 0.001393 | 0.266645 | source.cte.duplicate → 217 |
| records-wrong-type | 0.046047 | 0.119767 | 0.002400 | 0.204523 | source.type-mismatch |
| records-unknown | 0.039944 | 0.127461 | 0.001100 | 0.198937 | source.undefined |
| records-readonly | 0.036160 | 0.067079 | 0.000249 | 0.134420 | source.immutable-field |
| records-eight | 0.037155 | 0.063538 | 0.000157 | 0.135008 | 13 |
| records-plain | 0.050319 | 0.085919 | 0.000241 | 0.172016 | 1 |
| records-nested | 0.037559 | 0.212059 | 0.001378 | 0.286507 | 218 |
| records-empty-input | 0.048151 | 0.094996 | 0.001302 | 0.177706 | 0 |
| records-position | 0.042852 | 0.071682 | 0.000272 | 0.153499 | source.attribute-position |
| records-duplicate-rule | 0.044007 | 0.063118 | 0.000267 | 0.138112 | source.attribute-duplicate |
| records-generic | 0.049738 | 0.062754 | 0.000323 | 0.144260 | source.cte.record |
| records-generic-shadow | 0.038411 | 0.050601 | 0.000269 | 0.123476 | source.cte.record |
| records-alias | 0.048016 | 0.050879 | 0.000150 | 0.129856 | source.cte.duplicate |
| records-type-clash | 0.036830 | 0.057760 | 0.000150 | 0.120117 | source.cte.duplicate |
| records-late-clash | 0.033653 | 0.054376 | 0.000291 | 0.121503 | source.cte.duplicate |
| records-field-clash | 0.037181 | 0.074524 | 0.000216 | 0.146602 | source.cte.duplicate |
| records-odd | 0.035115 | 0.054768 | 0.000228 | 0.125966 | source.attribute-argument |
| records-named | 0.039886 | 0.081198 | 0.000156 | 0.153036 | source.attribute-argument |
| records-non-string | 0.037538 | 0.059051 | 0.000234 | 0.128794 | source.attribute-argument |
| records-empty | 0.039678 | 0.069812 | 0.000226 | 0.135249 | source.cte.name |
| records-empty-record | 0.035542 | 0.051159 | 0.000247 | 0.114137 | source.cte.name |
| records-bad-tag | 0.038290 | 0.054265 | 0.000142 | 0.120080 | source.cte.name |
| records-keyword | 0.035548 | 0.053854 | 0.000300 | 0.126276 | source.cte.name |
| records-invalid | 0.041355 | 0.058160 | 0.000234 | 0.131220 | source.cte.name |
| records-long | 0.043655 | 0.058646 | 0.000234 | 0.131861 | source.cte.budget |
| records-too-many | 0.045917 | 0.071013 | 0.000236 | 0.146976 | source.cte.budget |
| probe-reading | 0.039773 | 0.124754 | 0.002103 | 0.192516 | 121 |
| probe-alternate | 0.046204 | 0.116989 | 0.002335 | 0.194134 | 210 |
| probe-rename | 0.035286 | 0.124063 | 0.001943 | 0.189922 | 120 |
| probe-add-field | 0.042786 | 0.109895 | 0.001792 | 0.183535 | 131 |
| probe-unselected | 0.050220 | 0.091641 | 0.002336 | 0.174775 | 121 |
| probe-runtime | 0.041636 | 0.071596 | 0.000222 | 0.138936 | 121 |
| probe-warm | 0.041111 | 0.163763 | 0.001119 | 0.231332 | 121 → 121 |
| probe-changed | 0.038158 | 0.289418 | 0.001809 | 0.356736 | 121 → 120 → 131 |
| probe-generic | 0.037960 | 0.124638 | 0.001726 | 0.188512 | 1021 |
| probe-generic-warm | 0.036400 | 0.187591 | 0.002922 | 0.255548 | 1021 → 1021 |
| probe-generic-rename | 0.040119 | 0.106858 | 0.001144 | 0.172269 | 1020 |
| probe-functions | 0.040219 | 0.080167 | 0.000241 | 0.152464 | 37 |
| probe-missing | 0.041445 | 0.073298 | 0.000207 | 0.143707 | source.undefined |
| probe-duplicate | 0.037866 | 0.054328 | 0.000278 | 0.117613 | source.duplicate |
| probe-no-meta | 0.045482 | 0.096211 | 0.000651 | 0.170782 | source.cte.meta-capability |
| probe-no-scalar | 0.041672 | 0.066731 | 0.000230 | 0.133910 | source.cte.capability |
| probe-unknown-type | 0.053991 | 0.110564 | 0.001204 | 0.188943 | cte.meta/unknown-type |
| probe-bad-result | 0.036299 | 0.098892 | 0.001671 | 0.162391 | source.type-mismatch |
| probe-recovery | 0.040695 | 0.187608 | 0.002402 | 0.257434 | source.type-mismatch → 121 |
| probe-revoked | 0.038324 | 0.239867 | 0.001059 | 0.306588 | 121 → source.cte.meta-capability → 121 |
| probe-local-query | 0.035736 | 0.093005 | 0.001358 | 0.155923 | 102 |

#### T-04 · V04 固定组

全程按既有许可隔离并行，无额外排队等待。occ-*.json 在预建、独立探针和统一运行前记录机器级占用，存在其他任务的 cargo、rustc 和 Python。复用固定组默认过滤与原生条件，未发起周期性全仓或图形验证。工作树内 cargo t 包装器单独开发构建 0.407831。cargo t --list 0.346491 与 cargo t ace-source ace-comptime --select-only 0.346553 和先前直接调用 scripts/fixed-tests.py 的输出逐字节一致。wrapper.json 记录对照，筛选未计为执行。

- 旧版本 prepare 在同名模板缺陷出现后主动结束专属旧归档，266.630198，日志记录子进程清理完成、无剩余。修复后的 prepareB 共 673.262656，因原生测试输入问题仅用作调查，未计为固定组通过。D 盘紧张时仅对本工作树 426 个已写完的 rlib、rmeta 做 NTFS 透明压缩，耗时 23.521098，未更改编译参数、测试或其他目录。
- 最终命令 python -B scripts/fixed-tests.py ace-source ace-comptime --prepare-only --debug-tools --out <日志>/prepC，外层 84.110043，驱动准备 83.725。13 项工具。随后同脚本与分组 --run-prepared <日志>/prepC/prepared.json --out <日志>/runC --timings，外层 29.433007，驱动 28.609。prepC/prepared.json 的 SHA-256 为 855c421c595cac628caf7bfdf7626eacc9f17571ff10820f06eb0c85d91e6605，runC/results.json 为 57027cc001513440931bdca0b945d3a520c1fa6758e75ea18a1f7037f173e6e5，current-run/suite.json 为 2a017ce5c11133200e5626538d21d1968570978f7372d18dc22c7860fd54fab1。准备与执行源码身份相同，debug_tools、两组子项校验和 gate_passed 均为真，选中未运行 0，错误 0。
- ace-source 1465/1465，含新增 8 项，组耗时 11.174431，归档发现 0.561，执行 10.588。原有忽略项 run_exe_60s_deadline_bounds_descendant_pipe_hold 未运行。
- ace-comptime 142/142，组耗时 17.403689，归档发现 1.725，执行 15.663。驱动记两个既有忽略项 resources_revision_cost_probe、resources_short_cost_probe。nextest 原始汇总另按组过滤口径记 19 skipped。未选、忽略与未运行均不计入 1607。组别的环境准备与清理计入组总时长，不另行估算。
- 13:11:24 通过 python -B native.py nativeFinal 从 prepC 第一个归档清单解析 ace-core 的 lib，核验实际程序摘要 60d614965939c404ce412ef60f454b5f102bde059f36257c68e9aea702aab1a4。逐个 --exact source::record_expansion::tests::<名称> --nocapture，含归档清单、摘要、列表与八次进程共 0.526774。下表为每次子进程从创建至退出。与固定组中的八例相同，不重复计数。

| 原生测试 | 外层秒 | 结果 |
| --- | ---: | --- |
| a_late_collision_with_a_source_type_rolls_back_all_annotations | 0.043520 | 通过 |
| a_request_without_meta_capability_is_rejected_at_the_source | 0.044828 | 通过 |
| annotations_in_one_unit_keep_their_own_templates_and_fields | 0.043852 | 通过 |
| each_round_reads_the_previous_record_in_declaration_order | 0.043949 | 通过 |
| ordinary_records_do_not_need_capabilities_or_generate_items | 0.042987 | 通过 |
| program_only_bridge_cannot_silently_drop_a_request | 0.043369 | 通过 |
| reserves_names_removed_by_projection | 0.043645 | 通过 |
| source_budgets_are_inclusive_and_shared_by_annotations | 0.067149 | 通过 |

#### T-05 · V05 · AC-04

SD-03 在 docs/designs/autustry-game.md 首版对应章节说明代码归属，14458e0、fd58c00 对照 README、路线、两份历史研究、当前报告及样例命令。无 specs.json 写入。用 python -B validate.py 核对候选、批准的语义文本、改动范围、git diff --check 及 git merge-tree --write-tree 后的预览。verifyC.log 计 0.878571。预览 a29c977d37728bd22276a3dea8e4b364ca4b1564 的 42 份 Markdown、405 条相对链接及 30 个 Python 文件均通过。未执行实际合入。AC-01 至 AC-03 的实施证据齐备，AC-04 待独立终审裁定。

stage: work · outcome: execution_done · next: review。T-06、T-07 待执行。

### 2026-12-29 · stage: review · PLAN-012 r1

review_scope: final · outcome: pass · next: merge。批准 3d797d009de04f2ba6b1ab60571432900e9b4cbd，执行交接 1e3ed0934f1d31e2291790bac62057da91abfcce。独立终审见 plan-012-cte-records 分支 docs/reviews/012-cte-records.md，仅复审文档提交 fec4c6dd38d4a931ea32e1ef8ec7ada65e63f0eb。冻结的实现为 Autustry fd58c001f22f3f1d7b36b4e35864f4e82c05996e 与 auto-lang e812b0f32bf853cfad8e2c18517d60a70197bb48。AC-01 至 AC-04 通过。SD-01、SD-02 归 auto-lang，SD-03 及上层路线归 Autustry。保留单文件、有限模板和分阶段验证范围。

正式合入前应核对两仓基线、编译器依赖与固定组覆盖，按真实入口处理新冲突和复测。此轮交付授权限 PLAN-011。PLAN-012 进入 reviewed，T-07 待后续合入、交付和归档。

### 2026-12-29 · stage: merge · PLAN-012 r1

用户授权正式合入两仓。prepared · 核对批准 3d797d0、独立复审 fec4c6d 及依赖 e812b0f32b。合入前预览检查 0.681550 秒。原固定组在未改变的 auto-lang 提交、工具、依赖和配置上完成。重读 runC/results.json 的 1607 个实际事件、子项和原生 8 例，排除项见 T-04。单文件探针在变基后以原 worker 再跑 58/58，合计 10.607714 秒，最大单项 0.576613 秒，摘要及输入一致。

landed · auto-lang master 1982bdcfc9 → e812b0f32bf853cfad8e2c18517d60a70197bb48。Autustry main ee029d0 → 3bfbe39a19ce7e969d9bbc926eacbae98d46d7ca。两仓均为快进。range-diff 六项等价，e82143c → b377443，9149e88 → 381d4a9，be4ca3c → 9f14d95，14458e0 → cea96a8，fd58c00 → 61d5f42，fec4c6d → 3bfbe39。落地树与审核预览 401d8b1c56e433fa85bc1e11b29e18f1f9e03b0c 完全相同。auto-lang 主检出 rust/ 原有三文件摘要未变。

canonical_verified · auto-lang 规范与展开实现 Git blob 前缀分别为 072dc47afa16、d86ad2be1ca1。Autustry 设计、路线、测试分别为 5df276321217、8f3f39b07f26、3c41da20a241。archived · 7/7，详见[交付报告](../../reports/012-cte-records.md)和[终审](../../reviews/012-cte-records.md)。

cleaned · 归档提交 3e7b206。44 份 Markdown、417 条链接和 30 个 Python 文件通过。两棵树经位置、祖先、状态和 wt-guard 复查后连同已合入分支移除，用时 3.338842 秒。空分组和本计划登记的 444 个临时文件已清理，登记表已更新。auto-lang 自 d8acc90657 后无新增整十计划或已验收里程碑，不触发周期批次。

## 10. 待澄清事项

无阻断。更广的通用宏与其他后端另行验证。
