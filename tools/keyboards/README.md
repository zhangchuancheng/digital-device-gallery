# 键盘模型维护

每个 source/master.blend 都可以在 Blender 中独立打开。工程按机身、轴体、分行键帽、控制件和背板组织，图像已经打包。直接编辑时保留活动物体的原点、层级和自定义属性，按工程原尺寸导出 Y 向上、包含 Extras 的 GLB。按键的动作由网页驱动。源码中的结构尺寸单位为毫米，写入网格时换算成米。

## 参数索引

| 索引 | 目录 | 机身脚本 | 普通键帽 |
|---|---|---|---:|
| 0 | centauri80-rei | centauri_unit.py | 79 |
| 1 | centauri80-mari | centauri_unit.py | 79 |
| 2 | centauri60-asuka | centauri60.py | 66 |
| 3 | made68-eva01 | chassis.py | 68 |
| 4 | made68-drg | chassis.py | 68 |
| 5 | falchion-hfx | rog.py | 68 |
| 6 | scope98-white | rog.py | 98 |
| 7 | ev63-shell-core | iqunix.py | 64 |
| 8 | ace75-v2x-lava | rog.py | 83 |

以上数量只计算由键位表生成的键帽。旋钮、滚轮、功能键和脚架由对应机身脚本生成。

## 按参数重建

这些命令会重写指定索引的纹理、源工程或模型。使用脚本再生成前先另存手工编辑的版本。已交付的源工程和网页无需重建。

在项目根目录用 PowerShell 执行，变量指向本机 Steam 安装的 Blender。下面示范初号机。

~~~powershell
$blender = 'E:\SteamLibrary\steamapps\common\Blender\blender.exe'
$env:PYTHONUTF8 = '1'
& $blender --background --factory-startup -noaudio --threads 4 --python-exit-code 3 --python tools/keyboards/legends.py -- 3
& $blender --background --factory-startup -noaudio --threads 4 --python-exit-code 3 --python tools/keyboards/markings.py -- 3
& $blender --background --factory-startup -noaudio --threads 4 --python-exit-code 3 --python tools/keyboards/make.py -- 3
& $blender --background --factory-startup -noaudio --threads 4 --python-exit-code 3 --python tools/keyboards/audit.py -- 3
~~~

- 印刷轮廓由项目现有 Node 依赖 `@napi-rs/canvas` 输出，Blender 在 legends.py 内自动调用。traces.cjs 接收同一份键位表，press-3.cjs 和 box-3.cjs 分别记录初号机键面、联名副标。transfer.py 对接墨层、漫射层与透光图。edge-3.cjs 由 markings.py 调用，提供侧板、灯箱和脚垫轮廓。手工更改文字前核对对应产品图。
- 对使用照片投影的旧款，legends.py 根据 bake.py 的透视矩阵和逐键校准提取字图与发光遮罩。改动原图时先调整 GRID 和 fit，逐键检查 Crown.png 以及 uv.json。
- 0 至 4 使用 markings.py 制作机身图案。5 至 8 改用 engraving.py。命令末尾可写多个索引，空格分隔。
- make.py 调用 archive.py 里的型号和配列、caps.py 的键帽及轴座，以及对应机身脚本。修改尺寸后检查微小零件与相邻按键的干涉。
- audit.py 重开源工程，核对打包图片、GLB 内嵌资源、命名及动作数量，检测退化面和键帽碰撞。输出在 .checks/keyboards/audit.json。碰撞范围包括键帽与静止邻键、外壳和控制件。键轴内部的插接件与滑动面不在检测范围内。
- 网页预览中保持透明件按轴座、侧壁、边缘、字面顺序绘制，避免内部件覆盖文字。更改材质名称时同步核查 src/materials/finishes.ts。调整后重新生成网页视角与缩略图。

## 三把奇点联名款

索引 0、1、2 分别为绫波丽、真希波·真理和明日香。逐件图源与剩余偏差见 [绫波丽](../../collections/keyboards/centauri80-rei/references/README.md)、[真理](../../collections/keyboards/centauri80-mari/references/README.md)、[明日香](../../collections/keyboards/centauri60-asuka/references/README.md)。

- archive.py 存配列和尺寸。centauri.py 将 80 和 60 分派给不同机身。centauri_cnc.py 提供铣槽、端口与格栅。centauri_caps.py 构建分排冠面、透明壁、十字套筒、轴体、稳定器与导光件。
- legends.py 调用 centauri_print.py。press-0.cjs 至 press-2.cjs 使用 centauri-type.cjs 和 traces.cjs 里的路径。键面与发光遮罩独立，空格按 4000 × 640 单独制版。80 键面图集为 7970 × 2898，60 为 7392 × 2310。明日香的 Frost.png 通过纹理变换重复采样，帽壁 Lens 文件以颜色区分。
- markings.py 调用对应的 edge-0.cjs 至 edge-2.cjs。共用逻辑在 engraved.cjs。真理和明日香的背板独立路径分别在 mari-ink.cjs 与 asuka-ink.cjs。局部实拍提取用本地 references，制作期间无需从网页下载。
- 测试加载本机的 file 页面。tools/studies 中每行依次给出镜头名、焦点三坐标、俯仰偏航翻滚、短边视野、观察部件和最小横向视野。距离用毫米，角度用度。横向视野用于保证竖屏下长印刷完整。拖拽、平移或缩放后相机交还手动控制。

以下以明日香为例。运行前另存手动修改过的版本。前两项变量换成表中其他对应值即可单件重建。保留 .checks/baseline-56 内的原版供对照，比较脚本使用带有本机 Playwright 的测试环境。

~~~powershell
$index = 2
$id = 'centauri60-asuka'
$blender = & .\tools\find-blender.ps1
$python = '.\.checks\venv\Scripts\python.exe'
$env:PYTHONUTF8 = '1'
foreach ($step in 'legends','markings','make','audit','centauri_test') {
    & $blender --background --factory-startup -noaudio --disable-autoexec -t 5 --python-exit-code 1 -P "tools/keyboards/$step.py" -- $index
    if ($LASTEXITCODE -ne 0) { throw $step }
}
npm.cmd run build
& $python tests/render.py $id --detailed
npm.cmd run assets
& $python tests/interact.py $id
& $python tests/orbit.py $id
& $python tests/compare.py $id
node tools/status.mjs
& $python tests/views.py $id --force
& $python tests/study.py $id
& $python tests/centauri.py $id
& $python tests/power.py $id
node tools/status.mjs
~~~

脚本 centauri_test.py 会重开指定工程，逐字节核对贴图，扫描每键 5 个行程点、独立功能键 5 个位置、旋钮 24 个角度。tests/centauri.py 在本地网页中逐一操作并按相同倍率出图。tests/study.py 的快速模式只适用于调试，完整验收时每个镜头都要有 4K 图。

三款均更新后，运行下列测试并核查 [对照](../../验收/精修对照/) 与 .checks/gallery 下的实际截图。测试通过后仍需人工看图。只有已经完成目检的型号才可用 `node tools/art.mjs --reviewed` 加对应 ID 记录该版本。

~~~powershell
& $python tests/centauri_entry.py
& $python tests/performance.py centauri-speed 720 2 centauri80-rei centauri80-mari centauri60-asuka
npm.cmd test
node tools/art.mjs --centauri
~~~

## 原版检查记录

在 Steam Blender 5.3.1 内重新打开 9 份源工程，检查 673 颗普通键帽的静止与按到底位置，修正初版明日香方向键支架、MADE 定位板、游侠指示条及 EV63 帽裙行程干涉。最终这两种位置均未检出键帽与外壳或邻键相交。另已从 GLB 加载实际 Three.js 画面观察各款俯视、斜视、底面和局部，并按结果调整透射、白字对比度与底板纹理。每款仍需补拍的范围见该产品 references/README.md。
