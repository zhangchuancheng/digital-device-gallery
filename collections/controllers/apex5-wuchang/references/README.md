# 飞智八爪鱼 5《明末：渊虚之羽》 · 内部比对

## 资料与用途
- [飞智俄文产品图，黑红面板、手写底字与屏幕](https://flydigi.ru/archive/flydigi-apex-5-wuchang.html)
- [同款实拍、肩键、灯带及明末字样特写](https://www.vgover.com/news/174384)
- [游民星空产品发布图](https://www.gamersky.com/news/202507/1959913.shtml)
- [TapTap 手柄与包装同框](https://www.taptap.cn/moment/705349978574291344)
- [实拍视频封面](https://www.bilibili.com/video/BV1xNuuzVEex/)
- [同代基础版的背部轮廓与肩键位置，仅作结构参考](https://flydigi.ru/catalog/apex-5.html)
- [日本代理的 APEX 5 机身尺寸与控制规格](https://www.scythe.co.jp/category/product/gaming-accessories/gamepad/apex5/)

同目录 images.json 逐文件记录图片地址。参考图片限制作和比对使用，网页直接加载自带贴图的 model/display.glb。图中出现的展示底座和零售包装不代表个人物品。

## 印刷与材质

左侧明末字样使用 review4-6.jpg 透视校正，中部屏幕和飞智标来自 review0-4.webp，右侧笔墨、浅色竖行文字取自 review0-0.webp，剔除强高光和零件阴影后印在独立壳面。

## 曲面和活动结构

约 155 × 105 × 65 mm。内凹方向盘、红色球轴、扳机、附加肩键、两组背键、连接触点、电源滑块和发光导轨分别制作。 根据产品照拟合边界和高度，方向键、拇指帽、滚边、肩键、背键、端口金属框分别建模。每只摇杆以球头为转轴，扳机按独立铰点转动。按压只模拟机械行程，显示和指示状态按实物的可见内容选取，不接管固件。

## 有待实物比对

背壳以本款侧拍与同模结构图结合，铭牌仅写可确认品牌和型号。部分竖排底字和外弧隐约反光处缺字，扳机半透红塑料与内齿轮视觉层次为近似。 模型无原厂 CAD 或实物扫描，壳厚、弧度、透光深浅及键程为看图估算。补拍建议为同一焦段的正、背、两侧、肩部和弧面印花特写，尽量避开强反光和个人序列号。

## 可编辑工程

source/master.blend 包含贴图，textures 留有独立通道。制作脚本在 tools/pads-cn 下，先在项目根目录执行 node tools/pads-cn/texture.cjs apex5-wuchang（需要 @napi-rs/canvas），再使用 Steam Blender 5.3.1 后台执行 --factory-startup --background --python tools/pads-cn/build.py -- apex5-wuchang。建模单位为毫米，glTF 导出为米，正面朝 +Z。贴图分辨率为工作图尺寸，原始素材细节上限因照片而异。
