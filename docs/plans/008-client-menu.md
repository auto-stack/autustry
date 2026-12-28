---
plan_id: PLAN-008
status: executing
delivered: false
feature_name: client-menu
author: [codex]
created_at: 2026-12-28
updated_at: 2026-12-28
plan_revision: 1
current_step: 0
total_steps: 8
depends_on: [PLAN-007]
affects: [autustry, auto-ui]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-008 · 客户端菜单与 AGE 界面状态

## 0. 变更摘要

经用户授权，在 PLAN-007 交付后推进 G2、E1 和 E2，运行 WindRest Haven 兼容性回归。只在专用分支开发，主检出负责计划。沿用隔离并行授权，原验收条件保持不变。

## 1. 目标

Windows 上真实启动可交互的客户端菜单，调整显示选项，浏览地图、选择、查看和取消。核实普通 UI 区域的比例与失败信息，验证固定步 HUD 能读取最近一次已提交值。

## 2. 架构方案

按 Java 模块的入口、状态归属、调用时序与取消路径建对照表。Autustry 的 Auto 脚本管理页面、请求及选择。复用 AGE 控件、输入、键值、脚本和图集。采用自有地图示意、图形和布局。验证到地图选择返回为止，不开启 G3 世界，不模拟经济。

## 3. 技术栈

Auto、AGE 2D、Rust debug/dev/test、Python 和 Pillow 用于声明生成、自制样本与像素验证。运行时不依赖 Python、Java 或报告轮询。

## 4. 需求分析与背景调查

- [G2](../roadmaps/autustry-game.md)、[上层设计](../designs/autustry-game.md)、[E1 与 E2](../roadmaps/age-2d-runtime.md)、[底层设计](../designs/age-2d-runtime.md)、[目录基线](../reports/007-catalog.md)、[兼容基线](../reports/006-staged-startup.md)。
- 本地 E:/github/Mindustry `40da0047` 的 core/UI.java 组装页面，MenuFragment.buildDesktop 分派菜单，SettingsMenuDialog 区分子页返回与关闭，CustomGameDialog、MapListDialog 和 MapPlayDialog 在 Control.playMap 前保留未提交选择。逐模块走读后标注覆盖和差异。只以结构和行为作参考。
- Autustry `ce9cb63`、auto-ui `ad81eb24a`、auto-lang 初始 `b41693a6f`，冻结实际构建输入。共享 auto-ui 有在研工作，隔离树不含其未提交文件，兼容层使用已留存的历代 WindRest 冻结副本。PLAN-1526 存在并行任务，程序、输出和锁均隔离。
- 现有 gameplay2d/ui_layout.rs 把 TextureRect 排成正方形，window2d/render.rs 忽略部分错误，mod.rs 只展开 KV，fixed.rs 提交后才有权威值。

## 5. 详细设计

1. 菜单采用 G1 图集与普通 Auto 回调。进入设置、改变实际可见选项，返回后保持本会话选择。地图选择和详情可逐级返回，清除临时选择。可见页面控制键鼠命中，重复操作不能触发隐藏页面或世界行为。桌面配置和缩放实测，不承诺跨进程偏好、退出保存、移动端、联网或开局。
2. 为 TextureRect 提供可选 fit，默认 square 沿用旧布局，contain 居中等比，stretch 拉伸。增加显式开启的严格纹理检查，定位可见控件的图集和源区域。保留旧缺图行为、旧序列化与物品槽。考虑动态换图和裁剪。
3. 固定模式用 `{fixed.KEY}` 只读显示已提交的整数，普通 KV 语义独立。命令、暂停或失败暂存不能提前改变可见值。覆盖单步、重置、回放及长帧对照。无固定模式项目保持原样。实验不新增 VM 写权限。
4. SD-01 更新上层设计的菜单状态及 Java 模块对照。SD-02 更新底层设计的资源布局、失败和只读绑定行为。更新两层路线、运行说明及兼容性记录。保留历史证据。

## 6. 测试设计

新增独立用例均含准备与清理不超过 10 秒，逐例记录时间。显式准备程序，测试不触发编译。保留失败与复测，旧套件保持时限、输入、阈值与执行范围。

| ID | 入口与输入 | 必须观察 | 边界 |
| --- | --- | --- | --- |
| V01 | Windows 播放器、Studio，普通目录和移开源目录后的 PCK，键鼠和不同视口 | 两轮进入及返回、设置改变画面、选择与取消、空闲、模态命中、状态和截图，另验实窗 | 游戏世界仅背景 |
| V02 | 布局单测、离屏像素、横纵源、动态换图、缺页和越界 | 旧方形不变，等比留边、拉伸铺满，严格失败能定位，隐藏和普通项目不误报 | 复跑旧目录实验 |
| V03 | 固定步原生和真实播放器指针操作 | 排队、提交、暂停、失败、重置和回放，长帧与单步对照，静态文字像素参照与 KV 负对照 | 固定状态不回写 |
| V04 | 预构建驱动和 WindRest 原冻结清单，原生、运行器、目录、包、图像 | 核对改动实际进入程序，保留 51 项原始和受控条件、七区十区十二区及种子对照，列出实际未选与历史问题 | 单列在研样本和旧程序对照 |
| V05 | 原仓路径、版本、调用链与设计、路线及说明链接 | 逐模块输入输出与覆盖吻合，代码、执行程序和证据身份可核验 | 独立复审 |

## 7. 验收标准

- AC-01 · G2 的普通客户端能完成 V01，Auto 决定行为，失败或取消不启动模拟。
- AC-02 · E1 的 V02 通过，旧项目无需改动。严格模式有实际失败断言。
- AC-03 · E2 的 V03 能区分模拟和 KV，呈现已提交值且不改变模拟语义。
- AC-04 · V04 无新增回归。不得用受控结果覆盖原始失败。既有异常或未覆盖路径逐一说明。
- AC-05 · V05 覆盖实现和文档，独立审查后方可交付。

## 8. 执行步骤

主计划位于 Autustry main。专用树 `D:/autostack/.wt/autustry-008/{autustry,auto-ui}`，两个仓库各用 `plan-008-client-menu`。证据根 `D:/autostack/plan-artifacts/plan-008/autustry-menu`。

- [ ] T-01 work · 调研源码与模块映射，V05。
- [ ] T-02 work · AGE 纹理适配、严格检查和兼容验证，V02。
- [ ] T-03 work · 固定状态只读投影及实验，V03。
- [ ] T-04 work · Auto 客户端菜单、设置与选图，V01。
- [ ] T-05 work · 驱动与 WindRest 兼容套件，V04。
- [ ] T-06 work · 汇总实测、更新 SD-01、SD-02 和路线，V05。
- [ ] T-07 review · 独立复审两个仓库及验收。
- [ ] T-08 merge · 后续授权后合入、归档和发布。

## 9. 复审记录

2026-12-28 · stage: new · PLAN-008 r1 · outcome: pass · next: work。使用本次提交 §1 至 §8 为批准基线。用户要求推进客户端菜单、修复 AGE UI 绘制、继续实验和兼容验证。

## 10. 待澄清事项

无阻断。基于实测记录范围，不将全游戏或整套界面一致性计为本次验收。
