# AGE 2D 双页图集实测

2026-12-28 · [引擎设计](../designs/age-2d-runtime.md) · [内容目录设计](../designs/autustry-game.md) · [验证脚本](../../tests/age_boot/atlas_probe.py)

**结论**　方格地图的一次绘制可以使用两张纹理页和带偏移的非正方形区域。普通目录与独立 PCK 得到同一帧。图块集内部的重名会报错，跨到 `extra_atlases` 时却可能直接跳过。下一项工作先做内容目录和跨文件校验，已有的纹理上传、区域裁切和打包能力可以继续用。

## 方法与范围

使用 Windows x64、PLAN-006 的 auto-ui `ad81eb24a78ecdf4b786a3665cd1bb83e3c9aafb` 纯计划 debug 程序。播放器和 Studio 的 SHA-256 见 [PLAN-006 §9](../plans/archived/006-staged-startup.md)。本次单独调用同步无窗入口，未修改或重新编译引擎。分阶段入口的窗口、取消和首帧结果由该计划单独记录。

在原启动样例上增加一格和一页。页一为 2×2，页二为 4×2。第二格取页二的 `[1,1,2,1]`，区域左右两端和邻接像素颜色各异，能发现取错页、未应用偏移或颠倒方向。将项目必需的玩家精灵移至相机外，避免遮挡地图。脚本先用目录运行，再用 Studio 导出并核对文件表，移走输入目录后只给播放器 PCK。成功路径比较实际像素、截图摘要、Auto 首步状态以及固定步录制，失败路径要求两边均退出 2，诊断指向同一对象，且没有成功报告或帧文件。

| 参数 | 输入变化 | 两条路径的实测结果 | 进程墙钟 s |
| --- | --- | --- | ---: |
| `pair` | 两页两格 | 第一页、第二页左右两端、背景四处采样均符合预期 | 1.4333226 |
| `duplicate` | 在同一图块集再声明完全相同的第一页 | 拒绝，`tileset.atlas-duplicate: sample` | 0.7755216 |
| `outside` | 将取样起点从 x=1 移到 x=3，宽度仍为 2 | 拒绝，`tileset.tile-rect: tile 2` | 0.8166611 |
| `missing` | 保留第二页声明但不写文件 | 拒绝，`game2d.atlas page.png` | 0.8209663 |
| `missing-extra` | 额外图集用独立 ID 引用不存在的文件 | 拒绝，`game2d.extra_atlas absent.png` | 0.8448327 |
| `shadow` | 仅把上项的额外 ID 换成已加载的 `sample` | 跳过不存在的文件，画面与 `pair` 相同 | 1.4371939 |

以上 6 个独立命令均含准备、子进程、断言和清理。每个命令只测一个参数。最初的重复 ID 实验同时使第二格失去所引用的页面，随后改成追加完全相同的声明。增加左右两个采样点后，默认出生点的精灵盖住了左侧，实测为第一页的蓝色。仅将出生点从 `[1,1]` 移到 `[3,3]` 后左侧显示为绿色。表中为修正后的整套复跑结果。

第一格为 `(20,120,180,255)`，第二格从左到右为 `(64,208,96,255)` 和 `(238,82,35,255)`，背景为 `(0,0,0,255)`。本机 `pair` 的帧 SHA-256 为 `a92c83be1cd5b13d01291b8571a81dee46cfd398b5ec0323b1029d2eaf1f616d`。自动断言比较同次运行的输出，不把本机哈希强加给其他设备。

## 怎样复现

在 Autustry 根目录使用已构建的程序和安装 Pillow 的 Python。按本机位置设置 `$bin`。依次将 `pair` 替换为表内其他参数即可。

```powershell
$bin = '../auto-ui/crates/autographics-auto-driver/target/debug'
python -B tests/age_boot/atlas_probe.py --case pair --player "$bin/age-2d-window.exe" --studio "$bin/age-2d-studio.exe"
```

`shadow` 记录当前加载器行为，不能作为业务接受冲突的依据。图块集声明的校验在 auto-ui 的 `crates/autographics-prototype/src/render2d/tileset.rs`，额外图集预读在 `crates/autographics-auto-driver/src/window2d/mod.rs`。若以后增加严格模式，应把新旧模式分开测。跨分区同名、旋转或裁边后的锚点、按名称回退、UI 九宫格和热替换未由本实验验证。
