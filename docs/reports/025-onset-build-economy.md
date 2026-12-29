# PLAN-025 · Stage C：建造、采集、导管运输、发电与核心入库交付

2026-12-30 · [归档计划](../plans/archived/025-onset-build-economy.md) · [独立终审](../reviews/025-onset-build-economy.md) · [实现与用例](../../examples/onset_play/README.md) · [素材归属](../../assets/ATTRIBUTION.md)

在 PLAN-024（Stage B · 512×512 The Onset + 可操控玩家飞船 `evoke`）的基础上，**零改动 `auto-ui` / `auto-lang`**（直接复用 PLAN-024 预建 `age-2d-window.exe`），在 `examples/onset_play/` 上交付完整的起始核心建造与经济闭环。

- **上层 Autustry（`examples/onset_play/`）**：
  - 保留 Stage B 左侧导航栏坐标不变；新增顶部核心资源栏（`Be` / `Gr` / `Pwr` / `Mined` / `Bores` / `Ducts`）与右侧建造工具栏（`[1]` 飞行射击、`[2]` 导管 `duct`、`[3]` 等离子钻头 `plasma-bore`、`[4]` 涡轮冷凝器 `turbine-condenser`、`[5]` 铍墙 `beryllium-wall`、`[6]` 拆除、`[R]` 旋转）。
  - 主包 `4096` 与备包 `2048` 均完整绑定 **14 个原版 AATLS 区域**（5 个 Stage B + 9 个 Stage C：`duct-bottom`、`duct-top-0`、`plasma-bore`、`plasma-bore-top`、`minelaser`、`turbine-condenser`、`turbine-condenser-rotator`、`beryllium-wall`、`item-beryllium`）。
  - 由 `onset.msav` 自动生成起始盆地（`x=255..305, y=385..420`）的 `is_core_tile(tx, ty)` 与 `map_tile_kind(tx, ty)`，零手写硬编码地形。
  - 绿/红吸附网格虚影预览与负例拒建、`plasma-bore` 激光采墙矿（`minelaser` `+pi/2` 朝向校准）、旋转 `duct` 链平滑运输 `item-beryllium` 入 `core-bastion` 实时增数、`turbine-condenser` 喷口发电 `+60` 并使钻头 2× 加速、多格建筑子格命中全额拆除退款以及 `4096 ↔ 2048` 切包完整恢复已建建筑与物品。
  - **作用域内性能优化**：切换为单入口 `pub fn dispatch(ctx str) Str` 统一分发 5 个 `node_scripts` 回调（消除 `script_vm.rs` 按唯一 hook 名重复编译 5 遍，空载无头启动从 `5.528s` 降至 `3.350s`）；叠加懒生成对象池（`zone_gen`）、单张不透明 `duct-top-0` 精灵（仍保留 `duct-bottom` AATLS 绑定）、直接整数桶 `state.*` 与 O(1) 瓦片占用表 `"occ_b"`、导管预计算浮点坐标 `cx/cy/fx/fy` 与节点 ID 缓存。
- **底层引擎（`auto-ui` / `auto-lang`）**：零改动，直接复用 PLAN-024 预建 `age-2d-window.exe`（SHA-256 `AF6DBC5E3B6727D6C284CF04834511C8D150E12D563F17A1123F24EE8A5326FE`）。

## 交付身份与等价映射

本次按用户授权仅合入本地主线，**未推送远端**。

| 仓库 / 轨道 | 基线 | 审定提交 | 落地提交 | `range-diff` / 等价校验 |
| --- | --- | --- | --- | --- |
| Autustry `main`（计划与状态） | `9bcd0430` | `1bd89981` | `1bd89981`（直连） | 语义基线完整保留 |
| Autustry `main`（实现） | `874baf86` | `55763def` | `6601e19e` | `55763de = 6601e19`（完全等价） |
| Autustry `main`（终审） | `55763def` | `e647998b` | `36977c0a` | `e647998 = 36977c0`（完全等价） |
| `auto-ui`（只读依赖） | `f88589b2` | 未改动 | 未改动 | 并行 WIP 原样保留 |
| `auto-lang`（只读依赖） | `7e18869d` | 未改动 | 未改动 | 主检出并行 WIP 原样保留 |

## 验证结果与耗时

预建播放器：PLAN-024 `D:/autostack/plan-artifacts/plan-024/autustry-unit-control/bin/age-2d-window.exe`（`512 MiB` 栈储备，WindRest Haven 6/6 帧一致）。

### 变基后 `main` 复跑（`tests/inspection/test_onset_build.py`，无 `--shots`，`HOST_IDLE`）

| 用例 | 准备秒 | 检查秒 | 清理秒 | 内层合计秒 | 外层秒 | 关键结果 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `manifest` | 0.095444 | 0.031036 | 0.000198 | 0.126678 | 0.2191 | 512×512、stage C、无 `.msav`、图集 SHA-256 与 14/14 区域齐备 |
| `build_ghost_and_rotate` | 0.067418 | 5.008836 | 0.000776 | 5.077030 | 5.1118 | `bores: "1"`, `beryllium: "110"` |
| `mine_and_transport_to_core` | 0.063627 | 7.820612 | 0.000419 | 7.884657 | 7.9173 | `ducts: "9"`, `bores: "1"`, `mined: 3`, `beryllium: 104` |
| `turbine_power_on_vent` | 0.072202 | 5.353775 | 0.000476 | 5.426454 | 5.4597 | `power: "60"`, `beryllium: "90"` |
| `wall_and_deconstruct_refund` | 0.067692 | 5.544500 | 0.000793 | 5.612985 | 5.6472 | `walls: "0"`, `bores: "0"`, `beryllium: "150"` |
| `pack_2048_economy` | 0.067695 | 6.551143 | 0.000432 | 6.619270 | 6.6515 | `pack: "fallback"`, `bores: "1"`, `ducts: "3"`, `walls: "1"`, `beryllium: "101"` |

全部 **6/6 通过**，单项外层 wall 严格 `<= 7.9173s`（远低于 `10.000s` 上限）。`py_compile` 3/3 通过。

### 独立终审与既有回归汇总

- **Stage B `test_onset_play.py`（终审独立复跑，PLAN-025 工程）**：**6/6 PASS**（outer `0.2250s`–`8.5553s <= 10.000s`）。
- **Stage A `test_onset.py`（PLAN-023 `autustry-onset512/projects`，复用 `task-1802`）**：**9/9 PASS**（outer `0.2592s`–`7.1853s <= 10.000s`）。
- **实窗 `--window --staged-loading`**：清醒桌面 `staged.py --external-project` `PASS`（`6.6800s`，`ready@5.234803s`）；在 `01:53` DWM 4 Hz（`250ms`/present）节流时段下直跑完成 `ready@8.633s` / handoff `8.683s` / `WM_CLOSE rc=0`（快于同条件未改动 PLAN-024 对照 `9.281s`）。
- **卫生检查**：`py_compile` 3/3、Markdown 相对链接 `838/838`（0 失效）、`git diff --check` rc=0、`specs.json == 0`。

## 演示入口与截图

- 一键启动：`D:/autostack/plan-artifacts/plan-025/autustry-build-economy/Open-Onset-Economy.cmd`（指向保留的 PLAN-024 `age-2d-window.exe`）。
- 截图目录：`D:/autostack/plan-artifacts/plan-025/autustry-build-economy/screenshots/`（`01_build_ghost.png`..`06_economy_2048.png`，全部目视核验零 HUD 重叠）。

## 非阻断说明

- **通电 2× 钻头加速**：已在 `step_economy` 实现并审阅确认，`turbine_power_on_vent` 未在同一用例内同时放置钻头做加速断言，将在 Stage D 电网集成测试中一并覆盖。
- **切包后虚影**：`on_sig("zone_entered")` 恢复飞船、全部建筑与在途物品，当前建造虚影需再次点击工具栏显示。
- **远端推送**：本次仅完成本地主线合入与归档，未推送 `autustry` 到远端。
