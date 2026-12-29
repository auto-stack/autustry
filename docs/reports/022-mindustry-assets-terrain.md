# PLAN-022 · 导入 Mindustry 原始 GPL-3.0 素材并渲染原版分层地形贴图交付

2026-12-29 · [归档计划](../plans/archived/022-mindustry-assets-terrain.md) · [独立终审](../reviews/022-mindustry-assets-terrain.md) · [素材归属](../../assets/ATTRIBUTION.md) · [运行说明](../../examples/terrain/README.md)

按本仓继承自 Mindustry 的 `GNU GPL v3.0` 授权，将 Mindustry `40da0047a1b78bd11d384ca5ea82e5722b84e0b5` 的已编译整页图集（主包 4096 4 页 + 备包 2048 8 页）与 `onset.msav` 原样导入 `assets/`（15 个文件），并将 `examples/terrain/` 默认切换为直接绑定与渲染 **Mindustry 原始贴图**（保留 `--mode synthetic` 供诊断对照）。本次**零改动 AGE 2D / Rust**，直接复用 PLAN-021 已审 dev 播放器 `age-2d-window.exe`（`49BDD896…`）。

## 交付内容

- **仓内资产（`assets/`）**：`assets/sprites/sprites.aatls` + `sprites.png`～`sprites4.png`（主包 4 页 / 5,200 区域），`assets/sprites/fallback/sprites.aatls` + `sprites.png`～`sprites8.png`（备包 8 页 / 5,200 区域），`assets/maps/erekir/onset.msav`（`9a24aece…`），全部字节级 SHA-256 登记于 [assets/ATTRIBUTION.md](../../assets/ATTRIBUTION.md)。
- **真实 AATLS 绑定（`examples/terrain/build.py` + `terrain.at`）**：默认 `--mode mindustry` 直接读取仓内 `assets/`，精确切分 `*-edge`（96×96 → 3×3）、`*-large`（64×64 → 2×2）、`yellow-stone-vent1/2`（96×96）、`core-bastion` 与 `core-bastion-team-sharded`（128×128，静止核心不绘落地推进器），并按 `BlockRenderer.drawShadows` 生成 `1152×704` 双线性滤波 `shadow_map.png`（含 1 格边界填充、`alpha = 0.71`）。底部状态栏加宽至 `880px` 避免 `Fallback 2048` 标签换行重叠。

## 交付身份与等价映射

本次按用户授权仅合入本地 `main`，**未推送远端**。

| 轨道 | 基线 | 审定提交 | 落地提交 | `range-diff` / 等价校验 |
| --- | --- | --- | --- | --- |
| 计划 | `aca82578` | `d374856b` / `5a8e7836` / `24986611` | `24986611` | 语义基线 SHA-256 `d4ec2ebc…` 一致 |
| 实现 | `d374856b` | `7eba01e3` | `870b0f19` | `7eba01e = 870b0f1`（完全等价） |
| 终审 | `7eba01e3` | `3a5fa2a0` | `fab21c6a` | `3a5fa2a = fab21c6`（完全等价） |

## 验证结果与耗时

### 变基后 `main` 复跑（`mindustry` 模式，预建 `age-2d-window.exe`，无 `--shots`）

| 检查 / 用例 | 准备秒 | 检查秒 | 清理秒 | 内层合计秒 | 外层秒 | 关键结果 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `test_aatls.py` | 0.143742 | 0.628618 | 0.000624 | 0.772984 | 0.8132 | 仓内主/备 AATLS 各 5,200 区域通过 |
| `manifest` | 0.080608 | 0.036001 | 0.000236 | 0.116845 | 0.1735 | 嵌入页 SHA-256 与 `assets/` 逐字节一致 |
| `atlas_4096` | 0.082334 | 7.014198 | 0.001151 | 7.097683 | 7.1404 | 实测 GPU `32768`，注入 `--limit: 4096` |
| `atlas_2048` | 0.082896 | 5.165498 | 0.001208 | 5.249602 | 5.2947 | 实测 GPU `32768`，注入 `--limit: 2048` |
| `pack_switch` | 0.156259 | 6.853014 | 0.001580 | 7.010853 | 7.0722 | `kept_layer_state_across_warp: true` |
| `layers` | 0.088276 | 9.006757 | 0.003701 | 9.098733 | 9.1435 | `layer_checks: 7` |
| `camera` | 0.083227 | 7.228157 | 0.002847 | 7.314231 | 7.3634 | `ore_click_px: [1134, 451]`，reset 一致 |

全部 `<= 10.000s`，`py_compile` 4/4 通过。独立终审另已顺序复跑 `mindustry` 6/6（`0.096860s–6.761654s`）与 `synthetic` 6/6（`0.084800s–6.462044s`）全部通过，详见[独立终审](../reviews/022-mindustry-assets-terrain.md)。

### 实窗与截图

- 启动入口：`D:/autostack/plan-artifacts/plan-022/autustry-mindustry-terrain/Open-Mindustry-Terrain-Viewer.cmd`
- 截图目录：`D:/autostack/plan-artifacts/plan-022/autustry-mindustry-terrain/screenshots/`（`01_all_4096.png`..`11_camera_panned.png`）
- `live-loading.json`：`outcome: "ready"`，经 `WM_CLOSE` 正常退出。

## 收尾说明

- 已顺手修正 `docs/designs/autustry-game.md` 中的叠字（`原原创测试纹理路径` → `原创测试纹理路径`）。
- 未改动 `auto-ui` / `auto-lang` / `age-examples`，未写 `specs.json`，未推送远端。
- 当前验证范围仍为 The Onset 核心周边 36×22（792 格）静态分层地形，全图 512×512 与玩法模拟见后续规划。
