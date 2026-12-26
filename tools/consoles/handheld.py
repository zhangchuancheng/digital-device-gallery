from joycon import *

def display(p):
    if oled:
        glass=(165.6,94.0);panel=(154.8,87.1);mask='glass'
    elif sw2:
        glass=(197.6,112.1);panel=(174.9,98.35);mask='glass'
    else:
        glass=(141.3,80.91);panel=(120.23,67.63);mask='gold' if gold else 'turquoise'
    w,h=glass
    form(p,'Display gasket',(0,0,6.496),(w+.41,h+.41,.142),.99,'edge',.042)
    form(p,'Bezel',(0,0,6.568),(w,h,.162),.94,mask,.069)
    if lite:form(p,'Black matrix',(0,0,6.652),(124.27,71.06,.072),.57,'glass',.029)
    material('Self-lit display','ffffff',.105,.11,tex='Display.png',lit=.58)
    a=form(p,'Active display',(0,0,6.717),(panel[0],panel[1],.111),.24,mats['Self-lit display'],.012,sub=4,n=2)
    a['action']='screen';a['label']='屏幕'
    lid=form(p,'Anti-reflective cover',(0,0,6.902),(w-.12,h-.12,.116),.93,'AR glass',.041,sub=7,n=3)
    # A single clear surface avoids a second alpha layer and depth noise near grazing angles.
    import bmesh
    bm=bmesh.new();bm.from_mesh(lid.data)
    bm.faces.ensure_lookup_table()
    bm.faces.remove(bm.faces[-2]);bm.to_mesh(lid.data);bm.free()
def port(p,at,axis,usb_a=False):
    w,h,r=(13.6,5.32,.64) if usb_a else (9.31,3.37,1.62)
    form(p,'Socket sleeve',at,(w,h,.284),r,'metal',.116,axis)
    form(p,'Socket interior',shift(at,(0,0,.157),axis),(w-.55,h-.55,.11),r-.26,'cavity',.052,axis)
    form(p,'Contact blade',shift(at,(0,.84 if usb_a else 0,.29),axis),(w-2.29,1.7 if usb_a else .58,.49),.21,'rail',.09,axis)
    n=4 if usb_a else 12
    for j in range(n):
        form(p,'Contact',shift(at,((j-(n-1)/2)*(2.45 if usb_a else .474),.25 if usb_a else -.16,.532),axis),(.82 if usb_a else .16,.36 if usb_a else .14,.037),.051,'pogo',.011,axis,3,1)
def stand_shape(clearance=0):
    hinge=-1.36 if clearance else -2.52
    # Re-entrant corners and nested radii of the second generation U hinge.
    pts=[];c=clearance
    def arc(x,y,r,a,b):
        for t in range(11):
            f=(a+(b-a)*t/10)*pi/180;pts.append((x+r*cos(f),y+r*sin(f)))
    arc(-89,hinge,1.72+c,90,180)
    arc(-79,-43.94,11.72+c,180,270)
    pts.extend([(-6.28,-55.66-c),(-5.69,-53.69-c),(5.69,-53.69-c),(6.28,-55.66-c)])
    arc(79,-43.94,11.72+c,270,360)
    arc(89,hinge,1.72+c,0,90)
    arc(82.81,hinge,1.72+c,90,180)
    arc(77.96,-43,3.13-c,0,-90)
    arc(-77.96,-43,3.13-c,270,180)
    arc(-82.81,hinge,1.72+c,0,90)
    return pts
def add_support(p,back,w,h):
    coat=paint('Ripple' if oled else 'Anniversary')
    a=node('Adjustable kickstand',p,(0,-.09,-6.69),action='stand',label='支架',turn='1,0,0,2.45' if oled else '1,0,0,2.57')
    if oled:
        # Both pieces use the same uv frame, including at the finger notch.
        carve(p,back,[slot(p,(0,-23.68,-7.12),(168.08,48.78,5.22),3.72,'b')])
        form(p,'Stand recess',(0,-23.68,-4.54),(167.98,48.67,.18),3.72,'edge',.069,'b')
        cut=form(a,'Adjustable plate',(0,-23.76,.73),(167.28,46.19,1.97),3.43,'graphite',(.27,.48),'b',16,5,coat,(.5-83.64/w,.5-46.945/h,.5+83.64/w,.5-.755/h))
        carve(a,cut,[slot(a,(0,-45.13,0),(9.15,14.68,4.02),1.12)])
        for z in [-1,1]:
            x=42.57*z
            form(a,'Non-slip foot',(x,-47.32,.745),(60.08,1.07,1.65),.5,'rubber',.4)
            form(p,'Intake',(x,-47.06,-4.69),(59.68,1.08,.41),.51,'cavity',.104,'b')
        sd=-61.75
    else:
        carve(p,back,[outline(p,'Stand recess',(0,0,-6.54),stand_shape(.34),4.06,None,'b',0)])
        outline(p,'Stand lining',(0,0,-4.53),stand_shape(.29),.145,'edge','b',.035)
        outline(a,'U support',(0,0,.74),stand_shape(),1.99,coat,'b',.31,lambda x,y:(.5+x/w,.5+y/h))
        for z in [-1,1]:
            form(a,'Non-slip foot',(z*16,-55.38,.73),(18.29,.78,1.52),.34,'rubber',.18)
        sd=-59.68
    for z in [-1,1]:
        x=z*(76.9 if oled else 85.68)
        lathe(p,'Bearing',(x,-.09,-6.69),[(.48,-2.67),(.48,2.67),(.29,2.67),(.29,-2.67),(.48,-2.67)],'alloy','r',32,True)
        rail(a,'Pivot',(x,0,0),.228,7.36,'metal','r',.091)
        for j in [-1,1]:
            form(a,'Hinge link',(x+j*3.06,-.82,.34),(.77,1.98,.93),.25,'metal',.19)
        form(p,'Bearing seat',(x,-.035,-5.385),(5.22,.93,1.87),.42,'graphite',.28)
        screw(p,(x,-8.17,-4.71),.874)
    y=-40.02 if oled else -50.99
    form(p,'Expansion slot',(sd,y,-4.67),(13.3,2.0,.228),.54,'cavity',.06,'b')
    caption(p,'microSD' if oled else 'microSD EXPRESS',(sd,y+2.66,-4.777),1.28,'ink','b')
def mechanical(p,front,back,seam,w,h):
    half=h/2;fc=[];bc=[];sc=[]
    def split_cut(x,y,z,size,r,axis):
        for bucket in ([fc,bc,sc] if axis in ['d','t'] else [fc,bc]):
            bucket.append(slot(p,(x,y,z),size,r,axis))
    def vent(x,y,z,width,depth,r,axis):
        split_cut(x,y,z,(width,depth,4.27),r,axis)
        form(p,'Vent throat',(x,y+(1 if axis=='d' else -1)*1.75,z),(width-.078,depth-.084,.46),r-.042,'cavity',.108,axis,6,2)
    for j in range(9 if lite else 7 if sw2 else 8):
        x=(-15.1+4.35*j if lite else -30.75+3.37*j if sw2 else -15.56+3.46*j)
        vent(x,half,-.68,2.46 if lite else 2.23,5.27,.82,'t')
    for axis in ['d','t'] if sw2 else ['d']:
        y=half*(1 if axis=='t' else -1)
        split_cut(0,y,-.3,(9.64,3.89,3.89),1.87,axis)
        port(p,(0,y+(-1 if axis=='t' else 1)*1.69,-.3),axis)
    for z in [-1,1]:
        screw(p,(z*13.58,-half,-.12),.97,'d',True)
        if lite:
            vent(z*73.05,-half,4.03,20.96,1.67,.78,'d')
            bc.append(slot(p,(z*25.36,-33.86,-6.95),(35.52,2.83,3.42),1.26,'b'))
            form(p,'Vent screen',(z*25.36,-33.86,-5.46),(35.40,2.72,.51),1.22,'cavity',.131,'b')
        elif oled:
            fc.append(slot(p,(z*68.42,-49.03,6.82),(17.95,1.24,2.44),.6))
            form(p,'Speaker mesh',(z*68.42,-49.03,5.81),(17.86,1.16,.22),.54,'cavity',.082)
        else:
            vent(z*80.36,-half,1.25,21.11,1.64,.8,'d')
            vent(z*41.28,-half,-2.33,41.48,2.33,1.12,'d')
        if not lite:screw(p,(z*(95 if sw2 else 80),-half,0),.83,'d',True)
        else:screw(p,(z*70.63,half,.61),.973,'t',True)
    # Volume rocker, power switch, cartridge door, audio jack.
    shell=('gold' if gold else 'turquoise') if lite else 'graphite'
    text='umber' if gold else '097b7b' if lite else 'ink'
    keycol=shell if lite else 'key'
    vol=-50.81 if lite else -65.53 if sw2 else -52.81
    power=vol-13.56
    rail(p,'Power button recess',(power,half,.61),2.79,.109,'edge','t')
    q=press(p,'Power',(power,half,.61),'0,-0.00041,0')
    rail(q,'Power key',(0,.066,0),2.39,1.01,keycol,'t',.167)
    torus(q,'Power icon',(0,.58,0),1.07,.092,text,'t',28,6)
    form(q,'Stem',(0,.606,.931),(.26,1.43,.083),.125,text,.036,'t')
    form(p,'Volume bezel',(vol,half,.61),(15.47,5.02,.118),2.46,'edge',.044,'t')
    for i in [-1,1]:
        q=press(p,'Volume −' if i<0 else 'Volume +',(vol+i*3.78,half,.61),'0,-0.0005,0')
        curve=[2.21,.35,.35,2.21] if i>0 else [.35,2.21,2.21,.35]
        form(q,'Rocker',(0,-.014,0),(7.42,4.54,1.27),curve,keycol,.193,'t')
        form(q,'Volume icon',(i*.98,.64,0),(2.17,.28,.062),.134,text,.019,'t')
        if i>0:form(q,'Plus',(i*.98,.64,0),(.28,2.17,.06),.134,text,.019,'t')
    caption(p,'VOLUME',(vol,half+.026,-3.77),1.18,text,'t',pi)
    game=53.55 if lite else 70.39 if sw2 else 64.73
    form(p,'Slot seam',(game,half,-1.75),(24.22 if not sw2 else 26.16,8.98,.161),1.61,'edge',.072,'t')
    form(p,'Game card cover',(game,half+.114,-1.71),(23.82 if not sw2 else 25.77,8.51,.272),1.4,shell,.128,'t')
    form(p,'Cover return',(game,half-2.17,-6.12),(23.82 if not sw2 else 25.77,4.91,1.77),[1.9,1.9,.5,.5],shell,.361,'b')
    caption(p,'GAME CARD',(game,half+.283,-1.48),1.64,text,'t',pi)
    jack=31.78 if lite else 51.09 if sw2 else 46.39
    split_cut(jack,half,-.45,(4.01,4.01,6.59),2,'t')
    torus(p,'Headphone rim',(jack,half,-.45),2.34,.387,'rail','t')
    rail(p,'Audio jack',(jack,half-2.69,-.45),1.94,.73,'cavity','t')
    if sw2:
        for x in [-82.78,-43.16,23.53,27.06]:
            rail(p,'Sensor aperture',(x,half,-.58),.683,.172,'glass','t')
    if lite:
        bc.append(slot(p,(0,-42.9,-6.21),(8.64,20.26,3.39),.97,'b'))
        form(p,'USB return',(0,-38.84,-4.88),(8.42,11.48,.94),.97,shell,.39,'b')
        form(p,'microSD seam',(73.1,-half,-2.96),(17.84,6.61,.111),1.57,'edge',.043,'d')
        form(p,'microSD cover',(73.1,-half-.09,-2.96),(17.46,6.21,.255),1.43,shell,.106,'d')
        form(p,'Cover lip',(73.1,-half+3.41,-6.22),(17.45,6.54,1.62),1.52,shell,.497,'b')
        caption(p,'microSD',(73.1,-half-.256,-2.05),1.56,text,'d',pi)
        form(p,'Serial label recess',(-41.61,-half,.07),(35.47,4.08,.108),.42,'edge',.046,'d')
    elif sw2:
        for k in [-1,1]:
            split_cut(k*w/2,0,0,(8.99,108.12,9.82),4.39,'r')
    else:
        for k in [-1,1]:
            split_cut(k*w/2,1.43,0,(8.97,102.02,6.34),.94,'r')
    carve(p,back,bc)
    carve(p,front,fc)
    carve(p,seam,sc)
    if oled:
        for shell in [front,back]:
            carve(p,shell,[slot(p,(k*w/2,half-.66,0),(15.87,6.42,5.66),.81,'r') for k in [-1,1]])
def build():
    p=node('Handheld',at=(0,-.47,0),**({} if lite else {'part':'body'}))
    w,h=(208,89.83) if lite else (175.52,100.89) if oled else (201.22,115.22)
    r=22.6 if lite else 1.16
    face='gold' if gold else 'turquoise' if lite else 'face'
    texture=paint('Hyrule') if gold else None
    rear=paint('Hylian crest' if gold else 'Turquoise' if lite else 'Ripple' if oled else 'Anniversary')
    seam=form(p,'Housing seam',(0,0,3.1 if lite else .0),(w-.46 if lite else w-10.03,h-.39,.43),r,'edge',.148,sub=14)
    front=form(p,'Display frame',(0,0,4.803 if lite else 3.238),(w,h,3.325 if lite else 6.456),r,face,(.208,1.79 if lite else .88),sub=18,n=7,face=texture)
    back=form(p,'Rear chassis',(0,0,-2.003 if lite else -3.484),(w,h,9.894 if lite else 6.932),r,face if lite else 'graphite',(.273,4.88 if lite else 3.37),'b',18,10,rear)
    mechanical(p,front,back,seam,w,h)
    display(p)
    if lite:
        for left in [True,False]:
            d=-1 if left else 1
            front_controls(p,left)
            shoulders(p,left,w/2,h/2,r)
            for y in [-25.3,25.21]:screw(p,(d*99.02,y,-6.96),1.19)
    else:
        add_support(p,back,w,h)
        for left in [True,False]:
            body_socket(p,left,w/2)
            assemble(left)
    return p
