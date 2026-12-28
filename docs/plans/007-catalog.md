---
plan_id: PLAN-007
status: executing
delivered: false
feature_name: catalog
author: [codex]
created_at: 2026-12-28
updated_at: 2026-12-28
plan_revision: 1
current_step: 0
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

依据 [G1](../roadmaps/autustry-game.md#g1-的最小交付)、[E1](../roadmaps/age-2d-runtime.md#e1-多页区域和诊断) 和 [E2](../roadmaps/age-2d-runtime.md#e2-脚本时间和界面状态)，对照[上层设计](../designs/autustry-game.md)、[底层设计](../designs/age-2d-runtime.md)和[双页实验](../reports/age-atlas-probe.md)。基线 Autustry `aa26ac7`，auto-ui `c5e6d2a30`，auto-lang `165f2956d4`。两个引擎提交的 AGE 部分相同。已知地图能跨页，额外页重名可能静默跳过。驱动的 `window2d/script_cmd.rs`、`mod.rs`、`fixed_vm.rs`、`fixed.rs` 和 `world_input.rs` 分别控制脚本命令、模板、导入、投递及指针。Rust 层支持不代表脚本可调用。

## 5. 详细设计

1. 目录源含页面、区域、内容、别名。区分必需和可选项。记录声明位置。先校验静态引用、循环、重复名称、文件尺寸与摘要、像素边界、可用占位，验证通过后再原子替换输出。失败保留上一次有效结果。未知格式不猜测。目录边界拒绝路径逸出和脚本分隔符。
2. 以两个稳定内容和一个可选项驱动最小 Auto 交互。将区域数据以已支持的项目字段或生成的 Auto 数据表交到应用层。脚本消费正常点击，写入选择，再读回状态改变图标或文本。构造彩色非对称区域，检查跨页、翻转方向和目标宽高比，记录普通 UI 与精灵的能力差异。
3. 固定步使用独立工程，通过真实控件或等价的指针操作触发命令，比对步前步后及只读标签。用不支持的回调、命令或绑定作为负对照。E2 此轮只验证 UI 状态交换，长帧、暂停全矩阵和引擎扩展另行跟踪。
4. 不改共享 auto-ui 或 age-examples，不开发菜单或游戏场景。本轮无引擎实现变化，沿用 [PLAN-006 交付](../reports/006-staged-startup.md)的兼容基线，不重复计作本轮执行。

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

- [ ] T-01 work · 新增 tools/catalog.py 和 tests/catalog/test_catalog.py，定义并验证可复用导出，V01、AC-01。
- [ ] T-02 work · 新增 Auto 样例与 tests/catalog/probe.py，结合 T-01 验证目录、包、跨页内容选择，V02、AC-02。
- [ ] T-03 work · 新增 tests/catalog/fixed_probe.py 及独立自有输入，和 T-02 对照状态交换，V03、AC-03。
- [ ] T-04 work · 汇总 T-01 至 T-03，复测反例和受影响入口，补齐 SD-01、SD-02、验证说明与路线，V04。
- [ ] T-05 review · 独立复核实施提交、AC-01 至 AC-04 和文档。
- [ ] T-06 merge · 经授权后集成、发布、归档。

## 9. 复审记录

2026-12-28 · stage: new · PLAN-007 r1 · outcome: pass · next: work。用户授权范围对应 §1 至 §8，以此次提交的计划原文为基线。

## 10. 待澄清事项

无决策阻塞。局限通过对照实验记录，若涉及新增通用引擎接口另行设计。
