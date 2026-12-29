# 用独立的测量记录验证 Auto 编译期能力

[Java 处理器研究](../../docs/reports/java-compile-time.md) · [实验结论](../../docs/reports/cte-evidence.md) · [自有 Java 对照](java/README.md)

以下四个 Auto 单文件样例可以单独运行。输入均为自有的静态文本。AV worker 读取源文件，在同一个请求中完成编译器前端、编译期处理和 AV 执行。没有使用 Java 游戏文件或图形窗口。

| 文件 | 验证内容 | 预期结果 |
| --- | --- | --- |
| [reading.at](reading.at) | 选择记录和函数，编译期按字段计算，运行期调用 code 和 offset | 121 |
| [generic.at](generic.at) | 两种记录实参分别求值，同一泛型函数得到 10 和 21 | 1021 |
| [functions.at](functions.at) | 展开两个已写出的函数声明，最后一行显式消费结果 | 37 |
| [records.at](records.at) | 两次枚举并命名，构造两代记录后读字段，编译期查询第二代 | 217 |

## 一次性准备

从 Autustry 根目录执行。前三个样例原验证环境是 Windows x64、CPython 3.14、Rust 1.98.0、auto-lang 提交 `b41693a6f91d94e2f07c27c485dc9b5b0084fc8f`。第四个样例需要含 PLAN-012 扩展的 auto-lang `e812b0f32bf853cfad8e2c18517d60a70197bb48`。四个样例均可用该版本复验。可以把 `$lang` 替换为已有的独立检出。构建使用离线依赖和新目标目录。若机器上的 sccache 拒绝增量编译，在本次构建的子进程中取消包装器即可。

```powershell
$lang = (Resolve-Path '../auto-lang').Path
$target = Join-Path $env:TEMP ("cte-dev-" + [guid]::NewGuid())
Push-Location $lang
try {
    $saved = $env:RUSTC_WRAPPER
    $env:RUSTC_WRAPPER = ''
    cargo build --locked --offline -p ace-av --bin av-worker --target-dir $target -j 4
    if ($LASTEXITCODE) { throw 'worker build' }
} finally {
    $env:RUSTC_WRAPPER = $saved
    Pop-Location
}
$worker = Join-Path $target 'debug/av-worker.exe'
```

## 单项与全组

[探针](../../tests/cte/probe.py)使用 Python 标准库。已有 worker 时直接从这里运行，不调用 Cargo、javac 或安装程序。Java 只在独立对照中使用。

```powershell
python -B tests/cte/probe.py --worker $worker --case reading
$cases = 'reading','alternate','rename','add-field','unselected','runtime',
         'warm','changed','generic','generic-warm','generic-rename',
         'functions','missing','duplicate','no-meta','no-scalar',
         'unknown-type','bad-result','recovery','revoked','local-query'
foreach ($case in $cases) {
    python -B tests/cte/probe.py --worker $worker --case $case
    if ($LASTEXITCODE) { throw $case }
}
```

第一行请求结果中，`row.value` 是最终整数，`row.counters` 中的 `ct_execute`、`ct_hits` 和 `runtime_calls` 分别为编译期执行、缓存命中和普通调用次数。`row.wall_ms` 为 worker 内部毫秒，`process` 为包含启动与退出的秒数。每个用例的最后一行包含准备、核验和清理时长，单例上限 10 秒。

多步骤用例在同一临时缓存目录中多次启动全新进程。每个用例之间使用不同目录，避免前一用例污染结果。拒绝用例须收到指定阶段、诊断码和指向实际输入的源码范围。程序跳过调用、返回空值或崩溃都不算通过。

## 对照记录生成

[新探针](../../tests/cte/records.py)与原探针共用请求和计时方式。以下命令在 Autustry 根目录使用上文预建的 worker。

```powershell
python -B tests/cte/records.py --worker $worker --case sample
$cases = python -B -c "import sys; sys.path.insert(0,'tests/cte'); import records; print(*records.CASES, sep=chr(10))"
if ($LASTEXITCODE -or !$cases) { throw 'records inventory' }
foreach ($case in $cases) {
    python -B tests/cte/records.py --worker $worker --case $case
    if ($LASTEXITCODE) { throw $case }
}
```

样例的类型和字段名完全由两个模板对产生。每一轮以当轮输入名替换 `{type}`，逐个字段替换 `{field}` 和零起始的 `{index}`。探针只提供输入、构造和断言。只授权字段能力也能生成记录，使用标量表达式时还需原标量能力。见[机制与实测](../../docs/reports/cte-records.md)。

## 多文件与生成方法

自动生成只读实例方法与跨文件记录需要 auto-lang `23112279a9820bd99f5f4ad8c9a4b8cce2344b32`。先按上面的准备步骤在对应独立检出预建 worker。三个源文件为 [z_measure.at](modules/z_measure.at)、[a_wire.at](modules/a_wire.at)、[main.at](modules/main.at)。[探针](../../tests/cte/methods.py)把每份文件分别传给 worker，入口构造并读取两轮产物。

```powershell
python -B tests/cte/methods.py --worker $worker --case sample
if ($LASTEXITCODE) { throw 'sample' }
$cases = python -B -c "import sys; sys.path.insert(0,'tests/cte'); import methods; print(*methods.CASES, sep=chr(10))"
if ($LASTEXITCODE -or !$cases) { throw 'methods inventory' }
foreach ($case in $cases) {
    python -B tests/cte/methods.py --worker $worker --case $case
    if ($LASTEXITCODE) { throw $case }
}
```

sample 预期 227 和四次真实方法调用，three 预期 272 和六次。changed 只改上游字段，末轮宽度应为 2、2、3、2。拒绝用例同样需要正确的文件名和源位置。见[编译流程与限制](../../docs/reports/cte-methods.md)及[Java 注解处理对照](../../docs/reports/java-method-rounds.md)。

## 已有方法与写入

按上面的准备步骤在 auto-lang `08c8f7b79f258792f6d31b9e24cb08f738aa5fc4` 或含相同扩展的检出预建 worker。使用 [z_counter.at](bodies/z_counter.at)、[a_output.at](bodies/a_output.at) 与 [main.at](bodies/main.at)。三个文件分别作为模块输入，[测试](../../tests/cte/bodies.py) 负责提供字段与方法能力、输入变体和断言。

```powershell
python -B tests/cte/bodies.py --worker $worker --case sample
if ($LASTEXITCODE) { throw 'sample' }
$cases = python -B -c "import sys; sys.path.insert(0,'tests/cte'); import bodies; print(*bodies.CASES, sep=chr(10))"
if ($LASTEXITCODE -or !$cases) { throw 'bodies inventory' }
foreach ($case in $cases) {
    python -B tests/cte/bodies.py --worker $worker --case $case
    if ($LASTEXITCODE) { throw $case }
}
```

sample 返回 209，reverse 返回 159。changed 在同一工作目录修改上游方法，依次得到 209、89、209。还可单独运行 view、local、readonly、restore 与 wrong-value。见[实测和限制](../../docs/reports/cte-bodies.md)。

## 跨组件方法

用含 PLAN-015 的 auto-lang `3a313960407e5c128b90bae6b5a7325aa229d80c` 按一次性准备步骤构建 worker。进入 Autustry 根目录运行。输入为[共享布局](components/z_layout.at)、[Alpha](components/z_left.at)、[Beta](components/z_right.at)、[合并规则](components/a_join.at)和[调用入口](components/main.at)。

```powershell
python -B tests/cte/components.py --worker $worker --case sample
if ($LASTEXITCODE) { throw 'sample' }
$cases = python -B -c "import sys; sys.path.insert(0,'tests/cte'); import components; print(*components.CASES, sep=chr(10))"
if ($LASTEXITCODE -or !$cases) { throw 'components inventory' }
foreach ($case in $cases) {
    python -B tests/cte/components.py --worker $worker --case $case
    if ($LASTEXITCODE) { throw $case }
}
```

sample 返回 1812，priority 返回 1321，early 返回 812 和 612。tie 必须在绑定阶段报歧义并且没有运行时调用。见[用例与断言](../../tests/cte/components.py)、[Java 选择顺序](../../docs/reports/java-component-order.md)和[Auto 合并与控制流实测](../../docs/reports/cte-components.md)。

## 自动生成实体

用 auto-lang `1fdf128fdcf278ce6010f2f0fe0b45cb87ab9d35` 或含相同能力的版本按一次性准备步骤构建 worker，回到 Autustry 根目录执行。先读 [b_make.at](entities/b_make.at) 和 [main.at](entities/main.at)。规则只选择一个根。根所在的 [z_top.at](entities/z_top.at) 通过两种字段类型关联 [Alpha](entities/z_left.at) 和 [Beta](entities/z_right.at)。二者共享 [Reading 和基础组件 Trace](entities/z_state.at) 的数据。[a_next.at](entities/a_next.at) 导入实体并生成快照。

```powershell
python -B tests/cte/entities.py --worker $worker --case sample
if ($LASTEXITCODE) { throw 'sample' }
$cases = python -B -c "import sys; sys.path.insert(0,'tests/cte'); import entities; print(*entities.CASES, sep=chr(10))"
if ($LASTEXITCODE -or !$cases) { throw 'entities inventory' }
foreach ($case in $cases) {
    python -B tests/cte/entities.py --worker $worker --case $case
    if ($LASTEXITCODE) { throw $case }
}
```

sample 返回 211812。early 返回 110812。priority 返回 161321。all-rounds 会额外生成 SeedRow 和 Envelope，返回值与 sample 相同。用 recovery 可复核失败后的恢复。见[全部输入和断言](../../tests/cte/entities.py)与[结果拆解](../../docs/reports/cte-entities.md)。

## 实体注册与调度

用 auto-lang `78c320c09e69748ca66ff3473f99ced066502346` 或含相同能力的版本按一次性准备步骤构建 worker。在 Autustry 根目录执行以下命令。离线命令只打印结果，示例使用已有的[历史清单](registry/ids.lock)，无需先生成任何 Auto 文件。

```powershell
python -B tools/cte/entity_ids.py --history examples/cte/registry/ids.lock --add zeta echo
if ($LASTEXITCODE) { throw 'ledger preview' }
python -B tests/cte/ledger.py
if ($LASTEXITCODE) { throw 'ledger tests' }
python -B tests/cte/registry.py --worker $worker --case sample
if ($LASTEXITCODE) { throw 'sample' }
$cases = python -B -c "import sys; sys.path.insert(0,'tests/cte'); import registry; print(*registry.CASES, sep=chr(10))"
if ($LASTEXITCODE -or !$cases) { throw 'registry inventory' }
foreach ($case in $cases) {
    python -B tests/cte/registry.py --worker $worker --case $case
    if ($LASTEXITCODE) { throw $case }
}
```

清单预览在原有三项后追加 `20=echo 21=zeta`。[示例入口](registry/main.at)返回 670117。用 reuse 核对空位复用和过期票号，用 reg-recovery 核对失败后的恢复。见[运行结果拆解](../../docs/reports/cte-registry.md)和[处理器对照](../../docs/reports/java-entity-registry.md)。

## 实体分组与批量调度

使用与 017 相同的 auto-lang 代码和预建 dev worker，另备本机测量宿主。先按上文准备 `$worker`。回到 Autustry 根目录，把 `$lang` 指向 auto-lang 的 `7e18869d7f76c880dc0a887d02f8265f8ee996ee` 检出。测量工具需 Python 3.11+、Rust 及该语言仓的离线依赖。在 Windows 上选独立空目录作为 `$build`，并在测试前一次性构建。

```powershell
python -B tools/cte/prepare_scheduler.py --lang $lang --out $build
if ($LASTEXITCODE) { throw 'prepare scheduler host' }
$bench = Join-Path $build 'target/debug/scheduler-host.exe'
```

日常检查只运行已有程序。[调度样例](scheduler/main.at)与[管理器](scheduler/world.at)直接引用 017 的注册、实体和组件文件。测试按模块名将这五份输入交给普通包绑定器。

```powershell
$cases = python -B -c "import sys; sys.path.insert(0,'tests/cte'); import scheduler; print(*scheduler.CASES, sep=chr(10))"
if ($LASTEXITCODE -or !$cases) { throw 'scheduler inventory' }
foreach ($case in $cases) {
    python -B tests/cte/scheduler.py --worker $worker --case $case
    if ($LASTEXITCODE) { throw $case }
}
python -B tests/cte/scale.py --host $bench --size 64 --mode dense --compare-worker $worker
if ($LASTEXITCODE) { throw 'cross-check' }
python -B tests/cte/scale.py --host $bench --size 10000 --mode dense --width 64
if ($LASTEXITCODE) { throw 'dense' }
python -B tests/cte/scale.py --host $bench --size 4096 --mode sparse --frames 4
if ($LASTEXITCODE) { throw 'sparse' }
```

sample 返回 52122，mutation 返回 642。规模程序可选 fill、dense、filter、sparse、refill，各次使用独立临时目录。测量宿主的运行预算与标准 worker 不同。见[源码对照](../../docs/reports/java-entity-scheduler.md)、[实测结果与限制](../../docs/reports/entity-scheduler.md)。
