# 模型和网页的接口

collections 下一级是分类，二级文件夹为全馆唯一 ID。每件产品有 product.json 和自动渲染的 preview/card.webp。建模文件与资料分别放在 source/master.blend、model/display.glb、textures/ 和 references/。记录来源、推定范围和补拍方向的文件为 references/README.md。GLB 内嵌图像，标准 glTF Y up，米制，默认应用缩放。原点尽量在产品中心。Blender X 向右，Z 向上，键盘、鼠标的前缘（靠身体）在 -Y。主机竖直，屏幕朝 -Y，设备顶面朝 Z。导出无需相机和灯光。不要压缩成 Draco。

目录中的内部 ID 固定不变。临时核对编号和列表的显示顺序可以独立调整。

- keyboards 包含 centauri80-rei、centauri80-mari、centauri60-asuka、made68-eva01、made68-drg、falchion-hfx、scope98-white、ev63-shell-core、ace75-v2x-lava
- mice 包含 deathadder4-eva01、viper4-pokemon、viper3-eva02、v2-white、gpw2-pink、gpw2-white、horus-asuka、horus-rei、viper4-faker
- consoles 包含 switch2-zelda40、switch-oled-totk、lite-hyrule、lite-turquoise
- controllers 下面 30 项各占一个目录
  - Sony 包含 edge-midnight、dualsense-astro-joyful、dualsense-yotei-gold、dualsense-yotei-black、dualsense-wilds、dualsense-30、dualsense-pearl、dualsense-indigo、dualsense-teal
  - Microsoft 包含 elite2-core-white、elite2-core-red、elite2-core-blue、xbox-pulse-cipher、xbox-ghost-cipher、xbox-sky-cipher、xbox-doom
  - Nintendo 包含 pro2-black、pro2-zelda40、pro2-requiem、pro-smash、pro-splatoon3、pro-totk
  - Flydigi 包含 apex4-dynasty、apex5-wuchang、apex5-asuka、vader4pro-black-flag、apex4-wukong
  - GameSir 包含 g7pro-xiaohai、g7pro-wuchang
  - 8BitDo 使用 ultimate2-wuchang
- headphones 包含 momentum4-white、momentum4-80、wh1000xm6-black、qc-ultra-plum
- 为掌机和其他数码产品预留 handhelds 与 others，空分类自动隐藏


GLB 运动零件用 Blender object 自定义属性（导出 export_extras=True，动画由网页驱动）。每个运动件的所有从属零件挂到活动父物体，空对象也可以。旋转轴用局部坐标，数据对应导出后的 Three.js 空间。按钮无需空物体，整体网格可直接带属性。

- o['action']='press'，可设 o['move']='0,-0.003,0'，为按到底的局部位置增量，单位米，三个浮点数以英文逗号分隔。默认键盘向下 3mm、鼠标向下 0.55mm、手柄向屏幕内 0.75mm。侧键/肩键需要显式写 move。铰链微转可用 o['turn']='1,0,0,-0.025'（局部轴 x,y,z,旋转弧度）替代 move。可选 o['label']='Enter' 等物理键名。
- o['action']='wheel' 鼠标或键盘滚轮，默认绕 X 轴，或者 'dial' 绕 Y 轴。可设 turn 字符串更改。
- o['action']='stick' 手柄摇杆，根在球心，绕 X、Y 轴偏转。
- o['action']='stand' 支架，根在铰链轴上，用 turn 表示最大展开角度。o['action']='releaseL' 或 'releaseR' 表示释放按钮，设置 move。
- o['action']='screen' 指独立显示区域网格（可用自发光材质，网页开关）。o['action']='rgb' 或材质名称含 RGB 的独立发光件会随灯光开关而变化。
- 主机组合件组根用 o['part']='body'、'left'、'right'、'dock'，各自挂全部子件。默认模型装配，底座摆一旁或后方。量出完全入坞位置，给 dock 根 o['docked']='0,0,0'（从初始位置到扣合主机时底座应移动的相对向量，glTF 坐标系、米）。Lite 无须 part。主机插拔沿 Y 上下，第一代手柄向上沿轨道、二代水平向两侧平移。
- 底座后盖用 cover=true 标记，底座视图下可以移开检查内仓。对于磁吸式主机，新产品可在 GLB 场景根指定 attachment=magnetic。轨道距离和入座前的运动需要拿实际模型检查。
- 手柄在网页上正面朝 +Z、肩部朝 +Y。扳机按真实轴心设置 turn，肩键与方向键拆成独立拾取面。整体式方向盘可用 press 和 label='方向键'，原点放在盘心，move 指向按下方向。点击边缘时网页会根据落点计算向下的倾角。摇杆和摇杆帽同属 stick 节点。设备指示灯独立分材质。
- 耳机的 extend 用 move 表示每侧最大伸长量，swivel 用 turn 表示耳罩转平的角度。只有实机支持折叠的转轴才加 fold 和最大转角。嵌套时让轴座、软垫随相应的上级运动。两侧角度可以不同。现有折叠款先缩短头梁、把两耳转平再折入，解除折叠后才允许拉长或回转。若新款的收纳机构不同，要补相应动作并检查中间帧。
- 固定小件酌情合批。优先保持清晰、法线正确和活动层级。运动件不应与固定几何合并。
- AI 不生成仿版印刷素材。不确定之处写到 references/README.md，网页档案由主开发者独立制作。
