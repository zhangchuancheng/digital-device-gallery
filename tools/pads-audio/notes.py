"""Create per-product provenance and dimensional notes after running audit.py."""
from pathlib import Path
import sys
from archive import *
import json
titles=[
'Xbox Elite Series 2 Core · 黑白','Xbox Elite Series 2 Core · 红色','Xbox Elite Series 2 Core · 蓝色',
'Xbox 无线控制器 · Pulse Cipher','Xbox 无线控制器 · Ghost Cipher','Xbox 无线控制器 · Sky Cipher',
'Xbox 无线控制器 · 毁灭战士：黑暗时代','MOMENTUM 4 Wireless · 白色','MOMENTUM 4 Wireless · 80 周年版',
'WH-1000XM6 · 海外版黑色','Bose QuietComfort Ultra 头戴式 · 绛梅紫']
references=[
'Xbox 品牌产品页','Xbox 品牌产品页','Xbox 品牌产品页','Xbox Wire · Pulse Cipher','Xbox Wire · Ghost Cipher','Xbox Wire · Sky Cipher','Xbox 官方限定版配件页',
'森海塞尔品牌新闻室 · MOMENTUM 4 Wireless','森海塞尔品牌新闻室 · Bond Truluv × Sennheiser','Sony Store 台湾 · WH-1000XM6-B 黑色','Bose · QuietComfort Ultra Headphones 初代']
def describe(i):
    if i<3:
        dye=['白色前壳、灰白透盖，黑色摇杆帽与银色球碗','红色前壳、红色双摇杆帽、红底透明键、红色肩扳机和方向盘','蓝色前壳、蓝色双摇杆帽、蓝底透明键、蓝色肩扳机和方向盘'][i]
        family=['背面按同系列蓝色版 back_family.jpg 的结构布置，白色版背部需确认。','背面按同系列蓝色版 back_family.jpg 的结构布置，红色版背部需确认。angle_family.jpg 仅参考白色版的摇杆、接缝与底层形状。','back.jpg 给出蓝色版后壳、扳机锁与背键安装位。angle_family.jpg 仅参考白色版的摇杆、接缝与底层形状。'][i]
        return (f'hero.jpg 中间手柄给出本件正面。variants.jpg 并列展示三色，核对{dye}。共同的黑色橡胶握持区、白色后盖和底沿分开建模。{family} [Xbox Wire 发布说明](https://news.xbox.com/en-us/2023/03/28/xbox-elite-wireless-controller-series-2-core-red-blue/)用于确认 Core 版本。', 
        '球碗、金属轴、内凹胶帽及三排凸点各有独立轮廓。盘式方向键保留中心和周围折面。ABXY 为立体字与透明盖，Xbox 圆钮和背面字标分别取自正、背原图。按键前面有配置档切换键及三条指示窗，背面有四个背键安装槽、三枚触点和两只扳机锁。Core 基础版不安装另售拨片。',
        '补拍背面正视、上下端口及两边扳机锁的近照，可核实槽内深度、背板字色、拨片座和充电触点。锁位按短行程演示，未模拟持久档位及游戏输入。')
    if i<6:
        dye=['红色透明面板、深酒红后盖、红色金属十字键和红色包胶','无色偏银透明面板、浅色背盖、灰色握把、金色扳机及方向键','蓝色透明面板、深海蓝后盖、天蓝包胶、蓝色金属方向键'][i-3]
        extra=['front.png 是微软配件页面的同版正面小图，辅助检查按键中心线。','angle.jpg 是同版的另一张产品图，用于参照侧透边缘。','未找到本色的独立正投影图，正、背视角均由组合照和同系列模具外形校准。'][i-3]
        return (f'Xbox Wire 发布的 hero.jpg 将本版正、背两面并排展示，核对{dye}。{extra}',
        'Xbox 按钮标记从本版组合图的斜角正面取样，仿射校正后独立映射。面壳、透明后侧框、中部载板、加强筋、圆柱螺座、偏心马达和方向键环分层建模。开孔面板和按键分别使用实时透射、吸收和独立粗糙度，背框与手柄分件。金属方向盘按十字平面和四个斜面切分，摇杆边缘有交错菱纹，扳机上有点阵。底部含耳机口和扩展接口，背盖有拆卸方向标记。',
        '内层反映透过外壳能看到的结构。载板边缘、加强筋与马达位置为照片估算，未重建完整电路或走线。玻璃般的边缘和透射深浅取决于照明与视角。建议补拍漫射背光下的正背面、斜侧、手柄肩部和电池盖字样。')
    if i==6:
        return ('hero.jpg 正面、left.jpg 与 right.jpg 两个斜角、back.jpg 前后对照。只使用绿色普通无线版。', 
        '橄榄色装甲、红色飞溅、银灰划痕和右握把红色符号从本款正面图分离。将孔位和高光区重新校色，按弯曲壳体坐标投影。符文键面各自取样为四张独立纹理。实体结构包括右侧红色摇杆、橙色扳机、混合十字盘、棕色握把及可见电池盖。', 
        '正面涂装图案清晰，底缘和侧缘在参考图中有透视压缩，银灰护甲边线、深处阴影和表面磨损的实际起伏未完全分离。建议补拍护甲两侧、枪灰后盖、肩键、橙色扳机外缘及底部接口。')
    if i==7:
        return ('hero.png 斜角、front.jpg 正视、side.jpg 侧视、flat.png 耳罩边缘和 case.png 收纳图均为白色版。', 
        '从侧图取织物样本与头梁金属标。米白色外壳、灰褐软垫与杂色布面独立分区。头梁与下层软垫有不同弧度；U 形悬臂包围椭圆杯壳，旋转轴位于悬臂上端。耳垫含内孔、折皱、缝边和网罩。右耳多功能按键独立，带音频及充电接口。', 
        '织物取样按镜像重复，曲度和缝线针距按外观估计。补拍内衬、右侧有线接口与指示灯、头梁完全拉伸状态及刻度。')
    if i==8:
        return ('hero.png、profile.jpg 和 flat.jpg 是品牌新闻室发布的 80 周年版成套原图。外部图案的落位以斜角图与展开图交叉判断。', 
        '右耳外侧 80 图形从展开图左半校正，左耳外侧黄色涂鸦从侧面图提取。右耳内衬 R 及 SENNHEISER 字样从展开图右半边取样。黑色布面、银色标志、黄色头梁内垫、金属灰壳和内侧网罩分别着色。两耳独立伸缩与转平，右侧多功能键可按。', 
        '左耳衬里在所获原图中遮挡，目前仅有参照右侧排版的 L 和品牌字，未虚构完整图案。建议补拍双耳内衬、两侧耳杯正投影、右耳按键和头梁内侧铭文，核对印刷朝向与转角。')
    if i==9:
        return ('hero.jpg 和 side.jpg 均为黑色版。controls.jpg 标示左侧按键，hinges.jpg、carry.jpg 标示转平及折叠关系。日本官网 fold.jpg、diagram.jpg 和发布照片作为结构补充。press.jpg 仅参考黑色部分。', 
        '外壳由连续椭圆截面收束至圆形触摸面；头梁滑轨、转轴、印字圆筒、耳垫、耳机插孔、USB-C、细长麦克风开口、独立电源及 NC/AMB 键均有立体结构。金色 SONY 标从黑色版原图校正，贴合折叠轴下方圆筒。按[索尼收纳说明](https://helpguide.sony.net/mdr/2984/v1/en/contents/TP1001856874.html)先收短和放平，随后折入左耳。', 
        '官网商品页为台湾地区黑色款，可核海外同型的外观。未核实收藏实物的具体销售地区，因此没有制作地区认证及序列贴纸。部分斜视角可能在头梁边界见到细窄的滑轨暗线。建议补拍内侧标贴、转轴、左右接口、滑轨最远端。')
    return ('photo0.jpg 至 photo5.jpg 均来自 Bose 初代 QuietComfort Ultra Headphones 的 Deep Plum 系列图。用正、侧、斜面图核对外形，photo4.jpg 核对两边衬布，photo5.jpg 为同款盒套。', 
    '外侧 BOSE 标志的比例和位置参考 photo3.jpg，字形从反光较弱的同版盒套分离，采用透明底遮罩。两耳内衬分别映射原版 L、R 字样。包覆式头梁、金属分叉悬臂、耳垫包边、针孔阵列、充电和模拟接口、电源和多功能键分别建模。旋转后仅左耳向头梁折入，参照[第一代用户指南第 43 页](https://media.croma.com/image/upload/v1722579589/Croma%20Assets/Entertainment/Headphones%20and%20Earphones/User%20Manual/303684_User%20Manual.pdf#page=43)。',
    '夹持张角、折叠终点、滑轨行程以及绛梅紫在真实光照下的色阶依照片估算。建议补拍中性日光正侧面、铰链、音量触摸条和伸缩、收纳两个极限位置。')
def main():
    selected={int(x) for x in sys.argv[sys.argv.index('--')+1:]} if '--' in sys.argv else set()
    stats=json.loads((WORK/'audit.json').read_text(encoding='utf-8'))
    for i,b in enumerate(BOARDS):
        if selected and i not in selected:continue
        r=stats[i];assert r['id']==b.id
        dest=b.path/'references'
        data=json.loads((dest/'sources.json').read_text(encoding='utf-8'))
        assert all((dest/k).is_file() for k in data['files'])
        source,model,gap=describe(i)
        bounds=' × '.join(f'{x:.1f}' for x in r['bounds_mm'])
        if i<7:
            scale='以[公开的 Xbox 无线控制器外形尺寸](https://en.wikipedia.org/wiki/Xbox_Wireless_Controller)作为同类手柄的尺度参照。不同模具的厚度和局部曲率按图推算。'
            actions='双摇杆以球心为支点。各方向按压、肩键、扳机转动和其他可动按钮通过 GLB 节点属性驱动。方向盘分为四个响应区，各方向联动倾斜。'
        elif i in [7,8]:
            scale='[MOMENTUM 4 技术数据表](https://files.bbystatic.com/aVM3pbSjj/Df1YPsAn6jdA%3D%3D/Spec%2Bsheet#page=3)给出转平尺寸 180 × 195 × 46.3 mm。模型按正面与转平图共同定标，以下默认姿态为佩戴方向。'
            actions='左右各有伸缩和转平铰链，右侧电源键可按。此款没有向内折叠铰链。'
        elif i==9:
            scale='[Sony 技术规格](https://www.sony.com/electronics/support/wireless-headphones-bluetooth-headphones/wh-1000xm6/specifications)没有给出可用于造型的全部展开尺寸。按官方正侧图、枢轴和接口的相对比例估算。'
            actions='左右独立伸缩和转平，左耳带收纳折叠节点。Power 与 NC/AMB 可按。'
        else:
            scale='以 Bose 公开的 7.7 英寸高度及 Deep Plum 正视图校准。耳罩在佩戴和收纳状态下的宽深不同。'
            actions='左右独立伸缩和转平，左耳带收纳折叠节点。Power 与多功能键可按。'
        if i>=7:actions+=' 模型为左右耳各设一组独立关节，网页的头梁伸缩和耳罩转平滑条分别同步驱动左右两侧。'
        desc=Path(__file__).resolve().parents[1]/"studies"/(b.id+'.json')
        if desc.is_file():
            detail=json.loads(desc.read_text(encoding="utf-8"))
            model+='\n\n'+detail['work']
            gap+='\n\n'+detail['limit']
        note=f"""# {titles[i]}

## 版本与原图

[{references[i]}]({data['page']})。逐图地址见 [sources.json](sources.json)，保留原文件供私人核对。{source}

## 模型与交互

{model}

{actions}

{scale} Blender 中默认姿态的网格包围盒约 {bounds} mm，按宽、高、深排列。这是本件数字模型读数，实物尺寸及运动极限仍应以测量为准。

## 校验与局限

已在 Steam Blender 后台重开源文件，验证模型和贴图的打包。导出的自包含 GLB 含 {r['images']} 张图像、{r['triangles']:,} 个三角面、{sum(r['controls'].values())} 个动作节点。网页复核使用实时 Three.js 加载。

{gap}

建模、重导出与批量检查见 [制作说明](../../../../tools/pads-audio/README.md)。
"""
        (dest/'README.md').write_text(note,encoding='utf-8')
if __name__=='__main__':main()
