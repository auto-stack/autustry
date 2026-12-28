---
plan_id: PLAN-006
status: executing
delivered: false
feature_name: staged-startup
author: [codex]
created_at: 2026-12-28
updated_at: 2026-12-28
plan_revision: 1
current_step: 0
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

[设计中的装载差异与优先验证项](../designs/age-2d-rts.md)、[路线](../roadmaps/autustry.md)、[启动测试](../../tests/age_boot/README.md)。Autustry b280f5b，独立历史编号至 005，auto-ui 本地 master 2fc5db3ce，auto-lang 65a33ebc6a，age-examples c9a64b7。共享引擎及兼容项目有在研改动，使用独立工作树、已提交基线和附带哈希的冻结副本。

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

- [ ] T-01 work · AGE 装载阶段、后台准备、进度与退出协议，AC-01、AC-02。
- [ ] T-02 work · AGE 桌面窗口、加载画面、首帧接管与诊断，依赖 T-01，AC-01、AC-02。
- [ ] T-03 work · 真实窗口验证、示例入口、V01/V02、SD-01 和路线，依赖 T-02。
- [ ] T-04 work · V03、V04，依赖 T-01、T-02，AC-03。
- [ ] T-05 review · 独立复审及证据核对，AC-04。
- [ ] T-06 merge · 主线集成、发布及归档交付。

## 9. 复审记录

2026-12-28 · stage: new · PLAN-006 r1 · outcome: pass · next: work。以首笔计划提交 §1–8 为执行合同。

## 10. 待澄清事项

无用户决策阻塞。执行者在 T-01 核实可跨线程的数据范围，T-02 核实首次渲染错误的交付时机。
