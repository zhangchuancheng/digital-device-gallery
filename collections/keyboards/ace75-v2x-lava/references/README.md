# ROG 魔导士 Falchion Ace 75 HE · HFX V2X 熔岩红

## 版本与依据

[ROG 熔岩红整机图库](https://rog.asus.com/keyboards/keyboards/aura-rgb/rog-falchion-ace-75-he/gallery/) · [ROG 国行产品页](https://rog.asus.com.cn/keyboards/keyboards/aura-rgb/rog-falchion-ace-75-he/) · [ROG V2X 轴体和爆炸图](https://rog.asus.com/content/rog-keyboard-switch/) · [熔岩红 V2X 上手](https://www.bilibili.com/video/BV1X15Y6DEeg/)

外部参照熔岩红整机图。top.png 为亮灯图，lit.png 为同款未亮灯图，后者原文件名来自资料索引，用于提取首列暗刻。顶部独立 F 行、横向滚轮、黑色透光条，背部单口和双色触控件与一代分别建模。轴体采用 rog-hfx-v2x-magnetic-switch.png 及 v2x-magnetic-m.png 中的乳白方芯、十字、四角孔位、透明轴盖和红黑交叉稳定件。

本目录的 [sources.json](sources.json) 记录了每张原始图片的地址。原图只在本地用于几何对照、色彩分离和 UV 校正。页面的展示图来自实际 GLB 渲染。品牌商标与联名图案归原权利人所有。

## 模型

- 机身定标约为 320 × 145 × 35 mm，按宽、深、高排列。开关、固定件和脚垫等突出物可能使包围盒略大。Blender 场景与导出文件均按米保存。
- 图中独立键帽 83 颗，控制件另外计算。每颗键帽都保留自己的网格、按压方向、行程和行高。键帽凹面、帽裙、轴座、导光件、定位板和外壳为分层几何。按压运动由鉴赏器控制。
- 键帽印刷由对应型号实拍或产品图逐键采样，图集和范围表在 [textures](../textures/) 下。图集尺寸不能提高原图中小字的实际分辨率。光照、涂层和半透明材质按照片观感校准。
- [源工程](../source/master.blend) 内打包 9 张纹理。[实时模型](../model/display.glb) 自含图片。制作和检查流程见 [键盘工具说明](../../../../tools/keyboards/README.md)，参数索引为 8。

## 仍需实物核对

官方整机图同时展示 V2 和 V2X 配置，整机外观按共用的熔岩红模具，轴体单独以 V2X 对照。轴座内部的弹簧、电路与磁铁未按实测尺寸复原。底部铭牌是官方样图，不代表用户设备序号。请补拍实际背标、未开灯字符及方便时能看到的轴体。

公开图片没有给出精密加工图。螺丝、转轴、卡槽和内部轴座按外观推定，接口含可见护套、舌片和触点，内部不按制造图复刻。补拍时可遮住序列号和二维码。
