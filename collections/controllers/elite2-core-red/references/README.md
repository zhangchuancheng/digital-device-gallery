# Xbox Elite Series 2 Core · 红色

## 版本与原图

[Xbox 品牌产品页](https://www.xbox.com/en-US/accessories/controllers/xbox-elite-wireless-controller-series-2-core)。逐图地址见 [sources.json](sources.json)，保留原文件供私人核对。hero.jpg 中间手柄给出本件正面。variants.jpg 并列展示三色，核对红色前壳、红色双摇杆帽、红底透明键、红色肩扳机和方向盘。共同的黑色橡胶握持区、白色后盖和底沿分开建模。背面按同系列蓝色版 back_family.jpg 的结构布置，红色版背部需确认。angle_family.jpg 仅参考白色版的摇杆、接缝与底层形状。 [Xbox Wire 发布说明](https://news.xbox.com/en-us/2023/03/28/xbox-elite-wireless-controller-series-2-core-red-blue/)用于确认 Core 版本。

## 模型与交互

球碗、金属轴、内凹胶帽及三排凸点各有独立轮廓。盘式方向键保留中心和周围折面。ABXY 为立体字与透明盖，Xbox 圆钮和背面字标分别取自正、背原图。按键前面有配置档切换键及三条指示窗，背面有四个背键安装槽、三枚触点和两只扳机锁。Core 基础版不安装另售拨片。

双摇杆以球心为支点。各方向按压、肩键、扳机转动和其他可动按钮通过 GLB 节点属性驱动。方向盘分为四个响应区，分别表达按下行程。

以[公开的 Xbox 无线控制器外形尺寸](https://en.wikipedia.org/wiki/Xbox_Wireless_Controller)作为同类手柄的尺度参照。不同模具的厚度和局部曲率按图推算。 Blender 中默认姿态的网格包围盒约 153.2 × 102.3 × 58.5 mm，按宽、高、深排列。这是本件数字模型读数，实物尺寸及运动极限仍应以测量为准。

## 校验与局限

已在 Steam Blender 后台重开源文件，验证模型和贴图的打包。导出的自包含 GLB 含 3 张图像、108,410 个三角面、21 个动作节点。网页复核使用实时 Three.js 加载。

补拍背面正视、上下端口及两边扳机锁的近照，可核实槽内深度、背板字色、拨片座和充电触点。锁位按短行程演示，未模拟持久档位及游戏输入。

建模、重导出与批量检查见 [制作说明](../../../../tools/pads-audio/README.md)。
