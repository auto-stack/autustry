# Stage N · Sector 88: Aegis (`examples/aegis_play/`)

Erekir 第二关 `aegis.msav`（`400×400`、`576` 建筑中心、`2` 座核心）完整可玩包，复用 Mindustry `40da0047a1` GPL-3.0 素材与 PLAN-028 预建 `--release` `age-2d-window.exe`（零改动 `auto-ui` / `auto-lang` / Rust）。

## 构建与启动

```bash
python examples/aegis_play/build.py --out <out>/projects/main --limit 4096
python examples/aegis_play/build.py --out <out>/projects/compact --limit 2048
```

产物启动器：`D:/autostack/plan-artifacts/plan-036/autustry-aegis-campaign/Open-Aegis-Play.cmd`

## 核心特性

- **预建 Sharded 电网**：3 座 `turbine-condenser`（`+180 Pwr`）与 `beam-node` 链，正交/邻近 10 格光束供电。
- **水-电-钨生产链**：`vent-condenser`（`3×3` 喷口校验，产 `30 water/s`）→ `reinforced-conduit` / `reinforced-liquid-router` / `reinforced-bridge-conduit`（2–4 格桥接）液体 BFS → `impact-drill`（`4×4` 钨矿校验 + 通电/通水双门控）开采 `tungsten`。
- **钨墙、雷达与前线核心**：`tungsten-wall`（`6 Tu`）、`radar`（通电揭开 `34` 格战争迷雾）、3 处真实 `4×4` `core-zone` 前线核心（空地与敌核存活双守卫）。
- **Malis 战斗与战役解锁**：摧毁 Malis 核心 `(103, 162)` 达成胜利并解锁 **`Sector 41: Lake`**（`Campaign [C]` 可见）。
- **真暂停、3 槽存读档与 `4096 ↔ 2048` 切包状态重放**：内置 `aegis.tungsten` 原版启示提示（`Guide [L]`）。

## 回归测试

```bash
python tests/inspection/test_aegis_play.py --root <out>/projects --player <age-2d-window.exe> --case <case>
```
