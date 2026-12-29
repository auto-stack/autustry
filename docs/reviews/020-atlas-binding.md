---
plan_id: PLAN-020
plan_revision: 1
review_scope: final
reviewer: Codex /root/audit20
reviewed_at: 2026-12-29
outcome: pass
approved_plan: 1e7aec5c64a140f441696d0b30932c25a278f5de
work_handoff: 98800c293c3a4021b8b89131a4f0b41020964b5d
base_commit: 89dc4a43e3358cd6ee577c9184174758f3a709a0
tested_commit: 83323336ce3fc58d0e64df66e7fa4748e63de667
reviewed_commit: ba84a4e46c3a344f8fd42cecb1154ff3dd0f3df2
supersedes_spec_components: []
new_spec_components: []
touched_goals: []
---

# PLAN-020 r1 · 本地图集绑定独立终审

**通过。** 8 项独立复跑全部通过。两套本地索引的页、矩形和字段与 Arc 读数一致。主备各 32 个字段在 AGE 脚本回放中全部命中。缺失会清空旧值，重新选择可恢复。结论限于冻结的九类内容、文件核对和诊断图采样，不覆盖原版整页上传或场景合成。

## 基线与依赖

独立审查者未参与实现。使用 auto-plan-review，技能文件 SHA-256 为 190740984be43036d887bb2523db015300aa80517506b59ea3aa1d992fcf3489。共享单写计划在 D:/autostack/autustry 的 main 分支 docs/plans/020-atlas-binding.md。将任务勾选还原为空后，批准和交接两次提交的 §1 标题至 §9 标题前 UTF-8 SHA-256 同为 339b782407abb5143a8611c3c659d9e2b36e47a48fb04a2fcd34f191b16fcac5。

开发树 D:/autostack/.wt/autustry-020/autustry，分支 plan-020-atlas-binding。已核对[019 终审](019-msav-survey.md)所在分支提交 cfba024、玩家选点修正基线和实测提交均为候选祖先。候选树 06ae416dddbebc84db37469179eb0a3d7e0cc164。自实测提交只改了 5 份 Markdown。审查前和写报告前工作树干净，本次只提交本文。

证据根为 D:/autostack/plan-artifacts/plan-020/autustry-atlas，下列日志与项目路径相对此处。Windows x64，Python 3.14.2，Pillow 12.3.0。核对以下身份。

- E:/github/Mindustry 与 E:/autustry-010-check/Mindustry 均在 40da0047a1b78bd11d384ca5ea82e5722b84e0b5。两份 onset.msav 的 SHA-256 均为 9a24aece5659ca6a1bd1c537b2897e9204803ad9145ab553362e4725e3a2d3d7。主备描述和各页摘要由 [test_aatls.py](../../tests/inspection/test_aatls.py) 的 REFERENCE 冻结。
- 沿用 auto-ui 5cec996173d676316ce24de030890a3f7cb00897 的 dev 播放器，bin/age-2d-window.exe SHA-256 为 3ac9a23d98689a8c419d92800ee336bc68930be8ab81feeb99e99d3c2fde8114。复用 published/releases 下的 default、compact、calibration。按候选脚本和界面函数核对三份绑定文件、控件及上限 4096、4095、4096。34 个文件的相对路径到 SHA-256 映射按 Python json.dumps 的 sort_keys=True 序列化，摘要 1d7d946b733fdd0adf356a94449fb42b744a31196d0b005397440d05ad3fcc59。
- 复用实施方 JDK 17 [AtlasOracle](../../tests/inspection/AtlasOracle.java) 输出 oracle.txt。核对类文件 SHA-256 为 3388ca93b5cdfaacbd0bdf4e9bc311053ea7cba9ab2e0cbe4972cdab430ec50d，Arc 2f367c89 的 JAR 为 a6eae757ee8b600fe646a08e7b14796619650b59b840f9409b819355b9d7188e。未重编或重跑 Java。

## 验收结果

**AC-01 · V01 通过。** [读取器](../../tools/aatls.py)核验文件头、页名、可选字段、矩形界限及 PNG 解码。主 4 页、备 8 页，各 5200 条、5161 个唯一名、39 个重名，查找取末项。原序字段摘要与 oracle.txt 的 e778908b…、820325f1… 一致。合成数据既有重名、非基本多文种平面字符与可选字段的正例，又有坏头、截断、缺页、错尺寸、坏 PNG、越界矩形等拒绝样本。

**AC-02 · V01 至 V03 通过。** [样本](../../examples/atlas/area.py)复用 019 的阵营选点，核心 (276,107)，X 259–294、Y 97–118。三层各 792 格，地面、覆盖、方块空位分别为 0、786、711。核对九类计数和坐标记录，墙铍 6 格，取样点 (290,105)。对照 [Java 走读](../reports/java-atlas-loading.md)、ClientLauncher、Blocks、Block.load、Floor 和生成的 ContentRegions，核对变体、混合组、通用及专用队标与推进器回退。2208 个原始 PNG 中未同名命中的专用队标和三种边缘均有打包记录。复用 delta.log 的五项差异共 501 个全透明像素，独立复查清单中的可见差异集合为空。

**AC-03 · V03、V04 通过。** [生成器](../../examples/atlas/build.py)只输出白名单记录及自绘诊断纹理。[Auto](../../examples/atlas/binding.at)按上限选包、按字段查找，并给 AGE 提交显示状态和裁切框。检查[回放](../../tests/inspection/test_atlas.py)报告、抓帧摘要及实际像素。核心主备的零基页号和左上角分别为 0 (637,1443)、2 (521,1919)，均为 128 × 128。备包墙铍第一个变体为 4 (1879,933)，32 × 32。六次 AGE 回放脚本错误和固定步数均为零。基线至候选 14 个文件均为源码或文档，无原始素材。未操作可见窗口，未改引擎、默认客户端或 019。

**边界。** 两套冻结索引都有通用队标。若以后使用只有专用队标而缺通用队标的包，area.py 的 bindings 按候选存在性会记录 direct，binding.at 则按 Block.load 的前置条件返回 missing。当前两份输入和已验回退路径均不触发此差异。扩展输入范围时，应对该组合单独核对静态候选与运行时结果。

## 终审实测

证据根执行 python -B checks.py，外层使用 age_artifacts.py run。依次分为 check（aatls、manifest、fallback、recover）、calibration（uv、switch）、main（main、missing）。每项均为单进程入口，参数见[复跑说明](../../examples/atlas/README.md)。无构建、隐式编译或单独发现阶段。三批开始前核对全机进程、父链、命令与创建时间，分别耗时 0.1882530、0.1719176、0.1697581 秒，见 review/occupancy-*.json。另有 lang-1526、musk-170 作业，按既有授权隔离并行，资源等待 0 秒。

| 模块 | 通过 / 未执行 | 准备秒 | 检查秒 | 清理秒 | 逐项外层合计秒 |
| --- | ---: | ---: | ---: | ---: | ---: |
| test_aatls.py | 1 / 0 | 0.0656907 | 0.3177558 | 0.0002165 | 0.4153429 |
| test_atlas.py | 7 / 0 | 0.5370738 | 20.2864853 | 0.0040479 | 21.0583305 |

| 用例 | 断言 | 外层秒 | 10 秒门槛 |
| --- | --- | ---: | --- |
| aatls | 主备索引、页摘要、Java 原序字段和合成负例 | 0.4153429 | 通过 |
| manifest | 三层计数、来源、字段、窗口偏移和诊断页摘要 | 0.1078697 | 通过 |
| fallback | 4095 选备包，32 个字段及首尾裁切 | 3.5277744 | 通过 |
| recover | 隐藏旧图、Esc 恢复、通用队标回退 | 3.8446691 | 通过 |
| uv | 三个区域的四角和编码中心 | 3.1526238 | 通过 |
| switch | 保留队标字段，切换到备包再回主包 | 3.7348648 | 通过 |
| main | 4096 选主包，32 个字段及首尾裁切 | 3.5727405 | 通过 |
| missing | 绑定、页、矩形和摘要清空，提示区以外无残影 | 3.1177882 | 通过 |

逐项外层含解释器、子进程、断言和清理，共 21.4736734 秒。三批含归档和独立 verify 回读分别为 8.1812292、7.1631833、6.9748964 秒。日志见 review/check.log、review/calibration.log、review/main.log。未重建项目，未执行无关全量回归。实施方初次空图断言误计抗锯齿的记录保留在 profile.log，已核对修正后的检查范围及 finalchecks.log。

V04 复核共 0.4042739 秒，其中 Git 身份和无落地预览 0.1868744 秒，候选文档、链接及语法检查 0.0907303 秒（67 份 Markdown、655 条链接、50 个 Python 文件），准备项目与地图核对 0.0767468 秒。交接提交与候选的预览树为 4779d0f1750b7dee5c81c962b3e2e4edbd5007e2，与 candidate-check.log 所载批准时的预览仅差共享计划，另核对差异耗时 0.0194981 秒。git diff --check 通过。

## 冻结文档与交接

SD-01 冻结在[资源入口](../designs/autustry-game.md#后续资源与图层验证建议)，SD-02 冻结在[资源检查的宿主接口](../designs/age-2d-runtime.md#sd-02--资源检查的宿主接口)。[根说明](../../README.md)和[路线](../roadmaps/autustry.md)标示独立入口和候选范围，保留分层合成待验。没有新增引擎接口或 specs.json 写入。未发布或落地。

以下本地清单相对证据根，归档清单相对 E:/autostack/AGE-archives/experiments。各包 1 项，均回读通过，无本次未收尾项。

| 恢复清单 | 归档清单 | 逻辑字节 | ZIP 字节 |
| --- | --- | ---: | ---: |
| review/check/recovery.json | 2026-12-29-atlas-review-check-d5e1c7ff57c54d4a893b62c28a802bf7/manifest.json | 1115 | 616 |
| review/calibration/recovery.json | 2026-12-29-atlas-review-calibration-c3ade2bc9fd84702aea7a383b841dd80/manifest.json | 454 | 378 |
| review/main/recovery.json | 2026-12-29-atlas-review-main-41b0a8a6801f46ea9f0c93b44554b3a4/manifest.json | 461 | 379 |

T-05 通过，由共享计划维护者在 §9 记录审查回执并更新为 reviewed。T-06 仍由后续交付负责核对依赖、主线与合并后验证。本次没有合入、推送或清理工作树。
