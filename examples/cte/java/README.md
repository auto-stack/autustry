# 用 Java 17 交叉核对编译期结果

这里用独立的测量记录做对照。三个输入各自定义同名的 `Reading`，每次编译只选一个。源标注 `@Inspect` 让处理器读取本类声明的实例字段，按字段数乘十、存在 `unit` 时加一，生成 `ReadingInfo.code()`。第二轮编译可看到这个新类。运行时 `Report` 将结果与 `Reading.offset()` 相加，无须带处理器。

| 输入目录 | 实例字段 | 生成值 | 偏移量 | 输出 |
| --- | --- | ---: | ---: | ---: |
| unit | value、unit | 21 | 100 | 121 |
| plain | value | 10 | 200 | 210 |
| label | value、label | 20 | 100 | 120 |

## 单独准备

在本目录打开 PowerShell，使用 JDK 17 的 `javac` 和 `java`。每次准备使用新的输出目录，避免旧文件掩盖生成失败。

```powershell
$out = Join-Path $env:TEMP ("reading-" + [guid]::NewGuid())
$proc = Join-Path $out 'processor'
javac --release 17 -proc:none -encoding UTF-8 -d $proc Inspect.java SchemaProcessor.java
if ($LASTEXITCODE) { throw 'processor' }
foreach ($name in 'unit','plain','label') {
    javac --release 17 -XprintRounds -encoding UTF-8 -processorpath $proc -classpath $proc -processor SchemaProcessor -d "$out/$name/classes" -s "$out/$name/generated" "$name/Reading.java" Report.java
    if ($LASTEXITCODE) { throw $name }
    Get-Content "$out/$name/generated/ReadingInfo.java"
}
```

## 运行已有产物

```powershell
$expect = @{ unit=121; plain=210; label=120 }
foreach ($name in 'unit','plain','label') {
    $actual = java -cp "$out/$name/classes" Report
    if ($LASTEXITCODE -or "$actual" -ne "$($expect[$name])") { throw $name }
    Write-Output "$name $actual"
}
```

核对时同时比较生成值和最终输出。单独改名这一组保持了字段数和偏移量，能区分只取数量与同时按名称查询的实现。Java 生成了独立源码文件，Auto 编译期求值可验证相同的数值行为。两者输出相同不足以证明具备相同的声明生成能力。
