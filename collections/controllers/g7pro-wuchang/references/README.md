# 盖世小鸡 G7 Pro《明末：渊虚之羽》 · 内部比对

## 资料与用途
- [GameSir 联名款官图，正面高清图、侧面和肩键](https://gamesir.com/resources/blog/gamesir-s-first-wireless-controller-for-xbox-is-here-g7-pro-x-wuchang-fallen-feathers)
- [IT 之家版本发布与背面结构](https://www.ithome.com/0/869/428.htm)
- [实拍图封面，用于核对外观](https://www.bilibili.com/video/BV1PEufzmEYj/)
- [GameSir 官方操作说明和 G7 Pro 的外形尺寸](https://gamesir.com/support/manuals/gamesir-g7-pro)

同目录 images.json 逐文件记录图片地址。参考图片限制作和比对使用，网页直接加载自带贴图的 model/display.glb。图中出现的展示底座和零售包装不代表个人物品。

## 印刷与材质

使用 review5-1.jpg 按两端弧度、按键及外沿校正金色飘带、中央人物线稿、羽毛和蓝绿色底色。金色字体键、Xbox 指南键和机身文字源于本款。另一组背面资料取自 0-6.jpg。

## 曲面和活动结构

按 152 × 103 × 58 mm 规格拟合。纯金色四粒定位点方向盘、深青后壳、摇杆、两枚背键、扳机行程和背键锁、L5/R5、模式开关、充电触点及下部麦克风与耳机接口。 根据产品照拟合边界和高度，方向键、拇指帽、滚边、肩键、背键、端口金属框分别建模。每只摇杆以球头为转轴，扳机按独立铰点转动。按压只模拟机械行程，显示和指示状态按实物的可见内容选取，不接管固件。

## 有待实物比对

缺左右端部无强高光的背斜视角。握柄弧度、羽片末端、微小铭文与白色指南键印刷边缘为参照照片还原。 模型无原厂 CAD 或实物扫描，壳厚、弧度、透光深浅及键程为看图估算。补拍建议为同一焦段的正、背、两侧、肩部和弧面印花特写，尽量避开强反光和个人序列号。

## 可编辑工程

source/master.blend 包含贴图，textures 留有独立通道。制作脚本在 tools/pads-cn 下，先在项目根目录执行 node tools/pads-cn/texture.cjs g7pro-wuchang（需要 @napi-rs/canvas），再使用 Steam Blender 5.3.1 后台执行 --factory-startup --background --python tools/pads-cn/build.py -- g7pro-wuchang。建模单位为毫米，glTF 导出为米，正面朝 +Z。贴图分辨率为工作图尺寸，原始素材细节上限因照片而异。
