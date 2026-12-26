# Nintendo Pro 与 Sony DualSense 手柄的建模和复核

工程位于 `collections/controllers/<id>/`。每件都包含打包贴图的 `source/master.blend`、嵌图的 `model/display.glb`、可编辑材质贴图、对应版本的参考原图、逐图网址 `references/sources.json` 与该件的 `references/README.md`。产品档案与预览由主项目维护，脚本不改动卡片。

| 结构 | 模型 ID | 可动部件 |
|---|---|---|
| Nintendo Switch Pro | `pro-smash`、`pro-splatoon3`、`pro-totk` | 17 个按压区、双摇杆 |
| Nintendo Switch 2 Pro | `pro2-black`、`pro2-zelda40`、`pro2-requiem` | 20 个按压区、双摇杆，包含 C、GL 和 GR |
| DualSense | `dualsense-astro-joyful`、`dualsense-yotei-gold`、`dualsense-yotei-black`、`dualsense-wilds`、`dualsense-30`、`dualsense-pearl`、`dualsense-indigo`、`dualsense-teal` | 17 个按压区、双摇杆 |
| DualSense Edge | `edge-midnight` | 24 个按压区、双摇杆，含 Fn、半球背键、限位及 RELEASE |

## 重建方法

从项目根目录在 PowerShell 运行。本次核实的 Steam 版 Blender 为 5.3.1。更换电脑后先查找 Blender 位置并调整变量。生成器使用随 Blender 安装的 NumPy 及项目内的脚本和资料，不联网下载。

```powershell
$Blender = 'E:\SteamLibrary\steamapps\common\Blender\blender.exe'
$Id = 'pro2-zelda40'
& $Blender --background --factory-startup -noaudio --threads 4 --python-exit-code 7 --python tools/pads-jp/build.py -- $Id
```

重建会更新该件的纹理、源工程和 GLB。手工编辑前先另存工作副本。只改网格、保留纹理时可在 ID 后加 `--reuse`。若修改贴图分色、版式或纹理路径，应正常重建。每件模型顶部的 SONY、L、R 等标记按实物字向排列。Sony 官网顶面图的摇杆朝上，页面的顶面预设将摇杆放在下方，对照时需把整张图旋转 180°。

## 结构和材料

- `formwork.py` 读取初代 Pro、二代 Pro 或 DualSense 的轮廓控制点，通过边缘加密、平面约束三角化及前后不同深度曲线建立外壳。控制点和配准坐标以毫米计。设计坐标 X 向右、Y 向上、Z 朝操作者，经 `../consoles/toolkit.py` 转成 Blender 米制。导出后采用 glTF 标准坐标，按键面朝正 Z、肩部朝正 Y。
- `pro.py` 管理两代任天堂手柄的间距、分件、按键、同步键、灯窗、肩部切线、手柄底部与专属纹样。首代带微点防滑纹、半透明表层和底材。二代改用上沿玩家灯、耳机孔和成对背键。
- `sense.py` 管理触控板、四枚方向键、透明质感的图形键、肩键、扳机、底部端口、音孔和 Edge 专用背键。摇杆帽为车削曲面，扳机动作围绕前缘的独立枢轴。Edge 仅展示标准帽与半球背键的一种安装状态。
- `coatings.py` 与 `../consoles/coating.py` 处理正反面配准和分色。面漆、金属度、粗糙度和细小凹痕单独制作。`textures/Face.png`、`Back.png` 为两面基色，`-ORM` 的绿色和蓝色通道保存粗糙度与金属度，`-N` 保存切线空间法线。摇杆纹理单独使用 `Microfinish.png`。净彩系列需要清漆和薄膜反射，`build.py` 补写 glTF 的 `KHR_materials_iridescence`，不同渲染环境的颜色会有变化。
- `build.py` 保存带材质和可编辑字形的 Blender 工程，再在导出副本上将文字转成网格。GLB 必须保留自定义属性和嵌入式图像。按钮为 `action=press`，摇杆为 `action=stick`，指示灯共用网页的 `action=rgb` 灯光接口。这里的字段名沿用项目约定，指示灯按照真实产品颜色制作。

## 实测和复核

使用已安装 `tests/requirements.txt` 依赖的测试解释器。网页需先按主项目说明构建。复核程序以离线模式打开独立的无头 Edge 页面，在该测试标签内加载指定 ID 的本地 GLB，不替换正式目录或浏览器配置。

```powershell
python -B tools/pads-jp/review.py --press $Id
& $Blender --background --factory-startup -noaudio --threads 4 --disable-autoexec --python-exit-code 7 --python tools/pads-jp/verify.py -- $Id
```

`review.py` 会生成正交方向、斜视及摇杆近照。传入 `--press` 后，复用主项目真实画布的指针命中测试，按正、顶、背三个角度逐个按下、放开并检查回弹，另对两根摇杆执行拖动和释放。`--press --only` 会跳过截图。检查结果存放在 `.checks/pads-jp/<id>-web.json` 及 `<id>-hits.json`。确认文件中的 hash 匹配 GLB 的前 16 位 SHA-256。

`verify.py` 重开源工程，检查嵌图、单位、顶点位置、模型外形、GLB 嵌入资源、按键标签和截图版本。不提供 ID 时覆盖本目录所管的 15 件手柄。结果写到 `.checks/pads-jp/assembly.json`，指定单件或部分 ID 时输出 `subset.json`。每次导出后还需要依主项目流程更新离线页面资源、卡片和验收图。

以上检查只验证虚拟模型。壳体样条、行程、金属颗粒、薄膜偏色和微小文字没有经过本人实物扫描，按钮按压和摇杆拨动是外观演示。未模拟独立摇杆按下、真实按键阻力、振动、耳机与充电线路、内部电路或拆换组件。各件最重要的待确认点列在对应的参考说明。
