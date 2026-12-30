# PLAN-031 · Stage I：CTE 实体注册/分组调度、原版 MLog 关卡目标、`evoke` 建造光束与 G7/E5 会话存读档交付

2026-12-30 · [归档计划](../plans/archived/031-onset-cte-mlog-save.md) · [独立终审](../reviews/031-onset-cte-mlog-save.md) · [实现与用例](../../examples/onset_play/README.md)

在 PLAN-030（Stage H · 战争迷雾、实时小地图、网格寻路避障与拉框 RTS）的基础上，交付 **Stage I**（Stage F–I 演进最终阶段）：**零改动 `auto-ui` / `auto-lang`**，直接复用 PLAN-028 独立构建的 `--release` `age-2d-window.exe`（SHA-256 `920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`），补齐第一关运行架构、关卡脚本、建造反馈与存读档闭环：

- **CTE 实体注册与分组调度（对齐 PLAN-017/018）**：在 `onset_play.at` 引入单调票号注册表（`1800000..1800127`，槽位回收 `cteReused`、过期票号守卫）与 4 组确定性调度器（`economy` / `combat` / `mlog_world` / `fx`，累计 `cteVisits`），覆盖全部 11 类玩家建筑与友军 `stell`。（诚实边界：运行时注册/调度对齐 `examples/cte/registry` 与 `examples/cte/scheduler`，多文件编译期生成仍保持在独立 `ac-av` 管线。）
- **原版 `onset.msav` `world-processor`（MLog）目标与标志引擎**：`build.py` 提取并校验 `onset.msav` 内 4 段真实 zlib 压缩 MLog 脚本（`breachAmmo` / `defStart` / `defDone` / `openMap`）；运行时驱动 5 步第一关任务链并在 `defStart` 刷出 2 辆 Malis `stell` 突袭兵，底部状态栏实时显示 `Obj {kv.mlogStep}/5: {kv.mlogObj}`。
- **`evoke` 核心建造光束**：建造或拆除建筑时生成金色 Sharded 建造光束（`evoke_build_beam`，持续 `4` ticks，累计 `buildBeams`）。
- **G7/E5 会话存读档**：配置 `save_dir: "saves"`，在 `res_bar` 右端新增 **`Save`** / **`Load`**（显式 `min_size` 消除 `UiTree2d` 默认 `120×42` 重叠，并一并关闭 PLAN-030 `N-02` / `N-03`），基于 AGE `kv_save` / `kv_load` + `emit_signal:post_load` 支持无存档负例保护（`No Save Found`）与跨进程冷启动完整恢复（建筑、坦克、已擦除敌建筑、迷雾、CTE 票号与 MLog 任务进度）。

## 交付身份与等价映射

本次仅合入本地 `main`，**未推送远端**。

| 仓库 / 轨道 | 基线 | 审定提交 | 落地提交 | `range-diff` / 等价校验 |
| --- | --- | --- | --- | --- |
| Autustry `main`（计划） | `e4b275e` | `cac2a72` / `a0b9eb5` | `a0b9eb5` | `execution_done` |
| Autustry `main`（实现） | `cac2a72` | `68e3147` | `ff397d2` | `68e3147 = ff397d2`（完全等价） |
| Autustry `main`（终审） | `68e3147` | `4ddb801` | `37235c6` | `4ddb801 = 37235c6`（完全等价） |
| `auto-ui` / `auto-lang` | 未改动 | 未改动 | 未改动 | 直接复用 PLAN-028 `--release` 播放器 |

## 验证结果（无 `--shots`，严格 `<= 10.000s`）

- **独立终审全阶段 48/48 回归**（`docs/reviews/031-onset-cte-mlog-save.md`）：
  - Stage I `test_onset_cte_mlog_save.py` **6/6 PASS**（`0.067s`–`5.565s`；`mlog_count=4, cteSerial=4, cteReused=1, cteLive=3, cteVisits=12, buildBeams=2, mlogStep=5, mlogFlags=breachAmmo,defStart,defDone,openMap, mlogRaiders=2, loadBlocked=1, saves=1, loads=1, power=60, fogRevealed=50`）
  - Stage H–B（42 项）：**42/42 PASS**（`0.078s`–`6.079s`；最大外层壁钟 `6.116s`）
- **合入后 `main` 冒烟（Stage I + H + G，18/18）**：**18/18 PASS**（`0.067s`–`6.229s`，结束后 `saves/` 不存在）。
- **截图与卫生**：`01_cte_registry_build_beam.png`..`06_cte_mlog_save_2048.png` 6/6 高清目视核验通过；`py_compile` 9/9 OK、Markdown 相对链接 `791/791`（0 失效）、`git diff --check` rc=0、`specs.json == False`。

## 演示入口与截图

- 一键启动：`D:/autostack/plan-artifacts/plan-031/autustry-cte-mlog-save/Open-Onset-Full.cmd`
- 截图目录：`D:/autostack/plan-artifacts/plan-031/autustry-cte-mlog-save/shots/`

## 非阻断说明与保留边界

- **多文件编译期代码生成**：当前 `onset_play.at` 对齐 PLAN-017/018 运行时注册表与分组调度；`examples/cte/` 多文件编译期代码生成仍留驻独立 `ac-av` 管线。
- **继承的 `auto-ui` 边界（PLAN-030 `N-01`）**：`Minimap2dConfig` 非插画路径调用的 `find_occupied_bounds` 仅扫描 `[-64..128, -64..128]`，512×512 地图仍由烘焙 `mm_overlay` 呈现准确地形与基地标记。
- **Stage I `T-06` 备忘**：`step_mlog_processors` 以 `ready_turret == 1 || beryllium >= 2` 近似 `wp_breachAmmo`；`spawn_build_beam` 首帧用整数坐标生成并于下一 tick 应用浮点精确定位/旋转；`cte_reg_despawn` 过期票号守卫由源码审计覆盖。
- 仅本地合入与归档，未推送远端。
