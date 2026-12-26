# 飞智黑武士 4 Pro《刺客信条 4：黑旗》 · 内部比对

## 资料与用途
- [实测图集，正背面及左右手柄、肩键、接口特写](https://megaobzor.com/review-Flydigi-Vader-4-Pro-Assassins-Creed.html)
- [IT 之家联名款发布资料](https://www.ithome.com/0/778/314.htm)
- [游民星空产品侧面图](https://www.gamersky.com/hardware/202406/1780537.shtml)
- [同模具背部结构对照，未采用其涂装](https://post.smzdm.com/p/a6pq8qn0/)
- [日本代理的黑武士 4 Pro 规格](https://www.scythe.co.jp/category/product/gaming-accessories/gamepad/vader4pro/)

同目录 images.json 逐文件记录图片地址。参考图片限制作和比对使用，网页直接加载自带贴图的 model/display.glb。图中出现的展示底座和零售包装不代表个人物品。

## 印刷与材质

ref9253.webp 按操纵杆、按键、端面和握柄锚点校正，分别隔离罗盘、骷髅、海图和联名字标。ref9263.webp 的铭牌只保留产品通用文字，码位留白。

## 曲面和活动结构

约 155 × 105 × 65 mm。浅色壳身、朱红摇杆调节环和刻度圈、黑色独立 C/Z 键、扳机锁、背键、电源、肩部插槽和握柄底螺丝均独立建模。 根据产品照拟合边界和高度，方向键、拇指帽、滚边、肩键、背键、端口金属框分别建模。每只摇杆以球头为转轴，扳机按独立铰点转动。按压只模拟机械行程，显示和指示状态按实物的可见内容选取，不接管固件。

## 有待实物比对

小字、地图外沿、摇杆环的细小标示和扳机锁刻度受反光与图片分辨率影响。刻度圈固定展示，无模拟阻尼调节。 模型无原厂 CAD 或实物扫描，壳厚、弧度、透光深浅及键程为看图估算。补拍建议为同一焦段的正、背、两侧、肩部和弧面印花特写，尽量避开强反光和个人序列号。

## 可编辑工程

source/master.blend 包含贴图，textures 留有独立通道。制作脚本在 tools/pads-cn 下，先在项目根目录执行 node tools/pads-cn/texture.cjs vader4pro-black-flag（需要 @napi-rs/canvas），再使用 Steam Blender 5.3.1 后台执行 --factory-startup --background --python tools/pads-cn/build.py -- vader4pro-black-flag。建模单位为毫米，glTF 导出为米，正面朝 +Z。贴图分辨率为工作图尺寸，原始素材细节上限因照片而异。
