# MelGeek MADE68 ULTRA+ · EVA 初号机

## 版本与依据

[MelGeek 系列规格](https://www.melgeek.com/products/made68-ultra-aluminum-case-magnetic-keyboard) · [初号机版实拍](https://watchmono.com/e/melgeek-made68-ultra-plus-eva) · [Panda Wagon 初号机版图集](https://panda-wagon.com/melgeek-evangelion-made68-ultra-eva-01-limited-edition-mechanic-gaming-keyboard/) · [初号机版介绍](https://risenty.com/products/melgeek-x-evangelion-eva-01-made68-ultra-magnetic-gaming-keyboard)

top.jpg 校正键阵，保留初号机 Esc、暴走、警报、空格联名字样和方向图案。side.jpg 的 TEST TYPE-01 与绿色楔面单独建模。plate.jpg 分离背面的黑色机体、联名文字和 NERV。window.jpg 用于尾部灯箱与 EMERGENCY 原始字样，采用紫色面罩，波形光带依实拍结构重建。

本目录的 [sources.json](sources.json) 记录了每张原始图片的地址。原图只在本地用于几何对照、色彩分离和 UV 校正。页面的展示图来自实际 GLB 渲染。品牌商标与联名图案归原权利人所有。

## 本轮补证

[同版商品图集](https://risenty.com/products/melgeek-x-evangelion-eva-01-made68-ultra-magnetic-gaming-keyboard)中的 [包装及标识](https://cdn.shopify.com/s/files/1/0722/4832/8469/files/melgeek-eva01-made68-keyboard-eva01-purple-sku.webp?v=1787856761&width=1800)用于核对空格键上方八字和窄体字形。[右部按键](https://cdn.shopify.com/s/files/1/0722/4832/8469/files/melgeek-eva01-made68-keyboard-gallery-transparent-keycaps.webp?v=1787856761&width=1800)与 [实拍](https://blog-imgs-169.fc2.com/w/a/t/watchmonoblog/MelGeek_MADE68_ULTRA_Plus_EVA_04.jpg)提供暴走、使徒、方向键和标点的完整轮廓。[两种面罩](https://cdn.shopify.com/s/files/1/0722/4832/8469/files/melgeek-eva01-made68-keyboard-gallery-rgb-lighting.webp?v=1787856761&width=1800)用于波形和 EMERGENCY 字样位置，[右斜侧](https://cdn.shopify.com/s/files/1/0722/4832/8469/files/melgeek-evangelion-eva01-made68-keyboard-main.webp?v=1787856761&width=1800)用于侧件边线，[灯效](https://cdn.shopify.com/s/files/1/0722/4832/8469/files/melgeek-eva01-made68-keyboard-gallery-berserk-mode.webp?v=1787856761&width=1800)仅对照透光路径。商家发布图与品牌官网分开记录。

top.jpg 的橙色 Esc 和右上角蓝紫色图案键用于当前装配。angle.jpg、caps.jpg 与 right-keys.webp 展示了装有其他替换键的状态，不混用两套键位。键面用实际布局数据生成独立印刷遮罩，从照片核对字形而非加载系统字体。空格键独立图版为 4000 × 640。底面实拍可见渐隐六角蚀纹和橡胶垫的 EMERGENCY 标记。

[同机位对照](../../../../验收/精修对照/made68-eva01.png) · 关闭背光 · 面罩熄灯

## 模型

- 机身定标约为 319 × 117 × 40 mm，按宽、深、高排列。开关、固定件和脚垫等突出物可能使包围盒略大。Blender 场景与导出文件均按米保存。
- 图中独立键帽 68 颗，控制件另外计算。每颗键帽都保留自己的网格、按压方向、行程和行高。键帽凹面、帽裙、轴座、导光件、定位板和外壳为分层几何。按压运动由鉴赏器控制。
- 键帽印刷由对应型号实拍或产品图逐键采样，图集和范围表在 [textures](../textures/) 下。图集尺寸不能提高原图中小字的实际分辨率。光照、涂层和半透明材质按照片观感校准。
- [源工程](../source/master.blend) 内打包 12 张纹理。[实时模型](../model/display.glb) 自含图片。制作和检查流程见 [键盘工具说明](../../../../tools/keyboards/README.md)，参数索引为 3。

## 仍需实物核对

键帽原片来自对应限定版商家实拍，缺厂家正投影和用户实际安装面罩的照片。背板机体插画只见局部，保留了可辨区域，未补画缺失图案。重描的小字笔锋、Esc 及右上角图标仍有偏差。底面外围刻字、尾灯小字、接口开孔的位置仍需后视和完整底面近照。

公开图片没有给出精密加工图。螺丝、转轴、卡槽和内部轴座按外观推定，接口含可见护套、舌片和触点，内部不按制造图复刻。补拍时可遮住序列号和二维码。
