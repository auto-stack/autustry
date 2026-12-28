---
plan_id: PLAN-009
status: executing
delivered: false
feature_name: browse-world
author: [codex]
created_at: 2026-12-28
updated_at: 2026-12-28
plan_revision: 1
current_step: 4
total_steps: 8
depends_on: [PLAN-008]
affects: [autustry, auto-ui]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-009 · 从桌面菜单进入可浏览世界

## 0. 变更摘要

用户授权在 PLAN-008 正式交付后执行 G3，沿用隔离并行与原验收条件。先把一个世界从选图到退出走通，再以第二个世界检验复用性。保留所有在研修改。只在计划分支开发，主检出记录计划。

## 1. 目标

用户从桌面菜单选择、确认并进入一张有地形和对象的方格地图，拖动相机、滚轮缩放、点选查看、返回菜单。相同场景重复进入和不同场景交替进入均可验证。加载失败可见、无半初始化场景。保留设置和原取消路径。

## 2. 架构方案

按 Java 的模块职责、调用顺序及异常路径建立对照。Auto 掌握选择、进入请求、确认、说明和清理。AGE 通用层负责资源解析与失败隔离、地图切换、相机投影、输入遮挡、实际绘制。复用已有分区、图集和普通节点。仅使用本项目自制资源。G3 为静态浏览会话，不含战役进度、经济、战斗、地图编辑器、存档或对原端视觉一致的承诺。

## 3. 技术栈

Windows x64、Auto、AGE 2D、Rust dev/test、Python 生成数据与验证、Pillow 生成自有图块。使用普通目录和独立 PCK，运行不依赖源码目录、Java、Python 或调试报告。

## 4. 需求分析与背景调查

- [上层 G3](../roadmaps/autustry-game.md)、[游戏层设计](../designs/autustry-game.md)、[E3 与 E4](../roadmaps/age-2d-runtime.md)、[引擎层设计](../designs/age-2d-runtime.md)、[上一阶段](../reports/008-client-menu.md)。
- 本机 E:/github/Mindustry `40da0047`。核对 MapPlayDialog、Control.playMap 与 playSector、World、Logic、DesktopInput、Renderer、选择反馈与 MapEditor。编辑器试玩也依赖开局，战役额外引入区域进度。G3 先走普通地图。
- Autustry `92e2c0c` 的 client/menu.at 与 client/build.py 停在预览。auto-ui 本地 `2a0200f51` 的 window2d/mod.rs 预载分区，错误会阻断启动，switch_zone 尚有交换后失败路径。world_input.rs 的镜头依赖固定模式，普通 UI 回调不能直接复用其建造命令。冻结 auto-lang `b41693a6f` 与上一计划一致。
- 两仓主检出及并行的 WindRest 开发、PLAN-1526 均独立。主 auto-ui 的未提交内容不进入计划。冻结兼容组合、实窗补充与现场未覆盖范围分别陈述。

## 5. 详细设计

### 规范增量

- SD-01 · `docs/designs/autustry-game.md`。从候选预览扩展到确认进入、选择、清空、退出与错误恢复。地图定义提供确定地形、坐标和对象说明。初始选择为空，同一地图重入恢复初始相机及可选对象，退出不保留世界指令或标记。AC-01、AC-02、AC-03。
- SD-02 · `docs/designs/age-2d-runtime.md`。普通分区可显式启用浏览镜头。中键拖动、指针锚定缩放、边界、遮挡和退出释放。未启用项、普通 UI、固定步和物品栏的处理保持兼容。AC-02、AC-04。
- SD-03 · 同一引擎设计。非初始可选分区的坏地图隔离，尝试进入结果传回 Auto，成功才切换业务页面。验证失败不得覆盖当前地图及相机。保留必需图错误与路径限制，声明可恢复的错误类别。AC-01、AC-03、AC-04。

更新两层路线、总路线、README 和模块研究文档。用共享的地图结构实例化 Copper Mesa 与 Tidal Reach。美术、对象信息、按钮名称只出现在 Autustry。尽量采用既有点击、道具与信号回调，禁止在测试驱动器中代做路由或调整业务状态。

## 6. 测试设计

下列项目初始均未执行。由 work 运行，review 独立核对。单个新增用例含准备、子进程、断言与清理不超过 10 秒。测试前显式编译程序并记录输入，保留旧套件条件、失败和重试，不用更低的像素标准或更长时限。

| ID | 入口、样本及操作 | 必须观察 |
| --- | --- | --- |
| V01 | 本地 Java 静态分析、Auto 源和 AGE 调用点 | 按模块记录意图、输入输出、状态归属与未迁移点。区分地图、战役、编辑器 |
| V02 | Windows dev 播放器及 Studio，client/build.py 导出，tests/client 下新增浏览验证，目录和移开原目录后的 PCK | 两张地图能从原菜单进入，有可见不同地形和对象。相同动作的跨入口画面与会话状态一致。重复进入同图、换图、返回、设置和取消。实窗交接 |
| V03 | 驱动原生单测和播放器事件流 | 中键移动、非中心滚轮锚点、越界、控件遮挡、取消、选格信息、高亮与清空。断言真实画面或投影坐标与命中结果，不能只验命令存在 |
| V04 | 损坏一张可选地图，保留另一张。必需图或不安全路径负对照 | 可选图失败显示错误，可返回并进入好图，原会话不受污染。必要资源错误仍明确拒绝 |
| V05 | 预建驱动 window2d 和 studio2d、原 G2、原启动、WindRest 冻结 51 项、受控重试、三代原生、独立运行器、七区十区十二区与目录/包/截图 | 标出候选源码进入各程序的范围、输入与历史差异、未选项、时长和原始失败。复核七区实窗。新旧代码有差异的路径重新验证 |
| V06 | 两仓差异、设计、说明与链接、独立复审 | 实现和试验依据可重现，明确后续限制 |

## 7. 验收标准

- AC-01 · V01、V02 证明真实菜单到世界的模块职责，两个场景可用、目录和包一致。
- AC-02 · V03 相机和点选生效，世界输入与 UI 隔离，边界和解除拖动正确。
- AC-03 · V02、V04 证明重入、清理、错误恢复，不污染另一会话。
- AC-04 · V05 原受控兼容范围无新增回归，不掩盖既有失败。
- AC-05 · V06 文档同步，复审结论和证据绑定双方提交。

## 8. 执行步骤

工作树 `D:/autostack/.wt/autustry-009/{autustry,auto-ui}`，各自分支 `plan-009-browse-world`。同组只读 auto-lang。证据根 `D:/autostack/plan-artifacts/plan-009/autustry-world/`。

- [x] T-01 work · 调研普通开局、战役和编辑器，新增 docs/reports/java-world-lifecycle.md。V01。
- [x] T-02 work · 基于既有 world_input、脚本与窗口输入增加浏览相机。V03。
- [x] T-03 work · 扩展分区加载、切换与回调，显式隔离可恢复失败。V04。
- [x] T-04 work · 在 T-01 的边界内完成两张自有地图、Auto 会话与 HUD，接入 T-02、T-03。V02、V03。
- [ ] T-05 work · 补齐玩家入口、损坏与兼容对照，完成 V02 至 V05。
- [ ] T-06 work · 更新 SD-01 至 SD-03、路线与操作说明，核对 V06。
- [ ] T-07 review · 独立终审 V01 至 V06。
- [ ] T-08 merge · 后续正式合入、归档与发布。

## 9. 复审记录

2026-12-28 · stage: new · PLAN-009 r1 · outcome: pass · next: work。以本次提交 §1 至 §8 为批准快照。用户授权开发 G3 和兼容回归，保留原验收条件。

### 2026-12-28 · T-01 至 T-04

stage: work · status: executing · next: T-05。批准快照 Autustry `947ded2`。主检出只记录计划，候选分支均为 `plan-009-browse-world`。保留 auto-ui 主检出及 WindRest Haven 的并行开发。

- T-01 · `a3bacc9` 通过本地 Java 静态对照，普通图先行，战役进度和编辑器试玩分离。详见候选 docs/reports/java-world-lifecycle.md。
- T-02、T-03 · auto-ui `3ea1ec12e`、`aa573008e`，加入普通分区的有界浏览镜头与失败隔离。V03 首次缩到 800×600 时脚本路径仍返回 16×9，实窗已更新。复用 world_resize 修复脚本的缩放和拉伸，限定在新开关，提交 `42a3350c3`。原断言不变。
- T-04 · Autustry `c19bebe`。两张 64×40 地图各有 8 个静态对象。Auto 在分区结果信号后切换页面。单函数生成点选表会超过编译期分配预算，已按对象拆分。实窗和目录、PCK 的交互均通过，兼容长任务在独立目录进行中。

## 10. 待澄清事项

无阻断。G3 以浏览为边界。选择具体场景和按调用链逐模块实现可以同时进行。战役和创作工具后续单独设计。
