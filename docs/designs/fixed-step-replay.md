# AGE 2D 固定步录制与回放

适用版本为 [PLAN-001](../plans/archived/001-fixed-step-replay.md) 的 Windows 驱动。示例是一个只更新整数状态的 Auto 节点。没有 `simulation` 的项目保持原来的窗口、UI、定时器、手柄和 `script_step` 行为。新模式使用 `age.game2d/2`，不支持将旧的即时世界更新和固定步写入同一场景。

## 运行探针

从含 `auto-ui`、`auto-lang`、`autustry` 的同级目录启动 PowerShell。构建使用驱动目录的 Cargo 配置。使用已合入 auto-ui 本地 master 的引擎提交 `9c8769f87` 与 auto-lang `65a33ebc6`。也可在干净的 auto-ui `c1de06bdd` 上依次应用 [拾取补丁](../../engine/age-2d-tile-click.patch) 和 [固定步补丁](../../engine/age-2d-fixed-step.patch)，后者包含与语言版本匹配的驱动锁文件。已有这些修改的分支无需再次应用。脚本示例见 [probe.at](../../tests/fixed-step/probe.at)，控制绑定见 [project.json](../../tests/fixed-step/project.json)。

```powershell
Push-Location .\auto-ui\crates\autographics-auto-driver
cargo build --locked --bin age-2d-window --bin age-2d-studio
if ($LASTEXITCODE) { throw "driver build failed" }
$player = (Resolve-Path .\target\debug\age-2d-window.exe).Path
$studio = (Resolve-Path .\target\debug\age-2d-studio.exe).Path
Pop-Location
$probe = (Resolve-Path .\autustry\tests\fixed-step).Path
$out = Join-Path $env:TEMP ("age-fixed-" + [Guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory $out | Out-Null
& $player --project $probe --window --record "$out\inputs.json" --report "$out\live.json"
if ($LASTEXITCODE) { throw "see $out\live.json" }
& $player --project $probe --replay "$out\inputs.json" --out-dir $out --report "$out\playback.json"
if ($LASTEXITCODE) { throw "see $out\playback.json" }
```

窗口按数字键 **1** 加 2，点居中的按钮乘 3。每步最后加 1。关闭窗口时输出录制和报告。窗口只在指定 `--report` 时收集逐步状态，指定 `--record` 可以单独保存输入。无窗 `--script` 读取动作数组，`--replay` 读取原始录制对象，二者互斥。两者均可用 `--pck <file>` 替代目录。只有固定步动作且无需截图时，播放器跳过 GPU 初始化。截图和旧模式仍走原渲染入口。

## 项目与 Auto 接口

- `simulation.mode` 为 `fixed_v1`。必填 `commands` 是去重的语义动作名列表，允许 ASCII 字母、数字、下划线、短横和点。可选 `initial` 是有序字符串键到 i32 的初值表，默认空表。可选 `keys` 将 `key_1`、`key_a` 等物理键映射到已声明的动作或控制。Tab 和 Enter 交给界面导航。弹窗、失焦、文本输入控件或键盘连发不会额外提交普通快捷键。
- 界面按钮的 `action_id` 可直接使用动作或控制名。保留 `close_modal` 只关闭当前弹窗。键盘与按钮命令在下一开放步生效，外部序号由当前会话递增分配。当前版本没有接入世界拖拽、相机和手柄映射。
- `auto_scripts.node_scripts` 只能配置一个节点，必须提供非空名称、脚本路径、`typed_ffi: true`、`on_fixed_command`、`on_fixed_tick`，不混用旧钩子、模块或浮点初值。两入口签名均为 `fn name(ctx str) str`。空返回字符串代表调用正常结束。非空返回、越权访问或 VM 故障会中止整步。
- 命令上下文例如 `event=fixed_command:add2;fixed_tick=1;session=1;seq=2;arg=-7;`，可选 `arg` 为 i32。更新上下文例如 `event=fixed_tick;fixed_tick=1;session=1;`。业务步号从 1 开始，不改变旧项目的 `ctx.tick`。
- 可调用 `node2d.self_id()`、本节点 `state.get_i32(id, key, default)` 和 `state.set_i32(id, key, value)`。VM 在装载时检查入口、模块导入和所有可达函数的操作。禁止全局状态及世界副作用。沿用 VM 指令、栈深和槽位限制，机器负载不会通过墙钟超时改变模拟结果。

## 步进与错误

| 脚本动作 | 含义 |
| --- | --- |
| `queue_command` | 提供 `session`、`seq`、`target_tick`、`action`，可选 `arg`。会话从 1 开始，序号为严格递增的正整数。可提前提交未来步，同一步内按提交序消费。 |
| `advance_ticks` | `steps` 为非负整数。直接精确推进，无追帧上限。0 步不调用钩子。 |
| `pause`、`resume` | 暂停时可提交，普通推进不改变状态，恢复后不补偿暂停时长。 |
| `single_step` | 仅暂停时可用，执行一步，仍然暂停。 |
| `reset_session` | 清空排队命令、时钟、错误和状态，恢复初值并递增会话号。保留带会话号的历史轨迹。 |
| `capture` | 只用于观察图像，不计入业务输入。 |

窗口以 16,666,667 ns 为一步，每帧最多推进 4 步。恰好凑齐四步时保留余数，出现第五个完整步时丢弃全部剩余积压。累计丢时和余数仅在报告里观察，独立于回放比较。

每步开始时封闭命令集合。所有命令与一次更新共用该步的整数副本。全部成功后才增加成功步数、替换状态和发布轨迹。脚本失败后窗口显示错误并冻结，显式重置才能继续。离屏进程保存报告后以非零状态退出。错误字段含最后一次失败尝试的步号、节点、入口、命令、回调次数和该步骤中已经成功的钩子所写的暂存值。失败钩子自己的写入不会泄漏到该副本。

## 对照与排查

`fixed.recording` 保存版本、模式、项目名、内容指纹、初值、按提交顺序排列的 `events` 和 `stop_tick`。指纹绑定项目文件原始字节和实际编译的 Auto 脚本快照，不涵盖未进入模拟的渲染素材。每个 `at` 是提交前成功步数。暂停、恢复、单步、重置均保留次序。失败尝试另记 `failed_tick`，回放时重新运行该步。版本或内容不匹配在第一步前拒绝。

`fixed.trace` 按执行顺序记录成功步，每步含 `session`、`tick`、完整 `commands`、该步 `command_calls` 与 `tick_calls`、有序 `state`。跨进程比较使用这组字段，排除真实时间、图形和设备信息。诊断模式会随步数增长，适用于有限长度采样。独立预期与首差定位见 [verify_fixed.py](../../tools/verify_fixed.py)。窗口测试使用 [verify_fixed_window.py](../../tools/verify_fixed_window.py) 向测试子进程的窗口投递 Win32 消息，需交互式 Windows 会话。
