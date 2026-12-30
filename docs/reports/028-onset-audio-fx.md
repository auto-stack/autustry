# PLAN-028 · Stage F：原版 GPL-3.0 音频、分层 BGM 与 Fx 爆炸/粒子特效交付

2026-12-30 · [归档计划](../plans/archived/028-onset-audio-fx.md) · [独立终审](../reviews/028-onset-audio-fx.md) · [实现与用例](../../examples/onset_play/README.md) · [素材归属](../../assets/ATTRIBUTION.md)

在 PLAN-027（Stage E · 第一关可玩垂直切片）的基础上，交付 **Stage F**：原样导入 **17 个** Mindustry `40da0047` GPL-3.0 `.ogg` 音频资产（3 首音乐 + 14 个 SFX），接入分层 BGM（`ambient` / `combat`）、空间 2D 音效（`play_sfx_at`）、3 个突发粒子发射器（`fx_dust` / `fx_spark` / `fx_explode`）与 4 槽位膨胀冲击波环（`fx_ring_0..3`），并在 **零源码改动** 的前提下基于 PLAN-024 确切提交（`auto-ui` `f88589b27a85505290061980ccda3441a3965536` + `auto-lang` `7e18869d7f`）独立构建 `--release` `age-2d-window.exe`，将加载 17 个原版 OGG 的单用例耗时从 debug `14.924s` 压至 `2.07s–3.10s`。

## 交付身份与等价映射

本次仅合入本地 `main`，**未推送远端**。

| 仓库 / 轨道 | 基线 | 审定提交 | 落地提交 | `range-diff` / 等价校验 |
| --- | --- | --- | --- | --- |
| Autustry `main`（文档同步） | `b698206` | `f430e54` | `f430e54` | Stage B–E 偏离登记与 Stage F–I 路线 |
| Autustry `main`（计划） | `f430e54` | `9b71424` / `e057deb` | `e057deb` | r2 发布播放器基线与 `execution_done` |
| Autustry `main`（实现） | `9b71424` | `25c7f46` | `7cec5db` | `25c7f46 = 7cec5db`（完全等价） |
| Autustry `main`（终审） | `25c7f46` | `7e27dd1` | `3936d4e` | `7e27dd1 = 3936d4e`（完全等价） |
| `auto-ui` / `auto-lang` | `f88589b27` / `7e18869d7f` | 零源码改动 | 未改动 | 隔离临时工作树构建后已清理 |

## 独立构建 `--release` 播放器

- 路径：`D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/bin/age-2d-window.exe`
- 体积 / 校验：`47,625,728` 字节，PE `magic=0x20b`，`SizeOfStackReserve=536870912`（`512 MiB`），SHA-256 `920F9FF20B2C1FE128D6D9D0033BEDBAF4BE28E92C00BF377ACBCFF322392FD3`。
- 实测收益（17 个原版 OGG 全量解码 + Auto 脚本编译）：debug 播放器 `14.924s` → `--release` 播放器 `2.07s–3.10s`（提速约 **6 倍**，为 Stage G–I 留出充裕性能裕量）。

## 验证结果（无 `--shots`，严格 `<= 10.000s`）

### 变基后 `main` 复跑（Stage F + Stage E 12/12 PASS）

| 套件 / 用例 | 耗时（秒） | 关键结果 |
| --- | ---: | --- |
| Stage F `audio_assets_and_manifest_parity` | 0.232145 | 17/17 `.ogg` SHA-256、`sound_assets=17`、`layered_bgm=2`、`particles=3` |
| Stage F `ambient_bgm_and_build_sfx_fx` | 2.496708 | `bgm={ambient:1.0, combat:0.0}`, `spatial=2`, `particles=22`, `sfx_count=6` |
| Stage F `evoke_fire_and_mine_beam_fx` | 2.467089 | `particles=14`, `has_shoot=true`, `has_mine=true` |
| Stage F `fabricate_stell_and_turret_fire_fx` | 2.589371 | `bgm={ambient:0.0, combat:1.0}`, `particles=152`, `tanks="1"` |
| Stage F `malis_core_explosion_and_victory_audio` | 2.379473 | `victory="true"`, `bgm="victory"`, `particles=160` |
| Stage F `fallback_2048_audio_fx_parity` | 2.071196 | `pack="fallback"`, `bgm={ambient:1.0, combat:0.0}`, `particles=16` |
| Stage E `manifest` | 0.139809 | `stage="F"`, 43 区域齐备 |
| Stage E `fabricate_stell_tank` | 2.274175 | `fabBlocked="1"`, `fabPowered="1"`, `tanks="2"`, `si="10"` |
| Stage E `rts_command_and_move` | 2.319130 | `tanks="3"`, `selectedTanks="2"`, `cmdOrders="1"`, `tank0Moved="1"` |
| Stage E `breach_turret_and_damage` | 2.640259 | `turrets="2"`, `turretShots="5"`, `malis1Hp="0"`, `enemyDef1Hp="0"` |
| Stage E `destroy_malis_cores_victory` | 3.098454 | `enemyCores="0"`, `malis1Hp="0"`, `malis2Hp="0"`, `victory="true"`, `enemyShots="1"` |
| Stage E `pack_2048_combat` | 2.851402 | `pack="fallback"`, `fabs="1"`, `tanks="3"`, `selectedTanks="2"` |

### 独立终审全阶段回归（30/30 PASS）

- Stage F `test_onset_audio_fx.py` **6/6 PASS**（`0.081s`–`2.091s`）
- Stage E `test_onset_combat.py` **6/6 PASS**（`0.107s`–`2.466s`）
- Stage D `test_onset_logistics.py` **6/6 PASS**（`0.106s`–`2.346s`）
- Stage C `test_onset_build.py` **6/6 PASS**（`0.179s`–`2.324s`）
- Stage B `test_onset_play.py` **6/6 PASS**（`0.178s`–`3.072s`）

## 演示入口与截图

- 一键启动：`D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/Open-Onset-AudioFX.cmd`
- 截图目录：`D:/autostack/plan-artifacts/plan-028/autustry-audio-fx/shots/`（`01_build_dust_fx.png`..`06_audio_fx_2048.png`，全部 6 张经高清目视核验通过）

## 非阻断说明与已知限制

- **`camera_shake` 避让**：预建 AGE 2D 播放器中 `fx2d.camera_shake` / `cam_shake` 会置位 `camera_fx_enabled = true`，导致后续 `script.rs` 强制 `camera2d.follow(ppos)` 覆写 `browse_camera` / `Siege Cam`。为保持零 Rust 改动与自由/围城镜头稳定，Stage F 暂不启用震屏，以粒子爆发与膨胀冲击波环提供视觉反馈（已登记于 [底层设计](../designs/age-2d-runtime.md#既有音频粒子与导航能力盘点供-stage-fh-复用)）。
- **无窗 mock 音频后端**：自动化验收校验 `sound_assets` SHA-256、`bgm_layer_weights`、`node_script_sfx_played` 与 `spatial_sfx_played`；真实扬声器播放需在交互桌面通过 `Open-Onset-AudioFX.cmd` 试听。
- **远端推送**：本次仅完成本地合入、归档与受护清理，未推送远端。
