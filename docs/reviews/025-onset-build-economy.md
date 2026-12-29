# PLAN-025 独立终审报告 · Stage C：建造、采集、导管运输、发电与核心入库

- **Plan ID & Revision**: `PLAN-025`（`onset-build-economy`），`plan_revision: 1`
- **Review Scope**: `review_scope: final`
- **Verdict**: **`pass`**
- **Reviewer**: 独立终审子代理（与 T-01–T-05 实施会话隔离，只读代码与契约审计 + 独立复跑 Stage C 6/6 与 Stage B 6/6 + 全部 6 张截图目视核验 + 文档/链接/卫生核验；不修改任何代码、不编辑 `D:/autostack/autustry/docs/plans/025-onset-build-economy.md`、不合入、不推送）
- **Reviewed At**: 2026-12-30

## 1. 冻结基线与范围核验

| 仓库 | 工作树 / 路径 | 分支 | 基线 commit | 精确 `reviewed_commit` | 工作树状态 | `git diff --check` | `specs.json` |
|---|---|---|---|---|---|---|---|
| `autustry`（共享计划） | `D:/autostack/autustry` | `main` | `874baf866e3bc4b5f6359fc734ad091ed7edf2e1` | `3cdba3ecae4a7fee1e23f75a80fbe074e9426315`（PLAN-025 `execution_done`，`current_step: 5`） | 未改写 | — | — |
| `autustry`（实施工作树） | `D:/autostack/.wt/autustry-025/autustry` | `plan-025-onset-build-economy` | `874baf866e3bc4b5f6359fc734ad091ed7edf2e1` | `55763deff109144aad6e43a8e8ecf57e92d384b1` | clean（审后仅新增本文件独立 doc-only commit） | exit `0` | `0` |
| `auto-ui` | `D:/autostack/auto-ui` | `master` | `f88589b27a85505290061980ccda3441a3965536` | 无 PLAN-025 提交（零改动，仅存在用户原有并行 WIP） | 未触碰 | — | — |
| `auto-lang` | `D:/autostack/auto-lang` | `master` | `04a936b13fbb583b609d3b28c1f06f0f8cc3d701` | 无 PLAN-025 提交（零改动） | 未触碰 | — | — |

- **语义基线**：`D:/autostack/autustry/docs/plans/025-onset-build-economy.md` `plan_revision: 1` 的 §1–§8（`status: execution_done`）。
- **依赖关系**：`PLAN-024`（Stage B 预建播放器 `D:/autostack/plan-artifacts/plan-024/autustry-unit-control/bin/age-2d-window.exe`，SHA-256 实测一致：`AF6DBC5E3B6727D6C284CF04834511C8D150E12D563F17A1123F24EE8A5326FE`）与仓内 Mindustry `40da0047` GPL-3.0 原始图集及 `onset.msav`。
- **产物溯源核验**：
  - 产物根：`D:/autostack/plan-artifacts/plan-025/autustry-build-economy/`（含 `projects/{main,compact}`、6 张截图 `01_build_ghost.png`–`06_economy_2048.png` 与 `Open-Onset-Economy.cmd`）。
  - 核对 `projects/main/project/onset_play.at` 前缀与 `55763deff109144aad6e43a8e8ecf57e92d384b1` 源码完全一致，`project.json` 节点脚本绑定为单入口 `dispatch`（`typed_ffi: true`），`metrics.json` 登记 `stage: "C"` 与主备各 `14` 个 AATLS 区域。
  - 产物目录与工作树内 `specs.json` 数量均为 `0`。
- **审阅限制**：按 `affects: [autustry]` 与测试纪律未执行 `cargo build` / `cargo test`；本次独立复跑全部 Stage C `test_onset_build.py` 6/6 与 Stage B `test_onset_play.py` 6/6、代码与契约审计、全部 6 张截图目视核验、`py_compile` 与 Markdown 相对链接检查。Stage A `test_onset.py` 9/9 引述 PLAN-023 未改动工程与未改动播放器的复用证据（`task-1802`）；实窗 `--window --staged-loading` 结合 §9 记录的清醒桌面 `staged.py` `PASS` 与最终 `dispatch` 构建直跑证据综合评估（见第 6 节说明）。

## 2. 验收标准（`AC-01`–`AC-05`）与代码证据映射

| AC | 结论 | 代码、契约与测试证据 |
|---|---|---|
| **AC-01** | **通过** | `examples/onset_play/build.py` 中 `UNIT_REGIONS` 包含 5 个 Stage B 区域 + 9 个 Stage C 区域（共 14 个原版 AATLS 区域），经 `_inject_unit_pages` 完整绑定并校验 SHA-256 至 `tileset_4096.json` 与 `tileset_2048.json`；`_build_map_tile_kind(msav)` 直接从 `onset.msav` 扫描 `BASIN_BOUNDS = (255, 305, 385, 420)`，以水平区间压缩自动生成 `is_core_tile(tx, ty)` 与 `map_tile_kind(tx, ty)`（零硬编码手写地图）。本次独立复跑 `test_onset_build.py --case manifest` 通过（`0.101508s` / outer `0.1388s`），确认 512×512、`stage == "C"`、无残留 `.msav`、全部图集 SHA-256 一致、起始盆地 `ore-wall-beryllium >= 6`、`vent >= 9`、主备 14 区域齐备。 |
| **AC-02** | **通过** | 审计 `tests/inspection/test_onset_build.py` 与依赖 `tests/client/menu_probe.py` 全调用路径（含错误与缓存未命中分支）：**零隐式编译/构建回退**，仅运行预建 `age-2d-window.exe` 与预建项目；强制 `limit_sec=9.4` 子进程超时与 `> 10.0s` `TimeoutError`。完整覆盖正向与负向行为不变量：非矿空地钻头拒建 + 4× 旋转 + 有效虚影与建造（`build_ghost_and_rotate`）、钻头激光采矿 + 9 格西向导管运矿入库核心实时增数（`mine_and_transport_to_core`，`mined=3, beryllium=104`）、非喷口拒建 + `3×3` 喷口涡轮发电 `+60`（`turbine_power_on_vent`，`power=60, beryllium=90`）、墙体与 2×2 钻头子格 `(289, 406)` 拆除全额退款（`wall_and_deconstruct_refund`，`walls=0, bores=0, beryllium=150`）、`4096 → 2048` 切包保留全部已建经济状态（`pack_2048_economy`，`pack=fallback, bores=1, ducts=3, walls=1, beryllium=101`）。本次独立复跑 6/6 全通过，内层与外层 wall 均严格 `<= 10.000s`（最大外层 wall `7.7362s`）。 |
| **AC-03** | **通过** | 核验 `D:/autostack/plan-artifacts/plan-025/autustry-build-economy/Open-Onset-Economy.cmd` 存在且准确启动 `D:\autostack\plan-artifacts\plan-024\autustry-unit-control\bin\age-2d-window.exe --project "%~dp0projects\main\project" --window --staged-loading`；全部 6 张截图（`01_build_ghost.png`–`06_economy_2048.png`）经高清目视核验准确清晰且四边 HUD 无任何重叠（见第 5 节）；实窗启动方面，清醒桌面下 `staged.py --external-project` 实测 `PASS`（`6.6800s`，`ready@5.234803s`），最终 `dispatch` 构建在 01:53 DWM 4 Hz 节流下直跑 `--window --staged-loading` 于 `ready@8.633s` / handoff `8.683s` 正常退出 `rc=0`（快于同条件未改动 PLAN-024 对照 `9.281s`；详见第 6 节说明）。 |
| **AC-04** | **通过** | 本次独立复跑 Stage B `tests/inspection/test_onset_play.py` 6/6（针对 PLAN-025 新建工程 + PLAN-024 播放器）全部通过且单项严格 `<= 10.000s`（最大外层 wall `8.5553s`）；Stage A `test_onset.py` 9/9 复用 PLAN-023 未改动工程与未改动播放器证据（`task-1802`，`0.219514s`–`7.143864s`，outer `0.2592s`–`7.1853s`）；本次独立核验 `py_compile` 3/3 OK、Markdown 相对链接 `838/838`（`0` 断链）、`git diff --check` exit `0`、`specs.json == 0`。 |
| **AC-05** | **通过** | 本次独立终审（`T-06`）完成全部基线、代码、测试、视觉与文档核验，出具 **`pass`**。 |

## 3. 规范增量（`SD-01`）与代码重构核对

- **SD-01 · `docs/designs/autustry-game.md`**：准确记录 Stage C 零改动 `auto-ui`/`auto-lang` 复用 PLAN-024 播放器、保留左侧栏坐标不变、新增顶部资源栏与右侧建造栏（`1–6` 工具 + `R` 旋转）、主备 14 区域 AATLS 绑定、`onset.msav` 生成 `map_tile_kind(tx, ty)`、直接整数桶 `state.*`、`zone_gen` 懒生成对象池、单精灵不透明 `duct-top-0`、绿/红虚影、`plasma-bore` 激光采矿、`duct` 运矿入 `core-bastion`、`turbine-condenser` 喷口发电（`+60`/2× 加速）、含多格建筑子格命中的全额拆除退款与 `4096 ↔ 2048` 切包状态保留，与实际实现完全一致。
- **作用域内等价优化核查**：
  - 单入口 `pub fn dispatch(ctx str) Str` 统一派发 5 类事件（`update` / `tile_click` / `ui_action` / `signal` / `ready`），规避 `script_vm.rs` 按唯一 hook 名重复编译字节码，启动与运行热路径无语义偏差且零 workaround。
  - `zone_gen` 懒生成对象池与 `on_sig("zone_entered")` 中 `spawn_active_cmds` + `need_restore` / `restore_all_visuals` 协同一致，切包后完整重建并归位所有已建建筑与运输中物品。
  - O(1) 瓦片占用表 `"occ_b"` 与 `"ds"` 在放置与拆除（含 2×2 钻头 4 格与 3×3 涡轮 9 格全占地清理）中成对维护，无残留占用泄漏。
  - 节点 ID 缓存（`nid_pl/sh/hu/ce` 与物品 `nid/ng`）均绑定 `zone_gen`，跨 zone 切包自动失效刷新，无悬空节点句柄风险。
- **另行声明的文档更新**：`docs/roadmaps/autustry.md`、`examples/onset_play/README.md`、`README.md` 均与实际实现与回归命令同步，未写入 `specs.json`。`supersedes_spec_components: []`、`new_spec_components: []`、`touched_goals: []`。

## 4. 本次独立复跑实测结果与耗时

### 4.1 机器占用检查与会话执行总览

两次独立测试运行前均即时检查 `Win32_Process`（`cargo.exe` / `rustc.exe` / `rust-lld.exe` / `link.exe`），结果均为 **`OCCUPANCY_IDLE`**（资源等待 `0.0000s`）。均使用预建 PLAN-024 dev 播放器（`age-2d-window.exe`）与预建 PLAN-025 工程，无任何隐式编译。

| 测试模块 / 实际范围 | 结果与执行/排除计数 | Preparation/build | Discovery | Tests (sum of cases) | Cleanup | Total wall time |
|---|---|---:|---:|---:|---:|---:|
| Stage C `tests/inspection/test_onset_build.py`（6 项顺序执行，无 `--shots`） | **6/6 PASS**（0 skipped, 0 excluded） | `0.0000s`（复用预建产物） | N/A（显式 `--case`） | `32.0633s`（内层和） | 含于各用例（`0.0041s`） | **`32.2788s`** |
| Stage B `tests/inspection/test_onset_play.py`（6 项顺序执行，针对 PLAN-025 工程） | **6/6 PASS**（0 skipped, 0 excluded） | `0.0000s`（复用预建产物） | N/A（显式 `--case`） | `40.3666s`（内层和） | 含于各用例（`0.0057s`） | **`40.5964s`** |
| 卫生检查（`py_compile` 3 文件 + Markdown 相对链接 838 项 + `git diff --check` + `specs.json` + SHA-256 + 产物溯源） | **ALL PASS**（0 errors, 0 broken links） | `0.0000s` | — | `< 1.0s` | `0.0000s` | `< 1.0s` |
| Stage A `tests/inspection/test_onset.py`（**复用证据**，PLAN-023 `autustry-onset512/projects` + PLAN-024 播放器，`task-1802`） | **9/9 PASS**（复用，未改动对象未重跑） | — | — | `0.219514s`–`7.143864s`（outer `0.2592s`–`7.1853s`） | — | 引述 §9 |

### 4.2 新增用例逐项实测表（`tests/inspection/test_onset_build.py` 6/6，无 `--shots`）

| New case ID | What behavior and oracle it tests | Profile | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | 外层 `wall_s` | Result / `<=10s` gate |
|---|---|---|---:|---:|---:|---:|---:|---|
| `test_onset_build.py::manifest` | 校验主备 `512×512`、`stage=="C"`、无 `.msav`、图集 SHA-256、`ore_wall_beryllium>=6`、`vent>=9` 及主备全部 14 个 AATLS 区域 | prebuilt dev (`age-2d-window.exe`) | `0.069326` | `0.031960` | `0.000223` | `0.101508` | `0.1388` | **PASS**（`<= 10.000s`） |
| `test_onset_build.py::build_ghost_and_rotate` | 非矿空地钻头拒建（负例）、`Rotate [R]` 4× 回东、有效墙矿旁虚影预览并放置钻头，断言 `bores=="1", beryllium=="110", dirName=="East", toolName=="Plasma Bore"` | prebuilt dev | `0.067919` | `5.321317` | `0.000707` | `5.389943` | `5.4226` | **PASS**（`<= 10.000s`） |
| `test_onset_build.py::mine_and_transport_to_core` | 放置东向钻头 + 9 格西向导管链通往 `core-bastion`，步进 15 帧采矿与运矿入库，断言 `bores=="1", ducts=="9", mined>=3 (实测 3), beryllium==101+mined (实测 104)` | prebuilt dev | `0.066377` | `7.636395` | `0.000711` | `7.703483` | `7.7362` | **PASS**（`<= 10.000s`） |
| `test_onset_build.py::turbine_power_on_vent` | 非喷口空地涡轮拒建（负例）、于 `(289, 395)` 完整 `3×3` 喷口放置涡轮，断言 `power=="60", beryllium=="90"` | prebuilt dev | `0.069189` | `5.204073` | `0.000809` | `5.274071` | `5.3107` | **PASS**（`<= 10.000s`） |
| `test_onset_build.py::wall_and_deconstruct_refund` | 建造铍墙 (`-6`) 与 2×2 钻头 (`-40`) 后切拆除工具，分别点击墙体与钻头右下子格 `(289, 406)`，断言全额退款 `walls=="0", bores=="0", beryllium=="150"` | prebuilt dev | `0.066705` | `6.132506` | `0.000849` | `6.200059` | `6.2350` | **PASS**（`<= 10.000s`） |
| `test_onset_build.py::pack_2048_economy` | 建造钻头 + 3 导管 + 1 墙后点击 `Fallback 2048` 切入 `onset_2048`，断言 `current_map=="onset_2048", pack=="fallback", bores=="1", ducts=="3", walls=="1", beryllium=="101"` | prebuilt dev | `0.171131` | `7.222388` | `0.000750` | `7.394268` | `7.4314` | **PASS**（`<= 10.000s`） |

### 4.3 Stage B 回归逐项实测表（`tests/inspection/test_onset_play.py` 6/6，针对 PLAN-025 工程）

| Case ID | `prep` (s) | `checks` (s) | `cleanup` (s) | 内层 `seconds` | 外层 `wall_s` | 退出码 | 关键观测 | Result / `<=10s` |
|---|---:|---:|---:|---:|---:|---:|---|---|
| `manifest` | `0.154168` | `0.034325` | `0.000238` | `0.188730` | `0.2250` | `0` | 512×512、图集 SHA-256、Stage B 5 区域齐备 | **PASS** |
| `spawn_and_fly` | `0.209811` | `7.390024` | `0.000736` | `7.600571` | `7.6312` | `0` | `player_pos: [283.364, 397.636]`, `camera_center: [283.364, 397.636]` | **PASS** |
| `aim_and_fire` | `0.065099` | `8.448580` | `0.001756` | `8.515435` | `8.5553` | `0` | `shots: "1"`, `status: "Firing"` | **PASS** |
| `camera_modes` | `0.079225` | `8.397132` | `0.001230` | `8.477587` | `8.5199` | `0` | `follow: "true"`, `cam_center: [277.0, 404.0]` | **PASS** |
| `pack_2048` | `0.230686` | `7.678194` | `0.001017` | `7.909897` | `7.9472` | `0` | `player_pos: [280.818, 400.182]`, `pack: "fallback"` | **PASS** |
| `pack_switch_and_layers` | `0.083177` | `7.590486` | `0.000718` | `7.674381` | `7.7137` | `0` | `kept_dark_off: true`, `pack: "fallback"` | **PASS** |

## 5. 全部 6 张截图目视核验结论

**结论：全部通过，零 HUD 重叠。** 逐张高清读取 `D:/autostack/plan-artifacts/plan-025/autustry-build-economy/screenshots/` 下 6 张冻结截图：

- `01_build_ghost.png`：顶部资源栏显示 `Be: 150 Gr: 50 Pwr: +0 Mined: 0 Bores: 0 Ducts: 0`，右侧建造栏 `[3] Bore (40)` 绿点激活、`Tool: Plasma Bore`、`Dir: East`、`Face Be wall`（前序空地负例拒建提示）；地图中半透明绿色 2×2 `plasma-bore` 虚影准确吸附在 `(288, 405)` 紧邻右侧 `ore-wall-beryllium` 墙矿，飞船 `evoke` 悬停于核心与矿壁之间。
- `02_mining_and_ducts.png`：顶部资源栏 `Be: 101 Gr: 50 Pwr: +0 Mined: 0 Bores: 1 Ducts: 9`，已切回 `[1] Fly / Fire`；地图中 `(288, 405)` 处 `plasma-bore` 朝东射出清晰金色 `minelaser` 光束击中墙矿，9 段西向导管箭头整齐指向 `core-bastion`，3 颗绿色 `item-beryllium` 矿石沿导管向西移动。
- `03_core_delivered.png`：顶部资源栏实时增至 `Be: 104`、`Mined: 3`（底部状态栏同步为 `Be: 104`），导管链上仍有 4 颗铍矿继续向核心输送，证明采矿→运输→核心入库闭环实时生效。
- `04_turbine_vent.png`：顶部资源栏 `Be: 90`、`Pwr: +60`（底部状态栏同步），右侧显示 `Placed Turbine`；地图中 3×3 `turbine-condenser` 与旋转转子精准落座于北方 `(289, 395)` 地热喷口。
- `05_deconstruct_refund.png`：顶部资源栏全额恢复 `Be: 150`、`Bores: 0`、`Ducts: 0`，右侧 `[6] Deconstruct` 激活并提示 `Removed Bore`；地图中原墙体与 2×2 钻头彻底清除无残影。
- `06_economy_2048.png`：底部状态栏切换为 `Fallback 2048 / Be: 101`，顶部资源栏保持 `Be: 101 Bores: 1 Ducts: 3`；地图中核心旁 `beryllium-wall`、3 段西向导管及在途铍矿、`plasma-bore` 与激光在 2048 备包下均完整重建且清晰锐利。

## 6. 非阻断说明与审阅局限（Non-blocking Notes）

1. **实窗 `staged.py` 与 DWM 4 Hz 节流说明**：清醒桌面下 `staged.py --external-project` 已测得 `PASS`（`6.6800s`，`ready@5.234803s`）；在最终单入口 `dispatch` 构建后的 01:53 息屏/闲置 DWM 4 Hz（`250ms`/present）节流时段，直跑 `--window --staged-loading` 于 `ready@8.633s` / handoff `8.683s` 正常退出（`rc=0`，快于同条件下未改动的 PLAN-024 对照 `9.281s`），而 `staged.py` 内置 `8.8s` `remaining()` 截止线加 `0.3s` handoff 等待在 4 Hz 节流下对两版同时触顶。该现象属宿主桌面 DWM 节流环境因素而非代码回归；如需留档最终构建的 `staged.py` 日志，可在清醒桌面下补跑一次（非阻断）。
2. **有电钻头 2× 加速的断言覆盖**：`onset_play.at` `step_economy` 已实装 `if state.get_i32(me, "power", 0) > 0 { step_p = 2 }`（无电 2 tick/矿、有电 1 tick/矿，严格 2×）；`turbine_power_on_vent` 当前断言 `+60` 电力与非喷口拒建，未在同用例中联动建造钻头比对产量速率，后续 Stage D 扩展测试时可补加一条联合断言。
3. **跨包切换时的激活虚影**：`on_sig("zone_entered")` 递增 `zone_gen` 并完整恢复飞船与所有已建建筑/物品，未自动重建当前选中的建造虚影（需再次点击工具键按需懒生成）。因正常切包前或切包后选工具即可触发，且 `pack_2048_economy` 先切回 `[1] Fly / Fire`，当前无缺陷。
4. **物品对象池容量与 `duct-bottom` 绑定**：Plan §2 初稿提及 12 格物品池，实装按单入口性能预算采用 8 格物品槽（`930000..930007`），满足起始盆地导管链运力且与 `SD-01` 一致；`duct-bottom` 已按 `AC-01` 完整绑定于主备 14 区域，渲染侧因 `duct-top-0` 为完整不透明 32×32 贴图而采用单精灵渲染（已在 `SD-01` 与 `examples/onset_play/README.md` 明确说明）。

## 7. 冻结文档增量与待闭环门禁

- **冻结实施提交**：`55763deff109144aad6e43a8e8ecf57e92d384b1`（`autustry` 分支 `plan-025-onset-build-economy`，7 文件，+1551/-56：`README.md`、`docs/designs/autustry-game.md`、`docs/roadmaps/autustry.md`、`examples/onset_play/README.md`、`examples/onset_play/build.py`、`examples/onset_play/onset_play.at`、`tests/inspection/test_onset_build.py`）。本次终审仅新增本文件 `docs/reviews/025-onset-build-economy.md`（独立 documentation-only commit），`reviewed_commit` 保持不变。
- **待闭环门禁（`T-07 merge`）**：由主协调会话更新共享计划 `D:/autostack/autustry/docs/plans/025-onset-build-economy.md` §9 简短 `stage: review` 回执并置 `status: reviewed`；合入 `main`、归档计划与清理工作树留待用户审阅后授权执行，本轮不合入、不推送。
