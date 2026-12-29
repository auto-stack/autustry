# PLAN-013 至 PLAN-020 联合交付核验

2026-12-29，Windows x64。Autustry main 从 667fcf1f0520d6e1ae01d8220df9becc7071b7e8 快进至 ec16abb1d1170820e2d77d1e6740f8f3065405d8。auto-lang master 从 e812b0f32bf853cfad8e2c18517d60a70197bb48 快进至 7e18869d7f76c880dc0a887d02f8265f8ee996ee。先合每步的编译器，再合应用。最后三步沿用 017 编译器。

## 依赖和提交对应

八份 r1 计划的批准方案、依赖、终审和待合入的源文件逐份核验。以下箭头表示变基前后的相同补丁，完整提交号与复审摘要见各归档计划。

| 交付报告 | Autustry 原提交 → 主线提交 | auto-lang 主线提交 |
|---|---|---|
| [PLAN-013](013-cte-methods.md) | f74d07eb94 → 6c2c133942 | 23112279a9 |
| [PLAN-014](014-cte-method-bodies.md) | 03111d3042 → 8f2059cb91 | a41cf190a1 |
| [PLAN-015](015-cte-components.md) | c5e94541db → 3685e91b11 | d2edf85323 |
| [PLAN-016](016-cte-entities.md) | 059166f54c → 216d00fc45 | 1395e53b93 |
| [PLAN-017](017-cte-registry.md) | eaa88bf81b → d4967b137f | 7e18869d7f |
| [PLAN-018](018-entity-scheduler.md) | 9e1c432750 → cb0673694d | 7e18869d7f |
| [PLAN-019](019-msav-survey.md) | cfba024cf3 → b4cd3b0325 | 7e18869d7f |
| [玩家定位修正](019-msav-survey.md) | 89dc4a43e3 → 019d028e82 | 7e18869d7f |
| [PLAN-020](020-atlas-binding.md) | 5930c2193e → ec16abb1d1 | 7e18869d7f |

Autustry 的 44 个补丁逐批用 git range-diff 对照，全部等价。每批提交树均与预览一致。变基后个别 Markdown 的工作区换行被规范化，复审正文的 Git 对象逐字相同。最终代码与文档树为 bd917bced458346a41955a054dc861b8a07fd1d3。auto-lang 主检出原有 8 个修改和 3 个未跟踪文件，快进前后逐文件 SHA-256 相同。没有落入交付提交。

## 编译器合入检查

在 017 的冻结语言树运行。实际三组使用同一份预备清单。每阶段前检查全机进程和父链。按用户已有授权与其他工作隔离并行，资源等待 0 秒。使用仓库开发和测试配置，NEXTEST_TEST_THREADS=4。没有新增用例。

```powershell
cargo build --locked --offline --manifest-path scripts/full-regression-driver/Cargo.toml
cargo t --list
cargo t ace-source ace-comptime ace-lowering --select-only
cargo t ace-source ace-comptime ace-lowering --prepare-only --debug-tools --out "$s/prep"
cargo t ace-source ace-comptime ace-lowering --run-prepared "$s/prep/prepared.json" --out "$s/run" --timings
```

其中 $s 为新的隔离输出目录。驱动预建 0.440644 秒，列组 0.231093 秒，检查选择 0.188362 秒。统一准备 159.553019 秒，运行外层 86.001883 秒。下表列驱动的组内时间，不含公共准备，清理未单列。

| 组 | 执行通过 | 原有忽略 | 已选未执行 | 准备及发现秒 | 运行秒 | 组内总秒 |
|---|---:|---:|---:|---:|---:|---:|
| ace-source | 1510 | 1 | 0 | 1.571 | 37.032 | 38.641 |
| ace-comptime | 142 | 2 | 0 | 8.824 | 34.675 | 43.642 |
| ace-lowering | 12 | 0 | 0 | 1.260 | 1.347 | 2.618 |

三个组的选择、实际执行和逐例成功数一致。子进程输入核对通过。保留 Windows 原有平台与性能过滤。忽略项为 run_exe_60s_deadline_bounds_descendant_pipe_hold、resources_revision_cost_probe、resources_short_cost_probe。

- 预备、运行两阶段的源状态同为 14241bfaaf0c369e0737ac76618dfaad0b667af40aa9eeaba47ac50370aea32f。
- prepared.json 的 SHA-256 为 a7bcbbf81c7c7366b951d77d711a50d31a3e22d416fe961d5a386fd88151360b。
- results.json 的 SHA-256 为 64b5a8c4220f7333930f4abb1d61de1642c6c30ff9748a3f530a815ac0411353。

## Autustry 验证

复用 018 已冻结的四组记录。按最终树核验所有输入文件、二进制、用例状态与单项 10 秒上限。455 项均通过，未作为本次重跑计数。旧计时为各项外层之和，分阶段及逐项断言见 [018 计划](../plans/archived/018-entity-scheduler.md)。

| 既有记录 | 通过 | 合计秒 | 最大秒 | suite.json SHA-256 |
|---|---:|---:|---:|---|
| av1 | 359 | 87.564762 | 0.977754 | c6f640b529e67c1ba054dbe6f06cc4a5795690375cfea14e012953c0d1f2b092 |
| ledger1 | 28 | 8.076653 | 1.644187 | 1ad4fbae7731e1e7279fdc9c4f9ec636dc22f5ba77b8479da5ca5e58d5b6ec6a |
| scale2 | 50 | 86.135614 | 8.523320 | 731d335f1e2c9df35af46c28408d0234dea8950ee1f3ac5dc1564f1ddaf6c27d |
| frames1 | 18 | 28.730835 | 2.343289 | ef588c5122280819314ba79993c7fc176fb63ed5046dc867b6ade2abf1bec530 |

AV worker 的 SHA-256 为 7762418036871dd0ce619aecb2374c665d9b108a6ad0dd264e2966a53a4291fe。独立测量宿主为 6d719f87fb7fca9ab204532bc36bf0a3332819d8beba5632d8f82a25dbc851e8。

地图和图集使用同一版本的开发播放器。逐项执行预备好的用例，每项 10 秒，未新增测试或改变阈值。无单独发现步骤。两个新归档包均已回读，原数据共 12285 字节，压缩后 3796 字节。初次两轮图集主包回放都在外层 10 秒时超时，其余未到达项不计成功。并发构建期间出现超时，未判定唯一原因。相同输入和断言整组重跑通过。

### PLAN-019

本次独立复跑 43/43 通过。逐项准备、检查、清理合计分别为 4.744498、16.598176、0.017087 秒，含解释器的逐项外层合计 23.371971 秒，最长 5.765721 秒。连同归档回读共 23.933306 秒。

逐项结果文件 SHA-256 为 9fa68958a82ed77f1074de12444b332b7627a5d57090fb5fe4b5e35de108bb7e。

| 用例 | 外层秒 |
|---|---:|
| onset | 0.276187 |
| aegis | 0.259284 |
| bad-zlib | 0.113767 |
| cut-zlib | 0.127127 |
| concatenated | 0.115277 |
| input-budget | 0.126804 |
| inflate-budget | 0.138657 |
| bad-header | 0.118531 |
| version | 0.116518 |
| short-region | 0.120519 |
| negative-length | 0.117667 |
| extra-file | 0.114201 |
| mismatch | 0.111710 |
| empty | 0.133873 |
| cell-budget | 0.131889 |
| axis-budget | 0.139029 |
| bad-string | 0.125872 |
| duplicate | 0.130610 |
| type-id | 0.118808 |
| wrong-order | 0.110824 |
| bad-patch | 0.113877 |
| floor-ref | 0.133779 |
| overlay-ref | 0.123298 |
| block-ref | 0.113600 |
| floor-run | 0.135951 |
| block-run | 0.141158 |
| trailing-map | 0.143322 |
| flags | 0.132995 |
| center | 0.181336 |
| empty-chunk | 0.167404 |
| cut-chunk | 0.145844 |
| plain | 0.172022 |
| reorder | 0.148025 |
| long-run | 0.183878 |
| opaque | 0.173282 |
| data-only | 0.140661 |
| unicode | 0.158861 |
| cli-failure | 0.265170 |
| grid | 1.086411 |
| build | 1.407721 |
| view | 5.336028 |
| camera | 4.254473 |
| wide | 5.765721 |

### PLAN-020

本次独立复跑 8/8 通过。逐项准备、检查、清理合计分别为 0.841026、28.298398、0.005713 秒，含解释器的逐项外层合计 29.481385 秒，最长 5.398809 秒。连同归档回读共 29.858259 秒。

逐项结果文件 SHA-256 为 e7bbfb79d28c1e0b24fe88b070b96f08a30ec202ac2ad39701b9a96e1a756981。

| 用例 | 外层秒 |
|---|---:|
| aatls | 0.513595 |
| manifest | 0.131860 |
| main | 5.174550 |
| fallback | 5.346045 |
| switch | 5.398809 |
| missing | 3.988436 |
| recover | 4.918165 |
| uv | 4.009925 |

本次没有修改 auto-ui、age-examples、默认客户端或引入原版素材。未执行 WindRest Haven 全量回归。

## 交付时的规范对象

下表记录交付代码落地后、归档链接更新前的 Git 文件对象。

- docs/designs/autustry-game.md 为 6ca05fb3bc96d0e102656ec4aef41e248f57a448。
- docs/designs/age-2d-runtime.md 为 e41f3b38070f725d3ad7b731aa4134e17bd6abfa。
- docs/roadmaps/autustry.md 为 7ffadecdc64debbf2e47f6356eee84bf28645635。
- docs/specs/ace-migration/m2-metaprogramming.md 为 516d05a3fc3af10ac3386c7bbc1882d0859fb5f7。

## 归档与清理

归档提交 5af833658e5ca5fb79ea80dfc00c3aa0010e34ae。八份计划共 53 项已完成。归档预检用时 0.179078 秒，84 份 Markdown、747 个链接和 50 个 Python 源文件通过。核对批准方案、终审对象、祖先和归档清单并提交共 1.266003 秒。

确认提交进入主线并核对路径、当前状态、忽略文件、活跃进程和 wt-guard 后，移除 Autustry 九棵、auto-lang 五棵专树及其 14 个已合入分支。耗时 111.924292 秒。清理 013 至 018 各自登记的 autustry-cte 目录，合计 9249 个文件、3218315223 字节，耗时 6.163782 秒。未触碰同号的其他项目。

保留两个仍在运行的 AGE 实窗及其交接资料。019 和 020 的持有责任与释放条件已登记，19 份 AGE 清单共 20 项，原 66209 字节，ZIP 19068 字节。按 AGE 工具核验清单并回读所有载荷，连同登记核对用时 0.532586 秒。

auto-lang 从上次批次覆盖提交 d8acc9065748 到本次 master 交付点没有新增语言仓整十归档或完成具名里程碑。外仓计划号不计入其批次，本次未触发 cargo t all。
