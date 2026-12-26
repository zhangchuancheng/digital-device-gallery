# 鼠标模型的局部重建

从收藏馆根目录运行。贴图脚本使用项目锁定的 `@napi-rs/canvas`，首次准备开发依赖时按根目录说明安装。建模脚本使用 Blender 内置 Python，本次验证环境为 Windows 下的 Steam Blender 5.3.1。播放收藏馆不需要 Blender 或 Node。

## 仅重建一件

下面的 PowerShell 命令以 Faker 白金款为例。先让 `$blender` 指向本机 Blender 可执行文件。重新执行会覆盖对应目录的 `textures`、`source/master.blend` 和 `model/display.glb` 同名产物。如果直接编辑过工程或贴图，先另存手工修改。

```powershell
$blender = 'E:\SteamLibrary\steamapps\common\Blender\blender.exe'
$id = 'viper4-faker'
node tools/mice/print-viper.cjs $id
if ($LASTEXITCODE -ne 0) { throw '贴图生成失败' }
& $blender --background --factory-startup -noaudio -t 4 --python-exit-code 5 --python tools/mice/build.py -- $id
if ($LASTEXITCODE -ne 0) { throw '模型生成失败' }
npm run assets
```

修改轮廓或材质参数且保持贴图不变时可跳过 Node 贴图步骤。只改印花也需要重建 GLB，网页从 GLB 的内嵌图像取材。最后的 `npm run assets` 在整馆范围刷新离线资源索引与载荷。

| 藏品 ID | 贴图入口 | 造型入口 |
| --- | --- | --- |
| deathadder4-eva01 | print-eva01.cjs，固定此 ID | deathadder.py |
| viper3-eva02、viper4-pokemon、viper4-faker | print-viper.cjs | symmetric.py |
| v2-white | print-core.cjs | viper2.py |
| gpw2-pink、gpw2-white | print-core.cjs | superlight.py |
| horus-asuka、horus-rei | print-horus.cjs | horus.py |

## 参考图与校正

- `collections/mice/<id>/references` 存放资料和对应版本的核实说明。保留原文件名和像素尺寸，替换参考图后需重新标定采样区域。
- 毒蝰 V4 Pro 两件共用 Faker 目录的底部结构照，GPW2 共用粉色目录的底部照。两件 HORUS 跨目录读取共有徽记和侧裙参考。单独重建时也需保留相应依赖图片。
- `print.cjs` 包含投影校正、局部变形、油墨分离和粗糙度通道工具。`assembly.py` 管理材质、单位、部件和导出，`casing.py`、`details.py` 管理壳面、接缝与结构件。鼠标局部坐标为毫米，第一轴向右、第二轴从线缆口指向掌尾、第三轴向上，导出为米制 glTF。

## 检查

先看 Blender 日志中的毫米外廓、纹理数和导出信息。网页中检查俯视、左右侧、充电口、尾端、底板与按压近景。检查重点为主体印花跨缝连续，侧裙图案不延伸到底板，主键、侧键、滚轮及底部开关各自独立。白色 V2 Pro 暂按毒蝰模具制作，最终系列待实物确认。
