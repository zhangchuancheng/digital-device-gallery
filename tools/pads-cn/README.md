# 国产手柄的局部重建

从收藏馆根目录运行。项目开发依赖已锁定 `@napi-rs/canvas`，首次使用按根目录说明安装。建模采用 Blender 自带的 Python 和 NumPy，已用 Steam Blender 5.3.1 后台验证。正常离线浏览无需这些工具。

## 单款流程

下面以《明末：渊虚之羽》暗红色手柄为例。请将 `$blender` 换成本机可执行文件位置。脚本直接重写对应 ID 的同名贴图、`source/master.blend` 和 `model/display.glb`。如果直接改过 Blender 工程，先另存手工修改。

```powershell
$blender = 'E:\SteamLibrary\steamapps\common\Blender\blender.exe'
$id = 'ultimate2-wuchang'
node tools/pads-cn/texture.cjs $id
if ($LASTEXITCODE -ne 0) { throw '贴图生成失败' }
& $blender --background --factory-startup -noaudio -t 4 --python-exit-code 5 --python tools/pads-cn/build.py -- $id
if ($LASTEXITCODE -ne 0) { throw '模型生成失败' }
npm run assets
```

若只修改几何，可复用已有贴图并跳过第一条 Node 命令。每次更新贴图后都要重导 Blender 工程和 GLB。最后的 `npm run assets` 在整馆范围刷新离线资源索引与载荷。各款资料和印刷可核实范围见 `collections/controllers/<id>/references/README.md` 与 `images.json`。

| ID | 取样和材质 | 结构 |
| --- | --- | --- |
| apex4-dynasty、apex4-wukong | iv.cjs | fly.py |
| apex5-wuchang、apex5-asuka | v.cjs | five.py |
| vader4pro-black-flag | vader.cjs | vader.py |
| g7pro-xiaohai、g7pro-wuchang | g7.cjs | g7.py |
| ultimate2-wuchang | ultimate.cjs | ultimate.py |

## 结构、贴图与交互

- `texture.cjs` 与 `print.cjs` 负责透视及局部曲率配准、分离印刷、生成按键图集与粗糙度和金属度通道。参考图坐标以原始像素计，替换图像时需重测对应点。面壳平面工作区为 174 × 116 mm，对应 3480 × 2320 像素。
- `assembly.py` 导出米制 glTF，局部建模坐标依次为向右、从肩部向下、朝向玩家，单位为毫米。`body.py` 生成前后壳面和模具接缝，`controls.py` 管理摇杆及按键。`fly.py` 包含飞智的共用机构，`bumpers.py` 实现小鸡与八位堂的独立肩键、扳机及锁扣。
- 前端通过节点附加属性 `action`、`move`、`turn`、`label` 驱动机械动作。摇杆轴心位于球座中，扳机绕铰点转动，按键和滑钮按局部向量移动。屏幕与 RGB 零件单独控制。操作逻辑见 `src/interactions/mechanics.ts`。
- 验收时分别观察正面字样、握把印花收边、背部铭牌、肩键及扳机底部。检查两支摇杆、方向键、字母键、背键、扳机和对应开关的运动方向。透明面罩款还需检查斜视时的柱位和内部结构。这八个目录只重建手柄本体。
