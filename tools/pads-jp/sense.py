"""DualSense series. Face controls, pivoting adaptive triggers, Sony utility strip
and the offset curved touch surface use local part coordinates throughout."""
from formwork import *

# keycoat, centre yoke, face key, legend, stick elastomer and shoulders
colours={
    'gold':('f0e4d9','a6a6a4','f5ece4','c59743','969795','a3a39f'),
    'black':('f0e4d9','a4a4a1','f6ebe3','292928','949592','a3a39f'),
    '30':('aaabb0','6f7179','57585e','e8e7e8','505156','55555b'),
    'midnight':('25232a','111016','232127','dad9df','1b1a21','1d1c21'),
    'joyful':('eeeff3','cfcfd5','f2f2f7','296ebf','dddde6','e4e3ea'),
    'wilds':('b21431','232329','92112a','f3bcad','24242b','212226'),
    'teal':('109199','133f4c','1b4954','60dae6','1b4251','163849'),
    'indigo':('3b35ba','312648','43316d','88a9f5','3e3256','3c2e58'),
    'pearl':('efeefa','cfcfdf','dfdfea','7580a0','deddea','dfdfed')}
def swatches():return colours[sku.split('-')[-1]]
border=[(32.8,51.2),(33.3,44.6),(31.4,35.9),(30.1,29.4),(29.35,22.3),(30.22,17.97),(33.04,13.5),(38.91,6.1),(45.02,-3.51),(50.06,-13.45),(55.65,-26.18),(60.8,-40.22),(64.49,-49.31),(66.8,-51.26),(67.97,-54)]
def base_mats():
    body,inner,key,mark,grip,bumper=swatches()
    material('Yoke',inner,.22 if edge else .423,.12)
    material('Housing',body,.427,.085)
    material('Stick base',grip,.373,.14)
    material('Rubber • cap',grip,.66,.018,normal=.64)
    # Use the stick's native island, once, for the diamond texture.
    s=mats['Rubber • cap'].node_tree.nodes.get('Mapping')
    if s:s.inputs['Scale'].default_value=(1.,1.,1.)
    material('Bumper',bumper,.235 if wilds else .441,.054)
    material('Button enamel',key,.145,.145)
    material('Button shoulder',grip,.265,.27)
    material('Print',mark,.308,.36 if sku.endswith('gold') else .015)
    material('PS central','3a3b45' if wilds or edge or chroma and not sku.endswith('pearl') else 'acada9',.29,.28)
    material('Trim mark','bbb9be' if wilds or edge or ps30 or chroma and not sku.endswith('pearl') else '56555b',.44)
    material('Pale trim','696a6c' if wilds or edge or chroma and not sku.endswith('pearl') else '99999a',.48)
    material('Mute bar','33343a',.277,.21)
def track(p):
    path=sample([(0,51.58),(13,51.3),(23.92,50.65),(29.44,49.87),(31.14,49.11),(31.82,47.86),(31.48,44.55),(29.96,36.4),(27.7,25.65),(26.6,22.3),(24.34,19.36),(21.0,17.92),(16.7,17.39),(0,17.32)],.64)
    path=np.concatenate([path,path[-2:0:-1]*[-1.,1.]])
    path=path[::-1]
    def panel(parent,title,m,scale,z0,z1,full=False):
        n=len(path)
        centre=[0.,34.9]
        def top(x,y):
            return 19.18-.00071*x*x-.00217*max(0,y-26)**2-.26*math.exp((y-48)/2.12)
        pts=[];uv=[]
        for factor,dz in [(scale-.019,z0),(scale,z0+.34),(scale,z1-.87),(scale-.002,z1-.49),(scale-.009,z1-.16),(scale-.025,z1-.02),(scale-.047,z1)]+[(scale*(1-i/17),z1) for i in range(1,17)]:
            for x,y in (path-centre)*factor+centre:
                pts.append((x,y-34.9,top(x,y)+dz-17.98))
                uv.append(project(x,y))
        faces=bridge(n,len(pts)//n)+[tuple(reversed(range(n))),tuple(range(len(pts)-n,len(pts)))]
        return mesh(parent,title,(0,0,0),pts,faces,m,uv,True)
    frame=node('Light guide',p,(0,34.9,17.98))
    panel(frame,'Control bed','LED bezel',1.054,-8.15,-.09)
    led=panel(frame,'Edge light','RGB • bar',1.041,-7.01,.43)
    led['action']='rgb'
    panel(frame,'Gasket','Baffle',1.007,-5.73,.546)
    pad=press(p,'Touchpad',(0,34.9,17.98),'0,0,-0.00062')
    panel(pad,'Touch-sensitive cap','Face',1.,-7.34,1.413,True)
    for i in range(-2,3):
        lamp=form(p,'Player lamp',(i*2.17,15.956,19.1),(1.2,.29,.23),.13,'RGB • player' if i==0 else 'Rim',.05)
        if i==0:lamp['action']='rgb'
def symbol(p,label,mark):
    if label=='Circle':torus(p,'Circle',(0,0,2.918),3.04,.274,mark,n=61,segments=8)
    elif label=='Cross':
        for d in [-1,1]:form(p,'Cross',(0,0,2.916),(6.96,.58,.115),.13,mark,.03,spun('f',d*pi/4),3)
    else:
        path=[(0,3.6),(-3.28,-2.25),(3.28,-2.25)] if label=='Triangle' else [(-2.65,-2.65),(2.65,-2.65),(2.65,2.65),(-2.65,2.65)]
        for (x,y),(u,v) in zip(path,path[1:]+path[:1]):
            form(p,'Shape • '+label,((x+u)/2,(y+v)/2,2.91),(math.hypot(x-u,y-v)+.49,.574,.116),.09,mark,.028,spun('f',atan2(v-y,u-x)),3,2)
def facebuttons(p):
    for name,x,y,ink in [('Triangle',49.69,34.08,'44c2ac'),('Square',37.93,22.39,'c584b6'),('Circle',61.44,22.39,'e75365'),('Cross',49.69,10.61,'75a6ec')]:
        z=face(x,y)+.23
        axis=orient(x,y)
        rail(p,'Key collar',(x,y,z-.59),5.38,1.63,'Bore',axis,.14,49)
        rail(p,'Clear edge',(x,y,z+.262),5.14,.25,'Button shoulder',axis,.053,47)
        q=press(p,name,(x,y,z),'0,0,-0.00128')
        q.rotation_euler=(Matrix.Rotation(pi/2,3,'X')@axis@Matrix.Rotation(-pi/2,3,'X')).to_euler()
        lathe(q,'Lens • '+name,(0,0,0),[(4.58,-1.67),(4.97,-1.48),(5.01,1.88),(4.96,2.19),(4.73,2.55),(4.48,2.73),(4.12,2.866),(3.58,2.88)],'Button enamel',n=56)
        torus(q,'Optical edge',(0,0,2.246),4.895,.097,'Button shoulder',n=56)
        symbol(q,name,ink if ps30 else 'Print')
    c=(-49.66,22.39)
    shape=sample([(0,1.99),(1.66,3.12),(3.97,5.7),(4.34,7.11),(4.43,10.98),(4.1,11.99),(2.94,12.66),(0,12.83),(-2.94,12.66),(-4.1,11.99),(-4.43,10.98),(-4.34,7.11),(-3.97,5.7),(-1.66,3.12)],.78,True)
    for i,name in enumerate(['Up','Left','Down','Right']):
        a=pi/2*i
        ax=spun('f',a)
        x,y=c[0]-8.11*sin(a),c[1]+8.11*cos(a)
        z=face(x,y)+.23
        pts=[(u,v-8.11) for u,v in shape]
        outline(p,'Directional recess',(x,y,z-1.43),[(u*1.113,v*1.127) for u,v in pts],3.37,'Button shoulder' if yotei or astro or sku.endswith('pearl') else 'Baffle',ax,.17)
        q=press(p,name,(x,y,z),'0,0,-0.00128')
        outline(q,'D-pad raised cap',(0,0,.24),pts,4.28,'Button enamel',ax,.93)
        outline(q,'Triangular mark',(0,0,2.419),[(-1.19,.973),(0,2.13),(1.19,.973)],.097,'Print',ax,.03)
    for side,title in [(-1,'Create'),(1,'Options')]:
        x,y=side*37.4,39.85
        axis=spun('f',-.206*side)
        z=face(x,y)+.136
        form(p,'Utility recess',(x,y,z-1.26),(4.01,7.72,3.55),2.,'Baffle',.2,axis)
        w=press(p,title,(x,y,z),'0,0,-0.00084')
        form(w,'Utility button',(0,0,.12),(3.52,7.13,3.72),1.75,'Button enamel' if edge or chroma else 'Housing',.62,axis)
        for j in [-1,0,1]:
            xy=(x+1.09*j,y+5.29) if side<0 else (x+.53,y+5.39+j*.632)
            xx,yy=xy
            ax=spun(orient(xx,yy),-j*.49 if side<0 else 0)
            form(p,'Utility mark',(xx,yy,face(xx,yy)+.285),(.281,1.262,.13) if side<0 else (2.12,.239,.13),.071,'Trim mark',.032,ax,3,2)
def central(p):
    for y,count in [(12.22,5),(9.66,4)]:
        for i in range(count):
            x=(i-(count-1)/2)*2.895
            z=face(x,y)+.166
            lathe(p,'Acoustic bore',(x,y,z),[(.929,-.416),(.929,.015),(.816,.047),(.73,.017),(.68,.013)],'cavity',n=26)
    ps=press(p,'PS',(0,2.03,18.35))
    logo=[[(12,1),(28,5),(34,9),(35,16),(34,21),(31,23),(26,22),(26,11),(24,9),(23,9),(23,40),(12,36)],[(0,26),(12,22),(12,26),(4,29),(4,30),(12,29),(12,34),(7,34),(0,32),(-2,30),(-2,28)],[(23,26),(33,22),(43,22),(47,23),(51,26),(51,29),(48,31),(23,40),(23,35),(43,28),(43,27),(37,27),(23,31)]]
    for k,path in enumerate(logo):
        pts=[((x-24)*.2,(20-y)*.2) for x,y in path]
        for thickness,offset,col in [(1.117,.17,'Bore'),(1.,.93,('e6261b','edac08','0088ba')[k] if ps30 else 'PS central')]:
            outline(ps,'PS moulding',(0,0,offset),[(x*thickness,y*thickness) for x,y in pts],1.12,col,'f',.144)
    if ps30:
        outline(ps,'Multicolour band',(0,0,1.516),[(.012,-1.122),(1.453,-.64),(1.381,-1.013),(.014,-1.421)],.043,'1cb485','f',.008)
    mute=press(p,'Mute',(0,-7.96,18.17))
    form(p,'Mute recess',(0,-7.96,18.09),(8.42,2.32,1.24),1.151,'Bore',.22)
    form(mute,'Microphone mute',(0,0,.35),(7.63,1.68,2.01),.827,'Mute bar',.29)
    form(mute,'Indicator',(0,0,1.36),(5.98,.19,.071),.085,'metal',.026)
    form(p,'Mic icon',(0,-11.39,face(0,-11.39)+.23),(.67,1.251,.134),.327,'Trim mark',.047)
    form(p,'Cancel stroke',(0,-11.48,face(0,-11.48)+.28),(.157,2.34,.16),.077,'Trim mark',.047,spun('f',.71))
    form(p,'Mic port',(0,-14.71,face(0,-14.71)+.214),(2.34,.562,.32),.277,'Rim',.081,orient(0,-14.71))
def shoulder(p):
    for s,h in [(-1,'L'),(1,'R')]:
        x=s*49.28
        form(p,'Articulated housing',(x,40.81,-8.9),(23.6,34.42,12.26),[9.35,9.35,8.79,8.79],'Housing',5.21,'t',13,7)
        form(p,'Trigger surround',(x,45.55,-8.13),(22.42,34.27,3.05),[9,9,8,8],'Baffle',1.28,'t',12)
        q=press(p,h+'1',(x,44.88,2.09),'0,-0.00141,0')
        form(q,'Shoulder switch',(0,4.72,0),(22.3,18.12,6.69),[2.08,2.08,8.63,8.63],'Bumper',2.99,'t',14,7)
        caption(q,h+'1',(-s*6.09,8.112,-2.53),2.26,'Trim mark','t',0)
        q=node(h+'2',p,(x,44.91,-6.66),action='press',label=h+'2',turn='1,0,0,-0.227')
        # Rearward taper and finger hook along the trigger travel.
        shape=sample([(-10.96,.26),(-10.64,11.21),(-8.73,17.67),(-6.92,20.82),(-3.96,23.64),(0,24.77),(3.96,23.64),(6.92,20.82),(8.73,17.67),(10.64,11.21),(10.96,.26),(10.27,-.17),(0,-.49),(-10.27,-.17)],.896,True)
        profile=[(.875,-7.21),(.975,-5.85),(1.,-3.74),(1.,1.97),(.99,3.84),(.957,4.94),(.886,5.26),(.75,5.37),(.49,5.52),(.26,5.59),(.07,5.64)]
        pts=[]
        for factor,height in profile:
            for u,v in shape[::-1]:
                t=(v-12)*factor+12
                pts.append((u*factor,height+.0172*(t-12)**2,-t))
        n=len(shape);faces=bridge(n,len(profile))+[tuple(reversed(range(n))),tuple(range(len(pts)-n,len(pts)))]
        mesh(q,'Adaptive trigger',(0,0,0),pts,faces,'Bumper',smooth=True)
        caption(q,h+'2',(-s*5.17,5.991,-7.28),2.35,'Trim mark',oriental('t')@Matrix.Rotation(-.156,3,'X'),0)
def hardware(p):
    usbc(p,(0,48.41,-.81))
    caption(p,'SONY',(0,50.24,-5.14),2.59,'Pale trim','t',pi)
    audio(p,(0,-15.825,1.24))
    for s in [-1,1]:
        form(p,'Charge moulding',(s*7.11,-15.97,1.4),(6.21,3.8,1.39),1.61,'Baffle',.42,'d')
        for j in [-1,1]:rail(p,'Docking contact',(s*7.11+j*1.12,-16.726,1.4),.752,.214,'Contact finish','d',.069,25)
    if ps30:caption(p,'PlayStation 30th Anniversary',(0,30.31,face(0,30.31,True)-.32),1.52,'brightmark','b')
    for i,(title,y,size) in enumerate([('Sony Interactive Entertainment Inc.',3.83,1.03),('SONY',.64,1.57)]):
        caption(p,title,(0,y,face(0,y,True)-.274),size,'Pale trim','b')
    rx,ry=(0,8.44) if edge else (-10.64,.59)
    rail(p,'Reset pinhole',(rx,ry,face(rx,ry,True)-.208),.79,.2,'cavity','b',.055)
    form(p,'Rear microphone',(0,-5.68,face(0,-5.68,True)-.21),(2.18,.893,.23),.447,'cavity',.081,'b')

def edge_controls(p):
    """Midnight Black model, set up with half-dome back buttons and standard caps."""
    material('Edge paddle','414044',.243,.69)
    for s,h in [(-1,'L'),(1,'R')]:
        # Hair-trigger stops, with the detents marked full/medium/short.
        x=s*29.77
        z=face(x,34.74,True)-.43
        axis=orient(x,34.74,True)
        form(p,'Stop track',(x,34.74,z+.82),(5.84,15.28,2.77),2.85,'Bore',.76,axis)
        q=press(p,h+'2 stop',(x,34.34,z-.618),'0,-0.00314,0')
        form(q,'Stop lever',(0,0,0),(2.1,4.75,2.142),1.029,'graphite',.65,axis)
        for i,t in enumerate([.65,1.48,2.97]):
            u,v=x-s*(3.76+t/2),31.42+i*3.42
            form(p,'Position mark',(u,v,face(u,v,True)-.223),(t,.64,.211),.32,'ink',.04,orient(u,v,True),5,3)
        a=sample([(0.,23.79),(15.83,23.01),(26.46,22.15),(34,19.65),(40.15,14.7),(45.6,5.35),(51.69,-7.63),(59.34,-28.45),(63.21,-47.32),(63.89,-51.2)],.61)
        seam(p,[(x*s,y) for x,y in a],.488,'LED bezel',True)
        # Back buttons slope in opposite directions. Centre is the socket pivot.
        xc=s*24.41
        at=(xc,7.42,face(xc,7.42,True)-.23)
        rail(p,'Paddle socket',at,4.56,.971,'Bore','b',.22)
        q=node(h+'B',p,at,action='press',label=h+'B',turn=f'0,1,0,{s*.155}')
        rail(q,'Button spindle',(0,0,-2.58),2.68,6.21,'Chrome','b',.463,31)
        axis=spun('b',s*-.867)@Matrix.Rotation(.481,3,'X')
        form(q,'Half-dome',(0,0,-6.26),(17.23,5.41,4.52),2.703,'Edge paddle',2.1,axis,13,8)
        caption(p,h+'B',(xc,-.22,face(xc,-.22,True)-.374),1.99,'Pale trim','b')
        # Forward Fn keys emerge below each stick module.
        q=press(p,'Fn '+h,(s*25.5,-15.66,12.05),'0,0.00146,0')
        form(q,'Function',(0,0,0),(11.54,6.56,6.27),[1.33,1.33,2.73,2.73],'Bumper',1.311)
        for i in range(8):
            form(q,'Fn rib',(0,-2.15+i*.536,3.13),(8.87+i*.17,.217,.274),.104,'graphite',.085,'f',3,2)
        caption(q,'Fn',(0,-3.38,.04),1.52,'silver','d')
    form(p,'RELEASE slot',(0,-9.06,face(0,-9.06,True)-.44),(8.51,3.53,1.313),1.74,'Bore',.44,'b')
    q=press(p,'RELEASE',(-.93,-9.06,face(0,-9.06,True)-1.21),'0.00186,0,0')
    form(q,'RELEASE slider',(0,0,0),(4.05,2.073,1.57),1.01,'graphite',.38,'b')
    caption(p,'RELEASE',(0,-11.63,face(0,-11.63,True)-.311),1.05,'ink','b')
def build():
    base_mats()
    p=node('DualSense Edge' if edge else 'DualSense')
    shell(p)
    for s,h in [(-1,'L'),(1,'R')]:
        marks=[(s*x,y) for x,y in border if y<=44.6 and y>-51.]
        seam(p,marks,.103)
        joystick(p,h,s*25.495,.46,'Yoke','Stick base','Rubber • cap')
    track(p)
    facebuttons(p)
    central(p)
    shoulder(p)
    hardware(p)
    if edge:edge_controls(p)
