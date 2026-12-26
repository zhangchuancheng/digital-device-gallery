"""Over-ear headphones, local cup frame U right, V up, W outward."""
from mill import *
import bake
import numpy as np
from math import pi,cos,sin,sqrt,radians,exp,atan2
FRAME='00 • Headband'
RAILS='01 • Sliders & hinges'
SHELL='02 • Acoustic enclosures'
PADS='03 • Cushions & linings'
MARK='04 • Trim'
def sat(t):return min(1,max(t,0))
def ease(t):
    t=sat(t)
    return t*t*(3-2*t)
def translate(v):
    return tuple(float(u) for u in v)
def art(img,name,centre,radius,angle,w,h):
    cx,cy=centre;rx,ry=radius
    cs=cos(radians(angle));sn=sin(radians(angle))
    corners=[(cx+sx*rx*cs-sy*ry*sn,cy+sx*rx*sn+sy*ry*cs) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    return bake.rectified(img,corners,w,h)
def swatches():
    rng=np.random.default_rng(167)
    y,x=np.mgrid[:512,:512].astype(float)*np.pi*2/512
    speckle=rng.normal(0,.41,x.shape)
    grain=sum(np.sin(i[0]*x+i[1]*y+i[2])*.16 for i in rng.integers(-27,28,size=(23,3)))
    bake.normap(grain+.3*speckle,path/'leather-normal.png',.65)
    weave=(np.cos(x*62+y*40)*np.cos(x*4-y*17)+.78*np.cos(y*42-x*36))
    bake.normap(weave,path/'lining-normal.png',.42)
    if mom:
        img=bake.read(b,'side' if n==7 else 'profile')
        logo=art(img,'emblem',((653.6,396.3) if n==7 else (979,595.5)),((30.2,22.1) if n==7 else (45.1,33.4)),0,224,164)
        bake.save(logo,path/'emblem.png')
        cloth=art(img,'cloth',((652,242) if n==7 else (977,336)),((57,72) if n==7 else (87,114)),0,224,332)
        grey=cloth.mean(axis=-1)
        grain=(grey-grey.mean())/(grey.std()+.006)
        # Mirror the swatch as four quadrants to make a repeating weave without edge seams.
        def mirror(a):return np.block([[a,a[:,::-1]],[a[::-1],a[::-1,::-1]]])
        seed=mirror(grain)
        tint=bake.hsv('b5a99b' if n==7 else '333335')
        bake.normap(seed,path/'twill-normal.png',.26)
        bake.save(tint[None,None,:]*np.clip(1+.12*seed[:,:,None],.6,1.5),path/'twill.png')
    if n==9:
        stamp=art(bake.read(b,'hero'),'logo',(1352,1026),(60.31,11.53),-84,324,62)
        ink=bake.normal((stamp[:,:,0]-stamp[:,:,2]-.032)*7.3)
        bake.save(bake.hsv('32312d')+ink[:,:,None]*(bake.hsv('ead69b')-bake.hsv('32312d')),path/'emblem.png')
    if n==10:
        photo=bake.read(b,'photo4')
        for side,cx in [('L',1040),('R',2209)]:
            source=art(photo,'mark',(cx,1244),(252,406),0,338,464)
            white=bake.normal((source[:,:,1]-.27)*3.88)
            base=bake.hsv('3c1324')
            bake.save(base+white[:,:,None]*(bake.hsv('ebbbcc')-base),path/(side+'-lining.png'))
        # Photo 3 establishes the size. The glare-free mark on the matching carrying case supplies the mask.
        stamp=art(bake.read(b,'photo5'),'logo',(1700.6,1240),(240.24,31.96),0,493,67)
        ink=bake.normal((stamp[:,:,1]-.225)*4.1)
        bake.save(np.broadcast_to(bake.hsv('ce7897'),stamp.shape),path/'emblem-alpha.png',ink)
    if n==8:
        flat=bake.read(b,'flat')
        exterior=bake.read(b,'profile')
        tag=art(exterior,'mark',(969,1342),(234,294),11.75,636,796)
        year=art(flat,'anniversary',(525,1351),(211.5,282),-14,584,766)
        for name,img in [('Bond',tag),('Eighty',year)]:
            # Preserve the yellow and black printing. Remove lighting from the underlying graphite.
            chroma=img[:,:,0]-img[:,:,2]
            code=bake.normal((chroma-.25)*4.9)
            gray=img.mean(axis=-1)
            base=np.where((gray<.21)[:,:,None],img,img*.6+.154)
            bake.save(base[:,:,0:3]+code[:,:,None]*(bake.hsv('ffca08')-base),path/(name+'.png'))
        artR=art(flat,'internal',(1370,1341),(195,249),37.5,432,560)
        k=bake.normal((artR[:,:,0]-artR[:,:,2]-.23)*3.2)
        bake.save(bake.hsv('101012')+k[:,:,None]*bake.hsv('e8b600'),path/'Right.png')

def textile(name,file,rough=.7,metal=0,ink='ffffff'):
    m=material(name,ink,rough,metal,texture=file)
    for t in m.node_tree.nodes:
        if t.type=='TEX_IMAGE':t.extension='REPEAT'
    return m
def palette():
    i=n-7
    shell=['ebe7de','676464','383734','632136'][i]
    pad=['93867c','222124','2a2927','6f213b'][i]
    body=['b4a99c','2d2c2d','393835','772643'][i]
    rail=['ebe8e2','575554','343330','73243e'][i]
    inner=['a99c90','ffca07','292826','7d2747'][i]
    edge=['aca49c','272626','161719','3b172b'][i]
    class P:
        case=material('Driver housing',shell,.562 if n==9 else .38,.1 if n==9 else .09 if n==7 else .28,coat=0 if n==9 else .08)
        rim=material('Chamfer • rim',shell,.247,.53)
        shade=material('Parting line',edge,.5)
        dark=material('Vent','100e11',.61)
        lining=material('Acoustic mesh','1d1c20' if n!=10 else '4e1629',.912)
        leather=material('Earpads • soft grain',pad,.64 if n==9 else .56)
        seam=material('Stitch • welt',edge,.63)
        thread=material('Stitch • thread',pad,.71)
        band=material('Underside cushion',inner,.63)
        slider=material('Slider',rail,.5 if n==9 else .326,.23 if n==9 else .42 if n!=7 else .1)
        metal=material('Slider • machined',rail,.25,.71)
        steel=material('Stainless','9d9997',.24,.83)
        head=textile('Woven arch','twill.png') if mom else material('Arch • leather',body,.658 if n==9 else .52)
        logo=material('Inlaid badge','c8c5ba',.25,.41,alpha=.997 if n==10 else 1,texture='emblem-alpha.png' if n==10 else 'emblem.png')
        ink=material('Screen printing',['77716a','efb610','b7b5b1','e8b7c6'][i],.43,.12)
    relief(P.head,'twill-normal.png' if mom else 'leather-normal.png',.85 if mom else .52)
    relief(P.lining,'lining-normal.png',.74)
    relief(P.band,'leather-normal.png',.26)
    relief(P.leather,'leather-normal.png',.48)
    return P

def rotate_mesh(q,mat,origin):
    out=[]
    for x,y,z in q.v:
        v=mat@Vector((x,z,-y))+Vector(origin)*S
        out.append((v.x,-v.z,v.y))
    q.v=out
    return q
def hollow(q,levels,m,seg=112,twist=0,offset=(0,0),shape=1,uv_scale=None,pleat=0,cap=True):
    # Sweep rings (depth, width radius, height radius) around an oriented oval.
    prev=None
    for i,(d,a,b0) in enumerate(levels):
        pts=[];uv=[]
        for j in range(seg+1):
            t=2*pi*j/seg
            def power(u):return (1 if u>0 else -1)*abs(u)**shape
            fold=pleat*(.61*sin(t*19+.1*i)+.51*cos(t*39)+.41*sin(t*63-.22*i))*(.46+.31*cos(i*.65))
            x=(a+fold)*power(cos(t));y=(b0+fold)*power(sin(t))
            u=x*cos(twist)-y*sin(twist)+offset[0];v=x*sin(twist)+y*cos(twist)+offset[1]
            pts.append((u,v,d))
            if uv_scale:uv.append((j/seg*uv_scale,(i/(len(levels)-1))*2))
        ids=q.loop(pts,uv or None)
        if prev:
            mat=m[i-1] if isinstance(m,list) else m
            for j in range(1,len(ids)):q.face([prev[j-1],prev[j],ids[j],ids[j-1]],mat,True)
        elif cap:q.face(ids[:-1][::-1],m[0] if isinstance(m,list) else m)
        prev=ids
    if cap:q.face(prev[:-1],mat)
def plate(q,at,rx,ry,d,m,twist=0,shape=1,uvscale=1,curve=0,seg=100,mirror=False):
    prev=None
    for i in range(0,14):
        t=(.002+i/13*.998)
        pts=[];uv=[]
        for j in range(seg):
            a=2*pi*j/seg
            x=cos(a);y=sin(a)
            x=(1 if x>0 else -1)*abs(x)**shape*t;y=(1 if y>0 else -1)*abs(y)**shape*t
            u=x*rx*cos(twist)-y*ry*sin(twist);v=x*rx*sin(twist)+y*ry*cos(twist)
            pts.append((at[0]+u,at[1]+v,d+curve*(1-t*t)))
            uv.append((.5+x*.5*uvscale*(-1 if mirror else 1),.5+y*.5*uvscale))
        ids=q.loop(pts,uv)
        if prev:q.skin(ids,prev,m)
        else:q.face(ids,m)
        prev=ids
def stroke(q,points,r,m,steps=6,cap=True):
    frames=[]
    axis=None
    for j,xyz in enumerate(points):
        point=Vector(xyz)
        d=(Vector(points[min(j+1,len(points)-1)])-Vector(points[max(0,j-1)])).normalized()
        if axis is None:axis=Y.copy() if abs(d.y)<.91 else X.copy()
        axis=(axis-d*d.dot(axis)).normalized()
        b0=d.cross(axis)
        frames.append([tuple(point+axis*x+b0*y) for x,y in disc(r,steps)])
    q.sweep(frames,m,cap,cap)

def crown():
    # True curved cross-section: visible woven outer strap and separately padded underside.
    width,radius,y0,front=[(77.1,82.1,18.2,30.61),(77.1,82.1,18.2,30.61),(83.65,75,26,28.9),(90.2,85.6,12.5,30.6)][n-7]
    span=pi*.5
    for padded in [False,True]:
        q=Mill()
        prev=None
        m=p.band if padded else p.head
        for j in range(157):
            a=(j/156*2-1)*span
            compression=ease((abs(a)/span-.88)/.12)
            if mom:
                thickness=(10.66-1.94*exp(-a*a/.02)-5.4*compression) if padded else 4.48
                mid=-(3.91+thickness*.5) if padded else -thickness*.5
            else:
                thickness=((7.01-3*compression) if n==9 else (16.3-7.4*compression)) if padded else (7.2 if n==9 else 6.84)
                mid=-((6.89 if n==9 else 6.36)+thickness*.5) if padded else -thickness*.5
            w=front-(2.4 if padded else 0)-3.2*compression
            if n==9:w-=8.26*ease(abs(a)/span)
            core=Vector((width*sin(a),y0+radius*cos(a),0))
            outward=Vector((sin(a),cos(a),0));cross=Vector((0,0,1))
            pts=[];uv=[]
            for x,z in outline(thickness,w,min(thickness*.497,6.78),7,5):
                tip=ease((abs(a)/span-.884)/.116)
                rounding=(2.2 if mom else 2.8)*tip*(z*2/w)**4
                pts.append(tuple(core+outward*(mid+x)+cross*z+Vector((0,rounding,0))))
                uv.append((z/22,(a*width+mid+x)/30))
            ids=q.loop(pts,uv)
            if prev:q.skin(prev,ids,m)
            else:
                c=q.loop([tuple(core+outward*mid)],[(0,a*width/30)])[0]
                for k in range(len(ids)):q.face([c,ids[k],ids[k-1]],m)
            prev=ids
        c=q.loop([tuple(core+outward*mid)],[(0,a*width/30)])[0]
        for k in range(len(prev)):q.face([c,prev[k-1],prev[k]],m)
        if mom and not padded:
            for s in [-1,1]:
                # Vertical orientation, legible on each side without mirroring.
                art=[]
                for i in range(13):
                    y0a=6.01+i*7.73/12
                    a=pi/2-y0a/radius
                    coords=[(s*(width*sin(a)+.167),y0+radius*cos(a),-s*z) for z in [-5.42,5.42]]
                    art.append(q.loop(coords,[(0,i/12),(1,i/12)]))
                    if i:q.face([*art[-2],*art[-1][::-1]],p.logo,True)
        q.finish('Underside • memory foam' if padded else 'Crown • outer band',FRAME)

def basis(s,tilt):
    ax=Vector((0,0,-s))
    ay=Vector((s*sin(tilt),cos(tilt),0))
    az=Vector((s*cos(tilt),-sin(tilt),0))
    return Matrix((ax,ay,az)).transposed()
def cushion(q,s,rx,ry,depth,w,twist,shape):
    # Continuous cup opening, foam, leather folds and two lines of thread.
    levels=[(-depth*.94,rx-3,ry-3),(-depth*.868,rx-1.56,ry-1.6),(-depth*.71,rx-.62,ry-.67),
        (-depth*.52,rx-.16,ry-.22),(-depth*.37,rx,ry),(-depth*.13,rx-.1,ry-.15),(-.56,rx-.81,ry-.8),(0,rx-1.6,ry-1.6),
        (0,rx-13.85,ry-14.9),(-1,rx-14.8,ry-15.7),(-depth*.63,rx-14.54,ry-15.89),
        (-depth*.834,rx-14.8,ry-15.7),(-depth*.937,rx-13.49,ry-14.9),(-depth*.984,rx-11.8,ry-12.3),
        (-depth,rx-8.71,ry-9.01),(-depth*.992,rx-5.92,ry-6.41),(-depth*.94,rx-3,ry-3)]
    hollow(q,[(d+w,r,t) for d,r,t in levels],p.leather,184,twist,shape=shape,uv_scale=9,pleat=.53,cap=False)
    def cord(t,delta,axis):
        x=cos(t);y=sin(t)
        x=(1 if x>0 else -1)*abs(x)**shape*(rx+delta)
        y=(1 if y>0 else -1)*abs(y)**shape*(ry+delta)
        return (x*cos(twist)-y*sin(twist),x*sin(twist)+y*cos(twist),axis)
    stroke(q,[cord(t,-.18,w-depth*.2) for t in np.linspace(0,2*pi,156)],.248,p.seam,7,False)
    for j in range(97):
        t=j*pi*2/97
        stroke(q,[cord(t+.04*k,-.065,w-depth*.2-.52) for k in [0,.5,1]],.102,p.thread,4,False)
    # Facing into the ear, so flip X in the local coordinates when applying the artwork.
    discq=Mill()
    silk=p.lining
    if n==10:
        silk=material('Cushion • '+('L' if s>0 else 'R'),'4e1629',.82,texture=('L' if s>0 else 'R')+'-lining.png')
        relief(silk,'lining-normal.png',.57)
    if n==8 and s<0:
        silk=material('80th • interior R','121113',.86,texture='Right.png')
        relief(silk,'lining-normal.png',.54)
    plate(discq,(0,0),rx-11.63,ry-12.83,-w+.34,silk,twist=-twist,shape=shape,uvscale=.906 if n in [8,10] else 2.5)
    if n==8 and s>0:
        typeface(discq,('L' if s>0 else 'R'),(0,2.4,-w+.66),18.34 if n==10 else 13.45,p.ink,spin=-twist,font='segoeuib.ttf')
        if n==8:typeface(discq,'SENNHEISER',(1.8,-5.41,-w+.71),3.56,p.ink,spin=-twist,font='segoeuib.ttf',width=28.5)
    rotate_mesh(discq,Matrix.Rotation(pi,3,'Y'),(0,0,0))
    return discq

def port(q,theta,x,y,z,w,h,m,tilt=0,slot=False):
    # Rounded slotted opening normal to the wall of the enclosure.
    rz=Matrix.Rotation(theta,3,'Z')@Matrix.Rotation(pi*.5+tilt,3,'X')
    q.block((x,y,z),(w,h,.63),m,h/2,.14,5,rot=rz)
    if slot:
        dx,dy=sin(theta),-cos(theta)
        q.block((x+dx*.31,y+dy*.31,z),(w-.76,h-.76,.41),p.dark,h*.5,.14,6,rot=rz)
        q.block((x+dx*.52,y+dy*.52,z),(w-3.55,.77,.25),p.metal,.28,.06,4,rot=rz)

def momentum(s):
    side='L' if s>0 else 'R'
    frame=basis(s,radians(22.18))
    twist=-s*radians(10.77)
    centre=Vector((s*55.41,-48.3,0))
    pin=centre+frame@Vector((0,50.82,1.84))
    root=hinge('Band slider • '+side,pin,'extend',side,move=(0,-.023,0),group=RAILS)
    spine=Mill()
    cross=[]
    # Offset pivot and sloping support neck entering the padded headband.
    for dx,dy,a,b0 in [(0,-.97,9.7,11.97),(0,1.34,9.87,12.31),(-.63,3.15,8.22,12.46),(-2.94,6.45,6.61,12.4),(-4.31,10.91,6.17,12.24),(-4.72,13.83,5.82,12.13),(-5.11,18,5.79,12.03),(-6.23,42.4,4.82,11.23)]:
        cross.append([(s*dx+x,dy,-z) for x,z in outline(a,b0,min(a*.48,3.21),7)])
    spine.sweep(cross,p.slider)
    for j in range(3):
        spine.turned((-s*(7.58-j*.16),15.6-j*2.72,1.67),[(-.61,1.08),(.39,.99),(.58,.78)],p.metal,axis='X' if s<0 else '-X',segments=14)
    spine.finish('Socket • '+side,RAILS,parent=root)
    v=frame@Y
    joint=hinge('Swivel • '+side,(0,0,0),'swivel',side,parent=root,turn=(*translate(v),pi/2),group=RAILS)
    def emit(q,name,group=SHELL):
        rotate_mesh(q,frame,centre-pin)
        return q.finish(name+' • '+side,group,parent=joint)
    q=Mill()
    hollow(q,[(-4.71,33.45,39.99),(-4.46,34.12,40.4),(-3.89,34.33,40.49),(-2.76,34.39,40.51),
              (.29,34.59,40.68),(6.18,34.53,40.46),(8.63,33.94,39.78),(11.92,32.33,38.36),
              (15.74,30.09,36.34),(17.97,28.68,34.32),(19.12,27.67,33.07),(19.62,26.46,32.18)],
              [p.shade,p.rim,p.case,p.case,p.case,p.case,p.case,p.case,p.case,p.rim,p.case],128,twist)
    hollow(q,[(19.61,26.56,32.06),(19.91,26.06,31.78),(19.95,25.62,31.35),(20.1,25.51,31.22)],[p.rim,p.shade,p.case],112,twist)
    m=p.case
    if n==8:
        m=material('Anniversary • '+side,'747072',.39,.16,texture='Bond.png' if s>0 else 'Eighty.png')
    plate(q,(0,0),25.47,31.24,20.13,m,twist=twist,curve=.49)
    # Capsule-shaped noise reduction holes on the rim and body.
    for t in [0,pi]:
        k=t+twist
        q.block((-sin(k)*31.56,cos(k)*31.56,19.99),(2.54,.66,.26),p.shade,.29,.081,4,rot=Matrix.Rotation(k,3,'Z'))
    def hole(theta,z,w,h,m,slot=False,offset=-.14):
        x=34.45*sin(theta);y=-40.49*cos(theta)
        a=theta+twist
        port(q,a,x*cos(twist)-y*sin(twist)+offset*sin(a),x*sin(twist)+y*cos(twist)-offset*cos(a),z,w,h,m,slot=slot)
    hole(-s*.59,2.54,3.56,1.71,p.shade,offset=.04)
    if s<0:
        hole(-.32,2.78,2.84,2.78,p.dark,offset=.11)
        hole(-.02,2.78,9.1,3.41,p.metal,True,.04)
        hole(.34,2.6,1.23,1.23,p.dark,offset=.11)
        for k in range(5):hole(.48+k*.067,2.67,.78,.78,p.dark,offset=.05)
        hole(1.05,2.01,11.2,3.56,p.shade,offset=.1)
        a=1.05+twist
        u,v=34.45*sin(1.05),-40.49*cos(1.05)
        pos=Vector((u*cos(twist)-v*sin(twist)+sin(a)*.83,u*sin(twist)+v*cos(twist)-cos(a)*.83,2.01))
        movable=Mill()
        movable.block((0,0,0),(10.3,2.86,1.71),p.slider,1.43,.44,6,rot=Matrix.Rotation(a,3,'Z')@Matrix.Rotation(pi*.5,3,'X'))
        rotate_mesh(movable,frame,(0,0,0))
        key=movable.finish('Power • multifunction',SHELL,frame@pos+centre-pin,parent=joint)
        action(key,'press','Power',translate(frame@Vector((-sin(a)*.00068,cos(a)*.00068,0))))
    emit(q,'Housing')
    arm=Mill()
    loops=[]
    # The yoke follows the ear's rake, but its pivot is in the plane of the headband.
    for angle in np.linspace(-1.688,1.687,83):
        u=37.12*sin(angle);v=43.69*cos(angle)
        a=angle-twist
        radius=5.28-1.38*abs(sin(angle))**3
        loops.append([(u*cos(twist)-v*sin(twist)+sin(a)*x,u*sin(twist)+v*cos(twist)+cos(a)*x,z+2.32)
                      for x,z in outline(3.89,radius*2,1.65,4)])
    arm.sweep(loops,p.slider)
    for k in [-1,1]:
        u=k*35.8*cos(twist);v=k*35.8*sin(twist)
        arm.turned((u,v,2.26),[(-2.92,3.51),(.32,3.44),(.92,3.29)],p.metal,'X' if k>0 else '-X',32)
    arm.turned((0,44.12,1.84),[(-2.18,6.18),(1.68,5.22),(2,4.81),(3.76,4.74),(6.69,4.95),(6.79,4.56)], [p.slider,p.metal,p.slider,p.slider,p.shade],'Y',40)
    emit(arm,'Articulated yoke',RAILS)
    pad=Mill()
    liner=cushion(pad,s,34.44,40.97,18.96,-4.54,twist,.946)
    emit(pad,'Pad • sewn',PADS)
    emit(liner,'Dust screen',PADS)

def build(index,board):
    global b,n,p,path,mom
    n=index;b=board;mom=n<=8
    path=b.path/'textures'
    swatches()
    p=palette()
    crown()
    for s in [-1,1]:
        if mom:momentum(s)
        else:folding(s)
    if mom:
        # Align the vertical span to the published folded-flat dimension.
        for o in bpy.context.scene.objects:
            o.location.z*=1.049
            if o.type=='MESH':
                o.data.transform(Matrix.Diagonal((1.,1.,1.049,1.)))

def folding(s):
    side='L' if s>0 else 'R'
    sony=n==9
    frame=basis(s,radians(11.78 if sony else 26.71))
    twist=-s*radians(15.03 if sony else 5.91)
    pin=Vector((s*(77.31 if sony else 82.82),8.93 if sony else -10.31,0))
    local=Vector((0,57.36,13.8) if sony else (0,49.52,11.8))
    centre=pin-frame@local
    root=hinge('Slider • '+side,pin,'extend',side,move=(0,-.025 if sony else -.021,0),group=RAILS)
    q=Mill()
    # Sliding section stays inside the headband at the hard stops.
    if sony:
        q.turned((0,0,0),[(-1.21,5.03),(.12,5.75),(1.31,5.89),(2.4,5.89),(2.82,5.54),(15.71,5.45),(16.1,5.46),(16.4,4.42)], [p.slider,p.shade,p.metal,p.slider,p.slider,p.metal,p.slider],'Y',52)
        q.block((-s*.3,27.61,0),(4.55,8.77,28.6),p.metal,2.18,.46,5,rot=Matrix.Rotation(-pi/2,3,'X'))
        q.block((-s*2.21,27.42,0),(.71,7.59,27.64),p.slider,.3,.21,3,rot=Matrix.Rotation(-pi/2,3,'X'))
        for k in range(6):
            q.block((-s*2.64,18.12+3.91*k,0),(.33,.54,3.73),p.shade,.14,.08,2)
        liner=Mill()
        liner.turned(pin+Vector((0,16.41,0)),[(-.55,7.08),(-.35,7.57),(2.55,7.62),(3.61,7.35)],p.slider,'Y',52)
        liner.finish('Slider stop • '+side,RAILS)
    else:
        q.block((0,10.82,0),(7.94,17.3,23.99),p.slider,3.84,.54,7,rot=Matrix.Rotation(-pi/2,3,'X'))
        q.block((-s*.87,32.98,0),(5.41,12.6,24.65),p.metal,2.7,.46,5,rot=Matrix.Rotation(-pi/2,3,'X'))
    q.turned((0,0,0),[(-5.75,2.81),(-5.61,3.14),(5.61,3.14),(5.75,2.81)],p.shade,segments=36)
    q.finish('Hinge receiver • '+side,RAILS,parent=root)
    pivot=root
    if s>0:
        pivot=hinge('Fold • '+side,(0,0,0),'fold',side,parent=root,turn=(0,0,1,radians(-91.3 if sony else -64.1)),group=RAILS)
    else:
        pivot=link(bpy.data.objects.new('Fixed axis • '+side,None),RAILS,root)
        pivot.empty_display_size=.004
    v=frame@Y
    # Both cups lie flat with their touch surfaces together on the same side.
    joint=hinge('Swivel • '+side,(0,0,0),'swivel',side,parent=pivot,turn=(*translate(v),-s*pi/2),group=RAILS)
    def emit(q,name,group=SHELL):
        rotate_mesh(q,frame,centre-pin)
        return q.finish(name+' • '+side,group,parent=joint)
    q=Mill()
    controls=[]
    def radial(t,rx,ry,d,w,h,m,slot=False,push=None,off=0):
        x=rx*sin(t);y=-ry*cos(t)
        a=t+twist
        pos=Vector((x*cos(twist)-y*sin(twist)+off*sin(a),x*sin(twist)+y*cos(twist)-off*cos(a),d))
        if not push:
            port(q,a,*pos,w,h,m,slot=slot)
            return
        port(q,a,*pos,w+.8,h+.87,p.dark)
        key=Mill()
        key.block((0,0,0),(w,h,1.54),m,h*.49,.28,7,rot=Matrix.Rotation(a,3,'Z')@Matrix.Rotation(pi*.5,3,'X'))
        if push=='Power' and sony:
            centreline=[(u*cos(a)+1.07*sin(a),u*sin(a)-1.07*cos(a),k) for u,k in [(1.57*sin(f),1.57*cos(f)) for f in np.linspace(.57,pi*2-.57,22)]]
            stroke(key,centreline,.154,p.dark,5)
            stroke(key,[(1.04*sin(a),-1.04*cos(a),.42),(1.04*sin(a),-1.04*cos(a),1.94)],.16,p.dark,5)
        rotate_mesh(key,frame,(0,0,0))
        dir0=Vector((sin(a),-cos(a),0))
        button=key.finish('Switch • '+push,SHELL,frame@(pos+dir0*.68)+centre-pin,parent=joint)
        action(button,'press',push,translate(frame@(-dir0*.00056)))
    def micpattern(t0,z,rx,ry):
        for j in range(5):
            for k in range(2):radial(t0+(j-2)*.035,rx,ry,z+1.39*k,.79,.79,p.dark,off=.04)
    if sony:
        rx,ry=39.93,49.22
        hollow(q,[(-2.52,39,48.48),(-2.12,39.84,49.18),(-1.76,40.21,49.48),(-1.31,40.26,49.56),(-1.05,40.28,49.59),
                  (2,40.29,49.63),(4.41,40.17,49.39),(7.46,39.87,49.05),(9.83,39.28,48.21),
                  (13.41,38.1,45.7),(16.37,36.56,43.16),(19.87,34.45,39.47),
                  (22.95,32.26,35.37),(25,30.3,32.24),(26.73,28.6,29.61),
                  (27.62,27.56,27.99),(27.97,27.1,27.13)],
                  [p.shade,p.shade,p.rim]+[p.case]*13,128,twist)
        hollow(q,[(27.93,27.01,27.12),(28.18,26.56,26.6),(28.22,26.22,26.27)], [p.shade,p.rim])
        plate(q,(0,0),26.26,26.26,28.29,material('Capacitive • satin','494844',.59,.09),curve=.27)
        if s>0:
            radial(-.352,40.18,49.4,5.1,6.67,6.67,p.slider,push='Power')
            radial(.069,40.18,49.4,5.22,8.9,1.95,p.slider,push='NC/AMB')
            radial(-.711,40.18,49.37,5.42,4.95,4.95,p.metal)
            radial(-.711,40.18,49.37,5.42,3.74,3.74,p.dark,off=.38)
            radial(-.18,40.18,49.37,5.24,.86,.86,p.dark,off=.13)
            # Text follows the edge of the NC/AMB switch.
            k=.293+twist
            t=Mill()
            typeface(t,'NC/AMB',(0,0,0),2.24,p.ink,width=7.01)
            rotate_mesh(t,Matrix.Rotation(k,3,'Z')@Matrix.Rotation(pi*.5,3,'X'),(40.42*sin(.293)*cos(twist)+49.59*cos(.293)*sin(twist),40.42*sin(.293)*sin(twist)-49.59*cos(.293)*cos(twist),5.18))
            emit(t,'NC/AMB • engraving',MARK)
        else:radial(.32,40.18,49.48,5.36,9.43,3.91,p.metal,True,off=.16)
        for t in [-2.38,-1.82,-1.03,.66,1.48,2.42]:
            radial(t,40.22,49.43,5.47,5.66,1.06,p.dark,off=.01)
            radial(t,40.22,49.43,5.47,4.85,.57,p.slider,off=.26)
        emit(q,'Acoustic enclosure')
        neck=Mill()
        neck.turned(local, [(-23.55,4.67),(-23.34,5.26),(-22.66,5.61),(-2.91,5.68),(-2.35,5.43),(-1.92,5.43),(-1.53,5.63),(.32,5.55),(1.08,4.53)], [p.slider,p.slider,p.slider,p.metal,p.shade,p.metal,p.slider,p.slider],'Y',48)
        neck.turned((0,37.93,12.94),[(-4.27,5.98),(2.23,5.77),(2.94,5.38)],p.shade,'Y',40)
        # Printed on the outside of the rotating barrel. The logotype follows the curvature.
        stripes=[]
        for i in range(11):
            a=(i/10-.5)*.366
            stripes.append(neck.loop([(5.728*sin(a),local.y-11.92+u,local.z+5.728*cos(a)) for u in (-5.09,5.09)],[(0,1-i/10),(1,1-i/10)]))
        for i in range(10):neck.face([stripes[i][0],stripes[i+1][0],stripes[i+1][1],stripes[i][1]],p.logo,True)
        emit(neck,'Rotating tube',RAILS)
        pad=Mill()
        liner=cushion(pad,s,39.68,48.97,16.39,-2.32,twist,.924)
    else:
        rx,ry=38.15,47.72
        hollow(q,[(-3.47,37.14,46.76),(-3.19,37.95,47.51),(-2.81,38.28,47.81),(-2.4,38.35,47.89),
            (-.74,38.46,47.94),(3.72,38.54,47.9),(6.91,38.23,47.57),(9.48,37.7,46.65),
            (12.26,36.66,45.51),(14.82,35.34,43.71),(17.46,33.7,41.77),(19.76,32.24,39.94),(21.56,31.3,38.92),
            (22.72,30.89,38.17),(23.51,30.52,37.53),(24.23,30.34,36.84),(24.81,29.91,36.08)],
            [p.shade,p.rim,p.shade]+[p.case]*10+[p.rim,p.case,p.rim],140,twist)
        hollow(q,[(24.7,29.84,36.1),(25.19,29.69,35.89),(25.67,29.56,35.51)], [p.case,p.shade],120,twist)
        plate(q,(0,0),29.54,35.48,25.72,p.case,twist,curve=.77)
        prev=None
        for j in range(24):
            u=(j/23-.5)*32.5
            cur=q.loop([(u,k,26.61-.77*(u/29.55)**2) for k in [-2.23,2.23]],[(j/23,0),(j/23,1)])
            if prev:q.face([prev[0],cur[0],cur[1],prev[1]],p.logo,True)
            prev=cur
        for t in [-1.18,.91,1.56,-2.45]:micpattern(t,4.43,38.45,47.84)
        if s>0:
            radial(-.24,38.54,47.88,3.81,9.61,3.95,p.metal,True,off=.13)
            radial(-.64,38.5,47.88,3.71,3.34,3.34,p.dark,off=.26)
            radial(.08,38.54,47.88,4.31,1.11,1.11,p.shade,off=.13)
        else:
            radial(-.342,38.54,47.89,2.69,6.43,3.72,p.slider,push='Power')
            radial(-.69,38.54,47.89,2.68,7.74,3.57,p.slider,push='Multifunction')
            for j in range(16):radial(-1.3+j*.035,38.54,47.89,4,1.88,.84,p.shade,off=.024)
        emit(q,'Acoustic enclosure')
        neck=Mill()
        neck.block((0,41.21,12.45),(16.12,17.2,8.08),p.slider,3.92,1.26,8)
        neck.turned(local,[(-2.31,4.21),(-.45,4.1),(.41,3.83)],p.metal,'Y',40)
        loops=[]
        for t in np.linspace(-1.64,1.45,90):
            r=11.48-3.11*abs(sin(t))**1.52
            a=t-twist
            x,y=35.07*sin(t),39.48*cos(t)
            loops.append([(x*cos(twist)-y*sin(twist)+sin(a)*u,x*sin(twist)+y*cos(twist)+cos(a)*u,13.93+k)
                            for u,k in outline(8.22,r,3.74,6)])
        neck.sweep(loops,p.metal)
        for k in [-1,1]:
            neck.turned((k*34.18*cos(twist),k*34.18*sin(twist),13.84),[(-3.26,3.98),(1.84,3.46)],p.metal,'X' if k>0 else '-X',36)
        emit(neck,'Yoke • anodised',RAILS)
        pad=Mill()
        liner=cushion(pad,s,38.24,47.85,18.46,-3.19,twist,.949)
    emit(pad,'Ear seal',PADS)
    emit(liner,'Lining',PADS)
