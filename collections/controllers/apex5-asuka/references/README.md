# 飞智八爪鱼 5 EVA 明日香 · 内部比对

## 资料与用途
- [日本代理 APEX5-EVA 的正面原图与规格](https://www.scythe.co.jp/category/product/gaming-accessories/gamepad/apex5-eva/)
- [飞智官方发布视频封面，核对红色灯带与亮屏数字](https://www.bilibili.com/video/BV1JvM3zqEuY/)
- [国内实拍封面，校正红色透明面板、金色键帽](https://www.bilibili.com/video/BV1RstFzVE1Q/)
- [多款对比实拍](https://www.vgover.com/news/174384)
- [同代基础版的背部轮廓与肩键位置，仅作结构参考](https://flydigi.ru/catalog/apex-5.html)
- [日本代理的 APEX 5 机身尺寸与控制规格](https://www.scythe.co.jp/category/product/gaming-accessories/gamepad/apex5/)

同目录 images.json 逐文件记录图片地址。参考图片限制作和比对使用，网页直接加载自带贴图的 model/display.glb。图中出现的展示底座和零售包装不代表个人物品。

## 印刷与材质

3-0.jpg 的明日香、EVANGELION、02 与版权标示分区提取后投射到双曲面，以国内实拍修正明度和底色。屏显 000.00% 直接取自 0-0.jpg，灯带选发布视频的红色状态。

## 曲面和活动结构

约 155 × 105 × 65 mm。金色滚边、旋压方向盘、背侧附加键、板状背键和桥部灯管均为分件。 根据产品照拟合边界和高度，方向键、拇指帽、滚边、肩键、背键、端口金属框分别建模。每只摇杆以球头为转轴，扳机按独立铰点转动。按压只模拟机械行程，显示和指示状态按实物的可见内容选取，不接管固件。

## 有待实物比对

缺国内版本完整背面近景，背面键色和铭牌排版仍需补拍。插画外围底色、肩键半透明感与尖角印刷因拍摄角度难以完全测定。 模型无原厂 CAD 或实物扫描，壳厚、弧度、透光深浅及键程为看图估算。补拍建议为同一焦段的正、背、两侧、肩部和弧面印花特写，尽量避开强反光和个人序列号。

## 可编辑工程

source/master.blend 包含贴图，textures 留有独立通道。制作脚本在 tools/pads-cn 下，先在项目根目录执行 node tools/pads-cn/texture.cjs apex5-asuka（需要 @napi-rs/canvas），再使用 Steam Blender 5.3.1 后台执行 --factory-startup --background --python tools/pads-cn/build.py -- apex5-asuka。建模单位为毫米，glTF 导出为米，正面朝 +Z。贴图分辨率为工作图尺寸，原始素材细节上限因照片而异。
