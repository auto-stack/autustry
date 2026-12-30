# AGENTS.md · Autustry 工程强制规范

## 0. 核心铁律（最高优先级）

**Autustry 是 Mindustry 的 `GPL-3.0-only` 源码级（类型/函数级）复刻工程（SourcePorting），不是受 Mindustry 启发的原创重做。**

- **权威上游版本**：`Anuken/Mindustry` commit `40da0047a1b78bd11d384ca5ea82e5722b84e0b5`
- **本机 Java 源码路径**：`E:/github/Mindustry/core/src/mindustry/`
- **本机原版运行与 JDK 参考环境**：`E:/autustry-010-check/`（含 `jdk/jdk-17.0.21.1+2/bin/java.exe` 与 `Mindustry/`）
- **总原则**：**先读 Java 源码，再写 Auto 代码。任何功能、界面、动画、物理、数值与素材都必须严格映射到原版 Java 源码的类型、字段、方法与原始资源，禁止自行设计代码逻辑、界面样式或替代素材。**

---

## 1. 四条绝对禁令

1. **禁止自行设计游戏逻辑与数值**
   - 包括但不限于：飞船移动/惯性/阻力（`UnitEntity` / `UnitTypes.evoke`）、镜头追随与平移（`DesktopInput`）、鼠标左右键采矿/射击/取消/拆除（`DesktopInput` / `InputHandler`）、传送带与液体导管（`Autotiler` / `Duct` / `Conduit` / `ArmoredConduit`）、采矿/电力/生产/炮塔/单位 AI、MLog 逻辑与存读档。
   - 每一项实现必须在代码注释与 Plan / Report 中注明对应的 **Java 文件名、类名、方法名与行号**。禁止用整格截断（如 `abs_i(f2i(dx)) > 0`）、硬切瞬移镜头、简化状态机或自造数值公式糊弄过关。

2. **禁止自行设计界面（UI）与调试风面板**
   - 禁止继续使用手写纯色矩形（`CARD`）+ 自定义左右调试栏 + 纯文字列表来充当游戏界面。
   - 全部界面必须按 `E:/github/Mindustry/core/src/mindustry/ui/` 的类与布局进行代码级复刻：
     - 皮肤与样式：`Styles.java`、`Tex.java`、`Icon.java`
     - 常驻 HUD：`HudFragment.java`、`CoreItemsDisplay.java`（顶中图标库存）、`MinimapFragment.java`（右上小地图）、`PlacementFragment.java`（右下 4 列方块图标网格 + 最右分类图标竖条）
     - 菜单与弹窗：`MenuFragment.java`、`PausedDialog.java`、`SettingsMenuDialog.java`、`ResearchDialog.java`
   - 必须启用仓内 `assets/sprites/sprites.aatls` 自带的 **52 个原版九宫格切图**（`button`、`button-over`、`button-down`、`button-edge-1..4`、`pane`、`pane-2`、`pane-left`、`pane-right`、`pane-solid`、`inventory`、`bar`、`check-on/off`、`scroll` 等）与 AGE 2D 原生 `nine_patch_atlas` / `texture_rect` 渲染。

3. **禁止自制素材或使用占位贴图**
   - 本仓根目录 `LICENSE` 继承自 Mindustry 的 `GPL-3.0-only`。图集、九宫格 UI 切图、地图、音乐与音效**必须原样复用** `assets/` 中从 Mindustry `40da0047a1b78bd11d384ca5ea82e5722b84e0b5` 导入的原始文件（`sprites.aatls` / `sprites*.png` / `*.msav` / `music/*.ogg` / `sounds/*.ogg`）。
   - 任何新导入的原始文件必须记录精确字节数与 `SHA-256` 到 [assets/ATTRIBUTION.md](assets/ATTRIBUTION.md)。
   - 禁止漏画分层贴图（例如 `reinforced-conduit` 必须按 `Conduit` / `ArmoredConduit` 完整绘制底层 + 液体层 + 顶盖 + 端盖，`Duct` 必须完整绘制 `botRegions` + 夹层滑动物品 + `topRegions` + `capRegion`）。

4. **禁止用上层 hack 绕过底层引擎缺口**
   - 如果 AGE 2D 缺少忠实复刻 Mindustry 所需的通用引擎能力（例如 `browse_camera` 吞掉右键、缺少 `lerpDelta` 平滑相机追随、缺少持续左键拖拽框选/铺管等），**必须正面扩展 `D:/autostack/auto-ui` 中的 AGE 2D 通用能力**，并完整执行 **WindRest Haven 兼容性回归**。
   - 禁止因为“不动引擎”而擅自改用偏离原版的交互或妥协方案（例如用按键代替右键、用瞬移代替平滑跟随、用单帧整格跳动代替连续浮点更新）。

---

## 2. 强制验收与复审门禁

1. **原版 Java 1:1 截图对照**：凡涉及地形、贴图、导管/传送带动画、光束、单位或 UI 界面的 Plan，必须使用本机 JDK + Mindustry 原版打开同一张 `.msav` 地图截取参考图，与 Autustry 运行截图做 **1:1 像素级与布局级对比**。未提供原版对照图的视觉验收视为无效。
2. **交互体验实测**：
   - 所有交互式 `.cmd` 启动器**必须传 `--window` 参数**（否则 `age-2d-window.exe` 会以无头报告模式运行后自动退出）。
   - 必须实测验证：连续浮点飞行无整格跳变、平滑镜头追随（`lerpDelta`）、鼠标左/右键完整响应（采矿/光束/建造/取消/拆除）与传送带物品夹层平滑滑动。
3. **开发流程纪律**：
   - 非平凡修改必须走 `Plan + 独立 git worktree + 独立终审（auto-plan-review）` 流程；终审必须逐项核对 **Java 符号对照表** 与 **1:1 原版截图差异**，确认无自造逻辑/自造 UI/占位素材与临时 hack 后方可出具 `pass`。
   - 禁止写入旧版 `specs.json`。
   - 未经用户明确要求，禁止执行 `git push`。
   - 所有日常无 `--shots` 自动化测试单项严格 `<= 10.000s`。

---

## 3. 历史原型边界说明

`examples/onset_play/`（Stage B–M）与 `examples/aegis_play/`（Stage N）为早期可玩垂直切片原型，存在多处自行实现的 UI 面板、简化镜头/移动、缺层导管与右键输入限制。后续工作不得以这些原型的自造风格为样板继续堆叠功能，而应以本文件第 0–2 节为准，逐步迁移为严格对应 Mindustry Java 源码的类型/函数级复刻实现。
