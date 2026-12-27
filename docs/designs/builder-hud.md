# Breakwater · 建造与资源面板

[PLAN-004](../plans/archived/004-builder-hud.md) · [生成场景](../../tools/prepare_builder.py) · [施工脚本](../../src/builder.at) · [相机与拖建](world-camera.md)

在 Windows 上运行 [launch-builder.cmd](../../launch-builder.cmd)。右侧面板显示已结算的资金、合金和设施总数。开局有 100 资金和 24 合金。点击工具或按数字键切换，移动指针预览，左键单击或拖动施工。可以在平台和矿脉上建造。钻机、传送带和仓库只用于建设与资源结算，暂不采矿、运输或存货。

| 按键 | 工具 | 占地与拖建步幅 | 资金 | 合金 |
| --- | --- | --- | ---: | ---: |
| 1 | Drill · 钻机 | 2×2，每两格 | 5 | 2 |
| 2 | Belt · 传送带 | 1×1，每格 | 2 | 0 |
| 3 | Depot · 仓库 | 2×2，每两格 | 12 | 4 |
| 4 | Remove · 拆除 | 逐格拾取，按整座设施去重 | 全额退还 | 全额退还 |

滚轮以指针为中心缩放，中键平移。右键、Esc、失焦、移出窗口、拖入侧栏、更换工具或调整窗口大小会取消拖动。R 重置模拟、余额和所选工具，保留当前镜头。

## 怎样读施工提示

绿色表示可以建造，红色表示拒绝，橙色标出拆除目标。侧栏显示可操作数量、总数和首个拒绝原因。按着鼠标时不会扣费。松开后由下一模拟步逐项处理，允许一条路径中部分成功。

![建好钻机、七段传送带和仓库后，在岩石带上试铺另一条路径](../builder-mixed.png)

图中第一排花掉 31 资金、6 合金。新预览的 7 格中有两格岩石，因此松开后只扣 10 资金。接着用拆除工具从仓库的右下角开始拖动，整座仓库只退一次 12 资金、4 合金。此时余额应为 71、22，剩余 13 座设施。

![从占用格回查并高亮整座仓库，面板提示可全额退还](../builder-remove.png)

## AGE 与 Auto 的边界

- 只有配置了 `simulation.world_input.builder` 的 `fixed_v1` 项目启用此面板。配置列出三个工具及 `remove_command`。工具含命令、短标签和图集矩形。首项必须与原默认命令和占地一致，含拆除的四种命令须分别声明。数字键以项目显式绑定为先。
- Auto 初始整数状态包含 `funds`、`alloy`、`count`、`result`，以及从 1 开始的 `size/i`、`cost/i`、`alloy_cost/i`。这些配置成本在本场景中不会变化。多格设施的每格都写入 `owner/格号 = 锚点格号 + 1`，锚点另存 `kind/格号`。0 代表空位。沿用打包格号 `(y + 128) * 256 + x + 128`，边界左上包含、右下排除。
- 试算先复制已结算状态，按顺序读取下一步待执行命令，再按拖动顺序调用同一 Auto 命令钩子。后续模拟步的命令不参与。界面不消费队列或序号。拆除先按占用标记去重，再处理命令。没有任何设施的空格会被拒绝。每座设施全部校验通过后才改写占地、余额、数量和版本号。
- `result` 的 0 表示成功，1 表示参数或类型无效，2 越界，3 水面，4 岩石，5 占用，6 资金不足，7 无可拆目标，8 合金不足。释放后保留最后一条命令的结果。指针移到下一位置即更新预览。
- 录制仅记录固定步输入、会话与命令。镜头、悬停、预览和选择不进入回放。带指针的脚本可重复产生同一界面。仅重放录制文件时校验每步命令和状态。更改规则或项目后需重新生成场景并重新录制。

## 构建与验证

使用配套 auto-lang 和已含 PLAN-003 的 auto-ui。对没有本次改动的干净基线 `70454d075` 或 `33f6b8636`，可在 auto-ui 根目录检查并应用[引擎补丁](../../engine/age-2d-builder-hud.patch)。若已检出本次实现则直接构建。auto-lang 与 auto-ui 应为同级目录。

```powershell
# 从 Autustry 根目录执行。仅干净基线需要这两行。
git -C ../auto-ui apply --check ../autustry/engine/age-2d-builder-hud.patch
git -C ../auto-ui apply ../autustry/engine/age-2d-builder-hud.patch

Push-Location ../auto-ui/crates/autographics-auto-driver
try {
    cargo build --locked --bin age-2d-window --bin age-2d-studio
} finally { Pop-Location }
.\launch-builder.cmd
```

启动脚本依次查找环境变量 `AGE_2D_WINDOW`、本仓 `out/age-2d-window.exe` 和同级驱动的 debug 播放器。第一次运行生成 `out/builder`，已有项目不会被覆盖。若更新了脚本，可在新目录用下列命令验证。按实际路径指定本次构建的播放器和 Studio。截图测试需要 Pillow 和 GPU，真实窗口测试需要 Windows 桌面，消息仅发送给测试子窗口。

```powershell
$bin = '../auto-ui/crates/autographics-auto-driver/target/debug'
$dir = 'out/check-' + [guid]::NewGuid().ToString('N')
python -B tools/prepare_builder.py --out "$dir/project"
$opts = @('--player', "$bin/age-2d-window.exe", '--project', "$dir/project")
python -B tools/verify_builder_rules.py @opts --out "$dir/rules"
foreach ($case in 'input','frames','replay') {
    python -B tools/verify_builder.py @opts --studio "$bin/age-2d-studio.exe" --case $case --out "$dir/$case"
    if ($LASTEXITCODE) { throw $case }
}
python -B tools/verify_builder_window.py @opts --out "$dir/window"
```
