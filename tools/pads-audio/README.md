# Xbox 与耳机的建模、导出和检查

这组源资产使用 Steam 版 Blender 5.3.1 后台生成。每个目录保留人工可编辑的 `source/master.blend`、`model/display.glb`、贴图、参考原图和 `references/sources.json`。图像均随文件打包。来源和未确认的细节逐件写在 `references/README.md`，图片仅作为本地私人收藏的对照与材质依据。

## 选择资产

| 编号 | 目录 | 母型及独立差异 |
| --- | --- | --- |
| 0 | elite2-core-white | 黑白 Core，镀银球碗 |
| 1 | elite2-core-red | 红色球碗、摇杆帽、肩部与方向盘 |
| 2 | elite2-core-blue | 蓝色球碗、摇杆帽、肩部与方向盘 |
| 3 | xbox-pulse-cipher | 透明红、深红后盖与红色电镀件 |
| 4 | xbox-ghost-cipher | 无色透壳、浅灰握把与金色电镀件 |
| 5 | xbox-sky-cipher | 透蓝、深蓝后盖与蓝色电镀件 |
| 6 | xbox-doom | 绿色标准版，四枚独立符文键，装甲外观 |
| 7 | momentum4-white | 米色织物、灰褐耳垫、白色耳杯 |
| 8 | momentum4-80 | 双侧不同涂装、石墨灰外壳与黄色内垫 |
| 9 | wh1000xm6-black | 黑色机身、伸缩转轴和折叠铰链 |
| 10 | qc-ultra-plum | 绛梅紫一代、金属悬臂与耳罩网印 |

## 更新步骤

如果要保留手工调整，先在 Blender 中另存副本。下面的脚本会按当前参数重新生成选中条目的主工程、PNG 纹理和 GLB，无法保留直接画在生成物上的改动。若只改工程，可直接在 Blender 中导出二进制 glTF，启用自定义属性、UV、法线、应用修改器及 Y Up，关闭 Draco 和相机灯光。

在收藏馆项目根目录使用 PowerShell，按本机实际 Steam 库位置指定 Blender。

```powershell
$blender = 'E:\SteamLibrary\steamapps\common\Blender\blender.exe'
& $blender --background --factory-startup -noaudio --threads 4 --python-exit-code 3 --python tools/pads-audio/make.py -- 7 8
& $blender --background --factory-startup -noaudio --threads 4 --python-exit-code 3 --python tools/pads-audio/audit.py
& $blender --background --factory-startup -noaudio --threads 4 --python-exit-code 3 --python tools/pads-audio/motion.py -- 7 8 9 10
python tools/pads-audio/notes.py
```

- `archive.py` 定义编号和相对路径。增加条目前，先准备准确版本资料、URL 和原图文件。
- `mill.py` 处理毫米坐标、曲面、材质、文字网格与本地动作属性。建模参数按观察者正视产品时的右、上、前方向指定，写入 Blender 后分别对应 X、Z、−Y。导入 Three.js 后产品正面朝 +Z。小字优先读取 Windows 自带 Segoe UI 字体，导出前已转网格。
- `bake.py` 使用 Blender 自带 NumPy 取样，原图不动。Xbox 表面图校准在 `xbox.py` 的 `marks`、`plates`，耳机在 `audio.py` 的 `swatches`。替换图片时按原图分辨率同步调整裁片坐标。
- `xbox.py` 按俯视轮廓和到边缘的距离建立握把与前后壳，依分界线切面分材质。Core、标准无线使用不同背壳、方向盘、功能键和握把。透明三款的支撑筋、螺柱、载板及电机按可见层次建模。
- `audio.py` 将耳罩局部截面转到实际装配角度。每副耳机左右分别设独立的伸缩和转平关节。网页的伸缩滑条同步控制左右头梁，转平滑条同步控制左右耳罩。可折叠款的收纳铰链放在左侧伸缩节点下。收纳折叠前先收回伸缩并转平，打开时反向操作。森海塞尔不含折叠动作。关节和按键的名称、位移及轴角以 GLB 节点 extras 为准。
- `audit.py` 重新打开全部 11 个主工程，核对贴图源字节、GLB 自包含、动作节点、包围盒与面数，结果在 `.checks/pads-audio/audit.json`。随后可用 Python 3 执行 `notes.py`，根据当前审计结果和逐件说明更新资料页。
- `motion.py` 在 Blender 里按真实层级采样两侧转平、伸缩和收纳动作，用 BVH 比较左右耳罩组合之间及与固定头梁之间的三角面交叉。每款森海塞尔取 11 个姿态，每款折叠式耳机取 27 个姿态。空列表表示该次采样未检出交叉。滑轨在头梁内的正常套接、同一刚性耳罩内的接合面不列入检测，离散检查不代表机械公差验证。

## 本次复核

11 份主工程均能重开，43 张外部源贴图与工程内打包内容逐字节一致。GLB 内嵌图像数量一致，无外部二进制文件引用，163 个动作节点均已导出。对各型号检查了包围盒、动作类型和实时加载后的多角度画面。头戴耳机的 76 个离散检查姿态中，以上检测组未发现三角面交叉。

| 资产 | 贴图数 | 三角面数 | 动作节点数 | GLB 大小（MiB） |
| --- | ---: | ---: | ---: | ---: |
| elite2-core-white | 3 | 108410 | 21 | 2.65 |
| elite2-core-red | 3 | 108410 | 21 | 2.65 |
| elite2-core-blue | 3 | 108410 | 21 | 2.65 |
| xbox-pulse-cipher | 2 | 161920 | 19 | 3.72 |
| xbox-ghost-cipher | 2 | 161920 | 19 | 3.71 |
| xbox-sky-cipher | 2 | 161920 | 19 | 3.72 |
| xbox-doom | 7 | 96028 | 19 | 3.45 |
| momentum4-white | 5 | 81244 | 5 | 3.84 |
| momentum4-80 | 8 | 81842 | 5 | 4.81 |
| wh1000xm6-black | 3 | 84188 | 7 | 2.82 |
| qc-ultra-plum | 5 | 104180 | 7 | 3.35 |

## 实时复核

导出后重新执行主项目的资产索引、缩略图和离线构建步骤。对照正面、背面、两侧、顶底、斜侧和局部近景，重点查看透明件排序、图案朝向、触点与接口、按键回弹、摇杆偏转、折叠过程中耳罩与头梁的间距。只更换工程文件不会自动更新网页内的 GLB。
