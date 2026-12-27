---
plan_id: PLAN-001
status: archived
delivered: true
feature_name: age2d-fixed-step-replay
author: [codex]
created_at: 2026-12-27
updated_at: 2026-12-27
plan_revision: 1
current_step: 8
total_steps: 8
depends_on: []
affects: [autustry, auto-ui/autographics-auto-driver, auto-ui/autographics-prototype]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-001 · AGE 2D 固定步与 Auto 命令回放

## 0. 变更摘要

本计划属于 Autustry 仓库。它对应[路线 S1](../../roadmaps/autustry.md#s1) 中的 E01、E02 以及 E12 的逐步观测部分。实现和最终复审已完成，Autustry 已将引擎补丁、验证器和文档推到远端 main。引擎改动已合入 auto-ui 本地 master，交付与保留记录见 §9。已有运行数据只用作对照。此计划不改游戏关卡、内容、渲染器、网络或存档格式。

## 1. 目标

同一份初值和带目标步号的语义命令，在窗口定步、离屏精确推进与 PCK 加载后，按相同顺序驱动 Auto。若执行失败，应能报告最后一次成功步、失败步和对应输入。旧项目不声明新模式时，原有 UI、定时器、手柄与节点回调继续工作。

首项用小型整数状态探针验证时序、跨接口传值和错误路径。它不证明跨机器物理模拟、全部游戏行为、批量地图接口或纯 CPU 服务端已经完成。

## 2. 架构方案

1. 在宿主入口显式启用新模式。窗口计时只计算本次应执行的步数。无窗口脚本显式提交步数，不读取系统时间。
2. 两条入口都调用同一个单步执行函数。运行前封闭当步命令集合，按序派发命令，再派发一次固定更新。成功后发布状态及摘要并递增成功步号。
3. Auto 探针只写本节点的整数状态，采用每步写入临时副本、成功后发布的方式。命令记录和逐步诊断从宿主的实际执行路径采集，预期序列由独立验证器计算。保留一次会话内的失败诊断，禁止继续推进已失败的状态。
4. 不改变全局 `TickClock`、`ActionQueue` 既有契约。新增适配器负责未来步分桶、外部序号校验和会话生命周期。首版优先限于驱动模块。

## 3. 技术栈

- Windows x64、Rust 驱动、AGE 2D、AutoVM 和 Script3。使用现有 `age.game2d/2` 项目入口，新增可选配置需走严格反序列化与显式能力检查。
- 新测试工程拟置于 `autustry/tests/fixed-step/`，与 `game/` 隔离。Python 标准库负责编排进程、独立预期值、JSON 对比和证据输出。测试必须执行编译后的 Auto 回调。
- 驱动仓相对路径 D 表示 `auto-ui/crates/autographics-auto-driver/src`。P 表示 `auto-ui/crates/autographics-prototype/src`。除标明“拟新增”的项外，下面的路径和符号来自现有工作区。

<a id="baseline"></a>
## 4. 需求分析与背景调查

依据[技术设计 §2–3](../../designs/age-2d-rts.md)、[历史样例](../../architecture.md)、[回放工具](../../../tools/verify.py)和[格子拾取补丁](../../../engine/age-2d-tile-click.patch)。设计与计划已推送至 origin/main `6f86bd9`，用户已授权执行 PLAN-001。

### 现状

| 位置 | 观察到的语义 | 对方案的限制 |
| --- | --- | --- |
| D 下 `bin/age-2d-window.rs` 与 `window2d/mod.rs::step_fixed` | 重绘入口先将帧差截到 50 ms。现有定步使用 1/60 秒，每次最多追 4 步。若干输入同步分发，窗口循环会忽略部分返回错误 | 新模式须在截断前取得时间和记录输入，不能只在渲染后补发回调 |
| D 下 `window2d/script.rs::Window2dSession::run_script` | `Step` 直接调用 `step_player`，`ScriptStep` 循环调用 `step_scripted` 后再派发一次 update | 不能把旧动作静默改成逐步调度。已有工具依赖旧批次语义 |
| D 下 `window2d/script_cmd.rs`、`script_vm.rs`、`script3_host.rs` | 旧上下文 tick 来自 `script_ticks`。脚本状态写回与字符串命令分开。旧解析器可能跳过不认识的命令，沙盒可记错后继续 | 为新调度另设步号和失败路径。禁止用“空返回”推断调用成功 |
| P 下 `core/time.rs`、`events.rs`、`rng.rs` | `feed_capped` 超额时丢弃积压，`advance` 递增步号。队列有会话与 FIFO，无未来步选择。确定性随机数可按种子重置 | 复用这些语义，单独保存命令目标步。首项探针不依赖随机数 |

### 复测记录

2026-12-27，Autustry `326674a`、auto-ui `c1de06bdd`、auto-lang `65a33ebc6a`、age-examples `db40e27`。引擎工作区包含其他未提交修改，拾取补丁可通过逆向应用检查。使用本机现有 release 文件，没有将二进制归因于干净 HEAD。复制本仓 `game/` 和验证器至隔离目录运行 `verify.py --pack`，9 个项目场景与 1 个 PCK 场景通过。现场报告位于 `out/plan001-baseline-20261227130312/out/verify/`，该目录未纳入 Git。

| 通关回放 | script_ticks | fixed_ticks | 样例 tick | Script3 调用 |
| --- | ---: | ---: | ---: | ---: |
| win | 1960 | 0 | 96 | 9362 |
| map | 1920 | 0 | 96 | 9364 |
| pck | 1920 | 0 | 96 | 9364 |

win 比另两条脚本多推进 40 次，终局后样例不再生产。三条回放的 HUD 一致，均未经过桌面固定步入口。这解释了为什么需要新的逐步证据。下列 SHA-256 用于辨认本次测试产物，后续构建应记录自己的版本。

| 文件 | SHA-256 |
| --- | --- |
| age-2d-window.exe | `98e1668626d4d024c33271fcfb0ddf4a05b24f6f980d40c6bcc227947e9708e0` |
| age-2d-studio.exe | `7947de35a7ce34445c051b7bfb97c43f219ada080afe04853937dbf4f2f8529b` |
| Autustry.pck | `66bedca36d3466be168b5192a404453db0e9892980706b1fb664536a120f5ae7` |

## 5. 详细设计

### 规范增量

以下 SD 对应[技术设计](../../designs/age-2d-rts.md)中 E01、E02、E12。接口名为拟新增名。

| ID | 契约位置与入口 | 当前行为 → 拟交付行为 | 验收 |
| --- | --- | --- | --- |
| SD-01 | D 下 `window2d/schema.rs::Game2dProjectDoc`、`NodeScript2dBinding`，`script_vm.rs::AutoScript2dHost`，`mod.rs::has_node_hook`，`script_cmd.rs::dispatch_node_scripts` | 旧的 UI 与批末回调 → 显式配置后可绑定一个权威节点的 `on_fixed_command` 和 `on_fixed_tick`。检查声明、编译和实际注册，缺条目即拒绝装载 | AC-01、AC-04 |
| SD-02 | D 下 `bin/age-2d-window.rs`、`window2d/mod.rs::step_fixed`、`script.rs::run_script`，拟新增 `window2d/fixed.rs` | 两条不同路径 → 新模式调用共同的 `advance_one_tick`。窗口按时钟累积，无窗新增 `advance_ticks`。旧动作按原配置执行 | AC-01、AC-02 |
| SD-03 | D 下 `window2d/schema.rs::Game2dAction`、拟新增 `fixed.rs` 和 `script.rs` | 即时分发 → 新模式接收 `queue_command` 与控制动作，按会话和目标步排序、校验、消费 | AC-02、AC-03 |
| SD-04 | D 下 `window2d/schema.rs::Game2dReport`、`script3_host.rs::Script3RuntimeState`、`script_cmd.rs`、`bin/age-2d-window.rs` | 汇总计数 → 新模式分开保留提交记录与执行轨迹，整步提交探针整数状态，输出首错诊断，调用失败不会被窗口忽略或被验证器记作成功 | AC-02、AC-04、AC-05 |

### 时钟、命令与生命周期

- 配置提案为 `simulation.mode = fixed_v1`，首版 60 Hz，步长 Dₜ 取 16,666,667 ns。输入记录声明模式、版本、项目和内容指纹、初始值与逻辑会话。缺配置沿用旧路径。不得用新配置启动后静默退回旧播放器。
- 每条命令携带逻辑会话代号、目标步、外部序号、语义动作和可选整型参数。目标步从 1 开始，序号在会话内按提交顺序严格递增。可提前排未来步，先按步再按序号消费。队列分配的内部编号不能覆盖回放序号。会话代号映射到运行期 `SessionId`，进程内的临时句柄不参与跨次比较。
- **两种记录分开写。** 可回放文件保留原始提交顺序、每次提交前的成功步号、控制动作与最终停止边界。读取时推进到记录边界后按原顺序重送。观测轨迹按实际消费顺序输出，仅用于比较。下例提交序号依次为 1、2、3，实际消费序号为 2、3、1。暂停单步与恢复也要保留相对次序。
- 桌面动作在 UI 判定后转为已消费的本地操作或进入下一开放步的命令，两者互斥。执行期间产生的命令最早进入后一逻辑步。禁止重复键、已关闭步或陈旧会话修改世界。拒绝时给出原因和原命令身份。仅对新模式禁止混用直接改世界的旧动作。
- 暂停与恢复走控制通道，不依赖冻结的业务队列。暂停时可排命令，首个目标步是下一未执行步。单步控制只在暂停时执行一步并保持暂停。恢复不补偿暂停时长。重置更换会话、清空队列、时钟和样例状态，旧输入被拒。
- 窗口重绘使用 `feed_capped(elapsed, 4)` 的语义，适配器同步记录纳秒余数。累计时间含超过 4 个完整步时执行 4 步，记录丢弃的完整积压和余数并清零。恰好 4 个完整步时保留余数。仅看返回步数无法判断丢时。不得跳过逻辑步号。精确推进 N 步无需追帧上限，N 为 0 时无副作用。旧 `ctx.tick` 不变，新增 `fixed_tick` 表示正在执行的步号。
- 首版探针只开放本节点身份查询、专用整数状态读写和规定的命令标签，钩子仅允许返回空命令串。在写入前拒绝其他副作用。每步复制已提交的整型状态，按序执行的命令钩子与随后的一次更新钩子共用这份副本。全部成功才发布。任一失败则丢弃副本，不增加成功步数，不发布该步的成功轨迹。保留最后成功记录，冻结会话直到显式重置。未承诺旧宿主命令的全局事务回滚。错误必须传到离屏进程退出码与桌面可读诊断。
- 诊断模式记录步号、命令序列及负载、已执行回调次数、探针整数状态和错误。按稳定键序比较原始字段，排除物理帧数、计时、纹理和临时句柄。显示报告首个不等的步与字段，不以终局截图或单个摘要替代。

**文档同步**　工作阶段核实命名后同步设计中的观察列与接口提案，保留旧版本差异。复审通过后更新路线 S1 的状态并关联验证报告。后续 S2 交互与纯 CPU 运行仍是独立范围。

## 6. 测试设计

### 最小判别用例

探针状态 q 初始为 0。同一步先依序执行命令，再由一次固定更新将 q 加 1。标签 `add2` 表示加 2，`triple` 表示乘 3，`sub4` 表示减 4。推荐用下列顺序测试“先提交未来步”与“同一步保持顺序”。它是测试输入提案，旧播放器尚不能运行。

```json
[
  {"op":"queue_command","session":1,"target_tick":3,"seq":1,"action":"sub4"},
  {"op":"queue_command","session":1,"target_tick":1,"seq":2,"action":"add2"},
  {"op":"queue_command","session":1,"target_tick":1,"seq":3,"action":"triple"},
  {"op":"advance_ticks","steps":600}
]
```

前 3 个成功步 q 依次为 7、8、5。到第 600 步为 602。交换第 1 步两个动作的负载但保留序号后，第 1 步应为 3。仅执行每批一次更新、按入队顺序直接消耗未来命令、先更新再执行命令，都会产生可区分的失败结果。

| 用例 | 实际入口与刺激 | 必需观测 | 归属 |
| --- | --- | --- | --- |
| V01 | 旧项目按原脚本执行。新项目缺固定更新入口、重复权威节点、未声明模式却使用新钩子 | 旧项目正常。错误配置在首次推进前失败并指出字段或节点 | work · AC-01 |
| V02 | 无窗分别推进 600 步、600 次 1 步、0 + 1 + 4 + 595 步。另启进程回放实际录下的提交记录 | 每步完整轨迹相等，确认提交顺序 1、2、3 与消费顺序 2、3、1。600 次更新、3 条命令、成功步 600、q=602。0 步没有回调 | work · AC-02 |
| V03 | 窗口调度器合成 30、60、144 Hz 帧差，分别分 300、600、1440 段。第 k 段终点取 floor(k × 600 × Dₜ / 总段数) | 不丢时，每次刚好 600 步，与 V02 每步相同。另起时钟喂 4 个步长应丢 0 ns。再先喂 8,333,333 ns，后喂 10 个步长，应只进 4 步并丢 108,333,335 ns，下次喂 1 个步长只进 1 步 | work · AC-02 |
| V04 | 尝试过期目标步、重复序号、旧会话和未知动作。另跑交换负载的合法轨迹 | 异常输入有具体诊断，拒绝项不更新 q。合法变体在第 1 步报告 7 与 3 的差异 | work、review · AC-03 |
| V05 | 第 1 步后暂停，投入 2 秒墙钟时间，单步、恢复，重置后投递旧会话命令 | 暂停保持 7，单步得到 8，正常再走一步得 5。重置后状态为 0，旧命令未触发回调 | work · AC-03 |
| V06 | 同一合法脚本分别打开和关闭沙盒。对照脚本在第 3 步的更新钩子触发可复现 VM 错误 | 成功对照正常。失败时证明第 3 步命令已把暂存 q 改为 4，但最后成功步仍为 2、已提交 q=8。记录失败步 3、节点及钩子，步 4 未执行。离屏非零退出，窗口停止业务推进 | work、review · AC-04 |
| V07 | 使用同一驱动加载目录和仅有播放器与 PCK 的隔离目录，重新执行 V02，再换错误内容版本 | 两条正常路径实际执行 Auto，轨迹逐字段一致。错误版本在第一步之前拒绝。确认没有回退读取源码目录 | work · AC-05 |
| V08 | 实际窗口中一次按键与一次按钮操作分别录制再回放，关闭弹窗和切换焦点后重试 | 每个有效操作只有一条语义命令。UI 消费的动作不落入地图。回放使用录制的目标步，不以真实按键时刻跨机相同为前提 | review · AC-03、AC-05 |
| V09 | 新驱动复测旧 AGE 选定测试、历史样例和 WindRest Haven 的独立验证入口 | 选定测试实际被发现并通过。项目与 PCK 都走目标驱动。记录跳过项，未运行不能记通过 | work、merge · AC-01、AC-05 |

### 执行入口

下面列出准备命令和验证入口。WindRest 脚本只搜索名为 release 的目录，实测时使用临时目录中哈希一致的 dev 文件副本。详见 §9 的执行报告。以包含同级 `autustry`、`auto-ui`、`auto-lang` 和 `age-examples` 的根目录为起点。工作阶段应检查每个命令的退出码并归档输出。新测试前缀 `fixed_replay_` 由 T-05 加入，新验证器由 T-06 加入。旧样例中的 `--legacy` 会跳过格子测试，不能作为全面回归证据。

```powershell
$ui = (Resolve-Path .\auto-ui).Path
Push-Location .\auto-ui\crates\autographics-auto-driver
cargo build --locked --bin age-2d-window --bin age-2d-studio
if ($LASTEXITCODE) { throw "build failed" }
$artifacts = cargo test --locked --lib --no-run --message-format=json
if ($LASTEXITCODE) { throw "test preparation failed" }
$exe = $artifacts | ForEach-Object { $_ | ConvertFrom-Json } |
    Where-Object { $_.reason -eq 'compiler-artifact' -and $_.profile.test -and $_.executable } |
    Select-Object -ExpandProperty executable -Last 1
$env:RUST_MIN_STACK = "16777216"
& $exe fixed_replay_ tile_click_routes test_w2d19_adaptive_ui test_w2d20_node_scripts test_p8a_generic_kv test_p9_scripting35 test_p15_typed_script3
if ($LASTEXITCODE) { throw "AGE regression failed" }
$player = (Resolve-Path .\target\debug\age-2d-window.exe).Path
$studio = (Resolve-Path .\target\debug\age-2d-studio.exe).Path
Pop-Location
python .\autustry\tools\verify.py --player $player --studio $studio --pack
python .\autustry\tools\verify_fixed.py --player $player --studio $studio --pack
python .\autustry\tools\verify_fixed_window.py --player $player
# WindRest 另按报告中指定的临时副本执行，目录包含 dev 文件副本
# python <copy>/examples/2d/verify_w2d_25.py --auto-ui <prepared-ui> --skip-chains
```

务必逐项检查测试名、驱动文件身份、隔离包清单和实际执行的脚本。若分支尚无格子拾取改动，先对照补丁独立建立受检基线，不覆盖包含该能力的现有树。旧脚本、机器环境及图形适配器问题与新语义缺陷分别记录。

## 7. 验收标准

| ID | 通过条件 | 证据与负责人 |
| --- | --- | --- |
| AC-01 | 默认关闭、新配置严格校验，旧 UI、定时器和 Script3 保持原语义 | V01、V09，驱动实施者和合并者核对命名测试与旧项目报告 |
| AC-02 | 单步、不同分批、不同帧节奏执行相同命令和状态。超载有界且步号连续 | V02、V03，实施者提供逐步轨迹和时钟计数 |
| AC-03 | 会话、顺序、暂停和输入消费相互隔离。错误输入不可悄悄生效 | V04、V05、V08，实施者与复审者保存录制、负例和首次分歧 |
| AC-04 | 装载或执行失败可定位，沙盒不把失败步算成功 | V01、V06，复审者重跑故障和修复对照 |
| AC-05 | 目录、隔离 PCK 和窗口路径真实经过同一执行入口，旧项目有可复核的兼容记录 | V07–V09，复审与合并阶段记录版本、报告、未覆盖范围 |

## 8. 执行步骤

建议使用同一分支名 `plan-001-fixed-step`，在隔离的同级工作树中分别检出 Autustry 和 auto-ui，并提供匹配的 auto-lang 与 age-examples。拟用父目录 `D:\autostack\.wt\autustry-001`，实施前确认仓库现有工作树约定和实际路径。计划记录由 Autustry 主检出维护。已建立上述独立工作树，auto-lang 和 age-examples 固定在下列提交。无外部任务跟踪器。若项目启用任务跟踪，按以下 ID、依赖、负责人和证据位置登记。

- [x] T-01 · work · 无前置。锁定两个仓库的提交、实际依赖与工作树补丁，核对播放器及 Studio 身份。用 `tools/verify.py` 保存原始基线与旧动作批次语义。V01、V09，AC-01。
- [x] T-02 · work · 依赖 T-01。在 D 下 `window2d/schema.rs`、`script_vm.rs`、`mod.rs`、`script_cmd.rs` 加入显式模式、两个钩子和装载检查，保持未启用路径不变。V01，AC-01、AC-04。
- [x] T-03 · work · 依赖 T-02。在 D 下拟新增 `window2d/fixed.rs`，接入 `mod.rs`。验证时钟累计、按步排队、重置、控制通道与拒绝原因。V02–V05，AC-02、AC-03。
- [x] T-04 · work · 依赖 T-03。接通 D 下 `bin/age-2d-window.rs`、`window2d/script.rs` 的共同单步函数，补齐单步隔离与发布、脚本异常传播、提交记录、逐步报告与首错记录。V02、V03、V06，AC-02、AC-04。
- [x] T-05 · work · 依赖 T-04。在 D 下 `window2d/tests.rs` 增加拟定 `fixed_replay_` 用例，覆盖正常、错误、暂停、重置和合成帧差。V01–V06，AC-01 至 AC-04。
- [x] T-06 · work · 依赖 T-04。在游戏仓新增 `tests/fixed-step/` 与 `tools/verify_fixed.py`，实现独立数学预期、分歧定位、项目与 PCK 对照。可与 T-05 分仓并行。V02、V04、V06、V07，AC-02 至 AC-05。
- [x] T-07 · work · 依赖 T-05、T-06。运行新旧验证器、指定 Cargo 用例及 WindRest Haven 回归。输出输入、环境、二进制、轨迹和未通过项。V01–V07、V09，AC-01 至 AC-05。
- [x] T-08 · review / merge · 依赖 T-07。独立重放异常命令和脚本错误，在真实窗口录制输入，核对旧项目与合并后产物，更新设计与 S1 记录。V04、V06、V08、V09，AC-01 至 AC-05。

### 执行记录

- 2026-12-27 · work · r1 · 已核对远端计划与本地提交相同。工作树根目录 `D:\autostack\.wt\autustry-001`，分支 `plan-001-fixed-step`。Autustry 基线 `6f86bd9`，auto-ui `c1de06bdd` + 独立拾取补丁 `34a7fa716` + 锁文件同步 `ae4d72e51`，依赖 auto-lang `65a33ebc6`、age-examples `db40e275`。首次 locked 构建因路径依赖更新拒绝旧锁，已离线重算。测试使用 dev/test，日志在 `D:\autostack\plan-artifacts\plan-001\autustry-fixed-step`。

### work 交接

- stage: work · r1 · outcome: execution_done · T-01 至 T-07。冻结候选 auto-ui `9c8769f87920290835044d48b8a4c65df1186937`，Autustry `b2b908e44c1e7572d5a8a3a00d2654a13c5eefbd`，工作树与依赖同上。验收语义以远端计划 `6f86bd9` 的 SD-01 至 SD-04 与 AC-01 至 AC-05 为准。
- 已用 dev 构建播放器与 Studio（`9AFEEF8C…` / `75CE6C67…`，完整哈希见现场 binaries.txt），测试二进制用 test profile 构建。WindRest 检查器硬编码 release 目录，使用 dev 原文件副本，逐份核实哈希。复审请用现场 `wind-ui\crates\autographics-auto-driver\target\release` 中的冻结文件。无截图的固定步回放已跳过 GPU 设备创建。验证工具按组独立运行，未运行所有 Rust 测试。
- V01、V03、V05、V06 与 VM 约束见 native2.log，新增 7/7。V02、V04、V06 见 fixed-opt.log，14/14，600 步 q=602。V07 见 v07-opt.log，6/6 + 重复目录基准 1，含隔离包内容错配，包装器优化后 4.555 秒。V08 初测见 window2.log，2/2，按键与按钮回放目标 21、21、37、37，另测故障冻结。V09 见 native-legacy.log 6/6（共 157 项，本次合并覆盖 13，未测 144），baseline-legacy.log、new-legacy.log 各 10/10。WindRest db40e27 在未启用固定步的旧版即报生成结果过期，隔离副本运行自带 sync_auto_zones.py 后，新旧 W2D25 各通过 7 区与 201 条命令、6 张 PNG 逐一哈希相同，见 wind-base2.log、wind-new.log。跳过 W2D23/22 链。首轮失败、各项时间与额外 WIP 冒烟单列，不代替主线验收。
- 下一步为独立复审及合并门禁。本次不授权覆盖 auto-ui 主检出其他团队正在开发的内容。

## 9. 复审记录

| 日期 | 阶段 | 结果和交接 |
| --- | --- | --- |
| 2026-12-27 | stage: new · PLAN-001 · r1 | outcome: pass · next: work / T-01。已完成方案与旧样例基线核查。此处 pass 仅指计划已写成，尚无实现审批、独立复审或新接口验收结论 |

**2026-12-27 · stage: review · scope: final · outcome: pass**　独立复审覆盖 AC-01 至 AC-05、SD-01 至 SD-04。基线与 §8 相同，复审提交 `995cc09`。V04、V06、V08 独立重放 10/10，见[复审记录](../../reviews/001-fixed-step-replay.md)。

**2026-12-27 · Autustry 合并核对**　本地 main 已快进到 `ff91768`。在独立索引中从 auto-ui 基线按次序应用两份补丁，生成的树与 `9c8769f87` 完全一致。合并后 20 个回放用例和 13 个 Rust 目标均通过。所有 V01–V09 均有证据。详见[执行报告与实测时间](../../reports/001-fixed-step-replay.md)。原样的七区目录、重生成的七区 PCK 以及十区开发快照的区别见报告。

**2026-12-27 · stage: merge · r1 · delivered**　T-01 至 T-08 共 8/8。先推送 Autustry `ee56985` 并确认远端 main，随后将 auto-ui 本地 master 从 `c1de06bdd` 快进到 `9c8769f87`。重叠的 8 处开发改动已合并，13 个目标路径核验通过。已核对 E01、E02、E12 与 S1 的交付记录。

**合并后检查**　驱动 168 项、回放 20 项和旧样例 10 项的结果，WindRest Haven 七区与十区的原始失败、同输入对照和补充验证，见[验证报告](../../reports/001-fixed-step-replay.md#引擎合并与-windrest-haven-复测)。本次归档范围为引擎固定步、命令和回放。

**保留事项 · WindRest 兼容对照**　负责人为 PLAN-001 执行者。原版测试坐标、战斗接口和区数断言仍与项目不匹配，旧运行器源码仍需适配。保留 §8 的独立工作树、原始证据与 `merge-20261227` 中的对照构建。待 age-examples 维护者确认修订或替代基线并复测后，按工作树保护流程清理。

## 10. 原始待澄清事项与结论

前三项已分别通过独立拾取基线、受限整数桥和真实窗口录制确认。第四项仍属后续范围。

| 问题 | 责任与解除条件 |
| --- | --- |
| 引擎候选分支是否已经包含格子拾取 | T-01 负责人以实际源文件和补丁正反向检查确认。记录基线组合，避免把别的未提交功能一同带入 |
| 新模式能否限制权威钩子只写允许状态 | T-02 先用允许和拒绝各一个脚本证明限制生效。若现有接口无法隔离，先评审受限桥接方案，不宣称已有跨系统回滚 |
| 如何观测窗口语义命令 | T-04 给出桌面与无窗共用的提交记录格式，另外输出执行轨迹。T-08 用真实按键和按钮验证，不能以脚本注入替代 |
| 是否扩大到物理和跨平台逐位一致 | 独立的后续决策。需 S1 整数轨迹与跨平台对照数据，本计划不作承诺 |
