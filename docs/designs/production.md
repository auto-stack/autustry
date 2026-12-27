# Breakwater · 铜矿生产线

[PLAN-005](../plans/005-production.md) · [建造与拆除](builder-hud.md) · [Auto 规则](../../src/production.at) · [场景生成器](../../tools/prepare_production.py)

## 开局与操作

Windows 运行 [launch-production.cmd](../../launch-production.cmd)。开局的钻机位于 (1,3)，从右下方出矿，七格向东的传送带把矿石送进 (10,3) 的仓库。示例线已支付 31 资金和 6 合金。按 F 清空仓库并卖出铜矿，或用鼠标点侧栏的 Ship ore。已有建筑物的方向不会随 Q 改变。

![开采中的钻机、运送铜矿的传送带和仓内库存](../production-line.png)

| 输入 | 动作 |
| --- | --- |
| 1、2、3、4 或工具按钮 | 选择钻机、传送带、仓库或拆除 |
| 左键单击或拖动 | 预览并提交一条施工指令序列。右键或 Esc 取消 |
| Q 或 Output | 将下一次放置的输出方向顺时针旋转 90° |
| F 或 Ship ore | 把各仓库的铜矿全部出货。每件收入 1 资金 |
| P、N、O | 暂停、暂停时单步、恢复。侧栏右上角可切换暂停和恢复 |
| 中键拖动、滚轮 | 平移和缩放，屏幕外的设施照常运行 |
| R | 恢复当前项目的初始布局和余额 |

### 从空场接通第一条线

1. 运行 `launch-production.cmd --empty`。在左上区域第一片橙色矿脉放置 2×2 钻机。只有四格中至少一格是矿石才能开采，箭头指向出料口。
2. 默认输出朝东。从钻机右下角紧邻的空地向右拖建一行传送带。沿同一行接一座仓库，让最后一格带的箭头指向仓库的任一占用格。
3. 观察侧栏的 Mined、Moving 和仓容。断开中间一格，等上游停机，再把它接回。若转向建错，选 4 拆掉该格，再调好方向重铺。

出货和转向是下一模拟步的命令。暂停时可以先排好施工顺序，使用 N 单步查看结算。重置清空排队命令。

## 生产规则

- 60 Hz 固定模拟，每 12 步发生一次物流推进。开局第 12 步钻机产出第一份，以后每 36 步空闲的钻机尝试再产一份。矿脉不耗尽。钻机机内、单格带各容一份，每仓 16 份。示例线第 24 步首份入带，第 108 步首份入仓。
- 钻机四个方向相对于左上格的出料目标依次是 (2,1)、(0,2)、(−1,0)、(1,−1)。带只向前送一格。接收方可以是带或仓库。相邻的两座仓库各自计量，侧栏显示合计。
- 一次推进先读取所有接收方已有货物，记录候选，再提交胜者。接收方每次最多收一件。多个发送者竞争同一目标时，按格号从上次成交者之后循环选择。推进前已满的格子拒收，满环静止。断线、满带、满仓会沿上游逐格阻塞，重连或出货后自动消退。
- 选中拆除工具时，高亮整座设施。拆带、钻机或仓库会退还建造成本，其中的货物记入 Salvage。该数是累积回收量，不再计入可出售的库存。**累计开采 = 机内及带内 + 在库 + 已出货 + 已回收**。开局四项均为零。
- 红色叹号代表输出端没有可接收的设施，黄色叹号代表下游占用、争用或仓满。仓库下方有独立容量条。即使总仓容有余，只要一条线被满仓堵住，侧栏仍会提示 Depot full。退回侧栏可查看整条线的状态。开局只有一种铜矿，暂未接入加工配方、分流器或副产物。

## AGE 接口

在 `simulation.world_input.builder` 下提供 `production` 对象，`cargo_rect` 指定货物在同一图集内的矩形。工具顺序为钻机、带、仓库，第二项的矩形开始横向连续四帧，依次朝东、南、西、北。当前示例的图集由 [sprites.py](../../tools/sprites.py) 绘制，沿用矿站的设施与箱子。原建造项目不提供这个对象。

Auto 负责货物流转与结算。场景生成器将原建造校验函数与生产钩子组装为一个固定步模块。所有放置和拆除都经过原来的地形、占用、成本及单次退款检查。试算在状态副本上操作。库存与在途数量在固定步提交，AGE 从整数快照读取方向、动画相位和存量，不在绘制时改写货物。

| 固定状态键 | 含义 |
| --- | --- |
| `site/i`、`count` | 紧凑的活动锚点表。删除时以末项补空。仲裁只使用格号，独立于列表顺序 |
| `direction`、`dir/a`、`entry/a` | 当前方向、锚点 a 的输出方向、货物进入该格时沿用的上游方向 |
| `phase`、`cycle` | 步内插值相位 0–11 与三次物流推进中的开采相次 0–2 |
| `cargo/a`、`blocked/a` | 机内、带内或仓内件数。阻塞码 0 正常、1 断开、2 占用或争用、3 下游仓满 |
| `offer/a`、`rotor/a` | 本次候选、上次成功来源，格号加一编码。候选在提交后清零 |
| `mined`、`transit`、`stored`、`capacity`、`shipped`、`recovered` | 开采、机内及在途、库存、总容量、出货、回收 |
| `result` | 原建造命令结果另加 9，钻机未覆盖矿石 |

命令重播以逐步状态和顺序为准。窗口、脚本、目录和隔离包使用同一整数规则。报告的 `builder.production` 额外包含活动节点和暂停状态。预览方向可包含排队中的转向，已安装设备的朝向保持原值。

## 画面与交互基准

[地图准备](../../tools/prepare_world.py)从本仓复制 `game/art/reef.png` 和 `tileset.json`。[场景](../../tools/prepare_builder.py)规定相机与工具图标。引擎的 `builder_hud.rs` 和 `production_hud.rs` 另行绘制文字、按钮、图形和状态栏。更换图集只改变引用它的图块和图标。

截图使用 1024×704，侧栏从横坐标 744 延伸至右边界。界面缩放系数取窗口宽度除以 1024 和高度除以 704 中的较小值。绘制和指针命中使用同一组取整后的边界。复核画面时需固定窗口物理像素、字体、相机、模拟步、指针和暂停状态。

- [实机截帧与重播](../../tools/verify_production.py)核对运动中的货物中心、库存条、转向、暂停和故障提示。双仓用例要求只有一座直连满仓时，容量条显示一半，状态灯仍为黄色。出货后状态灯恢复，下一批进入原仓。
- 同一脚本的 `saturation` 用例从默认开局推进 1,020 步。第 648 步库存 16，第 852 步已堵满八个上游位置。第 901 步出货，第 912 步再次入仓，第 1,020 步钻机累计开采 25 份。每步核算物料和资金。
- [真实窗口输入](../../tools/verify_production_window.py)独立校验键盘、工具按钮、拖建、非锚点拆除、暂停、恢复、出货和重置。截图本身不验证按钮是否能操作。

## 构建与验证

使用同级的 autustry、auto-ui 和 auto-lang 仓库。auto-ui 的 `e65f5b1d1` 已包含这项扩展。如果从 PLAN-004 基线 `2fc5db3ce` 或 `6381012db` 开始，在单独的干净工作树应用[引擎补丁](../../engine/age-2d-production.patch)，然后构建调试播放器与 Studio。

```powershell
# 从 Autustry 根目录运行。仅缺少本次扩展的基线需要这两行。
git -C ../auto-ui apply --check ../autustry/engine/age-2d-production.patch
git -C ../auto-ui apply ../autustry/engine/age-2d-production.patch

Push-Location ../auto-ui/crates/autographics-auto-driver
try {
    cargo build --locked --bin age-2d-window --bin age-2d-studio
    if ($LASTEXITCODE) { throw 'AGE build' }
} finally { Pop-Location }
$bin = '../auto-ui/crates/autographics-auto-driver/target/debug'
$env:AGE_2D_WINDOW = (Resolve-Path "$bin/age-2d-window.exe").Path
.\launch-production.cmd
```

启动器优先使用环境变量指定的程序，其次使用当前仓库下的 `out/age-2d-window.exe`，最后查找同级驱动的 debug 播放器。首次运行生成 `out/production` 或 `out/production-empty`。修改脚本后可在新目录验证，避免复用旧项目。需要 Python、Pillow、可用的图形设备和 Windows 桌面。窗口测试仅向自己启动的子窗口投递消息。

```powershell
$dir = 'out/verify-' + [guid]::NewGuid().ToString('N')
python -B tools/prepare_production.py --out "$dir/project"
if ($LASTEXITCODE) { throw 'prepare' }
$opts = @('--player', $env:AGE_2D_WINDOW, '--project', "$dir/project")
python -B tools/verify_production_rules.py @opts --out "$dir/rules"
if ($LASTEXITCODE) { throw 'rules' }
foreach ($case in 'frames','route','partial','saturation','replay') {
    python -B tools/verify_production.py @opts --studio "$bin/age-2d-studio.exe" --case $case --out "$dir/$case"
    if ($LASTEXITCODE) { throw $case }
}
python -B tools/verify_production_window.py @opts --out "$dir/window"
if ($LASTEXITCODE) { throw 'window' }
```
