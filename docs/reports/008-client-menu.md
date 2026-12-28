# PLAN-008 r1 · 桌面客户端和 AGE 界面扩展交付

2026-12-28 · [计划与逐例记录](../plans/archived/008-client-menu.md) · [独立终审](../reviews/008-client-menu.md) · [模块对照](java-menu-lifecycle.md) · [运行与验证](../../tests/client/README.md)

交付 G2 自有桌面菜单，含本会话显示设置、两张预览、键鼠选择与逐级取消。选图时不启动对局。AGE 提供可选的纹理等比与拉伸、精确裁剪、可见纹理严格检查和固定步整数只读标签。旧 JSON 沿用方形与宽松检查，直接构造相关 Rust 类型需显式指定新字段。固定标签不回写 KV，也未开放模拟直接修改菜单。

## 合入与版本

- Autustry 在 `45ec786` 上逐项重放 `5177960 / c9f4c44 / cc9f346 / d0edeb3 / 9ad28db / a2b0a29 / dc0239b` 为 `6db629e / 1194a32 / 51cf699 / 185de0d / d45d228 / 4224ac7 / e387606`，七项 range-diff 均等价。实现、文档与复审正文不变，唯一差异为主检出的计划进度。main 快进至 `e38760637586fbbcd3135db1629ed41af9d2cd9f`。
- auto-ui 现场主分支 `ad81eb24a → 2a0200f51`。它和上游原先各有独立开发提交。沿用 PLAN-006 的发布方式，在 `c5e6d2a30` 上只重放 `505d02de1 / 4f24581f9 / a181e7e7b / 2a0200f51` 为 `558cf829b / 3258188b6 / 537aaaab4 / f98e575fb`。四项 range-diff 均等价。[上游引擎](https://github.com/auto-stack/auto-ui/commit/f98e575fbee5338caa1ea9649aa8acb482afea3f) 与本地实现的驱动树均为 `061380d29ad98ec711dc6bbabe953207f5d113c4`，AGP 均为 `203b61ab24ae20c9e66589a6204d3011f6d8ab1c`。不发布无关提交或未提交开发内容。
- 固定 auto-lang `b41693a6f91d94e2f07c27c485dc9b5b0084fc8f`。本地计划程序、布局与原冻结 WindRest 组合代码及输入未变，复用终审记录。兼容组合只含五文件变更，原始 44/51、受控 51/51、三代原生 648/648、运行器 84/84、固定种子截图 54/54，保留历史问题与未选范围。分阶段窗口及严格失败另用完整发布程序复验。在研十二区冷启动未经本次限时复验。

## 发布副本复验

由于远端 auto-ui-dialect 六个源文件不同，独立检出发布版本并重新构建。发现 PLAN-1526 的进程 15556、24076 和其他并行任务，按授权隔离运行，资源等待 0 秒。使用 Windows x64 dev/test 增量，显式 `cargo build --offline --locked -j 4 --config profile.dev.package.wgpu-core.codegen-units=4 --bin age-2d-window --bin age-2d-studio` 耗时 135.0997099 秒，备份路径错误，改正路径后以相同参数再建 3.0852029 秒。对应 `cargo test --lib --no-run` 75.3625144 秒。窗口 SHA-256 `6f11a1283ffbfbef6a8b62845e8a32cf27bb4d1093e6b4a6a40a0e675cdf2646`，Studio `f07ae53f8126b4e470a5860f033b9dfe29ffdd470d66574b2d35090a09df7e73`。

- 使用计划中的 `tests/client` 三组入口，菜单目录 8/8、独立包 6/6，14 对帧和最终状态均与受审结果一致。状态 3/3、纹理 10/10。用 `tests/age_boot` 的 staged、check 和 window 核对 22 项。全部保留原断言与时限。
- 驱动按 `window2d::`、`studio2d::` 前缀和 `--exact` 复验，123/123，另 54 项未选。总计 63.3312601 秒。布局 14 项未重新构建，AGP 与其输入不变。
- 七区仍用 81 个冻结输入、原独立包、37 个动作、15 个字段和 6 张图。目录与包分别 15.6572794、21.2002146 秒，连同准备及比较共 37.9463854 秒。除播放器本身的摘要，结果与受审主线相同。历史兼容版画面 01 和 06 的差异未消失。独立七区实窗另列。
- 原生准备 0.3334635、发现 1.7603776 秒。50 项发布检查与原生清单汇总核对用时 0.1779935 秒。contain、stretch 首次等待播放器超时且清理时日志仍被占用。cancel 首次两次 resize 通知间隔仅 10,357 微秒。三者用同一程序、样例和时限重测通过。

## 现场开发副本与三方合并验证

证据目录为 `D:/autostack/plan-artifacts/plan-008/autustry-menu/land/live`。先读取 `ad81eb24a`、受审的 `2a0200f51` 和现场文件。7 个目标文件里 3 个重叠，`age-2d-window.rs` 的两处保留手柄、焦点、槽位点击、渲染错误和退出检查，`window2d/render.rs` 的一处在原装扮预览前加入校验，`window2d/mod.rs` 自动合并。按原差异逆向撤去 3 份候选文件中的计划变更，逐字节恢复现场文件。三方核对 1.2466521 秒，首份 2,824 项输入准备 4.4290051 秒，完整外层 5.6797192 秒。仅将副本清单内的语言依赖路径定位到 `b41693a6f` 的隔离检出。首轮、第二轮和刷新后的快进预查分别用时 9.9974181、6.4044713、9.5782175 秒，最后一次七项和其余已冻结输入均无漂移。

本机 Windows x64 与 rustc 1.98.0，下列用时均为秒。20:48:36、20:56:19、20:58:32、20:59:54 核对进程、父链和锁。PLAN-1526、其他发布构建和测试占用中，按既有授权使用独立 dev 增量目录、可执行文件、临时路径和素材副本，准入等待 0 秒。运行 `python -B build8.py` 显式调用 `cargo build --offline --locked -j 4 --config profile.dev.package.wgpu-core.codegen-units=4 --bin age-2d-window`，测试均使用预建程序。

| 范围 | 结果 | 准备或发现 | 执行 | 总计 |
| --- | --- | ---: | ---: | ---: |
| 首次 dev 构建 | E0583，现场在研的 view、replay 尚未创建 | 0.8061229 | 427.7325733 | 428.5393418 |
| 更新现场副本后相同命令 | 通过，2,826 项源输入前后相同 | 3.4958140 | 112.6056143 | 127.2882139 |
| 第一轮实测 | 9/12，含下述超时 | 0.2186382 | 65.2119549 | 65.4305936 |
| 原条件重试与七区双入口 | 4/4，三项重试和一项追加 | 0.8718836 | 37.7773437 | 38.6492276 |

首轮构建后仅用现场已有的 `studio2d/balance_panel/diagnostics.rs` 以及 20:49 新增的 `diagnostics/view.rs`、`replay.rs` 更新副本，重新核对 6.4579005 秒。构建总计包括源文件和程序复核，清理未分计。最终 `inputs.json` SHA-256 为 `b1ae1b6d17c8c279fae2e7fb966257a842e0b9220dfa0008f1e5e8635d207fae`，窗口程序为 `560c185c272d9a071f1d4e371a2206576af700f1d0d7b55dbabc2d5df5dd7b8c`。从 Autustry `a2b0a29` 导出 20 个测例相关文件，复制并核对 11 个菜单文件、独立包与 81 个七区输入，准备 0.9216951 秒。

以下为 `python -B play8.py` 逐项调用的既有入口，日志与完整命令见 `runs`。未新增产品用例。所有短用例均以原时限和条件最终通过，保留初次超时。七区双入口为历史长用例。执行列含子进程和断言，短用例的外层另含 Python 启动。

| 入口与判据 | 准备 | 执行与断言 | 清理 | 内层合计 | 最终外层 |
| --- | ---: | ---: | ---: | ---: | ---: |
| texture:window-error 普通窗口坏图诊断 | 0.2186199 | 2.0284220 | 0.0110960 | 2.2581764 | 2.4166245 |
| texture:staged-error 分阶段窗口坏图诊断 | 0.1718304 | 3.3971801 | 0.0017848 | 3.5709852 | 3.7174074 |
| boot:directory 加载交接 | 0.1032023 | 2.0713541 | 0.0302108 | 2.2047771 | 2.3458892 |
| boot:cancel 阻塞资源时取消 | 0.3129511 | 6.4051238 | 0.0011418 | 6.7192264 | 6.8967480 |
| menuwin:project 独立包同窗交接 | 0.0486013 | 3.6332028 | 0.0003985 | 3.6822026 | 3.7182718 |
| menu:roundtrip 目录往返 | 0.1179670 | 3.2801385 + 0.0469045 | 0.0016289 | 3.4467579 | 3.4937243 |
| menupack:roundtrip 独立包往返 | 0.0787699 | 3.3668556 + 0.0336096 | 0.0006828 | 3.4800174 | 3.5346619 |
| menu:cancel 目录清除选择 | 0.0754342 | 2.7601707 + 0.0216519 | 0.0008632 | 2.8582157 | 2.9144902 |
| menupack:cancel 独立包清除选择 | 0.0890356 | 2.9809634 + 0.0232912 | 0.0005551 | 3.0939377 | 3.1449945 |
| texture:clip 裁剪采样 | 0.1403983 | 0.5561637 | 0.0024678 | 0.6992086 | 0.7549221 |
| state:commit 提交和回放 | 0.1531991 | 2.5493118 + 0.0109066 + 0.3236388 | 0.0016315 | 3.0387436 | 3.0831601 |
| boot:seven 七区实窗 | 0.0655527 | 5.2731862 | 0.0006172 | 5.3393675 | 5.3896456 |
| pair:seven 七区 37 动作目录与包 | 0.3542630 | 14.3192127 + 14.0989485，另含核对 | 保留证据 | 29.0827394 | 29.2919335 |

前三项首次分别在等待窗口退出、等待项目窗口、等待项目读取时超时。内层依次为 9.7375442、8.0213673、9.4432067 秒，外层 13.1114506、9.0028969、10.0604710 秒。第一和第三项退出清理遇 WinError 32，在进程退出并核实仅余空日志后清理，用时 0.0166745 秒。未增加测试时限。

最终 13 个不同入口通过。目录与包 6 对菜单帧一致，12 张图逐一与受审计划一致。七区目录与包的 15 字段和 6 张画面相同，除程序摘要外也与 PLAN-006 冻结合规条件下的历史兼容版 clean 相同。与 008 干净主线相比，第 01、06 张仍有已知差异。摘要 `summary-1798462844720310400.json` 的核对用时 0.0845087 秒。此副本针对冲突路径验证，未在现场副本重跑全部兼容清单、十二区冷启动、实物手柄或装扮专测。开发者在冻结后继续编辑的内容不在此次构建结论内。

主检出快进与复核共 9.1173977 秒，其中前置核验 4.7299044 秒。2,826 项输入无漂移。快进前后 67 项跟踪改动均保留，重叠三项与已验证的合成快照一致，其他项目无字节变化，暂存区和冲突索引为空。未跟踪路径从 43,708 变为 44,067，全部变动位于同时运行的 WindRest 诊断目录，新增 360 项并移除一项临时输出 `armor/before-zrakjcxt/run.json`。复核 0.2438672 秒，提交和三方替换均未触及诊断目录。

## 发布副本逐例时间

| 组 | 用例 | 含清理秒数及结果，按实际执行顺序 |
| --- | --- | --- |
| boot | alias-record | 0.3110588 通过 |
| boot | bad-pck | 1.3861288 通过 |
| boot | bad-project | 1.7177858 通过 |
| boot | both | 0.2641674 通过 |
| boot | cancel | 3.7907268 未通过，2.8690111 通过 |
| boot | check | 1.4355033 通过 |
| boot | check-capture | 3.0844674 通过 |
| boot | check-studio | 2.3988988 通过 |
| boot | check-studio-capture | 6.2921335 通过 |
| boot | corrupt | 2.0346508 通过 |
| boot | dimensions | 1.8043208 通过 |
| boot | directory | 2.5529334 通过 |
| boot | missing | 1.7515541 通过 |
| boot | no-source | 0.2739947 通过 |
| boot | no-staged | 0.3012017 通过 |
| boot | no-window | 0.2534765 通过 |
| boot | pck | 3.1036830 通过 |
| boot | replay | 0.2381028 通过 |
| boot | resize | 3.0044630 通过 |
| boot | same-report | 0.3861315 通过 |
| boot | script | 0.4449119 通过 |
| boot | window | 3.5440609 通过 |
| menu | cancel | 4.4948662 通过 |
| menu | idle | 3.8959917 通过 |
| menu | keyboard | 5.4009288 通过 |
| menu | modal | 3.7019820 通过 |
| menu | roundtrip | 5.0239778 通过 |
| menu | scaled | 4.3127540 通过 |
| menu | settings | 5.0693491 通过 |
| menu | uncovered | 1.7228566 通过 |
| menupack | cancel | 4.4708170 通过 |
| menupack | idle | 9.3040594 通过 |
| menupack | keyboard | 5.9461926 通过 |
| menupack | roundtrip | 4.9300181 通过 |
| menupack | scaled | 5.7431010 通过 |
| menupack | settings | 4.6419340 通过 |
| state | commit | 7.9139047 通过 |
| state | kv-control | 5.8467949 通过 |
| state | paused-reset | 4.6803586 通过 |
| texture | clip | 5.4194110 通过 |
| texture | contain | 9.5683934 未通过，5.9494444 通过 |
| texture | dynamic-error | 4.3578552 通过 |
| texture | hidden | 5.5431030 通过 |
| texture | legacy | 2.6301100 通过 |
| texture | missing | 3.7213218 通过 |
| texture | outside | 1.2480101 通过 |
| texture | staged-error | 3.6169600 通过 |
| texture | stretch | 10.1059690 未通过，3.9083162 通过 |
| texture | window-error | 2.1399717 通过 |
| wind | seven | 6.3145088 通过 |
| native | fixed_labels_at_the_frame_limit | 1.0656454 通过 |
| native | fixed_labels_capped_frame_matches_single_steps_without_trace | 0.7571478 通过 |
| native | fixed_labels_exclude_failed_batch_writes | 0.5660797 通过 |
| native | fixed_labels_keep_kv_and_legacy_text_independent | 0.6642916 通过 |
| native | fixed_labels_past_the_frame_limit | 0.8670527 通过 |
| native | fixed_labels_read_commits_across_pause_replay_and_reset | 0.7217548 通过 |
| native | original | 56.5882361 通过 |
