# 盖世小鸡 G7 Pro 天王星 8K 小孩冠军联名款 · 内部比对

## 资料与用途
- [GameSir 官方发布图与版本信息](https://gamesir.com/resources/blog/g7-pro-8k-pc-series-available-across-all-channels-now)
- [小黑盒的拆面板、按键、签字、背键、肩部和底部细节](https://www.vgover.com/news/201939)
- [GameSir 官方操作说明和 G7 Pro 的外形尺寸](https://gamesir.com/support/manuals/gamesir-g7-pro)

同目录 images.json 逐文件记录图片地址。参考图片限制作和比对使用，网页直接加载自带贴图的 model/display.glb。图中出现的展示底座和零售包装不代表个人物品。

## 印刷与材质

使用 4-4.jpg 校准右侧签名、左柄英文、三角方向盘、GameSir 字样和四枚金色字母键，以 4-8.jpg 的局部图核对徽章和彩色灯环。立方格按照片重建线条和渐变密度。4-10.jpg 的背铭牌去除条码，仅保留通用文字。

## 曲面和活动结构

约 152 × 103 × 58 mm。双背键和锁扣、扳机行程滑钮、肩内侧 L5/R5、模式开关、四触点、底部音频口与麦克风键、带彩色分段灯环的 Home 键。 根据产品照拟合边界和高度，方向键、拇指帽、滚边、肩键、背键、端口金属框分别建模。每只摇杆以球头为转轴，扳机按独立铰点转动。按压只模拟机械行程，显示和指示状态按实物的可见内容选取，不接管固件。

## 有待实物比对

签字最细收笔和标语线脚按实拍提取，细微掉色或边缘毛刺待补拍。金粉颗粒、背键锁符号和金色圆盘反光强度未实测。 模型无原厂 CAD 或实物扫描，壳厚、弧度、透光深浅及键程为看图估算。补拍建议为同一焦段的正、背、两侧、肩部和弧面印花特写，尽量避开强反光和个人序列号。

## 可编辑工程

source/master.blend 包含贴图，textures 留有独立通道。制作脚本在 tools/pads-cn 下，先在项目根目录执行 node tools/pads-cn/texture.cjs g7pro-xiaohai（需要 @napi-rs/canvas），再使用 Steam Blender 5.3.1 后台执行 --factory-startup --background --python tools/pads-cn/build.py -- g7pro-xiaohai。建模单位为毫米，glTF 导出为米，正面朝 +Z。贴图分辨率为工作图尺寸，原始素材细节上限因照片而异。
