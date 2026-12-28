# AGE 2D 启动验证

另见[双页图集的目录和 PCK 对照](../../docs/reports/age-atlas-probe.md)，使用独立的 `atlas_probe.py` 检查裁切、缺页和重复 ID。

从仓库根目录运行。默认只需 Python 标准库和显式指定的、支持 `fixed_v1` 的 AGE 程序。脚本不会编译引擎，临时项目建在本目录，退出时清理。`--studio` 增加一次 Windows 桌面 PCK 导出和加载。`--capture` 额外需要 GPU 渲染环境和 Pillow，可与 `--studio` 合用。

按实际构建位置修改 `$bin` 和 `$player`。若只有一套程序，两种测试使用同一个播放器即可。

```powershell
$bin = '../auto-ui/crates/autographics-auto-driver/target/debug'
$player = "$bin/age-2d-window.exe"
python tests/age_boot/check.py --player $player
python tests/age_boot/check.py --player $player --capture

python tests/age_boot/check.py --player "$bin/age-2d-window.exe" --studio "$bin/age-2d-studio.exe"
python tests/age_boot/check.py --player "$bin/age-2d-window.exe" --studio "$bin/age-2d-studio.exe" --capture
```

脚本生成一个 2×2 RGBA 色块，把 PNG 的 SHA-256 写入图集声明。播放器加载项目后，Auto 在首个固定步先收到 `ping`，再从同一步的状态中读出它并写入 `ack`。测试检查两次回调各执行一次、完整的单步轨迹、最终状态及脚本错误数。随后换成另一个有效 PNG，再删除 PNG，分别要求播放器返回 2、指出图集哈希不匹配和缺失的文件名，并且不生成成功报告。

指定 Studio 时，脚本在改图前打包并核对五个文件的清单。删除源纹理、移走项目目录后，播放器只用 PCK 加载。测试再校验同一条轨迹，并比较完整的 `fixed.recording`。

指定 `--capture` 时，播放器在首个固定步后离屏渲染一帧。脚本核对报告与实际 PNG 的 SHA-256，用 Pillow 只读检查左上方图块内部和右下方背景的 RGBA 值，随后删除帧文件。若同时打包，PCK 必须独立生成相同哈希的帧。

另在 `--capture` 下保留图片和正确摘要，只把 `tileset.json` 声明宽度从 2 改到 4，要求当前播放器在绘制时返回 1、指出 2×2 与 4×2 不符且不产出成功报告。独立对照中，同一错误声明在不请求绘制时返回 0，恢复声明后截帧也返回 0。三次探测合计 1.412 秒。这个无截帧时的漏检是现有实现的限制。后续若将校验前移，需更新错误阶段预期，并保留尺寸不符必须被拒绝的用例。

## Windows 桌面入口

在有交互桌面的 Windows 环境运行以下命令，变量沿用上文。每次调用会短暂打开一个色块测试窗口，只需 Python 标准库和对应的播放器。

```powershell
python -B tests/age_boot/window.py --player $player
```

`window.py` 复用相同的临时项目，以 `--window --report` 启动播放器。它按标题和子进程 PID 找到可见窗口，向该窗口请求两次重绘并发送 `WM_CLOSE`。不移动鼠标，不发送键盘输入。测试要求子进程正常退出，报告无固定步错误，且至少两个连续固定步各执行一次 Auto 回调。没有 `ping` 输入，因此首步写入的 `ack` 应始终为 0。

## Windows 实测

2026-12-28，Python 3.14.2，截帧检查使用 Pillow 12.3.0。以下耗时包含 Python 启动和临时目录清理。四种无窗口调用的正常加载均返回 0，状态为 `ping=1, ack=1`，换图与缺图均返回 2。

| 调用 | 无截帧 | 含截帧 | 播放器 SHA-256 |
| --- | ---: | ---: | --- |
| 目录 | 0.736 s | 1.572 s | `9f5ce5cc6e2a846fb04f2ce3de7c0cc6c079e5c677db51606b921a6f57051817` |
| 目录与 PCK | 1.762 s | 2.649 s | `28363abac500098c4e331af95c94fa39b57521d2ab377cda2f3a976de8b82b1a` |

- Studio SHA-256 为 `4d7e49dadd15f096698e0ec53f48547ef0d8db62cd831b01110e6684d376dbc5`。
- 本次 PCK SHA-256 为 `c73c1f3c10ef7f813e7b081103475fd9f7801d2b00c0fe89c101dcd31710750c`。
- 两个播放器的 `fixed.recording.content` 均为 `d76d4d71488df5182b8613ff86a142d785d6e1a5024acb88964308bf96b180b4`。该值覆盖项目描述和脚本，纹理由图集校验单独覆盖。
- 三次截帧均为 640×360，色块为 `(20, 120, 180, 255)`，背景为 `(0, 0, 0, 255)`，PNG SHA-256 均为 `c6668ef1375c31ea869a1bd738e98a269f65da4638881f398d7475c0414f987f`。

桌面入口另测两次。第一套播放器用时 1.574 s，第二套用时 1.559 s，均报告 32 步。两次退出码均为 0，均未触发命令或界面操作。实际步数随窗口调度变化。

窗口报告通过 `fixed.error` 表达固定步错误。一次校验误读了仅离屏报告具有的 `script_error_count` 字段，已改为核对实际窗口报告、会话、空输入和停止步。桌面测试验证可见窗口、固定步报告和正常关闭，像素检查仅覆盖离屏渲染。未验证桌面窗口的像素、交互、持续运行或其他平台。
