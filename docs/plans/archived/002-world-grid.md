---
plan_id: PLAN-002
status: archived
delivered: true
feature_name: world-grid
author: [codex]
created_at: 2026-12-27
updated_at: 2026-12-27
plan_revision: 1
current_step: 5
total_steps: 6
depends_on: [PLAN-001]
affects: [autustry]
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-002 · 世界定义与跨分块占地

## 0. 变更摘要

[路线 S2](../../roadmaps/autustry.md#s2) 从世界定义开始。交付一个可独立运行的方格地图、Auto 权威占地规则和 AGE 回放验证。沿用 [PLAN-001](001-fixed-step-replay.md) 的时序。

## 1. 目标

同一格在地图、脚本、录制和打包后含义一致。2×2 设施横跨四个 16×16 分块时，成功只扣一次，失败连最后一格也不改。施工预览可取消，业务拒绝后可继续下令。

## 2. 架构方案

地图源声明范围、地表例外、矿脉与一个设施规格。准备工具检查并同时产生 AGE 图层和固定步初值。Auto 接收格坐标命令，先查完整足迹再提交。引擎维护步序、原子发布和录制。无角色移动依赖。

## 3. 技术栈

Windows x64，Auto Script3，AGE 2D 的 TileMapV2、fixed_v1 与 Studio PCK，Python 3 标准库，Rust 仅作 AGE 地图读回测试。使用预构建的 debug 工具。

## 4. 需求分析与背景调查

- 用户授权启动 PLAN-002。Autustry 本地与远端 main 均为 `cbe7b5d`，没有同号文件或分支。按[技术设计 §3–4](../../designs/age-2d-rts.md)落实 S2 世界定义及 E06 的游戏侧占地。保留旧样例和所有既有测试。
- [固定步契约](../../designs/fixed-step-replay.md)来自 auto-ui 本地 `9c8769f87`。驱动 `window2d/fixed.rs` 绑定项目与脚本，外部 tilemap 不进入指纹。`fixed_vm.rs` 允许本节点整数状态，禁止即时更改世界。复用 [验证器](../../../tools/verify_fixed.py) 的真实播放器入口。
- 新代码在 `D:/autostack/.wt/autustry-002/autustry` 的 `plan-002-world-grid`，计划在主检出单写。证据归 `D:/autostack/plan-artifacts/plan-002/autustry-world/`。本次不改引擎仓，不推送 Autustry。

## 5. 详细设计

- 新增 `tests/world/map.json` 和 `tools/prepare_world.py`。方格边长 1，左上含、右下不含。负坐标按向下取整切块。源文件声明空洞、岩石、矿脉、2×2 成本及东侧输出端。拒绝错误版本、重叠、越界、非法尺寸与端口。基础地图复用本仓图集。
- 新增 `src/world.at`。固定步命令 inspect、preview、cancel、place、remove 使用 arg = (y+128)×256+x+128，两轴范围 −128 至 127。越界先拒绝，不允许行尾绕回。preview 只保留候选。place 总是重新校验。任意占地格可找到唯一锚点，拆除整座并返还成本。状态保留所有者、库存、设施数、变更版本和结果码。只在成功建拆时增加版本。
- 只验证地面一层和一个设施类型。可见施工、鼠标捕获、视口缩放、旋转拖建、导航失效和跨层批量写回仍属后续 S2 范围。

### 规范增量

SD-01 · `docs/designs/age-2d-rts.md` §4 现有世界规则仅为设计，补充首个可执行地图、坐标、命令和结果契约，关联 AC-01 至 AC-03。路线图仅更新本切片及链接，S2 整体验收继续保留。

## 6. 测试设计

准备命令为 `python tools/prepare_world.py --out <project>`，测试命令为 `python tools/verify_world.py --player <window> --studio <studio> --project <project> --map-probe <probe> --out <run>`。地图读回工具从 `tests/world/map_probe.rs` 显式预编译。初始状态均为待执行。

| 用例 | 实际入口及区分性断言 |
| --- | --- |
| V01 | 准备器拒绝畸形地图。真实 TileMapV2 读回地表与矿层、格心正反投影、负数分块、空洞和边界。与独立坐标预期对照。 |
| V02 | AGE --script 调用 Auto。逐步检查负坐标、空洞、岩石、矿脉、越界与非法参数，正常预览及取消没有占地或扣款。 |
| V03 | 在 (−1,−1) 与 (15,15) 跨四块放置。第四格非法、重叠、钱不足均保持账本。检查同一步两条命令、拆除与再次建造。故意注入残格，证明断言可检测。 |
| V04 | 比较目录原始轨迹、录制重播与隔离 PCK 的每步命令和完整状态。更换模拟地形后旧录制必须在第 0 步拒绝。复跑既有固定步探针。 |

## 7. 验收标准

- AC-01 · work。V01 的输入检查与 AGE 读回都通过。
- AC-02 · work。V02、V03 的每步可观察字段和失败前后账本通过独立预期，异常对照确实触发。
- AC-03 · work。V04 一致且错误内容拒绝生效。新用例各自含准备与清理不超过 10 秒，记录实测和依赖。
- AC-04 · review / merge。独立复审锁定实现提交，合入后检查链接、计数和清理。保留全部未覆盖项。

## 8. 执行步骤

- [x] T-01 work · 基于 PLAN-001 新增地图、准备器与真实 AGE 读回。V01 / AC-01。
- [x] T-02 work · 依赖 T-01。实现 Auto 查询、预览、取消及 V02 / AC-02。
- [x] T-03 work · 依赖 T-02。建拆事务、同步冲突、拒绝恢复及 V03 / AC-02。
- [x] T-04 work · 依赖 T-03。隔离包、录制、反例、旧探针、SD-01 文档及 V04 / AC-03。
- [x] T-05 review · 依赖 T-04。独立复审 AC-01 至 AC-04。
- [ ] T-06 merge · 依赖 T-05。合入、报告、归档和受保护清理。AC-04。

## 9. 复审记录

- 2026-12-27 · stage: new · PLAN-002 r1 · outcome: pass · next: work。授权依据为本轮启动指令及 `cbe7b5d` 路线 §3 首行。§5–8 为执行边界。

- 2026-12-27 · stage: work · PLAN-002 r1 · executing。基线 `751ceb3`。已核对工作树、分支和空白状态。

### 实施交接

2026-12-27 · stage: work · PLAN-002 r1 · outcome: execution_done · next: review。任务 T-01 至 T-04 完成。计划基线 `751ceb3d54100c64c9d998de46a7d58df122e506` 的 §5–8，工作树及分支同 §4。实现 `92d3812`，测试 `8009c3a`，仅补文档至 `ae409706da0d70da84139cb570acf17b731728c6`。SD-01 在该分支设计 §4，运行说明在 `tests/world/README.md`。复审与合入尚待执行。

**依赖与输入**　Windows x64，Python 3.14.2，rustc 1.98.0。复用 PLAN-001 留存的 gamepad-final/target/debug 播放器与 Studio，来源为本地 auto-ui 的开发快照。核对其 engine-at-test.json，fixed.rs、fixed_vm.rs 和 projection.rs 与 `93586737f` 匹配，tilemap_v2.rs 含额外角色绘制改动，读取与投影路径未变。没有重新构建播放器。实际 SHA-256 如下。

| 输入 | SHA-256 |
| --- | --- |
| age-2d-window.exe | `55fdaabcfc984ec1f1b98cd100ddfa9dcebb9e93a5902a2248cc43f7cbdcc0f2` |
| age-2d-studio.exe | `e02cbad3af4d0e69fcf5e42b13b1aca6a297ed19522d4712bc476c6ab251e374` |
| gamepad-regression 的同次 debug 依赖 libagp-55b0e0188a131a80.rlib | `0fe412ef56bec0a1c225203305773f5a85fd19c660ace23af28d3168378fc231` |
| map_probe.exe | `f0732d8ca43a20da14274a264a57fb19f8741dada296a5749a36124db5268f0d` |
| world.pck | `339438f5c11418150f543f9931b6e33028ff5f52bae0266fb0a32f2c2bc97693` |

**执行**　§6 两条命令按实施分支运行，工作阶段分项检查使用隔离输出。显式准备地图 0.1474728 秒，rustc 直接链接上述 debug AGP 构建读回工具 3.0030332 秒。保留的 `work-8009c3a/inputs.json`、`timings.json` 和各子目录以 §4 的证据目录为根。期间观察到其他 cargo 构建与测试，实施阶段未发起复审或合并阶段的统一构建与回归，独立等待 0 秒。下列时间含各子进程与用例内清理，未单列清理。

| 用例 | 耗时（秒） | 结果与可复核观察 |
| --- | ---: | --- |
| V01.map | 0.0166588 | 通过。10 个非法声明被拒，真实双层 484 格、两处四分块交界、格线两侧投影均一致。 |
| V02.queries | 0.3149329 | 通过。24 步含取消、缺参、整数极值及清除过期查询。 |
| V03.limits | 0.3233008 | 通过。宽 256 格，行尾不绕回，锚点 0 有效、端口编号 258、拆除后资金回到 10。 |
| V03.build | 0.3103780 | 通过。18 步第 4 步同步竞争后资金 5、设施 1、版本 1。第 17 步从合法预览改址到空洞无扣款，第 18 步恢复后版本 8。 |
| V03.residue | 0.3141747 | 通过。实际插入错误写入的副本在第 1 步精确多出 owner/33410。 |
| V04.replay | 0.3244447 | 通过。18 步目录重播逐字段一致。 |
| V04.export | 0.3871465 | 通过。Studio 包内 5 个文件的名称、哈希和真实字节一致。 |
| V04.pck | 0.7049945 | 通过。隔离 PCK 重播与目录版一致，含错误码与状态。 |
| V04.changed | 0.6457775 | 通过。新增 (0,0) 空洞后可启动，跨块施工被拒，旧录制在步 0 拒绝、轨迹为空。 |
| verify_world.py | 3.5755137 | 9/9 通过，外层 3.6955026 秒。 |

另跑 `python -B tools/verify_fixed.py --player <window> --case v02 --case v04 --case v06` 14/14，3.6627101 秒，外层 3.8347415 秒，证据 `fixed-step-72gd5pju`。同入口 `--pack --studio <studio> --case v07` 6/6，另复跑 v02.bulk，打包 0.3599323 秒计入总计 6.2418175 秒，外层 6.381911 秒，证据 `fixed-step-hfy1n2yr`。未改旧断言。51 个相对链接与锚点核查 0.0060622 秒，git diff --check、rustfmt --check 通过。未运行窗口 V08、WindRest Haven 或全引擎回归。

### 最终复审

2026-12-27 · stage: review · PLAN-002 r1 · review_scope: final · outcome: pass · next: merge。T-05 完成。[最终复审记录](../../reviews/002-world-grid.md)由独立复审者 `world_final` 写入实施分支，亦可用 `git show 98f2133:docs/reviews/002-world-grid.md` 查看。被审提交 `ae409706da0d70da84139cb570acf17b731728c6`，其后 `84596d548064a756289c00cdbfb058885ec8ff55` 仅新增复审文档。AC-01 至 AC-03、SD-01 及 AC-04 复审部分通过。独立复算 47 个正常步和 1 个故障步，未另行构建。T-06 仍需合入、发布报告、将复审链接改为仓内相对路径、归档及清理。此时实现仍在实施分支。

### 合入与归档

2026-12-27 · stage: merge · PLAN-002 r1。用户已授权合入及推送。prepared、landed、canonical_verified 完成。对照复审后的四个提交逐项验证补丁等价，主线快进到 `98f2133d0ceb8c9900cddaa0734067197e165b45`，SD-01、实现与测试和复审基线一致。[交付报告](../../reports/002-world-grid.md)记录提交映射、合入门禁和未覆盖范围。归档提交 `e6d6d4b`。归档后核对 68 个链接、主线祖先和保护检查，已移除干净的实施工作树和已合入分支。主机策略拒绝删除专属测试目录，保留 472 个文件（9,117,412 字节）并在暂存登记表按 `autustry-002` 登记。T-06 仅剩该目录清理，已合入的代码和归档无需重做。

## 10. 待澄清事项

本切片暂无阻塞。将 E04、E05 及引擎地图与导航同步留给后续计划，不能由本次模拟结果推断它们已经完成。
