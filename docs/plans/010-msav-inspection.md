---
plan_id: PLAN-010
status: executing
delivered: false
feature_name: msav-inspection
author: [codex]
created_at: 2026-12-28
updated_at: 2026-12-28
plan_revision: 1
current_step: 0
total_steps: 7
depends_on: [PLAN-009]
affects: [autustry]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-010 · The Onset 源码对照与 MSAV 检查

## 0. 变更摘要

PLAN-009 已交付，用户要求先做官方战役第一关的加载和素材绑定研究，暂停 G4。按实际源代码调用顺序将可独立验证的职责拆开，在本地做只读测量与非空间统计。用 Auto 与 AGE 显示来自真实文件的结果。当前不复制原关卡、美术、音乐或重现原版游戏画面。原素材直接用于游戏与关卡重现需要用户上传相关材料。

## 1. 目标

证明从星球选择、战役预设到实际的压缩文件、内容编号、图块类型、资源名称和图集绘制职责。The Onset 为主参考，Aegis 验证同版复用。输出能辨别不同文件的统计、缺失资源与尚未核实的边界。可通过独立桌面入口核查目录和包。保持 G3、共享 AGE 和 WindRest Haven 的原行为。

## 2. 架构方案

延续 [游戏层](../designs/autustry-game.md) 和 [AGE 设计](../designs/age-2d-runtime.md)。Python 构建期工具仅处理本地格式检查、只读资源索引与摘要校验，不输出可还原地图的格序、坐标、建筑载荷、整份资源或逐像素数据。Auto 持有检查器的选择、切页和呈现状态。AGE 使用已有 UI、文本、事件、窗口和包工具。不在引擎加入 MSAV、具体星球、资源名称或 Java 依赖。独立入口，不改 G3 默认游戏。

## 3. 技术栈

Windows x64、Python 3.14、zlib、Auto、AGE 2D，dev 播放器、Studio 与预建 test。输入为本地仓库，输出在独立暂存目录。版本、格式和资源断言需绑定证据。禁止将外部游戏文件提交入库。

## 4. 需求分析与背景调查

- Autustry `25d32fd`，[G1 目录基线](../roadmaps/autustry-game.md)、[E1 与 E4](../roadmaps/age-2d-runtime.md)、[G3 加载研究](../reports/java-world-lifecycle.md)、[交付](../reports/009-browse-world.md)。现有 client/build.py、tools/catalog.py 生成项目和目录，尚无外部格式诊断。使用 [总路线](../roadmaps/autustry.md) 的交付证据格式。
- 本机 E:/github/Mindustry `40da0047`，Planets、SectorPresets、FileMapGenerator、SaveIO、Save11、SaveVersion、ContentLoader、ClientLauncher、FloorRenderer、BlockRenderer 和制图集工具。onset.msav 47,020 字节，版本 11，元数据 512×512，七段。v11 的 content 在 patches 前。Aegis 也为 v11。core/assets-raw 下有源文件，运行时 sprites.aatls 尚未核实可用。
- 冻结 009 交付版 auto-ui `5cec99617`（本地驱动等价 `42a3350c3`）、auto-lang `b41693a6f`。共享工作区仍有并行开发。只使用绑定的独立程序，继续用户授权的隔离并行。

## 5. 详细设计

### 规范增量

- SD-01 · docs/designs/autustry-game.md。增加版本限定的源数据检查路径。区分格式验证、存储统计、运行期对象和原版画面。明确压缩与尺寸预算、封闭的错误结果和无空间输出。AC-01、AC-02。
- SD-02 · docs/designs/age-2d-runtime.md。增加原图、派生/变体名称、图集区域和绘制层的证据分级。定义 AGE 的可复用接口与未覆盖环节。保持引擎 API 不变。AC-02、AC-03。
- SD-03 · docs/designs/autustry-game.md。独立检查器只接受经过验证的统计值，使用真实 Auto 回调切换视图。项目不携带源地图或原素材，目录和 PCK 均可离开原仓库使用。AC-03、AC-04。

同步总路线、两层路线、README 和操作说明。源码研究记录引用固定提交、行号、已验证差异及缺口。未验证的内容映射、补丁执行、建筑反序列化、滤镜、帧缓存与着色不作通过声明。

## 6. 测试设计

以下均为待执行。work 计时，review 独立核查。单个新增用例含准备、进程、断言、清理最多 10 秒，保留失败与重试。已有用例不降低标准。测试中不隐式构建工具。

| ID | 命令、输入与观察点 |
| --- | --- |
| V01 | 只读核对本地 Git 版本和 Java 调用点。从 Erekir 10 号扇区到文件选择、v11 读取、内容映射、资源加载与最终绘制。列出分层和差异 |
| V02 | python -B 执行 tools 下新的 MSAV 检查器与 tests 下的逐项测试。两个本地 v11 文件及自有最小二进制，独立核对头、分段边界、尺寸、两层计数和内容引用。损坏、超预算、截断、错误版本、异常格数及无效引用必须显式失败。避免读取或转存无关载荷 |
| V03 | 运行独立资源检查与测试。根据实际引用统计与原图索引交叉核对具体样本，区分精确、变体、缺项和歧义。自有最小样本覆盖重名及缺失。不凭原图推断图集 UV。复用或复测有正反例的 AGE 图集能力 |
| V04 | python -B 构建独立检查项目，使用预建 age-2d-window 和 age-2d-studio，--project 和移开源目录后的 --pck。核对真实输入、Auto 交互、状态、实际帧、实窗交接、异常输入、包清单和不包含地图及原素材 |
| V05 | 逐项核对 009 原有客户端、原生和 WindRest 冻结组身份与覆盖范围。相同代码、配置及输入可复用现有原始结果。新跑七区实窗及目录/包对照，复测十区和十二区相关路径，保留历史失败、随机差异、未选组和实际时长。若发现引擎输入变化则重新验证影响范围 |
| V06 | 与批准快照比对，验证差异、文档、链接、阶段和独立复审 |

## 7. 验收标准

- AC-01 · V01、V02 对照源码和两个文件，证明读的是对应文件，验证版本顺序和失败边界。
- AC-02 · V02、V03 从真实内容引用到素材候选，有分项证据和无法确认的记录，无可还原的地图输出。
- AC-03 · V03、V04 证明 AGE 可承接真实统计的交互呈现，包可单独运行，未将检查器作为原关复现。
- AC-04 · V05 已验证范围无新增回归，不把已有失败计为首次通过。
- AC-05 · V06 文档与实现一致，独立复核绑定提交与依赖。

## 8. 执行步骤

上层工作树 D:/autostack/.wt/autustry-010/autustry，分支 plan-010-msav-inspection。证据根 D:/autostack/plan-artifacts/plan-010/autustry-msav/。不修改引擎主检出。

- [ ] T-01 work · 对照战役、IO、资源与渲染入口，新增 docs/reports 下的源码研究记录，V01。
- [ ] T-02 work · 依据 §4 的 v11 分支实现只读格式统计与测试，V02。
- [ ] T-03 work · 依据 §4 的加载顺序实现素材候选核对、样本与反例，接收 T-02 的统计，V03。
- [ ] T-04 work · 用 T-02、T-03 的非空间结果制作 Auto 检查器，验证实际画面、交互及包，V04。
- [ ] T-05 work · 完成跨版本兼容检查和 SD-01 至 SD-03，更新两层路线和索引，V05、V06。
- [ ] T-06 review · 独立终审全部验收项。
- [ ] T-07 merge · 后续正式合入、归档与清理。

## 9. 复审记录

2026-12-28 · stage: new · PLAN-010 r1 · outcome: pass · next: work。以本次提交 §1 至 §8 为批准快照。用户已授权研究、开发和回归，本计划未授权正式合入或推送。

## 10. 待澄清事项

本轮为只读分析和独立技术检查，来源游戏未运行时仅报告静态追踪与本地数据实测。若后续要求用原始关卡和素材制作游戏画面，由用户上传所需源材料后另行评估。
