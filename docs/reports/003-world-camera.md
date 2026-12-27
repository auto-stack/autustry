# PLAN-003 · 相机与拖建交付报告

2026-12-27 · [归档计划](../plans/archived/003-world-camera.md) · [独立复审](../reviews/003-world-camera.md) · [操作与接口](../designs/world-camera.md)

## 交付

[Breakwater 启动器](../../launch-camera.cmd)接入可选 world_input。支持中键平移、滚轮锚定缩放、跨步拖建预览、松开提交和取消，旧场景沿用原输入。模拟仍由 Auto 校验。S2 的建造菜单、资源 HUD、可视拆除、合法性提示、旋转和撤销待后续开发。

| 仓库 | 交付依据 |
| --- | --- |
| Autustry main | 基线 `29bb264`，快进至 `2197db21b68cbd0b9cdd7a032562c567dbcdb727`。四项 range-diff 均为等价。原 `c1cdda9 / 61d1773 / f65b958 / 61af505` 对应 `926085a / aa8c94d / 3d56160 / 2197db2`。除共享计划的执行与复审记录外，交付树与原复审树相同。 |
| auto-ui 本地 master | 从 `4f4f61818` 快进到 `70454d07542cbf0a685bfa00b869536f82ad281d`。5 个重叠文件三方合并，反向剥离本计划后与原文件逐字节相同。核对了 59 个已修改文件以及合入时 27,614 个未跟踪路径。 |
| auto-ui 远端 master | 以 `6c93b2ed3` 为起点，补齐 PLAN-001 的 6 个必要提交，再接入 5 个相机提交。[交付版本](https://github.com/auto-stack/auto-ui/commit/33f6b863627d72b8de5d32202b13a19aa4238544)与本地交付版本的驱动目录一致。两组 range-diff 等价。未推送本地无关提交，未改写远端历史。 |

PLAN-001 原 `34a7fa716 / ae4d72e51 / eec2dab9c / 6e6f372c2 / 935564983 / 9c8769f87` 对应远端 `8b52d5eef / cfed45465 / 0d467748b / 767a4d4e7 / b8a5faffb / 7e8896b91`。PLAN-003 原 `8efd8b87d / a6abb718c / c9461b8b3 / 408c24ddd / 70454d075` 对应 `e0b374f8b / 18e24a744 / 2624a62aa / a4b8e4a1f / 33f6b8636`。

## 验证与边界

- 受审基线覆盖 WindRest 两版的 51 项、窗口与 Studio 179 项、旧运行器 84 项。15 张参考图一致。历史在研快照的剑术体力差异在无本计划时同样存在，独立诊断补丁未合入。
- 远端方言依赖存在差异，另以 auto-lang `65a33ebc6a`、相同锁文件和隔离源码复建播放器与 Studio，debug 用时 48.1782 秒。原生测试首轮链接在 30.3657 秒遇到 wgpu-core 符号缺失，单次构建附加 `--config profile.dev.package.wgpu-core.codegen-units=4` 重新生成依赖，用时 100.0498 秒。未改仓库编译配置。
- 逐项运行 16 个固定步与世界输入原生测试均通过，9 个世界输入用例依次耗时 0.2625、0.2436、0.4955、0.4766、0.3409、0.2293、0.2315、0.2400、0.4610 秒。复跑 verify_camera_window.py 外层 2.6938 秒，四座设施在第 47 步提交，回放至第 71 步，漂移 0 像素。verify_camera.py 外层 2.8592 秒，画面及包用例分别为 1.3663 和 1.1957 秒。
- [设计](../designs/age-2d-rts.md) 中 E04、E05 已发布。文档图片来自真实渲染。未将 debug 工具或本机证据纳入仓库。
