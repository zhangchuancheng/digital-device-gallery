# 八位堂猎户座二代无线手柄《明末：渊虚之羽》暗红色 · 内部比对

## 资料与用途
- [8BitDo 联名专题，产品三视图、金印、摇杆灯带和字母键微距](https://www.8bitdo.com/ultimate-2-wireless-wuchang/)
- [产品宣传照片](https://www.notebookcheck.net/8BitDo-refreshes-Ultimate-2-Wireless-Controller-to-celebrate-upcoming-game-release.1046389.0.html)
- [国内货品图，正面、背键及肩部局部特写](https://tao.hooos.com/goods_G96Gem5F8tYkM7WWWOsYvBSQtJ-k5v00Gf8dj42PgYsn.html)
- [官方同模具尺寸与接口位置](https://www.8bitdo.com/ultimate-2-wireless-controller/)

同目录 images.json 逐文件记录图片地址。参考图片限制作和比对使用，网页直接加载自带贴图的 model/display.glb。图中出现的展示底座和零售包装不代表个人物品。

## 印刷与材质

review0-1.png 正面图按摇杆、控制区、边缘和桥底校正，分离左侧枯枝、金色卷纹与右侧金色人物线稿。3-1.jpg 核对主键标识和像素图形。3-5.jpg 铭牌和背部触点按局部实拍还原，玩家指示灯、导光圈与环形金印分开制作。

## 曲面和活动结构

约 147 × 103 × 61.3 mm。独立十字方向键、三枚配置灯、左右摇杆的琥珀色灯圈、顶部配对键、L4/R4、后侧 PL/PR、行程锁和三点式充电触点。仅还原手柄本体，参考图中位于下方的游戏名字样属于充电座。 根据产品照拟合边界和高度，方向键、拇指帽、滚边、肩键、背键、端口金属框分别建模。每只摇杆以球头为转轴，扳机按独立铰点转动。按压只模拟机械行程，显示和指示状态按实物的可见内容选取，不接管固件。

## 有待实物比对

正面靠近握柄侧缘的细枝和浅金色发丝受原图高光影响。背面铭牌、微型肩键压印和扳机止点需要更清晰的正反面特写。 模型无原厂 CAD 或实物扫描，壳厚、弧度、透光深浅及键程为看图估算。补拍建议为同一焦段的正、背、两侧、肩部和弧面印花特写，尽量避开强反光和个人序列号。

## 可编辑工程

source/master.blend 包含贴图，textures 留有独立通道。制作脚本在 tools/pads-cn 下，先在项目根目录执行 node tools/pads-cn/texture.cjs ultimate2-wuchang（需要 @napi-rs/canvas），再使用 Steam Blender 5.3.1 后台执行 --factory-startup --background --python tools/pads-cn/build.py -- ultimate2-wuchang。建模单位为毫米，glTF 导出为米，正面朝 +Z。贴图分辨率为工作图尺寸，原始素材细节上限因照片而异。
