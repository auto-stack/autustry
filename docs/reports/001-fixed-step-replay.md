# PLAN-001 · AGE 2D 固定步与回放的验证记录

2026-12-27，Windows x64。对应[计划](../plans/001-fixed-step-replay.md)、[接口说明](../designs/fixed-step-replay.md)和[独立复审](../reviews/001-fixed-step-replay.md)。交付范围是 AGE 2D 的可选整数模拟、命令队列及回放。引擎实现位于 `auto-ui` 的 `plan-001-fixed-step` 分支和本仓 [固定步补丁](../../engine/age-2d-fixed-step.patch)。没有改旧样例的玩法或启用固定步。

## 候选与边界

- Autustry `6f86bd9 → b2b908e`。auto-ui `c1de06bdd → 34a7fa716` 建立独立的拾取补丁基线，`ae4d72e51` 对齐驱动锁文件。固定步代码、单元测试和修复分别为 `eec2dab9c`、`6e6f372c2`、`935564983`、`9c8769f87`。auto-lang `65a33ebc6`，age-examples `db40e275c`。原工作区的额外改动不计入上述版本。
- 从驱动目录用 `cargo build --locked --bin age-2d-window --bin age-2d-studio -j 3` 准备 dev 产物，`cargo test --locked --lib --no-run -j 2` 准备 test 产物。候选播放器 SHA-256 为 `9AFEEF8CC45685C050FD992345D5D17BB6017B02D593B1589403D770A34CD921`，Studio 为 `75CE6C6792A9BCED5D5365EBB4CF72736FDE835DE9A948F99CAAB1FBBA43F56F`。旧版对照分别为 `7EB377F51A8EC82672F26A26B17378B25E8F9B8160D2B7C4777FB811D005E9E5`、`5884CD04E2F0AE23F6BFF9363A849EF966AEF1337D8A7B696CBD9B1156D35F8A`。
- 数据路径为 `D:\autostack\plan-artifacts\plan-001\autustry-fixed-step`。保留人是 PLAN-001 执行者，待引擎主分支与本机开发中的 WindRest 变更协调后复测再清理。原始输入、失败报告和冻结播放器均保留。独立运行各目标，未执行全仓联合验证。另有其他任务构建占用，首次等待窗口从 13:35:40 到 13:39:49，穿插开发和检查，未单独计净等待。没有停止其他进程。
- 旧样例与 WindRest 检查器沿用已有规模。后者只在名为 release 的目录找文件，实际使用上述 dev 二进制经哈希核对的副本。没有构建发布包。时间单位为秒，外层含进程启动。未拆分的阶段记为“含”，共用准备时间只列一次。多项工作重叠，不汇总伪造总墙钟。

## 执行结果

| 模块 | 结果 | 准备 | 发现 | 测试 | 清理 | 外层 |
|---|---|---:|---:|---:|---:|---:|
| 冻结旧驱动编译 | 成功 | 90.712430 | — | — | — | 90.712430 |
| 候选驱动最终增量构建 | 成功 | 23.845019 | — | — | — | 23.845019 |
| Rust test 最终增量构建 | 成功 | 14.401731 | — | — | — | 14.401731 |
| Rust fixed_replay_ | 7/7 | 共用 | 0.076147 | 2.561335 | 含 | 2.757556 |
| Rust 旧用例 | 6/6 | 共用 | 0.064895 | 10.415955 | 含 | 10.629079 |
| verify_fixed.py 未加 --pack | V02/V04/V06，14/14 | 共用 | 含 | 3.945570 | 含 | 4.077279 |
| verify_fixed.py --pack --case v07 | V07 6/6，另重跑 V02.bulk | 0.697271 打包，含在右列 | 含 | 4.554691 | 含 | 4.667267 |
| verify_fixed_window.py | V06/V08，2/2 | 共用 | 含 | 6.703601 | 含 | 6.822082 |
| 故障窗口的 --record 另进程 --replay | 1/1，预期退出码 1 | 共用 | 含 | 含 | 含 | 0.388635 |
| verify.py --pack 旧 / 新 | 各 9 目录 + 1 PCK | 共用 | 含 | 含 | 含 | 42.411157 / 19.362543 |
| WindRest 原始项目目录 旧 / 新 | 各 1/1 | 共用 | 含 | 6.644492 / 6.479107 | 含 | 6.798129 / 6.633620 |
| WindRest 同步生成 | 副本 7 区 | 1.117382 | — | 含 | 含 | 1.117382 |
| W2D25 --skip-chains 旧 / 新 | 各 1/1 | 含打包 | 含 | 含 | 含 | 12.643494 / 8.225583 |
| 额外开发版引擎快照 | 构建成功 | 79.742488 | — | — | — | 79.742488 |
| 额外开发版 10 区目录 / PCK | 两次功能核对通过，均超过 10 秒 | 含打包 | 含 | 24.387974 / 33.698831 | 含 | 24.504368 / 33.837054 |

Rust 发现共 157 个测试。逐项运行已构建二进制的 `--exact <完整名称> --nocapture`，环境 `RUST_MIN_STACK=16777216`。共选中 13，未选 144。旧模块前缀为 tile_click_routes、test_w2d19_adaptive_ui、test_w2d20_node_scripts、test_p8a_generic_kv、test_p9_scripting35、test_p15_typed_script3。未执行 W2D22/23 串联、全量引擎测试和跨平台浮点模拟。

## 逐项耗时

以下是最终候选数据，均含各用例自身设置、断言和清理。正式新增用例及实际采用的分组脚本均在 10 秒内。独立复审的重复运行另见复审记录。

| 入口或用例 | 耗时（秒） | 结果 |
|---|---:|---|
| `window2d::script_vm::fixed_vm::tests::fixed_replay_vm_isolates_calls_and_rejects_side_effects` | 0.2194407 | 通过 |
| `window2d::script_vm::fixed_vm::tests::fixed_replay_vm_rejects_world_access_at_load` | 0.2424482 | 通过 |
| `window2d::tests::fixed_replay_tests::fixed_replay_controls` | 0.4185225 | 通过 |
| `window2d::tests::fixed_replay_tests::fixed_replay_fault_is_atomic` | 0.4628327 | 通过 |
| `window2d::tests::fixed_replay_tests::fixed_replay_frame_pacing` | 0.6443383 | 通过 |
| `window2d::tests::fixed_replay_tests::fixed_replay_overload` | 0.2325748 | 通过 |
| `window2d::tests::fixed_replay_tests::fixed_replay_schema` | 0.3409609 | 通过 |
| `window2d::tests::test_p15_typed_script3_ffi_coros_fx_and_save_load` | 1.5295001 | 通过 |
| `window2d::tests::test_p8a_generic_kv_scene_nodes_raycast_and_sandbox` | 2.4440070 | 通过 |
| `window2d::tests::test_p9_scripting35_timers_areas_projectiles_lights_particles_audio_i18n_and_platformer` | 1.3093411 | 通过 |
| `window2d::tests::test_w2d19_adaptive_ui_layout_focus_click_and_multi_resolution` | 2.2649256 | 通过 |
| `window2d::tests::test_w2d20_node_scripts_bidirectional_commands_ui_and_hot_reload_exports` | 2.6506538 | 通过 |
| `window2d::tests::tile_click_routes_visible_grid_cells_after_ui` | 0.2172819 | 通过 |
| `v02.bulk` | 0.255724100 | 通过 |
| `v02.single` | 0.276827200 | 通过 |
| `v02.split` | 0.302152500 | 通过 |
| `v02.zero` | 0.313988400 | 通过 |
| `v02.replay` | 0.279980100 | 通过 |
| `v04.late` | 0.271510500 | 通过 |
| `v04.duplicate` | 0.259367700 | 通过 |
| `v04.unknown` | 0.246753000 | 通过 |
| `v04.stale` | 0.262852500 | 通过 |
| `v04.swapped` | 0.302468100 | 通过 |
| `v06.control-on` | 0.271358200 | 通过 |
| `v06.control-off` | 0.264683000 | 通过 |
| `v06.fault-on` | 0.259923500 | 通过 |
| `v06.fault-off` | 0.266095900 | 通过 |
| `verify_fixed.py` | 3.945569600 | 通过 |
| `prepare.pack` | 0.697270800 | 通过 |
| `v02.bulk` | 0.279046600 | 通过 |
| `v07.bulk` | 0.716066200 | 通过 |
| `v07.single` | 0.619601900 | 通过 |
| `v07.split` | 0.538482000 | 通过 |
| `v07.zero` | 0.506245000 | 通过 |
| `v07.replay` | 0.515878000 | 通过 |
| `v07.wrong-content` | 0.506134000 | 通过 |
| `verify_fixed.py` | 4.554690900 | 通过 |
| `v06` | 3.123720900 | 通过 |
| `v08` | 3.473399400 | 通过 |
| `verify_fixed_window.py` | 6.703601400 | 通过 |

## 核心观察

1. 批量、逐步、0+1+4+595、分段帧差和跨进程回放均得到 q 序列 7、8、5，600 步为 602。首三条命令提交 1、2、3，执行 2、3、1。交换负载后首步为 3。超载丢时 108,333,335 ns，下一帧只走一步。暂停单步、恢复、清队列、跨会话拒绝、旧动作拒绝及恢复后的再失败均有独立断言。
2. V06 实际除零在沙盒开关两种情况下都停在第 3 步，暂存值 4，已提交步数 2、q=8。窗口无预置命令，已提交 q=2，录制再次回放同样报错，未进入第 4 步。V08 只向测试子窗口投递 Win32 消息。关闭弹窗、重复键、焦点切换后有效命令各一次，目标步号 21、21、37、37，最后 57 步 q=269。不同运行可在不同停止步关闭。
3. V07 对照包只有六项素材。独立目录只有播放器与 PCK，输入输出在目录外，错误指纹在步 0 拒绝。历史样例旧版和新版均得到 win/map/pck 的 script_ticks 1960/1920/1920，fixed_ticks 均 0，Script3 调用 9362/9364/9364。
4. 原始 7 区项目直接复用 `verify_w2d_25.py` 的 37 个动作，项目文件哈希 `7e9e469296a06a603311fab13b4b7d98b4ea92a0e4d5d41f0748118d0877031f`。新旧均走完七区，执行 201 条脚本命令，脚本错误 0，存读档核验通过，6 张 PNG 一致。原始生成校验会失败，原因是同提交的生成器未输出 ui_bamboo 和农场 camera_bounds、camera_zoom。只在临时副本运行 `tools/sync_auto_zones.py`，新旧使用同一副本通过 `verify_w2d_25.py --skip-chains --save-shots <目录>`。纯 Auto 包 49 个文件，七区截图逐一哈希相同。原始检出保持不变。
5. 补充检查使用主检出的开发中版本，独立于上述提交。临时引擎源码保留角色、剑术和手柄路径，手工合入固定步增量。其播放器为 `C2034C2598CF1DA5E4C8672B179EE1D3AE3CDED3EB3C17928F24C36DFFBC35C9`。开发版验证器还按九区断言，项目已含第十区。临时验证副本保留 45 条原动作和玩法检查，区域预期改为十区，加入访问 slime_meadow、推进、截图三个动作。目录及 205.56 MiB PCK 共用输入，均返回农场，331 条脚本命令、55 个角色图层、0 脚本错误，20 个对照字段与 9 张 PNG 一致。此补充调查耗时超过每日新增用例预算，未计入正式新增测试。没有改写主检出的脚本、素材或引擎。

## 修复和未通过的尝试

- 初次 locked 构建 0.388847，拒绝过时锁文件。离线同步依赖后预热编译 281.419827，在实现尚未接通时中止。隔离旧源码第一次编译 211.780863，缺同级 include 依赖，按同一提交补齐后成功。候选前两次 dev 构建 101.589116 和 32.371343，首次 test 准备 75.951783。
- 旧 W2D25 生成检查 0.920146 在加载播放器前失败。见上文对照。首个 v02.bulk 0.560160 误拒未使用的标准库 ListPush，改为检查入口可达函数并保留全部导入校验，复跑 1.158413 通过。
- 无截图优化前 V02/V04/V06 外层分别为 10.018324、9.936846、4.981372，脚本内分别为 9.802812、9.745460、4.790137。V07 验证断言通过，但脚本 23.895957，外层 24.095343，超时。错误内容项曾耗时 9.941770。去掉无截图固定回放里的设备和离屏目标创建后，按相同断言复测，整组降到 4.554691。
- 初次 Rust 固定步检查 4.761735，6 通过，重复节点测试在构造 JSON 时下标越界，改为追加数组后重新编译复测。首轮窗口 V08 2.650654 未等到首帧呈现，关闭时命令尚未进入目标步，测试改为先等待子窗口消息循环与首帧，然后验证实际录制和重放。原始失败与最新通过记录均留存。

## 合并后核对

Autustry 本地 main 于 2026-12-27 从 `6f86bd9` 快进到 `ff91768`，含复审文档提交 `995cc09`。合并后执行以下检查。

- 在单独的 Git 索引中从 `c1de06bdd` 先后应用本仓的两个补丁，耗时 0.407051 秒。结果与引擎提交 `9c8769f87` 的 Git 树均为 `eefd5ef4fac501e4dac84e886ebf334e014f20d9`，逐文件无差异。冻结二进制、依赖、输入和测试与复审时一致。
- 13:59:37 与 13:59:50 检查全机无其他测试或编译占用，等待 0。使用已准备的 dev/test 文件。合并后 `python -B tools/verify_fixed.py --player <player> --studio <studio> --pack` 一次执行全部 20 个用例及打包，20/20，0 跳过，打包 0.8513554 秒，含打包脚本 8.2954988 秒，外层 8.4597007 秒。13 项 Rust 目标复测全部通过，144 项未选，发现 0.072796 秒，测试 11.314817 秒，外层 11.525852 秒。清理未拆分。其余旧脚本与窗口使用同一版本既有证据。
- 开发版快照另跑 v02.bulk 通过，0.2274889 秒，脚本 0.326314 秒，外层 0.430324 秒。保留两种引擎源代码的区别。标准补丁适用于文档指定的干净版本，主检出的未提交变动与标准补丁在 Cargo.lock、age-2d-window.rs、window2d/mod.rs、window2d/schema.rs 有上下文冲突。本地另备 `live-ui/age-2d-fixed-step-local.patch`，不含快照的绝对依赖路径，已在开发中主检出通过 `git apply --check`。没有修改该检出。待主检出的开发工作完成后，再将引擎分支整合到 auto-ui 默认分支并核对实际合并结果。

| 合并后复测 | 秒 | 结果 |
|---|---:|---|
| `window2d::script_vm::fixed_vm::tests::fixed_replay_vm_isolates_calls_and_rejects_side_effects` | 0.3757534 | 通过 |
| `window2d::script_vm::fixed_vm::tests::fixed_replay_vm_rejects_world_access_at_load` | 0.2475664 | 通过 |
| `window2d::tests::fixed_replay_tests::fixed_replay_controls` | 0.4341292 | 通过 |
| `window2d::tests::fixed_replay_tests::fixed_replay_fault_is_atomic` | 0.5384026 | 通过 |
| `window2d::tests::fixed_replay_tests::fixed_replay_frame_pacing` | 0.6158290 | 通过 |
| `window2d::tests::fixed_replay_tests::fixed_replay_overload` | 0.2326825 | 通过 |
| `window2d::tests::fixed_replay_tests::fixed_replay_schema` | 0.3427779 | 通过 |
| `window2d::tests::test_p15_typed_script3_ffi_coros_fx_and_save_load` | 0.9995560 | 通过 |
| `window2d::tests::test_p8a_generic_kv_scene_nodes_raycast_and_sandbox` | 2.1306530 | 通过 |
| `window2d::tests::test_p9_scripting35_timers_areas_projectiles_lights_particles_audio_i18n_and_platformer` | 0.8948022 | 通过 |
| `window2d::tests::test_w2d19_adaptive_ui_layout_focus_click_and_multi_resolution` | 1.9381536 | 通过 |
| `window2d::tests::test_w2d20_node_scripts_bidirectional_commands_ui_and_hot_reload_exports` | 2.3368453 | 通过 |
| `window2d::tests::tile_click_routes_visible_grid_cells_after_ui` | 0.2272353 | 通过 |
| `prepare.pack` | 0.851355400 | 通过 |
| `v02.bulk` | 0.270158500 | 通过 |
| `v02.single` | 0.248428100 | 通过 |
| `v02.split` | 0.247287700 | 通过 |
| `v02.zero` | 0.244159400 | 通过 |
| `v02.replay` | 0.266397500 | 通过 |
| `v04.late` | 0.241050500 | 通过 |
| `v04.duplicate` | 0.248632900 | 通过 |
| `v04.unknown` | 0.248527500 | 通过 |
| `v04.stale` | 0.245219100 | 通过 |
| `v04.swapped` | 0.267502600 | 通过 |
| `v06.control-on` | 0.258811400 | 通过 |
| `v06.control-off` | 0.261026600 | 通过 |
| `v06.fault-on` | 0.278081500 | 通过 |
| `v06.fault-off` | 0.246247400 | 通过 |
| `v07.bulk` | 0.605441900 | 通过 |
| `v07.single` | 0.642746900 | 通过 |
| `v07.split` | 0.618367300 | 通过 |
| `v07.zero` | 0.589843700 | 通过 |
| `v07.replay` | 0.607385000 | 通过 |
| `v07.wrong-content` | 0.594749800 | 通过 |
| `verify_fixed.py` | 8.295498800 | 通过 |
