# PLAN-001 r1 · 固定步、队列和回放的最终复审

2026-12-27 · review_scope: final · verdict: pass

独立复审者为 Codex 子代理 `/root/independent`，主会话整理记录。复审者未参与实现，独立执行下列三组重放，其余检查复用冻结证据。没有重新编译。依据[计划](../plans/archived/001-fixed-step-replay.md)在 Autustry `6f86bd96dca1b51ff92142ebfc1fb5dceef2a27f` 的语义快照，计划 blob `b3e0fcf64f507d521abf75cd0206a32df4835923`。

## 覆盖的提交

工作树根为 `D:\autostack\.wt\autustry-001`。Autustry 与 auto-ui 使用 `plan-001-fixed-step` 分支。复核前后工作树干净，HEAD 与依赖未改变。

| 组件 | 基线 | reviewed_commit |
| --- | --- | --- |
| Autustry | 6f86bd9 | b2b908e44c1e7572d5a8a3a00d2654a13c5eefbd |
| auto-ui | c1de06bdd，拾取与锁文件基线 ae4d72e51 | 9c8769f87920290835044d48b8a4c65df1186937 |
| auto-lang | 固定依赖 | 65a33ebc6a268b282bf71817cfd798f08f6b1d2b |
| age-examples | 固定样例 | db40e275c86d786f48b7331b2d38134206648730 |

播放器使用 [执行报告](../reports/001-fixed-step-replay.md) 所列 SHA-256 为 `9AFEEF8C…` 的 dev 文件。复审命令使用 `python -B tools/verify_fixed.py --case v04` 与 `--case v06`，以及 `python -B tools/verify_fixed_window.py --case v08`，分别传入 `--player` 和 `--out`。证据在报告现场目录的 review 子目录。时间为秒，已含子进程开销，准备、发现和清理未分拆。

| 目标 | 通过 | 用例顺序与实测 | 脚本 | 外层 |
|---|---:|---|---:|---:|
| V04 | 5/5 | 迟到 0.2861300，重复 0.2610067，未知 0.2416902，旧会话 0.2450473，交换 0.2619091 | 1.4011042 | 1.4992152 |
| V06 | 4/4 | 正常开/关 0.2565627、0.2765786，故障开/关 0.4707940、0.3443423 | 1.4641770 | 1.5671646 |
| V08 | 1/1 | 真实窗口与回放 3.6884322 | 3.7955988 | 3.8964571 |

## 验收映射

- AC-01 与 AC-04。核对 schema、可达 MIR、独立整数桥和成功步发布。V06 在第 3 步 Probe.on_fixed_tick 遇到 DivByZero，命令暂存 q=4，已提交 q=8，最后成功步为 2，无第 4 步。沙盒开关对故障结论无影响。
- AC-02。窗口时钟和离屏精确推进均调用 advance_one_tick。V02 不同批次和 V03 帧分段、超载余数的断言与轨迹相符。
- AC-03。V04 最早分歧是第 1 步 7 与 3，V05 控制动作可回放。V08 通过 Win32 消息实际进入窗口按键和按钮事件，目标步为 21、21、37、37，在第 58 步关闭，q=270。真实时间没有进入业务轨迹。
- AC-05。核对 V07 六项包清单与隔离目录，600 步 q=602，错误内容在第 0 步拒绝。V09 六项旧 Rust 与十个历史样例通过。WindRest 原始生成检查已过期，手工复核的是同一生成器同步后的隔离副本。新旧各 49 项、7 区、201 条命令，6 张 PNG 哈希逐一相同。未运行 W2D22/23。主会话后续的额外调查另列在执行报告。
- SD-01 至 SD-04 与[接口说明](../designs/fixed-step-replay.md)、[技术设计](../designs/age-2d-rts.md) E01/E02/E12、[路线 S1](../roadmaps/autustry.md#s1) 对应。增量补丁逆向检查通过。

无阻断发现。结论仅绑定上述提交，后续文档登记不改变实现。合并者应核对交付的补丁、合并后版本和旧项目。auto-ui 主检出的未提交开发内容没有纳入本次最终复审。