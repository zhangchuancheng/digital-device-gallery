# 飞智八爪鱼 4《黑神话：悟空》 · 内部比对

## 资料与用途
- [IT 之家发布图，核对握把、方向键与面板纹理](https://www.ithome.com/0/789/059.htm)
- [小黑盒评测正面、摇杆、背铭牌和肩键近照](https://www.vgover.com/news/129606)
- [游民星空开箱图](https://www.gamersky.com/news/202408/1802710.shtml)
- [Flydigi 的联名版说明](https://shops.flydigi.com/blogs/flydigi-blog/flydigi-apex-4-black-myth-wukong-edition-the-ultimate-gaming-companion)
- [Scythe 日本代理的 APEX 4 规格、机身尺寸与按键布局](https://www.scythe.co.jp/category/product/gaming-accessories/gamepad/apex4/)

同目录 images.json 逐文件记录图片地址。参考图片限制作和比对使用，网页直接加载自带贴图的 model/display.glb。图中出现的展示底座和零售包装不代表个人物品。

## 印刷与材质

1-12.jpg 中的悟空标志、飞智标和摇杆帽刻纹独立提取，1-9.jpg 的联名铭牌只取上方联名部分。保留铭牌版式及机型通用文字，中间批次区域留空。根据实拍垂向纤维分布重建拉丝和粗糙度，深色鳞片采用独立起伏几何。

## 曲面和活动结构

约 155 × 105 × 65 mm。握把斜嵌件、金色肩键、金色背键、独立扳机、四向一体方向盘及 IPS 区域按这套照片还原。 根据产品照拟合边界和高度，方向键、拇指帽、滚边、肩键、背键、端口金属框分别建模。每只摇杆以球头为转轴，扳机按独立铰点转动。按压只模拟机械行程，显示和指示状态按实物的可见内容选取，不接管固件。

## 有待实物比对

未区分典藏或标准，也没有推定任何编号。鳞片排列密度、摇杆面浮雕及局部亮度由实拍估算，需补拍非反光近景。 模型无原厂 CAD 或实物扫描，壳厚、弧度、透光深浅及键程为看图估算。补拍建议为同一焦段的正、背、两侧、肩部和弧面印花特写，尽量避开强反光和个人序列号。

## 可编辑工程

source/master.blend 包含贴图，textures 留有独立通道。制作脚本在 tools/pads-cn 下，先在项目根目录执行 node tools/pads-cn/texture.cjs apex4-wukong（需要 @napi-rs/canvas），再使用 Steam Blender 5.3.1 后台执行 --factory-startup --background --python tools/pads-cn/build.py -- apex4-wukong。建模单位为毫米，glTF 导出为米，正面朝 +Z。贴图分辨率为工作图尺寸，原始素材细节上限因照片而异。
