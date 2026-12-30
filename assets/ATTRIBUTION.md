# Mindustry 素材来源与归属（PLAN-022）

本目录收录从 Mindustry 编译产物原样导入的图集与战役地图文件，供 Autustry 直接复用与本地渲染验证。

- **上游项目**：[Anuken/Mindustry](https://github.com/Anuken/Mindustry)
- **上游提交**：`40da0047a1b78bd11d384ca5ea82e5722b84e0b5`
- **授权协议**：`GNU GPL v3.0`（与本仓根目录 [LICENSE](../LICENSE) `GPL-3.0-only` 兼容并继承）
- **本地源目录**：`E:/autustry-010-check/Mindustry/core/assets/`
- **校验结果**：主包 `sprites.aatls` 4 页 / 5,200 区域；备包 `fallback/sprites.aatls` 8 页 / 5,200 区域；`onset.msav` 与 `tests/inspection/test_msav.py` 参考摘要一致。

## 文件清单与 SHA-256

| 相对路径（`assets/` 下） | 尺寸 / 模式 | 字节数 | SHA-256 |
| --- | --- | ---: | --- |
| `sprites/sprites.aatls` | - | 164311 | `09203864a35df7739e210d71a73d48ff3afe5a84db39eda40757ff1d0d84adc4` |
| `sprites/sprites.png` | 4096x4096 (RGBA) | 4303916 | `9c2e1d9f68396e3318078380161800cc74414b93048a552a09653d4384fcd6d7` |
| `sprites/sprites2.png` | 2048x2048 (RGBA) | 936191 | `2c5bc273091cc4e76237f4f40079f6a03d663f115f72a89777800f37bdd2698f` |
| `sprites/sprites3.png` | 4096x2048 (RGBA) | 1205851 | `a11b04a6b3c26c3e5c602590fc95f22d2075307dbdaa75f3292df87a1585ef9c` |
| `sprites/sprites4.png` | 2048x2048 (RGBA) | 1601863 | `e1a521124074fb85c9cef98839e852e31bb3d76b8d7e87b366f8d690e3103be1` |
| `sprites/fallback/sprites.aatls` | - | 164419 | `f1b5d479f505b26130cac72b12a112a5756544a10eb5b2c40edafe8a8a7c8330` |
| `sprites/fallback/sprites.png` | 2048x2048 (RGBA) | 729284 | `1f6a5691d9ca5851e8ff3033cbc1c4f77eda36fd8dac9c6aadbb0c1966b45fff` |
| `sprites/fallback/sprites2.png` | 2048x2048 (RGBA) | 873849 | `b139465657ca6cbbf3e8b490ec7b28cc533530554a350504dc38bec9b7e87620` |
| `sprites/fallback/sprites3.png` | 2048x2048 (RGBA) | 1039152 | `21236e76dff879c4c2a880e0608b014ee1df8214d1eff36575e62782d8a71668` |
| `sprites/fallback/sprites4.png` | 2048x2048 (RGBA) | 1344807 | `2bf1478aa534fe995ece1f217a5f1a01e7cb7a668fedcb46a18b2b1b006bc466` |
| `sprites/fallback/sprites5.png` | 2048x2048 (RGBA) | 936191 | `2c5bc273091cc4e76237f4f40079f6a03d663f115f72a89777800f37bdd2698f` |
| `sprites/fallback/sprites6.png` | 2048x2048 (RGBA) | 629834 | `b83463599a70556d78bb6f047d699971486caf0fe44505e3b8c20e599db3b5d2` |
| `sprites/fallback/sprites7.png` | 2048x2048 (RGBA) | 540219 | `a9550ef18e0a65cd056098c34c13e420b10558aa8e11e14d65b37e27a2c924dd` |
| `sprites/fallback/sprites8.png` | 2048x2048 (RGBA) | 1601863 | `e1a521124074fb85c9cef98839e852e31bb3d76b8d7e87b366f8d690e3103be1` |
| `maps/erekir/onset.msav` | - | 47020 | `9a24aece5659ca6a1bd1c537b2897e9204803ad9145ab553362e4725e3a2d3d7` |

## 音频素材（PLAN-028 · Stage F）

以下 17 个 `.ogg` 音频文件（3 首音乐 + 14 个 SFX）原样自上述 Mindustry `40da0047a1b78bd11d384ca5ea82e5722b84e0b5` `core/assets/` 导入，遵循相同 `GPL-3.0-only` 授权。

| 相对路径（`assets/` 下） | 字节数 | SHA-256 |
| --- | ---: | --- |
| `music/game1.ogg` | 1281219 | `e9e43cdad01597b49e40d78349851d92872c034a5fa316019a6f34413dc30c77` |
| `music/boss1.ogg` | 2566868 | `ace3b69200b25625804e5395e077028af285babee670f167b8554a4359d6b277` |
| `music/land.ogg` | 343172 | `d5a0878ed8e6731b9e503d7c53cabf9becc0debae4bae3d1b229ca04c62beee0` |
| `sounds/blockPlace1.ogg` | 13246 | `ea30ff4ba133662e2227198a96180d9bc936481df1eba8381ba3ed622c4281bc` |
| `sounds/blockBreak1.ogg` | 18769 | `b3cb45fcaa1e9113037955d9469bc511320b3d0bf1df101a8a6aea340153e7d5` |
| `sounds/blockRotate.ogg` | 10442 | `387c9af262a4cab73373ad35ce9b34ca791ef28b9d23def8727d7d4cfc6edd38` |
| `sounds/unitCreate.ogg` | 17972 | `674772956493ab6ee75df438c21fb4f424720045c305422303b3c00755a767d2` |
| `sounds/shootMissilePlasmaShort.ogg` | 19755 | `9b1e7166820868fcf37197135bb20f7b9c1a80167653136e7bf5b724a061afda` |
| `sounds/shootStell.ogg` | 16046 | `a413de2497139ceba34b3b5a00f5aa2577183e907471a4cfc0aa0f0cdadf0b07` |
| `sounds/shootBreach.ogg` | 19130 | `84b779655de1e9573e31d69347f8b9b74158a667eddd37ae026977fc56098c11` |
| `sounds/explosionCore.ogg` | 87532 | `8ca58b13154c3c9efc108254a731c9efdbaf9900f81dbed2f12755bea8a57766` |
| `sounds/unitExplode1.ogg` | 23898 | `43a3c31352ee13aa30cabc1fde6cd778a95cbf93b27a4426a293a29b5094b757` |
| `sounds/blockExplode1.ogg` | 25316 | `51bbdeef1ed98a91ee767e82b278444266168beac286c3aaa94302ac722f23f6` |
| `sounds/explosionPlasmaSmall.ogg` | 29389 | `b2515758efe9b4d832e36a525a2bdeec876fe300edadbcd290a8a7865f61025f` |
| `sounds/loopMineBeam.ogg` | 35831 | `16a01c44150024b801d0ac5c8b57104872dac8811493abceb777ef9f3914ce21` |
| `sounds/uiButton.ogg` | 4735 | `f0ab7d4f81e7b23fcccd33b6c55a635e8919f84e4927bdcce027611ce2422c1c` |
| `sounds/uiUnlock.ogg` | 7880 | `eb7f0cebb7ee0b6622be58883f76cba13c84456e426a643856faa838ba79139e` |

## 补充音频素材（PLAN-034 · Stage L）

以下 5 个 `.ogg` 文件（核心着陆与循环环境音）同样原样自上述 Mindustry `40da0047a1b78bd11d384ca5ea82e5722b84e0b5` `core/assets/sounds/` 导入，遵循 `GPL-3.0-only` 授权。

| 相对路径（`assets/` 下） | 字节数 | SHA-256 |
| --- | ---: | --- |
| `sounds/coreLand.ogg` | 126211 | `f52cf6fb601bc11281221e1ddbdbab874d9fcb8278eee90967a86c783f7d065b` |
| `sounds/loopDrill.ogg` | 53377 | `eb96521ee822eafc4d5f6a2b1606b828dab119d8ee8e60c4d4a9261af7f745a6` |
| `sounds/loopSmelter.ogg` | 29846 | `6e4566543cf0bd8df79c1e0b836a6e14f534fb5ddadcd3adab1009986a4c36cb` |
| `sounds/loopHum.ogg` | 49959 | `a8a11e2d4ae37924ac248fa8e8eddddf9caf1681afcc2c999e0569d85c66dc4b` |
| `sounds/loopSteam.ogg` | 58651 | `05dcb9f35cddc6449cb22fbbbc90b84a9214d863164c589879f5b15786bab6cf` |

## 第二关战役地图（PLAN-036 · Stage N）

以下地图文件原样自上述 Mindustry `40da0047a1b78bd11d384ca5ea82e5722b84e0b5` `core/assets/maps/erekir/` 导入，遵循 `GPL-3.0-only` 授权。

| 相对路径（`assets/` 下） | 字节数 | SHA-256 |
| --- | ---: | --- |
| `maps/erekir/aegis.msav` | 43467 | `6d22c625c5d5768e2dc221ecde75349799e293ce686940b345d65a9ae08ec623` |
