# Breakwater · 地图交互演示

[PLAN-003](../plans/archived/003-world-camera.md) · [世界坐标与占地](age-2d-rts.md#世界网格与施工命令) · [可运行场景生成器](../../tools/prepare_camera.py)

在 20×20 的海岸平台上建造设施。场景使用本仓既有的像素图集，启动时显示 16×16 格。初始预算 100，每座设施占 2×2 格，消耗 5。可以在平台或矿脉上建造，岩石和水面会拒绝施工。

![在海岸平台上拖建四座设施](../camera-built.png)

## 启动

Windows 桌面双击 [launch-camera.cmd](../../launch-camera.cmd)。第一次运行会在 `out/camera` 生成可独立加载的项目。播放器优先采用 `AGE_2D_WINDOW`，其次采用本地准备好的 `out/age-2d-window.exe`，最后查找同级 auto-ui 驱动的 debug 构建。原来的 [launch.cmd](../../launch.cmd) 继续启动历史样例。

| 操作 | 行为 |
| --- | --- |
| 按住中键拖动 | 平移镜头。边缘处限制可见区域，地图比视口小时居中 |
| 滚轮 | 以光标下的世界点为中心，每格缩放 1.25 倍，范围 0.8 到 4 倍。触及地图边缘时优先限制边界 |
| 左键按下、拖动、松开 | 按两格步幅插入锚点。半透明图标表示候选位置，松开后按顺序由下一步模拟判定。也可以单击施工 |
| 右键或 Esc | 取消正在预览的整条路径，退出文本框输入。失焦、离开窗口、进入受控 UI 区或改变窗口尺寸也会取消 |
| R | 重置模拟与预算，保留当前镜头 |

每座设施单独判定。同一次拖建允许前面成功、后面因冲突或资金不足被拒绝。候选图标不保证足迹合法。画面展示地表、矿脉、岩石、候选和已建设施，尚无生产、运输、拆除工具栏或库存 HUD。

## 从源码准备

引擎基线为含 [fixed_v1](fixed-step-replay.md) 的 auto-ui `4f4f61818`，配套 auto-lang `65a33ebc6a`。已合入 auto-ui 本地 master `70454d075` 和远端 master `33f6b8636`，见[交付报告](../reports/003-world-camera.md)。已包含 world_input 的源码无需重复打补丁。若从上述干净基线构建，可先在其根目录执行 `git apply --check <补丁路径>`，再执行 `git apply <补丁路径>`，使用[驱动补丁](../../engine/age-2d-world-input.patch)。同级目录需要 auto-lang。驱动目录的 Cargo 配置设置了 Windows 栈大小。

```powershell
# 在 Autustry 根目录运行。已有工具时跳过构建。
Push-Location ../auto-ui/crates/autographics-auto-driver
try {
    cargo build --locked --bin age-2d-window --bin age-2d-studio
    if ($LASTEXITCODE) { throw 'AGE build failed' }
    $player = (Resolve-Path target/debug/age-2d-window.exe).Path
    $studio = (Resolve-Path target/debug/age-2d-studio.exe).Path
} finally {
    Pop-Location
}
$run = Join-Path 'out' ([guid]::NewGuid().ToString('N'))
python -B tools/prepare_camera.py --out "$run/project"
& $player --project "$run/project" --window
```

生成器只写新目录。编辑地图或脚本后请在新目录重新生成。原始 PLAN-002 探针和无相机项目的项目文件保持原状。

## 引擎接口

`simulation.world_input` 只能在 `fixed_v1` 方格地图中启用。示例的配置如下。

```json
{
  "bounds": [-2, -2, 18, 18],
  "footprint": [2, 2],
  "command": "place",
  "min_zoom": 0.8,
  "max_zoom": 4,
  "display": {
    "owner_prefix": "owner/",
    "atlas": "reef",
    "built_rect": [416, 0, 32, 32],
    "preview_rect": [416, 0, 32, 32]
  }
}
```

- `bounds` 为左、上、右、下，前两者含边界，后两者不含。坐标限制在 −128 至 127。格距与显示尺寸使用 `footprint`。命令必须已在 `simulation.commands` 声明。换算沿用 PLAN-002 的双字节参数编码。
- 项目载入和窗口尺寸变化都按物理视口宽高比调整相机宽度，保持原中心和相机高度，再做边界限位。物理指针先裁剪到可见矩形。相机变换始终用完整物理视口。世界锚点等于相机左上角加归一化坐标乘视野尺寸。新左上角由锚点减同一归一化坐标乘新尺寸得到。若有留黑，限位只约束实际露出的地图部分。
- `display` 可省略。启用时，只有占地键的数字后缀加一等于保存的正值才绘制。一个设施只画一个实体。预览是局部显示状态，不修改地形分块。固定步的状态、回放和资产指纹不记录手势或镜头轨迹，仍记录项目配置和提交的世界命令。
- 脚本动作使用 `{"op":"world_pointer","event":{"kind":"move","position":[260,340]}}`。其余事件为 `left_down`、`left_up`、`middle_down`、`middle_up`、`wheel`（含数值 `lines`）、`cancel` 和 `leave`。桌面与脚本共用同一控制器。停留在空面板背景时世界仍可操作。按钮、编辑控件、标签页、滚动区和模态优先。拖动时检测相邻指针位置之间的整段路径。即使系统合并了移动消息，跨过控件也会取消拖建。文本框获焦时暂停世界操作，按 Esc 或右键退出输入。

## 回归

使用上面准备的独立项目与工具。窗口验证只向本次启动的 AGE 测试窗口投递消息。截图验证单独检查长按跨步、取消、等待提交、建造五个画面与 PCK 回放。

```powershell
python -B tools/verify_camera.py --player $player --studio $studio --project "$run/project" --out "$run/frames"
python -B tools/verify_camera_window.py --player $player --project "$run/project" --out "$run/window"
```

保留的 V03 断言包括未松开时状态不变、取消恢复原图、同一步四条命令、每座只画一次、地形不重建和重放完整一致。驱动测试另覆盖初始宽屏拾取、宽窗口留黑、禁用控件、跨控件拖动、文本框焦点、图集错误、边界限位、反向回拖与重置。
