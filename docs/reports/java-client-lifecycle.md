# 桌面客户端如何启动和加载资源

2026-12-28 · SourcePorting 首轮源码调研 · [引擎边界](../designs/age-2d-rts.md) · [路线](../roadmaps/autustry.md)

**结论**　桌面窗口、资源依赖和逐帧分发属于 Arc。Mindustry 决定何时注册内容、激活哪些模块和进入哪种游戏状态。图集已经可以查找、客户端已经就绪、世界已经可以进行模拟，是三个不同条件。

## 调研范围

本地 Mindustry 检出 `40da0047a1b78bd11d384ca5ea82e5722b84e0b5`。桌面启动采用 SDL 后端。该检出旁没有 Arc 源码目录，按构建配置核对了 Arc `2f367c89060e89f743982012fba27c932736b050` 的上游源码。若使用同级 Arc 工作树，应另记实际提交，因为构建可优先使用本地依赖。[版本声明](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/gradle.properties#L29)、[本地依赖选择](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/settings.gradle#L31-L37)

以下是客户端的静态走读，未运行 Java 客户端，未提取或导入其素材。桌面普通启动和新建本地地图是本次取样范围。存档恢复、战役、联网、移动端和独立服务器有各自入口。

## 一、从桌面入口到可交互状态

| 阶段 | 源码中观察到的行为 | 容易混淆的边界 |
| --- | --- | --- |
| 进程与窗口 | [DesktopLauncher.main](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/desktop/src/mindustry/desktop/DesktopLauncher.java#L37-L63) 创建桌面后端。[Arc 的 SDL 循环](https://github.com/Anuken/Arc/blob/2f367c89060e89f743982012fba27c932736b050/backends/backend-sdl/src/arc/backend/sdl/SdlApplication.java#L167-L213) 负责初始化回调、窗口事件、输入、每帧更新和交换缓冲。 | 游戏启动类配置宿主。系统消息循环属于框架。 |
| 准备加载 | [ClientLauncher.init](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/ClientLauncher.java#L291-L295) 调用自身的 [setup](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/ClientLauncher.java#L41-L61)。它准备早期加载画面、资源服务和模块。模块若同时实现 Loadable，还会进入加载队列。参见 [add](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/ClientLauncher.java#L195-L203)。 | 注册了模块，仍不能推断它已经执行初始化或可以参与游戏更新。 |
| 加载期间 | [ClientLauncher.update](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/ClientLauncher.java#L217-L255) 在未完成时绘制加载界面并推进资源队列。队列满足完成条件后才初始化模块，广播客户端就绪事件并同步尺寸。 | 加载时窗口在更新，世界模拟尚未因此开始。 |
| 进入菜单 | [GameState](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/core/GameState.java#L50-L68) 的默认状态为菜单。[UI](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/core/UI.java#L229-L250) 建立菜单与局内 HUD 容器，分别由状态控制可见性。 | 加载结束只意味着客户端走到了可用阶段，菜单可以没有正在游玩的世界。 |
| 打开地图 | 在[普通地图路径](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/core/Control.java#L396-L426)中，控制模块安排地图装载和规则切换。[Logic.play](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/core/Logic.java#L269-L275) 进入游玩状态。 | 地图选择、规则生效和开局是游戏决策。底层的文件读取不应自行改变游戏状态。 |
| 稳定帧循环 | [ClientLauncher](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/ClientLauncher.java#L256-L262) 在异步工作边界内委托 [ApplicationCore](https://github.com/Anuken/Arc/blob/2f367c89060e89f743982012fba27c932736b050/arc-core/src/arc/ApplicationCore.java#L30-L36) 分发更新。模块注册包括逻辑、控制、渲染、UI 与网络。[注册位置](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/ClientLauncher.java#L177-L182) | 此时仍有菜单、暂停和运行等区别。[逻辑更新](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/core/Logic.java#L503-L530)、[世界绘制](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/core/Renderer.java#L200-L227)和 [UI 更新](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/core/UI.java#L160-L170)各有条件。 |

**时间语义**　[客户端时间提供器](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/ClientLauncher.java#L83-L89) 将帧间隔按 60 倍换算到逻辑时间单位并限制异常值。[局内时钟](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/core/Logic.java#L519-L532)也使用实际帧间隔。由此不能推导出每秒恰好调用 60 次更新，更不能把每个回调当成 AGE 的一次整数固定步。比较时要分别记录真实时间、模拟时间、调用次数与暂停区间。

## 二、素材从哪里来，什么时候可用

### 构建产物和运行时对象

在本地执行 `git ls-files 'core/assets-raw/sprites/*.png'` 得到 2,208 条跟踪记录。抽查该检出的 `core/assets/sprites/sprites.aatls` 和 `core/assets/sprites/fallback/sprites.aatls`，两者均不存在。此结果只描述当前工作副本。

[构建任务](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/tools/build.gradle#L44-L112)有原图准备、派生内容生成和图集打包阶段，区分 4096 与 2048 两种页面配置，调试构建有条件分支。[客户端选择](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/ClientLauncher.java#L146-L164)依据最大纹理尺寸取相应索引。原图、图集索引、纹理页和运行时区域各自有独立含义。

[Arc 图集加载器](https://github.com/Anuken/Arc/blob/2f367c89060e89f743982012fba27c932736b050/arc-core/src/arc/assets/loaders/TextureAtlasLoader.java#L22-L49)读取索引，把各纹理页声明为依赖，页面可用后组装图集。因此只看到一组 PNG，无法判断名称解析、区域矩形、页面、采样方式和回退配置是否正确。

### 谁负责调度

- **资源管理器**　[AssetManager](https://github.com/Anuken/Arc/blob/2f367c89060e89f743982012fba27c932736b050/arc-core/src/arc/assets/AssetManager.java#L417-L468)推进队列和活动任务。[任务执行器](https://github.com/Anuken/Arc/blob/2f367c89060e89f743982012fba27c932736b050/arc-core/src/arc/assets/AssetLoadingTask.java#L37-L70)区分依赖发现、工作线程阶段和渲染线程阶段。同步加载器和异步加载器的行为不同。[自定义任务](https://github.com/Anuken/Arc/blob/2f367c89060e89f743982012fba27c932736b050/arc-core/src/arc/assets/AssetManager.java#L317-L343)还允许非文件工作进入加载过程。
- **客户端预算**　[加载频率常量](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/ClientLauncher.java#L31-L35)与更新处对应名义 50 毫秒的处理预算。一次主线程任务可以越过这个时间。这是加载期时间预算，和模拟步长、显示刷新率需要分别衡量。
- **基础服务**　[Vars](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/Vars.java#L306-L394)参与加载，负责设置及全局服务准备。[FileTree](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/core/FileTree.java#L25-L49)为使用该解析器的资源选择来源。不同加载器可以有不同来源和就绪条件。
- **内容定义**　[加载注册](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/ClientLauncher.java#L155-L192)把基础内容、扩展、字体合并及内容初始化纳入进程。[ContentLoader](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/core/ContentLoader.java#L103-L133)把逻辑初始化与图标和表现绑定分开。[图标解析](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/ctype/UnlockableContent.java#L108-L118)体现内容名称与区域名称之间的选择和回退。这种选择由内容层决定。
- **音频例外**　[音频加载器](https://github.com/Anuken/Mindustry/blob/40da0047a1b78bd11d384ca5ea82e5722b84e0b5/core/src/mindustry/ClientLauncher.java#L94-L144)的音效使用延迟装载，音乐加载还会提交给执行器。拿到对象、解码完成和可播放要分别观测。本次只核对调度代码，未读取音频内容。

## 三、对 AGE 的直接含义

1. 以可观测结果区分项目解析、纹理可读、图集绑定、首帧呈现、脚本可执行和业务可交互。一个“完成”标记覆盖不了这些状态。
2. 保留 AGE 的窗口、输入、文件读取、渲染器和脚本宿主。是否需要增量装载，取决于实测主线程阻塞、加载期间是否必须响应事件及取消要求。
3. 资源名称和矩形适配先用自有测试数据核对。内容缺失时选择替代图标还是拒绝开局，由项目规则决定。引擎应提供明确的缺失对象与失败阶段。

具体职责、可复用 API 和待验证假设见[技术设计](../designs/age-2d-rts.md)。AGE 的实测入口见[启动与资源测试](../../tests/age_boot/README.md)。
