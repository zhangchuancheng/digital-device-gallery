# 任天堂主机建模与验收

每件主机在 `collections/consoles/<id>/` 下拥有独立的 `source/master.blend`、`model/display.glb`、`textures/` 与 `references/`。四个 ID 为 `switch-oled-totk`、`switch2-zelda40`、`lite-hyrule`、`lite-turquoise`。印刷与开机图的出处、对照方式和待补拍位置记录在各自的 `references/README.md`。相机朝向和动作字段见 [接口约定](../contract.md)。

## 编辑与重建

- 手工雕刻、调整零件或微调材质时，先把源工程另存为工作副本。源工程保存了可编辑的曲线文字、独立材质、活动根和已打包的纹理。手工导出 GLB 时需勾选应用修改器、自定义属性和 Y 向上，保留灯光和相机在导出范围之外。文字须在导出副本中先转网格。
- 脚本重建会更新该件的纹理、工程和 GLB。请先保留手工调整过的版本，或将调整同步到建模脚本再生成。生成程序只使用 Steam 版 Blender 随附的 Python、NumPy 和工作区内的参考文件，无联网依赖。
- `toolkit.py` 处理毫米坐标、母线旋转、轮廓放样、端口开槽、PBR 和文字。`coating.py` 处理印刷分色、参照图配准、材质掩模和微表面。`controls.py`、`joycon.py`、`handheld.py`、`dock.py` 分别管理控制件、手柄、掌机机身和底座。`build.py` 生成工程，在副本上把字形转换成网格，导出后解析 GLB，检查嵌图和动作节点。参数 `--reuse` 可沿用已保存的材质文件，`--preview` 在导出完成后追加离线 Cycles 预览。
- 设计空间 X 向右，Y 向上，Z 朝屏幕正面，单位毫米。脚本转换为 Blender 米制，再按 glTF 的 Y 向上导出。底座在本地坐标系后方 100 mm，入坞时与主机平齐。后盖根带有 `cover=true`，可沿局部 Z 负向移出，再向 X 正向平移观察。主机的支架绕自身 X 轴转动。两件 Lite 共用一体机结构，均没有底座、活动支架、独立手柄或拆装节点。

从项目根目录在 PowerShell 运行。下面使用本次实际核验的 Steam 路径与 Blender 5.3.1，换电脑时可先运行 `tools/find-blender.ps1`。

```powershell
$Blender = 'E:\SteamLibrary\steamapps\common\Blender\blender.exe'
$Id = 'switch-oled-totk'
& $Blender --background --factory-startup -noaudio --threads 4 --python-exit-code 7 --python tools/consoles/build.py -- $Id
& $Blender --background --factory-startup -noaudio --threads 4 --python-exit-code 7 --python tools/consoles/verify.py -- $Id
```

## 复核

`verify.py` 重新打开打包的源工程，按实际网格包围尺寸记录宽、高、最大厚度。对两台带底座的机型，在手柄扣合、导轨或磁吸脱离、支架不同角度、底座不同高度及后盖抽离位置执行 BVH 网格求交。输出 `.checks/consoles/<id>-fit.json` 的各项空对象表示该姿态未测得跨组面片相交。离散位置求交不能验证连续路径中的全部公差，也不覆盖电子元件、材料弹性或键程力学。

安装并构建主项目后，可用项目的 Playwright 测试环境执行 `python -B tools/consoles/review.py <id>`。测试复用正式页面和 Three.js 渲染器，将该件的最新 GLB 在测试页本地编码加载，不改动正式资源包。覆盖标准视角、不同环境、胶帽放大、亮屏和熄屏、按键及摇杆。组合主机还检查分离状态、支架展开、各部件、入坞和后盖内部。输出在 `.checks/consoles/`。使用 `-web.json` 中的 hash 与当前 GLB 前 16 位 SHA-256 比对，避免看旧截图。测试不测量硬件帧率。交付前还需按项目根目录的方式重新生成卡片并打包核对。
