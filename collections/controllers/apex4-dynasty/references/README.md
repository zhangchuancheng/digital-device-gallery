# 飞智八爪鱼 4《刺客信条：王朝》 · 内部比对

## 资料与用途
- [飞智俄文产品页的正背面、扳机和屏幕特写](https://flydigi.ru/archive/flydigi-apex-4-ac.html)
- [IT 之家发布与定妆图](https://www.ithome.com/0/768/851.htm)
- [小黑盒用户实拍的配色、屏幕、摇杆与按键](https://www.vgover.com/news/110698)
- [卡饭网的中心结构图](https://www.kafan.cn/news/22574.html)
- [限定款外观与灰色摇杆](https://panda-wagon.com/flydigi-apex-4-x-assassins-creed-limited-edition-wireless-gaming-controller/)
- [Scythe 日本代理的 APEX 4 规格、机身尺寸与按键布局](https://www.scythe.co.jp/category/product/gaming-accessories/gamepad/apex4/)

同目录 images.json 逐文件记录图片地址。参考图片限制作和比对使用，网页直接加载自带贴图的 model/display.glb。图中出现的展示底座和零售包装不代表个人物品。

## 印刷与材质

主图 ref7-0.jpg 的刺客、云纹、左侧印章和中部刺客徽记经分区取色及多点变形校正，使用 ref1-2.webp 核对文字和灯条位置。飞智标来自 5-5.jpg，亮屏字样取自 ref1-14.jpg。两端暖色灯条单独开关，烟灰键帽、枪色球头和香槟金方向键独立。

## 曲面和活动结构

按约 155 × 105 × 65 mm 标称外廓构建。三角仪表盖板、两处槽头螺钉、四颗背键、电源滑块及后盖小圆孔依照本款官网图。 根据产品照拟合边界和高度，方向键、拇指帽、滚边、肩键、背键、端口金属框分别建模。每只摇杆以球头为转轴，扳机按独立铰点转动。按压只模拟机械行程，显示和指示状态按实物的可见内容选取，不接管固件。

## 有待实物比对

实拍 5-1.jpg 按键近浅灰，俄区棚拍更深，模型取石墨灰。左柄竖排细字受反射和拍摄角度影响，部分较浅。背盖沿用官方无清晰可读标识的状态，需补拍国行背面铭文和扳机透明度。 模型无原厂 CAD 或实物扫描，壳厚、弧度、透光深浅及键程为看图估算。补拍建议为同一焦段的正、背、两侧、肩部和弧面印花特写，尽量避开强反光和个人序列号。

## 可编辑工程

source/master.blend 包含贴图，textures 留有独立通道。制作脚本在 tools/pads-cn 下，先在项目根目录执行 node tools/pads-cn/texture.cjs apex4-dynasty（需要 @napi-rs/canvas），再使用 Steam Blender 5.3.1 后台执行 --factory-startup --background --python tools/pads-cn/build.py -- apex4-dynasty。建模单位为毫米，glTF 导出为米，正面朝 +Z。贴图分辨率为工作图尺寸，原始素材细节上限因照片而异。
