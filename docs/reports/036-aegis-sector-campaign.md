# PLAN-036 交付报告 · Stage N：Erekir 第二关 `Sector 88: Aegis` 完整可玩接入

2026-12-30 · 基线：`main` `7cf94dc` → 实施 `1af6906` → 评审 `6b9398b` → 变基快进合入 `8e6e274`（未推送远端，`origin/main` 保持 `cc6e806`）· 归档计划：[036-aegis-sector-campaign.md](../plans/archived/036-aegis-sector-campaign.md) · 独立终审：[036-aegis-sector-campaign.md](../reviews/036-aegis-sector-campaign.md)（`verdict: pass`）

## 一、交付范围

依据 Mindustry `40da0047a1` 的 `aegis.msav`、`Blocks.java`、`ErekirTechTree.java` 与 `SectorPresets.java`，在 **零改动 `auto-ui` / `auto-lang` / Rust**、复用 PLAN-028 `--release` `age-2d-window.exe`（SHA-256 `920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`）并保持 **`examples/onset_play/` 零改动**的前提下，交付 **Stage N（`examples/aegis_play/`）**：

1. **导入 `aegis.msav` 与通用化 Erekir 提取器**：原样导入 `assets/maps/erekir/aegis.msav`（`43,467` 字节，SHA-256 `6d22c625c5d5768e2dc221ecde75349799e293ce686940b345d65a9ae08ec623`）并登记于 [assets/ATTRIBUTION.md](../../assets/ATTRIBUTION.md)；在 `examples/onset/rules.py` 与 `examples/onset/build.py` 中向后兼容提取 `extract_erekir_map()`（`extract_onset()` 保留为薄包装，校验 `512×512 / 743 / 3` 不变），补齐 `reinforced-bridge-conduit` 与 `reinforced-payload-conveyor`。
2. **完整 `400×400` Aegis 地图与 12 工具操作台**：14 地表、2 矿石、576 建筑中心、2 核心（Sharded `(176, 291)` / Malis `(103, 162)`）、3 处 `4×4` `core-zone` 簇、`4×4` 战争迷雾、烘焙小地图 `minimap_aegis.png`、`__empty` 透明擦除瓦片、20 个既有原版 `.ogg` 音频及 `aegis.tungsten` 启示提示（`Guide [L]`）；全部新按钮显式 `min_size=[w, h]`。
3. **水-电-钨生产链、钨墙、雷达与前线核心**：
   - 预建 3 座 Sharded `turbine-condenser`（`+180 Pwr`）+ `beam-node` 链（10 格正交光束供电）；
   - `vent-condenser`（`3×3` 喷口校验，通电产 `30 water/s`）→ `reinforced-conduit` / `reinforced-liquid-router` / `reinforced-bridge-conduit`（2–4 格桥接）液体 BFS 传播；
   - `impact-drill`（`4×4` 钨矿校验 + **通电 & 通水双门控**）开采 `tungsten` 入核心（`ore` / `power` / `water` 三类负例全数实测阻断）；
   - `tungsten-wall`（`6 Tu` 建造 / 拆除全额退还 `+6 Tu`）；
   - `radar`（通电揭开 `34` 格战争迷雾，`fogRevealed: 112 -> 222`）；
   - `core-zone` 前线核心（`100 Be`，空地与敌核存活双负例守卫）。
4. **Malis 战斗与 `Sector 41: Lake` 解锁**：实体化 1 座 Malis 核心、3 座 `breach` 与 2 座 `tank-fabricator`，支持 `tank-fabricator` 造 `stell`、RTS 进攻、`"__empty"` 擦除与核心连锁爆破 → **`VICTORY — SECTOR 88 AEGIS CAPTURED!`** 并解锁 **`Sector 41: Lake`**（`Campaign [C]` 面板可见）；包含真暂停、3 槽存读档与 `4096 ↔ 2048` 切包状态重放。

## 二、验证结果

| 检查项 | 结果 | 耗时 / 说明 |
| --- | --- | --- |
| `tests/inspection/test_aegis_play.py`（执行期，无 `--shots`） | **8/8 PASS** | `0.073s`–`4.494s`（严格 `<= 10.000s`） |
| Onset 非回归（执行期：`techtree_core` + `play`） | **12/12 PASS** | `0.087s`–`3.212s`；`extract_onset` 校验 `512×512 / 743 / 3` |
| 独立终审 `T-06` 串行复跑（20 项，0 重试） | **20/20 PASS** | `0.097s`–`4.894s`（Aegis `8/8`: `0.165s`–`4.894s`） |
| 合入后冒烟回归（Aegis `8` + Onset Stage M `6`） | **14/14 PASS** | `0.076s`–`3.992s` |
| `py_compile` / `git diff --check` / `range-diff` | **通过** | `16/16`、`0` 告警、`1af6906 = 8e6e274`、`specs.json == 0` |
| 6 张高清截图目视核验 | **6/6 通过** | `01_aegis_spawn_base.png`..`06_aegis_2048_parity.png`，无重叠/截断 |
| `saves/` 残留清理 | **干净** | `projects/main/project/saves` 与 `projects/compact/project/saves` 均不存在 |

## 三、启动器与产物

- Aegis 启动器：`D:/autostack/plan-artifacts/plan-036/autustry-aegis-campaign/Open-Aegis-Play.cmd`
- 截图目录：`D:/autostack/plan-artifacts/plan-036/autustry-aegis-campaign/shots/`
- 产物统计：`89` 个文件 / `47,889,515` 字节（`45.671 MiB`），已登记至 `D:/autostack/plan-artifacts/.retention/policy.json`（`autustry-036`）。

## 四、非阻塞说明（`N-01`–`N-05`）

- **`N-01`**：竖向光束 `pb_*` 与竖向液桥跨段 `ls_*` 当前按水平 `(len, thickness)` 绘制，未施加 90° 旋转（`02_aegis_water_tungsten_drill.png` 可见）。
- **`N-02`**：`on_sig:post_load` 尚未将恢复的 KV 回填到整数 `state` 桶；`aegis_save_load_pause_and_2048_parity` 使用冷启动 `compact/project` 验证 `Fallback 2048`。
- **`N-03`**：Malis `tank-fabricator` 已可摧毁且 `mlogBeginBuild` 在 `y < 230` 时翻转，尚未接入敌方定时造兵循环。
- **`N-04`**：`try_place_fab` 硬编码 `pw=1`（未走电网可达校验）；`04_aegis_forward_core.png` 擦除 Malis 核心东侧露出一段原有暗墙区块。
- **`N-05`**：`Open-Aegis-Play.cmd` 未在交互桌面双击实测。
