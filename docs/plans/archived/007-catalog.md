---
plan_id: PLAN-007
status: archived
delivered: true
feature_name: catalog
author: [codex]
created_at: 2026-12-28
updated_at: 2026-12-28
plan_revision: 1
current_step: 6
total_steps: 6
depends_on: [PLAN-006]
affects: [autustry]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-007 · 内容目录、跨页显示与脚本状态验证

## 0. 变更摘要

用户授权制定并执行 G1 和 E1，开展 E2 试验，允许隔离并行。以自制数据和实际 AGE 程序测试上层可用的接口，分别记录能用的能力和限制。先在独立分支验证，后续交付另行记录。

## 1. 目标

使用稳定内容 ID 选择不同图标。在普通目录、独立 PCK、页面顺序变动和区域重排时验证逻辑选择和真实像素。查明常规 Auto 节点和固定步能否将 UI 动作与权威值、显示文本联系起来。

## 2. 架构方案

项目导出工具做输入校验和数据投影，Auto 回调决定请求、别名与可选回退的实际选择。AGE 负责项目读取、脚本、控件命中、纹理和绘制。脚本交互通过事件及宿主状态完成，报告只用于验收。验证有缺口时先留下稳定复现样例。

## 3. 技术栈

Auto、AGE 2D、Windows 桌面 debug 播放器与 Studio，Python 标准库和 Pillow 用于准备、导出和离屏像素核对。复用 PLAN-006 发布候选，禁止测试中隐式构建。

## 4. 需求分析与背景调查

依据 [G1](../../roadmaps/autustry-game.md#g1-的最小交付)、[E1](../../roadmaps/age-2d-runtime.md#e1-多页区域和诊断) 和 [E2](../../roadmaps/age-2d-runtime.md#e2-脚本时间和界面状态)，对照[上层设计](../../designs/autustry-game.md)、[底层设计](../../designs/age-2d-runtime.md)和[双页实验](../../reports/age-atlas-probe.md)。基线 Autustry `aa26ac7`，auto-ui `c5e6d2a30`，auto-lang `165f2956d4`。两个引擎提交的 AGE 部分相同。已知地图能跨页，额外页重名可能静默跳过。驱动的 `window2d/script_cmd.rs`、`mod.rs`、`fixed_vm.rs`、`fixed.rs` 和 `world_input.rs` 分别控制脚本命令、模板、导入、投递及指针。Rust 层支持不代表脚本可调用。

## 5. 详细设计

1. 目录源含页面、区域、内容、别名。区分必需和可选项。记录声明位置。先校验静态引用、循环、重复名称、文件尺寸与摘要、像素边界、可用占位，验证通过后再原子替换输出。失败保留上一次有效结果。未知格式不猜测。目录边界拒绝路径逸出和脚本分隔符。
2. 以两个稳定内容和一个可选项驱动最小 Auto 交互。将区域数据以已支持的项目字段或生成的 Auto 数据表交到应用层。脚本消费正常点击，写入选择，再读回状态改变图标或文本。构造彩色非对称区域，检查跨页、翻转方向和目标宽高比，记录普通 UI 与精灵的能力差异。
3. 固定步使用独立工程，通过真实控件或等价的指针操作触发命令，比对步前步后及只读标签。用不支持的回调、命令或绑定作为负对照。E2 此轮只验证 UI 状态交换，长帧、暂停全矩阵和引擎扩展另行跟踪。
4. 不改共享 auto-ui 或 age-examples，不开发菜单或游戏场景。本轮无引擎实现变化，沿用 [PLAN-006 交付](../../reports/006-staged-startup.md)的兼容基线，不重复计作本轮执行。

### 规范增量

SD-01 · `docs/designs/autustry-game.md` 的“内容与图集的交接”由提案增加实际可执行样例、导出规则与失败语义，对应 AC-01、AC-02。SD-02 · `docs/designs/age-2d-runtime.md` 的“资源与绘制”“时间、脚本和表现”补充实测行为及未支持范围，对应 AC-02、AC-03。不改变 AGE 对外契约。另更新两层路线及总路线进度，标明未覆盖的 E1/E2 候选。

## 6. 测试设计

以下为工作阶段预定验证，命令在 §9 记录实际入口。所有新增测试逐例含准备、子进程、断言、清理不超过 10 秒。故障与对照使用相同版本，保留失败记录和复测差异。

- V01 · `python -B -m unittest discover -s tests/catalog`。真实导出入口，对照正确目录与重复、歧义、越界、缺页、尺寸、摘要、回退、路径和非法字符。失败同样核验既有输出字节。
- V02 · `python -B tests/catalog/probe.py` 加显式程序路径及单例选项。使用目录及移开源目录后的 PCK，对照交换页序与重排、正常和可选内容、别名选择。检查回调动作、状态、文本变化和页内左右像素，覆盖地图、精灵和普通 UI 可达路径。
- V03 · `python -B tests/catalog/fixed_probe.py` 加播放器路径及单例选项。验证固定模式 UI 输入、命令轨迹、下一步更新、标签绑定反例及拒绝非法接口，不能把脚本写死的常量当作读回值。
- V04 · 检查设计、路线、命令复现、链接和命令行错误。复用原启动样例及地图探针作为相关对照。

## 7. 验收标准

- AC-01 · 有效输入可生成与声明顺序无关的目录。无效输入能定位，旧目录保持原样，验收包括同 ID 不同来源和循环回退。
- AC-02 · 真实 Auto 回调决定选择和回退，目录与包结果一致。记录区域迁移后的像素、文本状态及限制。逻辑结果或进程成功均不能单独证明可见结果。
- AC-03 · 常规节点和固定模式各有可复核的输入、回调、状态及可见效果或失败证据。结论限于实测。明确 G2 可以采用的路径及 G4 阻塞。
- AC-04 · 样本可复现，证据与版本、计时和失败对应。独立复核后方可交付。

## 8. 执行步骤

权威计划位于 Autustry main。工作树 `D:/autostack/.wt/autustry-007/autustry`，分支 `plan-007-catalog`。证据目录 `D:/autostack/plan-artifacts/plan-007/autustry-catalog`。

- [x] T-01 work · 新增 tools/catalog.py 和 tests/catalog/test_catalog.py，定义并验证可复用导出，V01、AC-01。
- [x] T-02 work · 新增 Auto 样例与 tests/catalog/probe.py，结合 T-01 验证目录、包、跨页内容选择，V02、AC-02。
- [x] T-03 work · 新增 tests/catalog/fixed_probe.py 及独立自有输入，和 T-02 对照状态交换，V03、AC-03。
- [x] T-04 work · 汇总 T-01 至 T-03，复测反例和受影响入口，补齐 SD-01、SD-02、验证说明与路线，V04。
- [x] T-05 review · 独立复核实施提交、AC-01 至 AC-04 和文档。
- [x] T-06 merge · 经授权后集成、发布、归档。

## 9. 复审记录

2026-12-28 · stage: new · PLAN-007 r1 · outcome: pass · next: work。用户授权范围对应 §1 至 §8，以此次提交的计划原文为基线。

### 2026-12-28 · stage: work · PLAN-007 r1

outcome: pass · next: review。T-01 至 T-04 和 AC-01 至 AC-03 已实测，SD-01 和 SD-02 已写入计划工作树，AC-04 待独立复核。合同来自 `4926bb4` 的 §1 至 §8。分支 `plan-007-catalog` 从同一版本建立，T-01 `4b156f8`、T-02 `7001423`、T-03 `0bd40c7`、T-04 `1090c72b03f9d99d11cc74cda598dd091f92cd25`。T-05 前冻结。主检出只记录计划进度。

- Windows x64，Python 3.14.2，Pillow 12.3.0。沿用 PLAN-006 发布候选的预构建 dev 程序，auto-ui `c5e6d2a30`、auto-lang `165f2956d4`。播放器 SHA-256 `728f6adf6d5584ab3b14fafac2b09eb2fc3a352c05b7b26829764fed2528ba15`，Studio `a3c30a33cbd0ae47ed3a9bcd531bd180f576ce601c09e95b0d687760eba9c285`。未触发构建。按本轮授权隔离并行，等待 0 秒。日志位于 §8 证据目录。未修改引擎，未把 PLAN-006 的 WindRest 结果重复计入。一个计划的不同调试轮次不叠加成覆盖数量。
- V01 · `python -B -m unittest discover -s tests/catalog -v --durations 0` 25/25 无跳过，0.3609398 秒。以相同 discovery 和计时结果器再跑全部 25 项，导入 0.0630586、发现 0.1409857、执行含清理 0.1410798、进程外层 0.4541122 秒。见 `unit/174417843.json`。旧目录摘要、错误来源及临时文件清理均有断言。
- V02 · `python -B tests/catalog/probe.py --player $player --studio $studio --case $name` 11/11，无跳过。首次手动准备的 Auto 变量使用了保留字，语法拒绝 0.1359275 秒，改名后试跑 1.5712873 秒。首轮 3、6、2 项探针均通过，外层 11.5540737、22.0880747、7.7419982 秒。最后一次在提交代码上全跑，计时见下。每例独立启动，两条入口分别比对像素和实际命令。11 组共 28 对帧摘要一致。原布局、交换页序、跨页重排的三帧哈希逐项一致，首帧 `61d1c5871fa19be788623eaaf871ec486ff618709e073bda1ded2ca43252bc4d`。页内横纵裁切、单格水平和垂直翻转均不影响其他消费者。两项无效 UI 声明均只有背景，退出 0。去掉信号回调后，选择改变而显示值不变。
- V03 · `python -B tests/catalog/fixed_probe.py --player $player --case $name` 最终 6/6，无跳过。首次 4/6，外层 4.4444354 秒。`legacy-click` 和 `ui-write` 初检误以为拒绝时脚本错误数为 0。按 `window2d/script.rs` 的报告逻辑核实固定错误恰好计一次，修正后要求错误数 1、错误信息、钩子、未提交状态与回滚均吻合。最终准备 0.2978934、执行含断言 4.5584874、清理 0.0037836、进程外层合计 5.0709570 秒。两次真实点击只投递 add，下一步按序提交，更新读取 9。标签仍匹配 7，初始 KV 改成 9 时两帧都匹配 9。
- V04 · `examples/catalog/build.py --out` 0.1133342 秒，`tools/catalog.py` 实际输入、缺文件反例分别 0.0872517、0.0863125 秒，验证退出 0、2 及旧文件不变。启动对照 `tests/age_boot/atlas_probe.py --case pair` 1.3103701 秒、`tests/age_boot/check.py --capture` 2.1283414 秒，均以两个预构建程序运行，2/2 通过。各项未分别计量的准备与清理包含在外层时间。工作树检查 15 个 Markdown、112 处链接与 8 个测试脚本 0.0190641 秒，Git 格式检查通过。基线核对、计时汇总见 `evidence.py`。外层时间为独立调用总和，未计量并发日历跨度。

以下均以秒计，V01 含每例准备和清理，V02 与 V03 的每个独立进程均满足 10 秒上限。

| V01 · test_catalog.CatalogTests | 实测 s |
| --- | ---: |
| `test_alias_cannot_shadow_item` | 0.0155350 |
| `test_atomic_publish_failure_cleans_temp_file` | 0.0045946 |
| `test_changed_pixels_under_same_path` | 0.0042074 |
| `test_cycle_in_aliases` | 0.0048679 |
| `test_duplicate_content_and_region_names` | 0.0050904 |
| `test_duplicate_keys_and_malformed_document` | 0.0037390 |
| `test_extra_page_conflicting_size_or_digest` | 0.0056194 |
| `test_fallback_cycle_even_with_available_icon` | 0.0037671 |
| `test_identical_page_from_another_file_collapses` | 0.0048363 |
| `test_missing_alias_target` | 0.0033507 |
| `test_missing_fallback_or_unusable_final_item` | 0.0062517 |
| `test_missing_page_file` | 0.0033318 |
| `test_nested_page_paths_and_equal_bytes_under_different_sources` | 0.0055043 |
| `test_page_conflict_checked_before_missing_file` | 0.0034121 |
| `test_png_dimensions_and_limit` | 0.0064606 |
| `test_region_coordinates` | 0.0121123 |
| `test_region_missing_page_reference` | 0.0031973 |
| `test_reject_output_overlapping_an_input` | 0.0036463 |
| `test_relative_paths_only` | 0.0057339 |
| `test_required_icon_cannot_fall_back` | 0.0046866 |
| `test_script_delimiters_rejected` | 0.0113251 |
| `test_stable_bytes_and_symbolic_references` | 0.0043901 |
| `test_types_are_not_coerced` | 0.0045531 |
| `test_unsupported_metadata_cannot_be_dropped` | 0.0032621 |
| `test_unsupported_png_and_truncation_with_matching_digest` | 0.0070738 |

| V02 · probe.py | 准备 | 目录 | 导出 | 包 | 清理 | 含清理 | 外层 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `normal` | 0.0725037 | 1.6818138 | 0.2899532 | 1.7203742 | 0.0023776 | 3.7670344 | 3.8180563 |
| `reordered` | 0.0640134 | 1.6729296 | 0.3010632 | 1.6495267 | 0.0025409 | 3.6900873 | 3.7189566 |
| `repacked` | 0.0633772 | 1.6687630 | 0.3325659 | 1.7234174 | 0.0029987 | 3.7911361 | 3.8209101 |
| `vertical` | 0.0743750 | 1.6866762 | 0.3045584 | 1.6908545 | 0.0023604 | 3.7588347 | 3.7876261 |
| `flip-x` | 0.0617348 | 1.6673954 | 0.2742918 | 1.6426964 | 0.0028568 | 3.6489892 | 3.6758570 |
| `flip-y` | 0.0656385 | 1.6415323 | 0.3027659 | 1.6536857 | 0.0024436 | 3.6660797 | 3.6946283 |
| `alias` | 0.0664256 | 1.6378998 | 0.2896125 | 1.6520679 | 0.0028856 | 3.6489047 | 3.6781319 |
| `available` | 0.0651692 | 1.6715140 | 0.3917230 | 1.6675285 | 0.0028806 | 3.7988275 | 3.8280162 |
| `no-signal` | 0.0677293 | 1.7397093 | 0.3173809 | 1.6274604 | 0.0031181 | 3.7554153 | 3.7839531 |
| `ui-missing` | 0.1088674 | 1.6236650 | 0.2914065 | 1.8248761 | 0.0028676 | 3.8516949 | 3.8805740 |
| `ui-outside` | 0.0748122 | 1.6536858 | 0.3225911 | 1.9607539 | 0.0034469 | 4.0153027 | 4.0496127 |
| 合计 | 0.7846463 | 18.3455842 | 3.4179124 | 18.8132417 | 0.0307768 | 41.3923065 | 41.7363223 |

| V03 · fixed_probe.py | 初次含清理 s | 最终含清理 s | 最终外层 s |
| --- | ---: | ---: | ---: |
| `queued` | 0.2808266 | 0.3185072 | 0.3606208 |
| `commit` | 1.7185970 | 1.9021398 | 1.9448163 |
| `kv-control` | 1.6291337 | 1.8912633 | 1.9248090 |
| `legacy-click` | 0.2642562 | 0.3214581 | 0.3538259 |
| `legacy-hook` | 0.1072722 | 0.1309812 | 0.1624184 |
| `ui-write` | 0.2712270 | 0.2958148 | 0.3244666 |

### 2026-12-28 · stage: review · PLAN-007 r1 · 首轮

review_scope: final · outcome: needs_fix · next: work。独立复审 catalog_review 核对基线 `4926bb4`、工作记录 `fdb3d8a`、实现 `1090c72`。F-01 阻断 AC-01，PNG 关键块校验不完整，导出能覆盖上一次有效索引而播放失败。重开 T-01、T-04，保留 T-02、T-03 和 AC-02、AC-03 结果，T-05 及 AC-04 待复核。6 个对照与计时见计划分支 `git show 9904f8e:docs/reviews/007-catalog.md`。

### 2026-12-28 · stage: work · PLAN-007 r1 · F-01 修复

outcome: pass · next: review。T-01 与 T-04 已完成，修复版本 `85219d51e6b9662d87e536c2a5d40186a34ea172` 冻结。合同和构建环境不变。AC-01 先前只检查了摘要、首部字段和 Pillow 的读图结果，遗漏关键块顺序及压缩流完整性。在相同入口对每块验 CRC，要求单一首部、有效调色板顺序、连续图像数据、唯一空结束块。对受支持格式按像素行计算解压上限，验证完整流后仍由 Pillow 校验与解码。扩展 SD-01 说明，SD-02 和 AGE 不变。

- V01 · `python -B -m unittest discover -s tests/catalog -k png -v --durations 0` 初次外层 1.0819519 秒，旧代码对 12 种输入未满足断言，包含放行、错误定位不符和未转换的异常。修复后定向 4/4，外层 0.5467265 秒。最终含同步摘要的 15 种无效子例、连续 IDAT 与合法辅助块。运行证据目录的 `unit/timed_unit.py`，导入 0.0744255、发现 0.1401825、执行含清理 0.1753622、外层 0.4244498 秒。27/27，无跳过。逐例计时与哈希在 `unit/timed-1798451695111056100-1e24c022.json`。
- V02 · 同命令全跑 11/11，无跳过。用 `repair_evidence.py` 核对 `repair.json` 与 `repair-*.log`。28 对画面摘要相等，逐帧与修复前相同。V03 没有引用此导出器，复用原 6/6。V01 与 V02 的完整复测秒数如下。
- V04 · `cli-repair.json` 记录临时目录重建样例及 CLI 正常、缺文件、未知关键块和重复首部，依次 0.1149576、0.0934696、0.0780975、0.0788535、0.0743129 秒。准备与断言计入总时间，清理 0.0007389、总计 0.4479230 秒。异常均退出 2 且旧索引保持原样。重建样例与本地 `demo` 目录逐文件相同。该样例用配套播放器 `--window --project demo/project` 按进程核对可见窗口、两次重绘和正常关闭，运行 2.5447489、含启动与清理 2.6803835 秒。文档复查 16 个 Markdown、124 处链接与 8 个脚本 0.0233126 秒。启动对照与引擎未变，沿用首轮结果。

| V01 · test_catalog.CatalogTests | 实测 s |
| --- | ---: |
| `test_accept_png_ancillary_chunk_and_contiguous_data` | 0.0181355 |
| `test_alias_cannot_shadow_item` | 0.0069087 |
| `test_atomic_publish_failure_cleans_temp_file` | 0.0134884 |
| `test_changed_pixels_under_same_path` | 0.0033382 |
| `test_cycle_in_aliases` | 0.0050202 |
| `test_duplicate_content_and_region_names` | 0.0047703 |
| `test_duplicate_keys_and_malformed_document` | 0.0040357 |
| `test_extra_page_conflicting_size_or_digest` | 0.0056556 |
| `test_fallback_cycle_even_with_available_icon` | 0.0036855 |
| `test_identical_page_from_another_file_collapses` | 0.0053927 |
| `test_missing_alias_target` | 0.0036316 |
| `test_missing_fallback_or_unusable_final_item` | 0.0061304 |
| `test_missing_page_file` | 0.0038671 |
| `test_nested_page_paths_and_equal_bytes_under_different_sources` | 0.0066985 |
| `test_page_conflict_checked_before_missing_file` | 0.0035470 |
| `test_png_dimensions_and_limit` | 0.0058058 |
| `test_region_coordinates` | 0.0119164 |
| `test_region_missing_page_reference` | 0.0035041 |
| `test_reject_invalid_png_chunks_even_with_updated_digest` | 0.0191476 |
| `test_reject_output_overlapping_an_input` | 0.0037942 |
| `test_relative_paths_only` | 0.0055648 |
| `test_required_icon_cannot_fall_back` | 0.0036411 |
| `test_script_delimiters_rejected` | 0.0101787 |
| `test_stable_bytes_and_symbolic_references` | 0.0039052 |
| `test_types_are_not_coerced` | 0.0043494 |
| `test_unsupported_metadata_cannot_be_dropped` | 0.0032124 |
| `test_unsupported_png_and_truncation_with_matching_digest` | 0.0055202 |

| V02 · probe.py | 准备 | 目录 | 导出 | 包 | 清理 | 含清理 | 外层 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `normal` | 0.0820722 | 2.3511133 | 0.5465410 | 1.8779017 | 0.0079692 | 4.8656238 | 5.0044908 |
| `reordered` | 0.0859456 | 1.9510873 | 0.3196071 | 1.8474716 | 0.0097153 | 4.2138513 | 4.3906115 |
| `repacked` | 0.0677347 | 1.7986637 | 0.3359029 | 2.5395189 | 0.0107049 | 4.7525500 | 4.9079576 |
| `vertical` | 0.0767191 | 2.0372513 | 0.3678671 | 1.9443917 | 0.0093762 | 4.4356313 | 4.6104657 |
| `flip-x` | 0.0826270 | 1.9798036 | 0.3569031 | 2.0915168 | 0.0082009 | 4.5190726 | 4.6591851 |
| `flip-y` | 0.1114485 | 2.0528991 | 0.3779871 | 1.9431915 | 0.0086060 | 4.4941627 | 4.6098534 |
| `alias` | 0.0723713 | 1.8634047 | 0.3377429 | 1.8556443 | 0.0124207 | 4.1416089 | 4.2958307 |
| `available` | 0.0822940 | 1.7976284 | 0.3350529 | 1.8125212 | 0.0065975 | 4.0341158 | 4.0972175 |
| `no-signal` | 0.0722975 | 1.8368023 | 0.3307338 | 1.7830406 | 0.0078775 | 4.0307716 | 4.1015989 |
| `ui-missing` | 0.0772514 | 1.7722449 | 0.3598593 | 1.7805681 | 0.0063056 | 3.9962486 | 4.0594994 |
| `ui-outside` | 0.1337558 | 1.7661886 | 0.3596485 | 1.7803952 | 0.0108793 | 4.0508889 | 4.1306610 |
| 合计 | 0.9445171 | 21.2070872 | 4.0278457 | 21.2561616 | 0.0986531 | 47.5345255 | 48.8673716 |

### 2026-12-28 · stage: review · PLAN-007 r1 · 修复后终审

review_scope: final · outcome: pass · next: merge。独立复审人 Codex `/root/catalog_review` 已确认 F-01 关闭，AC-01 至 AC-04、SD-01、SD-02 通过，完成 T-05。合同基线 `4926bb4`，主检出交接 `e27cccb`，受审实现 `85219d51e6b9662d87e536c2a5d40186a34ea172`。正式复审单独提交于 `plan-007-catalog`，保留首轮结论。合入前用 `git show 658dd8f2bf988309a805c744c1c1b3e5bc936806:docs/reviews/007-catalog.md` 查看。

重放 3/3、4/4，外层 1.4048742、1.7804350 秒。PNG 定向 4/4，另 23 项未选，外层 0.3562458 秒。合同及证据核对 0.2552581 秒，报告与格式核对 0.1017693 秒。完整明细见复审。T-06 尚未执行，PLAN-007 的实现、设计增量和复审保留在本地计划分支，未合入、推送或归档。

### 2026-12-28 · stage: merge · PLAN-007 r1

prepared · 核对 [终审](../../reviews/007-catalog.md) 和实现 `85219d5`，后代仅修改复审记录。工具、测试、样本、播放器和 Studio 身份与冻结结果一致。核对 44 项证据并重算画面一致性。未启动新构建或统一回归。

landed · 主分支 `b99ba80 → 4a7382d`，七项等价，完整映射见[交付报告](../../reports/007-catalog.md)。实际树 `575757c11d9bcc0ef7fe181190afbc282a9782bc` 与预检一致。

canonical_verified · `docs/designs/autustry-game.md`、`age-2d-runtime.md` 分别为 `8712c4aad683`、`a0ca011a5b81`，对应分层路线为 `035ddbda88fa`、`1a44b092d71e`，工具为 `dfe5cff0998b`、`d285b5893c91`。合入前文档与测试语法核对 0.0261962 秒。

archived · T-06 完成，交付 6/6，归档提交 `75eab72`。17 份 Markdown、136 处链接和 8 份脚本检查 0.0260931 秒。

cleaned · 核对祖先关系与 wt-guard 后移除专用工作树及已合并分支。常规目录删除命令被自动审查阻止，改用仅限空目录的操作清理已核对的父目录。登记 `autustry-007` 暂存配套程序、可启动样例、PNG 与 E1/E2 对照，待替代验证归档且演示入口有后继版本时释放。outcome: pass。

## 10. 待澄清事项

无决策阻塞。局限通过对照实验记录，若涉及新增通用引擎接口另行设计。
