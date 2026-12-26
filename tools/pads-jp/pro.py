"""Nintendo Switch and Nintendo Switch 2 Pro Controllers. All dimensions in mm.
The separate yoke, trigger shapes, side switches, sockets, split lines, ABXY
pitch, left stick location and grip panels differ between the two families."""
from formwork import *
from coatings import start,sat,trim,finish,read,sampleplate,blur
second_edge=[(56.85,39.22),(58.97,32.21),(60.17,23.4),(59.85,15.62),(58.35,8.61),(54.77,.41),(48.12,-9.71),(42.98,-15.25),(38.53,-17.19),(33.3,-17.92),(0,-18.04)]
first_edge=[(67.52,19.86),(62.75,12.56),(55.13,1.31),(45.62,-11.16),(39.57,-18.94),(36.79,-22.42)]
lower_edge=[(67.5,17.4),(65.41,14.19),(60.2,11.13),(49.36,7.88),(42.3,4.84),(38.95,.68),(36.73,-6.94),(36.11,-22.61)]
sticks=[(-40.16,20.79),(18.04,-.55)] if second else [(-41.97,20.96),(19.99,0.)]
dpad=(-21.56,-.22) if second else (-23.53,0.)
facekey=(38.39,20.77) if second else (40.23,21.01)
pm=(17.87,32.31) if second else (18.83,32.62)
utility=(8.98,20.75) if second else (10.79,21.04)

def controls(f):
    x,y=f.X,f.Y
    mask=(abs(abs(x)-pm[0])<3.59)&(abs(y-pm[1])<3.54)
    mask|=(abs(abs(x)-utility[0])<3.26)&(abs(y-utility[1])<3.29)
    for u,v in sticks:mask|=f.circle(u,v,10.51)
    for i in range(4):
        a=i*pi/2
        mask|=f.circle(facekey[0]+12.04*cos(a),facekey[1]+10.39*sin(a),5.99)
    dx,dy=abs(x-dpad[0]),abs(y-dpad[1])
    mask|=((dx<4.08)&(dy<11.82))|((dy<4.08)&(dx<11.82))
    if second:mask|=(abs(x)<3.09)&(abs(y+11.68)<3.195)
    return ~mask
def second_ink():
    base=('27282c',.448,.046)
    if zelda:
        f=start('n21',6.35,599.84,337.55,base)
        b=start('n24',(6.132,6.03),599.83,301.02,base)
    elif requiem:
        base=('323233',.483,.16)
        f=start('n31',6.379,600.,336.51,base)
        b=start('n34',(6.16,6.03),600.,300.61,base)
    else:
        f=start('n11',13.47,999.95,999.51,base)
        b=start('n16',(13.56,13.41),1000.,927.,base)
    x,y=f.X,f.Y
    border=trim(f,sample(second_edge,.34))
    frame=(border<-.058)&(y>-17.91)&(y<48.96)
    contour=(y<39.1)*sat((.16-abs(border))/.123)
    front=frame&controls(f)
    if zelda:
        # The triangular metallic pigment and the black-on-black cage are
        # separated by local chroma. Crest, gold perimeter and stripes stay in
        # the same UV coordinates as the official front view n21.
        k=f.r-f.b
        goldmask=sat((k-8)/46)*sat((f.g-f.b-7)/31)*front
        f.ink(frame,'202126',.425,.125)
        f.ink(frame*sat((f.g-29)/67)*sat((26-abs(k))/21)*front*(y<12.82),'414145',.52,.146)
        f.ink(goldmask,'d4a652',.333,.49)
        f.ink(sat((k-83)/36)*goldmask,'ecc570',.273,.52)
        f.ink(sat((x-2)/29)*(~frame),'24503e',.364,.385)
        f.ink(sat((x-30)/34)*(~frame),'285340',.38,.383)
        b.ink(sat((4-x)/26),'25533d',.363,.354)
        b.ink(sat((-x-29)/35),'315d45',.376,.372)
        # The rear crest includes a pixel sword, 8-bit hero and two Nintendo logos.
        g=b.g*.66+b.r*.34
        lower=b.box(-22.7,-12.92,20.61,-8.95)
        imprint=b.box(-30.48,-1.57,26.29,18.24)
        bias=np.interp(b.u,[400,433,466,500,533,566,600,633,666,700,733,766,800],[51,57,58,58,55,50,44,41,40,40,40,40,38])
        mark=sat((bias-g-6.7)/11.7)
        b.ink(mark*imprint,'090e0d',.438,.072)
        b.ink(sat((44.5-g)/8.53)*lower,'0e1511',.446,.087)
        grain=5.51
    elif requiem:
        # Newspaper, Raccoon Police Department and the Biohazard masthead.
        # Correct the top hot spot and low-edge light falloff prior to masking.
        threshold=np.interp(y,[-18,-12,0,17,28,34,39,43,47,49],[52,61,76,103,119,132,154,196,133,107]).astype('f')
        threshold-=sat((abs(x)-46)/14)*11.75
        photo=sat((f.g-threshold*.32)/(threshold*.61))
        f.ink(frame,'535052',.364,.27)
        f.ink(front,'1e1d21',.424,.12)
        f.ink(front*photo,'939092',.33,.367)
        f.ink(front*photo*sat((11-y)/31),'545156',.429,.24)
        for u,v in sticks:
            f.ink(f.circle(u,v,10.22),'393739',.43,.23)
        b.ink(sat((28-b.g)/17)*b.box(-17.02,3.74,17.06,12.9),'111114',.471,.03)
        grain=4.62
    else:
        f.ink(frame,'2c2f33',.463,.041)
        correction=np.interp(f.v,[394,430,478,527,572,638],[103,86,75,68,61,51])
        f.ink(sat((correction-f.g)/26)*f.box(-10.43,25.87,10.19,44.93),'0e1013',.433,.012)
        # Back placement calibrated on n16 (2000-square transparent field).
        b.ink(sat((24-b.g)/16)*b.box(-17.01,3.7,17.21,12.84),'111215',.495,.014)
        grain=1.
    f.ink(contour,'141518',.53,.005)
    finish(f,'Face',-.47*contour,grain)
    finish(b,'Back',None,grain)

def first_ink():
    base=('46494d',.411,.11)
    if splatoon:
        f=start('n50',7.54,574.84,398.24,base)
        b=start('n50',(7.48,7.26),574.7,1511.25,base)
        tint=['434aa8','d9ec42']
    elif totk:
        f=start('nt1',6.344,599.8,337.58,base)
        b=start('nt3',(6.25,6.041),599.9,282.12,base)
        tint=['36383e','eeeef1']
    else:
        f=start('n40',5.794,439.93,305.82,base)
        b=start(None,1.,1.,1.,base)
        tint=['efeeec','efeeec']
    x,y=f.X,f.Y
    boundary=trim(f,sample(first_edge,.37))
    mask=(boundary<0)|(y>19.86)
    keep=controls(f)&mask&(y<47.14)
    frame=abs(x)<15.3
    if splatoon:
        # Preserve the many separate low-contrast graphic layers. Fit the
        # correction by vertical reference values instead of baking reflections.
        level=np.interp(y,[-23,-14,-1,8,18,28,34,39,44,48],[56,59,69,72,80,94,107,124,156,155]).astype('f')-sat((abs(x)-48)/15)*17.6
        f.ink(keep*sat((level-f.g-2.4)/15),'37383e',.42,.08)
        f.ink(keep*sat((level*.66-f.g)/(level*.29)),'18191c',.47,.046)
        f.ink(keep*sat((f.g-level-1.62)/24),'55565d',.415,.127)
        b.ink(sat((63.-b.g)/15.75)*b.box(-51.8,-16.38,51.9,20.01),'35363a',.434,.11)
        b.ink(sat((48.96-b.g)/13.619)*b.box(-51.32,-16.51,51.11,20.31),'1c1e22',.439,.037)
    elif totk:
        neutral=np.interp(y,[-22,-12,1,15,20,32,38,45,48],[49,57,63,67,69,102,120,151,145])-sat((abs(x)-37)/19)*16
        keep&=y>-18.25
        f.ink(keep*sat((neutral-f.g-1)/26),'23252b',.422,.15)
        detail=f.circle(19.99,0,30.731)&keep
        f.ink(detail,'1d1f22',.375,.168)
        f.ink(detail*sat((f.g-37)/32),'404046',.408,.145)
        f.ink(keep*sat((f.r-f.b-4)/17)*sat((f.r-67)/36),'daba75',.311,.442)
        f.ink(keep*sat((f.r-f.b-11)/19)*sat((f.r-135)/61),'eed293',.317,.46)
        f.ink(keep*sat((f.g-159)/44)*sat((f.b-147)/52)*(x>16),'e7dbbc',.345,.257)
        b.ink(sat((63-b.g)/22)*b.box(-13.63,-6.46,13.89,14.53),'242629',.475,.074)
        b.ink(sat((53-b.g)/16)*b.box(-31.1,-19.7,31.6,-13.92),'2a2c2f',.46,.082)
        for c in [-1,1]:
            corr=b.box(c*21-6,-7.5,c*21+6,17.25)
            b.ink(sat((66-b.g)/19)*corr,'3f4144',.459,.138)
    else:
        # A secondary real-unit close-up supplies rear positioning for this
        # edition. Remove non-uniform illumination before transferring the stamp.
        crop=sampleplate(read('shx9'),582.2+5.264*x,260.22-5.62*(y-11.17))[:,:,1]
        light=crop.copy()
        for _ in range(19):light=blur(light)
        b.ink(sat((light-crop-1.3)/8.43)*b.box(-15.62,7.36,15.7,14.95),'212329',.426,.098)
        mid=np.interp(y,[-23,0,20,38,47],[62,76,93,131,158]).astype('f')
        f.ink(keep*sat((mid-f.g-7)/28),'373a40',.456,.137)
        f.ink(keep*sat((f.g-mid-20)/44)*sat((y+18.7)/.52),'eeeef0',.356,.21)
        f.ink(keep*sat((mid*.72-f.g)/22)*f.box(-11.5,25.7,11.5,45.36),'121316',.467,.017)
    for side,g in [(1,f),(-1,b)]:
        d=boundary if side==1 else trim(g,sample(lower_edge,.46))
        edge_y=19.86 if side==1 else 17.44
        zone=(d>0)&(y<edge_y)|(y<-22)
        g.ink(zone&(x*side<0),tint[0],.584,.036)
        g.ink(zone&(x*side>=0),tint[1],.547,.034)
        crease=sat((.23-abs(d))/.185)*(y<edge_y)*(y>-22.55)
        g.ink(crease,'111318',.54,.015)
        # Staggered micro-dimples of the first-generation grip.
        u=x*.69;v=y*.674
        radial=np.hypot((u+.5*(np.floor(v)%2))%1-.5,v%1-.5)
        h=zone*sat((.139-radial)/.093)*.62
        finish(g,'Face' if side==1 else 'Back',h-.64*crease,.41)

def bake_ns():
    if second:second_ink()
    else:first_ink()

def base_mats():
    shell='d7bc6e' if zelda else '424248' if requiem else 'd4d7da' if second else '36383c'
    material('Shoulder',shell,.353 if second else .404,.42 if zelda else .142)
    material('Shoulder legend','73562f' if zelda else '1b191c' if not second or requiem else '989ca1',.43,.158)
    material('Shoulder housing',shell if second else '191a1c',.337 if second else .237,.343 if zelda else .132)
    material('Key top','424448',.407,.064)
    material('Key skirt','1b1c1f',.354,.09)
    material('Glyph','cacbcf' if not zelda else 'bbb9b4',.45,.15)
    material('Matte print','13161a',.49,.046)
    material('Analogue L','265837' if zelda else 'b7b9b9' if second and not requiem else '2a2c31',.398,.25 if zelda else .064)
    material('Analogue R','c0a654' if zelda else 'b7b9b9' if second and not requiem else '2a2c31',.381,.36 if zelda else .064)
    material('Analogue well','242629' if not second else '313236',.432,.097)
    mats['Stick elastomer'].node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=linear('37383c')
    material('Cross key','393b40',.457,.063)
    material('Recessed side switch','37373b',.466,.037)
    material('Bar','858890',.319,.199)
    material('Screw port','242632',.63,.021)
def smoke(p,top,bottom):
    # A low-opacity, clear-coated smoke skin sits over the dark substrate.
    # Leave the patterned grips and the edge fillet as solid mouldings.
    film=material('Smoked PC','818690',.257,.11,alpha=.084)
    shade=film.node_tree.nodes.get('Principled BSDF')
    shade.inputs['Coat Weight'].default_value=.31
    shade.inputs['Coat Roughness'].default_value=.21
    for obj,rear in [(top,False),(bottom,True)]:
        line=sample(lower_edge if rear else first_edge,.35)
        xyzs=[(v.co.x*1000,v.co.z*1000,-1000*v.co.y+(-.245 if rear else .245)) for v in obj.data.vertices]
        x,y,z=np.transpose(xyzs)
        a=np.abs(x)-np.interp(y,line[::-1,1],line[::-1,0])
        ok=((a<-.417)|(y>line[0,1]+.33))&(y<-1+max(v[1] for v in contour))&(y>-21.282)&((z<-7.41) if rear else (z>7.63))
        faces=[tuple(v.vertices) for v in obj.data.polygons if all(ok[q] for q in v.vertices)]
        selected=sorted(set(i for v in faces for i in v))
        remap={k:i for i,k in enumerate(selected)}
        mesh(p,'Smoke • rear skin' if rear else 'Smoke • front skin',(0,0,0),[xyzs[i] for i in selected],[tuple(remap[k] for k in t) for t in faces],film,smooth=True)
def cross(p):
    x,y=dpad
    z=face(x,y)+.36
    pts=[(-4.27,12.17),(4.27,12.17),(4.27,4.27),(12.17,4.27),(12.17,-4.27),(4.27,-4.27),(4.27,-12.17),(-4.27,-12.17),(-4.27,-4.27),(-12.17,-4.27),(-12.17,4.27),(-4.27,4.27)]
    outline(p,'Rocker • recess',(x,y,z-.84),pts,2.47,'cavity',edge=.72)
    outline(p,'Rocker • pivot',(x,y,z-.859),[(a*.943,b*.943) for a,b in pts],2.84,'Key skirt',edge=.562)
    for j,label in enumerate(['Up','Left','Down','Right']):
        a=j*pi/2
        axis=spun('f',a)
        q=node('D-pad '+label,p,(x,y,z),label=label,action='press',turn=f'{cos(a):.2f},{sin(a):.2f},0,-0.114')
        # Individual picking regions blend into a single flush cross at zero travel.
        shape=[(.0,.0),(3.58,3.58),(3.582,10.38),(3.46,10.82),(3.16,11.04),(2.84,11.14),(-2.84,11.14),(-3.16,11.04),(-3.46,10.82),(-3.582,10.38),(-3.58,3.58)]
        pts=[]
        for inset,h in [(0,-.41),(0,1.58),(.072,1.941),(.22,2.102),(.488,2.185),(.735,2.23)]:
            for vx,vy in shape:
                u=vx*(1-inset/3.58)
                v=vy if vy<1 else vy-inset
                pts.append(axis@Vector((u,v,h+.328*(vy/11.14)**2)))
        n=len(shape)
        faces=bridge(n,len(pts)//n)+[tuple(reversed(range(n))),tuple(range(len(pts)-n,len(pts)))]
        obj=mesh(q,'Direction rocker',(0,0,0),pts,faces,'Cross key',smooth=True)
        obj.data.polygons[-1].use_smooth=False
        obj.data.polygons[-2].use_smooth=False
        outline(q,'Direction',(0,0,2.49),[(0,8.217),(-.879,6.798),(.879,6.798)],.059,'Glyph',axis,.027)
def front_keys(p):
    x,y=facekey
    for j,label in enumerate(['A','X','Y','B']):
        a=j*pi/2
        xx=x+11.97*cos(a);yy=y+10.43*sin(a)
        axis=orient(xx,yy)
        z=face(xx,yy)+.274
        rail(p,'Key • undercut',(xx,yy,z-1.437),6.216,3.588,'cavity',axis,.211,54)
        q=press(p,label,(xx,yy,z),'0,0,-0.00138')
        q.rotation_euler=(Matrix.Rotation(pi/2,3,'X')@axis@Matrix.Rotation(-pi/2,3,'X')).to_euler()
        lathe(q,'Button barrel',(0,0,0),[(5.32,-2.22),(5.82,-1.86),(5.81,2.201),(5.72,2.634),(5.46,2.837)],'Key skirt',n=49)
        lathe(q,'Button crown',(0,0,0),[(5.735,2.21),(5.71,2.554),(5.59,2.731),(5.36,2.936),(4.99,3.024),(4.62,3.056),(3.11,3.08)],'Key top',n=49)
        caption(q,label,(0,0,3.124),3.778,'Glyph')
    cross(p)
    for side in [-1,1]:
        x=pm[0]*side;y=pm[1]
        z=face(x,y)+.36
        rail(p,'PM seat',(x,y,z-1.02),3.637,2.961,'cavity',edge=.185)
        q=press(p,'+' if side>0 else '−',(x,y,z))
        rail(q,'Select key',(0,0,.22),3.174,2.852,'Key top',edge=.442,n=48)
        for i in range(2 if side>0 else 1):
            form(q,'Select mark',(0,0,1.686),(3.48,.678,.104),.093,'Matte print',.041,spun('f',i*pi/2),3,2)
        x=utility[0]*side;y=utility[1];z=face(x,y)+.376
        if side>0:
            rail(p,'HOME ring',(x,y,z-1.014),4.514 if second else 4.62,2.926,'Key skirt',edge=.227,n=49)
            led=torus(p,'Notification',(x,y,z+.443),4.124,.197,'RGB • home',n=56)
            led['action']='rgb'
            q=press(p,'HOME',(x,y,z))
            rail(q,'HOME key',(0,0,.23),3.712,2.914,'Key top',edge=.392,n=47)
            outline(q,'Home symbol',(0,0,1.717),[(-2.25,.21),(0,2.033),(2.25,.21),(1.64,.21),(1.64,-1.565),(-1.64,-1.565),(-1.64,.21)],.074,'Matte print',edge=.02)
            form(q,'Home symbol • inset',(0,-.317,1.773),(1.443,1.261,.066),.087,'Key top',.03,'f',3)
        else:
            form(p,'Capture • recess',(x,y,z-.94),(6.71,6.71,2.717),1.073,'cavity',.137)
            q=press(p,'Capture',(x,y,z))
            form(q,'Capture key',(0,0,.237),(5.918,5.918,2.945),.812,'Key top',.373)
            rail(q,'Camera',(0,0,1.724),2.149,.087,'Key skirt',edge=.027,n=37)
            rail(q,'Camera • centre',(0,0,1.785),1.991,.086,'graphite',edge=.022,n=37)
    if second:
        y=-11.72
        z=face(0,y)+.255
        form(p,'Chat recess',(0,y,z-.682),(6.77,6.77,2.113),1.07,'cavity',.191)
        q=press(p,'C',(0,y,z))
        form(q,'Chat key',(0,0,.151),(5.905,5.905,2.94),.832,'Key top',.343)
        caption(q,'C',(0,0,1.656),3.48,'Matte print')
def shoulders(p):
    # The back edge of the Pro Controller is a USB fascia between two nested,
    # curved trigger wings. Axes local to each button point towards the top.
    face_shape=sample([(-33,-13.54),(-31.45,2.48),(-26.,10.59),(-21.1,13.46),(0,13.88),(21.1,13.46),(26.,10.59),(31.45,2.48),(33,-13.54),(16,-14.4),(0,-14.53),(-16,-14.4)],1,True)
    outline(p,'USB fascia',(0,47.75,-.35),face_shape.tolist(),5.145,'Shoulder housing','t',.814)
    usbc(p,(0,48.691,-.153))
    for side in [-1,1]:
        x=side*11.1
        rail(p,'Sync seat' if side>0 else 'Charge indicator',(x,50.214,-.15),2.043 if side>0 else .754,.46,'Baffle' if side>0 else 'Bar','t',.091)
        if side>0:
            q=press(p,'SYNC',(x,50.265,-.15),'0,-0.00074,0')
            rail(q,'Pairing switch',(0,0,0),1.679,1.608,'Shoulder','t',.282)
    for i in range(4):
        x=(i-1.5)*4.014
        pos=(x,50.36,7.48) if second else (x,-21.97,1.24)
        ax='t' if second else 'd'
        form(p,'Channel window',pos,(1.663,1.624,1.063),.354,'Baffle',.124,ax,4)
        lamp=form(p,'Player channel',shift(pos,(0,0,.54),ax),(1.292,1.221,.147),.26,'RGB • channel' if i==0 else 'Bar',.057,ax,4,2)
        if i==0:lamp['action']='rgb'
    if second:audio(p,(0,-21.44,.81))
    for s,h in [(-1,'L'),(1,'R')]:
        shiftx=0 if second else 1.18
        # Curved inset under the wings, so the gap shows the top rail.
        base=[(20.58,-13.47),(39.1,-12.54),(50.5,-10.14),(56.84,-5.89),(57.,1.74),(54.02,8.714),(49.17,12.62),(38.2,14.84),(28.61,13.66),(20.12,-1.6)]
        path=sample(base,.888,True)
        if s<0:path=path[::-1]
        pts=[];shape=[(.924,-9.86),(.99,-7.77),(1.,-2.15),(.996,-.41),(.963,.12),(.83,.19),(.52,.22),(.21,.24)]
        for f,hgt in shape:
            for a,b in (path-[40,0])*f+[40,0]:
                pts.append((s*(a+shiftx),48.51-.01279*(a-34)**2+hgt,-b))
        n=len(path)
        mesh(p,'Shoulder infill',(0,0,0),pts,bridge(n,len(shape))+[tuple(reversed(range(n))),tuple(range(len(pts)-n,len(pts)))],'Shoulder housing',smooth=True)
        # XY coordinates below use local X outwards and local Y towards the rear.
        bumper=[(20.64,-13.99),(42.55,-12.78),(51.93,-10.75),(56.7,-8.13),(57.84,-5.14),(56.39,-4.03),(47.8,-3.25),(29.48,-2.88),(25.53,-3.45),(23.78,-6.24)]
        trigger=[(28.95,1.63),(30.29,.59),(43.01,-.01),(53.29,-.83),(57.43,-1.51),(57.57,.13),(55.38,7.65),(52.24,12.77),(47.91,14.97),(39.29,16.5),(35.86,16.2),(33.81,13.36)]
        if not second:
            bumper=[(22.38,-13.17),(42.81,-12.61),(53.79,-10.68),(57.54,-8.45),(57.23,-5.05),(53.22,-3.22),(41.59,-2.53),(27.31,-2.32)]
            trigger=[(30.68,.51),(32.23,-.17),(51.24,-.96),(57.55,-1.48),(58.08,.73),(56.58,6.92),(54.21,11.68),(48.14,14.67),(38.87,15.56),(34.02,14.91)]
        for n,profile in enumerate([bumper,trigger]):
            outline_pts=sample(profile,.806,True)
            centre=np.mean(outline_pts,axis=0)
            if s<0:outline_pts=outline_pts[::-1]
            label=('Z' if n else '')+h
            loc=(s*(40+shiftx),46.73,1.24 if n else 0.)
            if n:q=node(label,p,loc,action='press',turn='1,0,0,-0.131',label=label)
            else:q=press(p,label,loc,'0,-0.00163,0')
            pts=[];seq=[(.91,-7.28),(.978,-6.17),(1.,-5.57),(1.,-.24),(.997,.64),(.987,1.172),(.956,1.828),(.918,2.215),(.867,2.4),(.73,2.532),(.47,2.577),(.18,2.593),(.055,2.594)]
            for scale,rise in seq:
                for u,v in (outline_pts-centre)*scale+centre:
                    base=3.12-.01194*(u-34.12)**2
                    if n:base+=.31-.0188*(v-8.81)**2
                    pts.append((s*(u-40),base+rise,-v-(1.24 if n else 0)))
            ct=len(outline_pts)
            faces=bridge(ct,len(seq))+[tuple(reversed(range(ct))),tuple(range(len(pts)-ct,len(pts)))]
            mesh(q,'Wing • '+label,(0,0,0),pts,faces,'Shoulder',smooth=True)
            # Printed/etched marks follow the crown tangent.
            base=3.12-.01194*(40.-34.12)**2
            if n:base+=.31-.0188*(5.45-8.81)**2
            angle=math.atan(-.02388*s*(40.-34.12))
            ax=Matrix.Rotation(angle,3,'Z')@oriental('t')@Matrix.Rotation(.117 if n else 0.,3,'X')
            caption(q,label,(0,base+2.71,-6.69 if n else 7.05),3.274 if n else 3.612,'Shoulder legend',ax,0)
def rear_keys(p):
    # Mirrored GL/GR follow the inner return of the grips.
    template=[(35.33,-16.56),(36.11,-11.78),(38.13,-8.1),(42.69,-3.98),(45.16,-3.14),(47.29,-4.72),(50.58,-13.57),(50.54,-16.91),(48.74,-19.36),(43.62,-22.63),(41.03,-24.35),(39.77,-24.16),(38.49,-21.27)]
    points=sample(template,.75,True)
    for s,name in [(-1,'GL'),(1,'GR')]:
        x,y=43.25*s,-13.66
        z=face(x,y,True)
        q=node(name,p,(x,y,z),action='press',turn=f'0,1,0,{s*.11}',label=name)
        for outline_only in [True,False]:
            path=points if s>0 else points[::-1]
            seq=[(1.01,-2.25),(1.028,.153),(.994,.373),(.45,.43),(.13,.428)] if outline_only else [(.938,-2.52),(.954,.47),(.925,.76),(.865,1.05),(.65,1.27),(.47,1.391),(.25,1.43),(.08,1.43)]
            allpts=np.concatenate([(path-[43.25,y])*r+[43.25,y] for r,h in seq])
            fields=shellfields(*allpts.T)[1]
            positions=[]
            n=len(path)
            for i,((a,b),field) in enumerate(zip(allpts,fields)):
                positions.append((s*a-x,b-y,field-z-.158-seq[i//n][1]))
            faces=bridge(n,len(seq))+[tuple(reversed(range(n))),tuple(range(len(positions)-n,len(positions)))]
            mesh(p if outline_only else q,'Rear button recess' if outline_only else name+' • switch',(x,y,z) if outline_only else (0,0,0),positions,faces,'Bore' if outline_only else 'Recessed side switch',smooth=True)
        caption(q,name,(0,0,-1.74),2.446,'Matte print',orient(x,y,True),-s*.729)

def build():
    base_mats()
    root=node('Nintendo Switch 2 Pro' if second else 'Nintendo Switch Pro')
    body=shell(root)
    if not second:smoke(root,*body)
    for i,(s,side) in enumerate([(-1,'L'),(1,'R')]):
        if second:seam(root,[(x*s,y) for x,y in second_edge],.114)
        else:
            seam(root,[(x*s,y) for x,y in first_edge[:-1]],.129)
            seam(root,[(x*s,y) for x,y in lower_edge[:-1]],.122,back=True)
            screw(root,(s*63.7,-52.34,-12.39),1.523,'d',True)
        joystick(root,side,*sticks[i],'Analogue well','Analogue '+side)
    front_keys(root)
    shoulders(root)
    if second:rear_keys(root)
