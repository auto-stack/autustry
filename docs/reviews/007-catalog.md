---
plan_id: PLAN-007
plan_revision: 1
review_scope: final
reviewer: Codex /root/catalog_review
reviewed_at: 2026-12-28T17:52:11+08:00
outcome: needs_fix
reviewed_commit: 1090c72b03f9d99d11cc74cda598dd091f92cd25
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-007 r1 · 内容目录与脚本状态最终复审

**需修复 AC-01。** 自制 PNG 中存在播放器明确拒绝的关键块时，导出器仍会发布新索引并替换上次有效结果。AC-02、AC-03 的实验结论有证据支持。AC-04 的独立复核门槛尚未通过。请回到 T-01 修复并更新 T-04 证据，随后继续 T-05。T-06 仍待授权集成、发布和归档。

## 冻结范围

独立复审人 Codex `/root/catalog_review` 未参与实现。唯一工作树 `D:/autostack/.wt/autustry-007/autustry`，分支 `plan-007-catalog`，基线 `4926bb4d109486f6e9a6c36fc16040443e1a8e9c` 是以上冻结提交的祖先。开始和写入复审前均无未提交变更。本提交只含复审文档，计划 §9 由主检出维护者记录。

权威计划为 Autustry main `fdb3d8a3f299c0a76b69b751efee2f93ccabc564` 的 `docs/plans/007-catalog.md`，交接状态 `execution_done`。将完成标记还原后，§1 至 §8 与批准快照 Git blob `5491b2c292a65edb4912f2fd6ff907d2997fd393` 一致。共审查 15 个变更文件。

Windows x64、Python 3.14.2、Pillow 12.3.0。依据 [PLAN-006 交付记录](../reports/006-staged-startup.md)，auto-ui `c5e6d2a3077c19e273748bf8a0fb60695e18cbfa`，auto-lang `165f2956d406b2aa260ab26198a0598dda747ad5`。复核 `D:/autostack/plan-artifacts/plan-006/autustry-startup/publish-bin` 内 dev 程序 SHA-256，播放器为 `728f6adf6d5584ab3b14fafac2b09eb2fc3a352c05b7b26829764fed2528ba15`，Studio 为 `a3c30a33cbd0ae47ed3a9bcd531bd180f576ce601c09e95b0d687760eba9c285`。

## F-01 · 缺少关键 PNG 结构校验

[导出器](../../tools/catalog.py) 的 `_verify_image` 检查摘要、首部部分字段、块跨度、动画和尾随数据，再由 Pillow 验证及解码。Pillow 对下列两个输入都能读出像素，但 AGE 的 `crates/autographics-prototype/src/assets/png.rs::decode_png_bytes` 会拒绝。因而 `export_catalog` 仍然执行 `os.replace`。这违反了 r1 §5 第 1 项及 AC-01 的失败保留约定。

每例均在独立临时目录操作。复现方法如下。

1. 调用 [build(root)](../../examples/catalog/build.py)，保存原 `catalog.json` 字节。令 `raw` 为 `first.png`。对照用原文件，对异常输入在首个 IHDR 后插入一个新块。一个块的字节可用 `struct.pack(">I", len(body)) + tag + body + struct.pack(">I", zlib.crc32(tag + body))` 生成。
2. 未知关键块用 `raw[:33] + chunk(b"ABCD", b"") + raw[33:]`。重复头用 `raw[:33] + raw[8:33] + raw[33:]`。合法辅助块对照用 `abCD` 代替 `ABCD`。分别替换样例根目录和项目目录的 `first.png`，将 `source.json` 的 `pages[0].sha256` 和项目 `tileset.json` 的 `atlases[0].sha256` 同步为修改后的真实摘要。
3. 运行 `export_catalog(root / "source.json", root / "catalog.json")`，比较原文件。将空数组写入动作文件，以 `age-2d-window.exe --project <project> --script <actions.json> --out-dir <root> --report <report.json>` 复核。两种错误输入均应报告页面声明位置和错误并保持旧索引不变。实际都成功替换了索引，播放器均以 2 退出，分别报告 `Unrecognized critical chunk` 和 `IHDR ... must appear at most once`。
4. 补充观察包括翻转 IEND 最后一个 CRC 字节及将末尾 12 字节改为 `chunk(b"IEND", b"A")`，两端均放行。这两例仅记录格式校验边界，未计作播放器差异。

建议在现有块扫描中明确校验关键块类型、次序和唯一性，保留合法辅助块。可同时检查 IEND 的长度和 CRC。增加同步摘要的两项拒绝测试，断言来源、旧文件字节与临时目录清理，保留正常 RGB/RGBA 和合法辅助块对照。复跑 V01、V04 正负导出入口与至少一例 V02 目录和独立包，定向复核修复提交。固定步不使用该导出器，未改变时可复用相应证据。

## 本次实际执行

17:50 检查进程和锁时可见另一计划的 Cargo 编译及其他任务。获准隔离并行，本轮仅单独复现上述输入及只读核对，等待 0 秒。无统一测试、构建或引擎修改。下表是两次临时 `python -B -` 调用中的独立检查，使用预构建 debug 播放器，单位为秒。执行包括导出、文件比较和播放器子进程，逐例均在 10 秒内。共 6 例，无跳过。未在仓库增加测试用例。

| 复审输入 | 准备 | 执行 | 清理 | 含清理 | 结果 |
| --- | ---: | ---: | ---: | ---: | --- |
| A 原始样例 | 0.0990784 | 1.1728515 | 0.0014469 | 1.2733770 | 导出成功，索引相同，播放器 0 |
| A 未知关键块 ABCD | 0.0113046 | 0.0880825 | 0.0024731 | 0.1018605 | 失败，替换索引，播放器 2 |
| A IEND CRC | 0.0118563 | 0.8099117 | 0.0023071 | 0.8240755 | 两端放行 |
| B 辅助块 abCD | 0.0286533 | 0.7784002 | 0.0023110 | 0.8093649 | 导出成功，播放器 0 |
| B 两个 IHDR | 0.0129183 | 0.0874058 | 0.0022587 | 0.1025835 | 失败，替换索引，播放器 2 |
| B IEND 非空 | 0.0146743 | 0.8055130 | 0.0027266 | 0.8229143 | 两端放行 |

A、B 各 3 例，无发现阶段，导入分别 0.0836867、0.0886311 秒，含导入的内部总时长 2.2830490、1.8235699 秒，进程外层 2.4840319、2.0077910 秒。另一次只读检查核对合同、祖先、Git 格式、变更 Python 语法、72 处本地路径、日志、用例数及计时，内部 0.2788500 秒、外层 0.4634035 秒，通过，准备与清理未分计。

## 其余验收及复用证据

证据根为 `D:/autostack/plan-artifacts/plan-007/autustry-catalog`。下列为工作阶段结果，未计作复审重跑。完整用例名和分项时长见交接提交的 §9。核对 V01 至 V03 共 42 项计时和 V04 五条记录，未见超过 10 秒的单例。测试代码只生成自有数据并显式调用已备程序，无缓存缺失触发编译的分支。

- **AC-01 / V01**　核对 `unit/174417843.json` 中源文件摘要和 [25 项测试](../../tests/catalog/test_catalog.py)，25/25 通过，无跳过。导入 0.0630586、发现 0.1409857、执行含清理 0.1410798、外层 0.4541122 秒。声明逆序、同名异源、循环回退、缺项和替换失败均有断言。上述 F-01 未被既有截断或附加字节用例覆盖。
- **AC-02 / V02**　[投影](../../tools/catalog_auto.py)只给出数据和查询函数，[控制器](../../examples/catalog/selection.at)根据请求遍历别名及回退边，由信号回读已提交 ID。[探针](../../tests/catalog/probe.py)检查实际操作、状态、文字对照、三处绘制、包清单及移开源目录后的包。核对 `v2.json` 与 11 份 `v2-*.log`，11/11，无跳过。28 对帧摘要一致，正常、页序互换和重排三组逐帧相同。去信号后选中值变化，显示仍为 none。控件方形布局与 AGE `gameplay2d/ui_layout.rs` 每边留 2 像素再取短边的实现一致。准备、目录、导包、读包、清理分别 0.7846463、18.3455842、3.4179124、18.8132417、0.0307768 秒，独立进程外层合计 41.7363223 秒。
- **AC-03 / V03**　[固定步脚本](../../tests/catalog/fixed_counter.at)读取计数，增量写回并在 tick 再读。[探针](../../tests/catalog/fixed_probe.py)核对按钮、队列、提交轨迹和文字。核对 `fixed/initial-*.log` 与 `verified-*.log`，首次 4/6。旧点击与非法 UI 命令初次误判错误数，按 AGE `window2d/script.rs` 的固定错误计数规则更正后 6/6，无跳过。准备 0.2978934、执行 4.5584874、清理 0.0037836、外层合计 5.0709570 秒。两次点击后第 1 步 count 与 observed 均为 9，标签仍为 7。仅改变初始 KV 后两帧均为 9。非法 UI 返回则未提交。G2 可用常规回调，G4 尚无被证明可行的固定状态只读投影。
- **AC-04 / V04**　[运行说明](../../tests/catalog/README.md)和 `checks.txt` 对应。样例生成 0.1133342 秒，命令行成功和缺文件各 0.0872517、0.0863125 秒，双页、启动对照各 1.3103701、2.1283414 秒。均符合原预期，子阶段未分计。未复跑 PLAN-006 的完整集成套件。

SD-01 对应[上层设计](../designs/autustry-game.md)的导出与回调，失败语义须在 F-01 修复后再确认。SD-02 对应[底层设计](../designs/age-2d-runtime.md)的跨页绘制和固定状态观察。总路线与两层路线保留分区、裁边、暂停、长帧和 HUD 等未覆盖范围。未改 AGE 外部契约，无 `specs.json` 写入，三个组件和目标列表保持为空。
