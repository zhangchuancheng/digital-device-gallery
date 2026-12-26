# 私人数字收藏馆

用 Blender 和 Three.js 制作的离线 3D 数码收藏馆。当前是阶段性版本，56 件藏品均有可编辑工程和实时模型，其中 6 件已完成这一轮精修。[查看精修对照](验收/精修复核.md)

[![奇点 80 绫波丽](collections/keyboards/centauri80-rei/preview/card.webp)](验收/精修对照/centauri80-rei.png)

## 离线浏览

从 GitHub 的 **Code → Download ZIP** 下载并完整解压，或使用 Git 克隆仓库。解压后约占 1.5 GiB。请保留整个文件夹，单独下载 HTML 无法载入模型。

双击 [打开收藏馆.html](打开收藏馆.html)，用本机 Edge 或 Chrome 打开。日常使用只需要支持 WebGL 2 和 gzip 解压的浏览器，不用启动 Blender、Steam、Node 或服务器。迁移电脑时保留整个项目的目录关系。浏览页只读模型缩略图，进入单品后才加载这一件的 GLB 和所需的摄影棚。

当前共 56 件，含 9 把键盘、9 只鼠标、4 台游戏机、30 只手柄和 4 副头戴耳机。主机的原装手柄和底座随主机展示。单独收藏的 Pro 手柄在手柄分类。

[精修对照和局部图](验收/精修复核.md)　·　[尺寸核对](验收/尺寸核对.md)　·　[逐件工程、图源与实测进度](制作进度.md)　·　[验收与已知差异](验收/验收报告.md)　·　[多角度实机画面](验收/多视角/)　·　[GLB 零件约定](tools/contract.md)

## 从哪儿看起

- 首页支持分类、品牌、联名作品、限定系列、名称及型号检索，支持按名称、品牌、分类或型号排序。按 `/` 将焦点移到搜索框。用空格隔开的关键词同时匹配，例如 `GPW 白色`。右上角可在深浅两种主题间切换。
- 打开一件藏品。用左键或单指拖动旋转，右键、Shift 加左键或双指拖动平移，滚轮或双指捏合缩放。双击细节可把它移到中心，双击空白或按 R 恢复视角。移到模型的滚轮或旋钮上时，滚轮优先操作零件，此时按住 Shift 滚动可缩放画面。
- 底栏「视角」中的「细节鉴赏」可对准该款的局部，仍可继续拖动和缩放。底栏可以切换常用方向、调整布光、控制零件或自动旋转。手动拖动会暂停旋转。当前产品支持的操作才会出现。左右方向键在浏览结果中切换。H 隐藏界面，轻触空白或按 Esc 恢复。Esc 也可收起面板、返回列表。
- 相机按钮保存长边 4096 像素的 PNG，保留当前姿态、镜头和布光。浏览器按自身下载设置保存文件。信息面板只列产品名称、品牌、型号、具体版本、配色、联名作品和限定系列，有空项时自动隐藏。

### 值得放大看的部位

| 分类 | 操作 |
| --- | --- |
| 键盘 | 打开初号机版 MADE68 ULTRA+，双击空格附近检查联名字符。按住键帽看行程，转到底部看背板。按具体机型操作旋钮、脚撑、屏幕或灯光。 |
| 鼠标 | 将毒蝰 V4 Pro Faker 转到顶面查看签名与星纹。左右键、侧键可点按，滚轮可拖动。荷鲁斯可从底面看到支撑结构。 |
| 游戏机 | 在「零件」中选择主机、某侧手柄或底座。OLED 的手柄沿滑轨拔出，Switch 2 的手柄向两侧分离。打开底座后盖可看接口。入座自动收支架、熄屏。结束后点「恢复装配」。两台 Lite 只保留一体机操作。 |
| 手柄 | 拖动摇杆后松开观察回中。正面点方向键和功能键，从顶部按肩键与扳机。可在深色、浅色摄影棚间切换，比较净彩涂层与透明外壳。 |
| 耳机 | 在「零件」调节伸缩量和耳罩角度。可折款会先缩短头梁、转平耳罩再折入，反向调节时先解折。森海塞尔两款不提供折叠按钮。 |

按钮交互展现机械运动。灯光、屏幕只作本地鉴赏用，不连接硬件。参考图、推测部分与补拍方向均在产品目录的 `references` 里，网页不展示原始照片。

## 公开版范围

仓库包含离线运行文件、56 份 Blender 工程、GLB、工作贴图、缩略图、制作脚本、来源索引和验收图表。[源工程重开记录](验收/公开版源工程.json)列出每件源文件的网格、贴图和交互节点统计。第三方原始参考照片、旧版备份、4K 单帧和本机测试缓存未随仓库发布。文档中的照片数量、测量和性能数据来自制作时的本地记录。品牌、标识、联名图案及参考照片归各自权利人所有。

浏览和编辑已打包的模型无需原始照片。需要从原图提取贴图或重复完整制作验收时，请先查看各件的 `references/README.md` 和同目录的 JSON 图源清单，按原文件名补齐资料。图源可能变更或失效。

安装开发依赖后，用 `npm.cmd test` 检查目录和交互节点，用 `npm.cmd run check:public` 检查类型、离线副本、缩略图、模型、贴图及图源索引。下文的 `npm.cmd run check` 还要求原始参考照片在本地。

## 目录与维护

- `collections/<分类>/<id>/` 是一件产品。保留 `source/master.blend` 可编辑源文件、`textures/` 工作贴图、`references/` 资料及来源、`model/display.glb` 内嵌贴图的展示模型、`preview/` 实时渲染缩略图和 `product.json`。
- `src/` 包含 TypeScript 源码，`data` 和 `components` 管档案和交互界面，`core` 管资源，`renderer`、`materials`、`controls`、`interactions` 分别管渲染、材质和布光、观察操作与机械运动。
- `environments/` 是本地 HDR 光照和出处。`runtime/`、`打开收藏馆.html` 由构建命令生成。不要只修改构建产物。
- `tools/` 有素材和建模脚本、资源扫描与检查程序。[键盘](tools/keyboards/README.md)、[鼠标](tools/mice/README.md)、[主机](tools/consoles/README.md)、[索尼与任天堂手柄](tools/pads-jp/README.md)、[Xbox 与耳机](tools/pads-audio/README.md)、[飞智、盖世小鸡与八位堂](tools/pads-cn/README.md) 各有独立制作说明。`@napi-rs/canvas` 已锁定在开发依赖中。各系列的生成脚本会写回工作文件，做过手工调整的工程应先另存。保留原始下载和校正贴图便于将来继续修。完整浏览不依赖重新下载任何资料。
- `tests/` 是离线浏览器测试和采图工具。`.checks/` 保存当前机器上的检查环境、截图、日志和测量原始值。浏览器测试默认通过系统 Edge 的独立无头进程执行。

### 修改档案或新增藏品

在项目根目录用 PowerShell 执行维护命令。开发环境使用 Node.js 24、npm、Three.js 0.180.0、TypeScript 5.9.3、Vite 7.3.5 及 Steam Blender。依赖已装好时无需安装。换电脑开发时用 `npm.cmd ci` 按锁文件重装。运行 `npm.cmd run dev` 可在本机开发服务器调试，日常直接使用双击入口。

1. 参照 [一份档案](collections/consoles/lite-turquoise/product.json) 建立目录和 JSON。保持 `id` 与目录名相同，使用全馆唯一的小写字母、数字与短横线。分类与上级目录相同，`order` 控制默认排序。只填写 `info` 的七个键，缺少作品或系列时保留空字符串。改名、修色或补实物细节时沿用原 ID。不要复制旧预览或旧模型充当新品。
2. 仅改信息时运行 `npm.cmd run assets`，刷新已打开的网页。分类数量、品牌和作品选项自动由档案计算。若修改了前端源码，用 `npm.cmd run build` 重建双击入口。
3. 模型改动时先用 `& .\tools\find-blender.ps1` 查出安装路径。在 Blender 打开对应 master.blend。修改几何、原点、材质或分件后保存，确认贴图已打包。用 glTF 2.0 格式导出二进制 GLB，开启自定义属性，保持米制和 Y 向上，保留活动件层级。覆盖展示模型前保留上一版。具体动作及坐标见 [零件约定](tools/contract.md)。
4. 用下列流程替换离线模型、重渲缩略图、验证操作并更新索引。示例以初号机键盘为例。把 `$id` 换成实际产品目录名。只在重新搭建测试环境时才需要建立 Python 3.12 虚拟环境并执行 `pip install -r tests/requirements.txt`。本机已有的环境在 `.checks\venv`。

```powershell
$env:PYTHONUTF8 = '1'
$id = 'made68-eva01'
$py = '.\.checks\venv\Scripts\python.exe'
npm.cmd run build
& $py tests/render.py $id --detailed
npm.cmd run assets
& $py tests/interact.py $id
& $py tests/orbit.py $id
& $py tests/compare.py $id
node tools/status.mjs
& $py tests/views.py $id --force
node tools/status.mjs
npm.cmd run check
npm.cmd test
```

最后打开 `.checks/gallery/check-<id>.png` 对照实物资料，并在网页近看键位、底部、印花接缝和零件运动。前端自动统计馆藏。增减藏品时同步更新 `tests/catalog.test.mjs` 中的清单、数量和品牌，以及涉及该款的浏览测试。测试会核对当前 56 个 ID、源目录和离线模型包，避免多出旧记录。移出藏品时保留其他产品的 ID 和顺序值，把对应目录、`runtime/payload/<id>.js` 和多视角图移到项目外的本地归档，再重建索引。

### 整体验收

在项目根目录执行，保留上文的 `$py` 变量。运行时关闭其他重负载程序可减少性能测量波动。Blender 检查仅读取源工程，禁止运行项目自带的自动执行脚本。

```powershell
$engine = & .\tools\find-blender.ps1
& $engine --background --factory-startup --disable-autoexec -t 3 --python-exit-code 1 -P tools/audit_blends.py
& $py tests/verify.py
& $py tests/library.py
& $py tests/keys.py
& $py tests/interact.py
& $py tests/orbit.py
& $py tests/assembly.py
& $py tests/folding.py
& $py tests/performance.py benchmark 90 2
& $py tests/memory.py
& $py tests/retention.py
node tools/status.mjs
& $py tests/views.py
node tools/status.mjs
node tools/evidence.mjs
```

`tools/evidence.mjs` 根据同一版本的模型、缩略图、源工程检查、性能测试和网页记录生成 [逐件实测](验收/逐件实测.md)。它会检查文件指纹。变更了模型要先更新该件的截图和交互记录，重新执行资源检查与性能测试。若只有补充照片和维护说明变化，无需重做几何。

### 复测大分辨率与源工程效果

`tests/readback.py` 在每次旋转渲染后用 WebGL 读回一行像素，核实画面是否确实发生变化。它读取 highres.json 里的抽样名单。用下列命令重做这次抽样。Cycles 的相机和灯光在临时场景里设置，不会写回源文件。

```powershell
$env:BENCH_SIZE = '2560x1600'
& $py tests/performance.py highres 180 1 made68-eva01 deathadder4-eva01 switch-oled-totk switch2-zelda40 horus-rei edge-midnight apex5-asuka xbox-ghost-cipher momentum4-80
$env:BENCH_SIZE = '1440x900'
& $py tests/readback.py
& $engine --background --factory-startup -noaudio --disable-autoexec -t 4 --python-exit-code 1 -P tests/cycles.py
```

若遇到目录有产品、网页却加载不了的情况，检查 `runtime/payload/` 是否随入口一起保留，执行 `npm.cmd run assets` 并重新打开入口。若浏览器提示无法开启 3D，请确认 WebGL 2 和硬件加速可用。品牌图案和参考图片保留各自来源及权利归属。
