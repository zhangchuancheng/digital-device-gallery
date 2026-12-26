"""Xbox Wireless and Elite Core. Dimensions in millimetres in X right, Y up, Z facing you."""
from mill import *
import mill,bake
import cipher as optic
from math import sqrt,pi,sin,cos,exp,atan2
import numpy as np
C='01 • Controls'
SHELL='00 • Compound shell'
REAR='02 • Rear / connections'
INSIDE='03 • Internal assembly'

def palette():
    m=material
    ink=['e3e1de','ec4641','3d72ef','f52f29','e6eff1','21a9e9','798d44'][n]
    capcolor=['c2bfb9','c82829','2453c7','33191a','9b9b9b','14283b','788744'][n]
    rearcolor=['e3e1de','e3e1de','e3e1de','582429','e3e0de','23384d','514d4c'][n]
    rubber=['29272a']*3+['d51219','afb4ba','1082c3','8b735b']
    gripcolor=rubber[n]
    class P:
        black=m('Graphite ABS','191a1f',.34)
        rubber=m('Soft knurl • sticks',['242327','e73931','3174ed'][n] if elite else rearcolor,.56)
        dark=m('Recess','09090d',.68)
        steel=m('Machined stainless','afafae',.23,.87)
        gold=m('Connector • gold','d8ae5c',.22,.88)
        contrast=m('Back moulding • letters','959491' if elite else '383538',.52)
        shell=m('Faceplate • satin',ink,.39,.06,coat=.12)
        rear=m('Lower moulding',rearcolor,.43,.03)
        grip=m('Grip • elastomer',gripcolor,.59)
        corner=m('Trim • rear',ink,.36)
        cap=m('Button • insert',capcolor,.27,.12,coat=.4)
        clear=m('Polycarbonate • smoked key lens','dfdddb' if n==0 else '37373a',.11,.11,.126 if elite else .23,coat=.5)
        d=m('Direction • PVD',['b1b0af','e1342c','2365db','e81818','d8b479','0c91d3','728440'][n],.26 if not doom else .48,.68 if not doom else .15)
        shoulders=m('Shoulder • lacquer',ink if elite else rearcolor,.31,.15)
        triggers=m('Triggers • PVD','c9ae83' if n==4 else ink if n!=6 else 'ff7327',.18 if not doom else .43,.49 if n else .16,coat=.39)
        joint=m('Mould split','a3a19c' if n==0 else '262426',.56)
        signal=m('RGB • active profile','ededff',.19,.16,brightness=1.3)
        lens=m('Status lens','23242a',.28,.21,coat=.3)
    if cipher:optic.palette(P,n)
    if doom:
        P.shell=m('Olive • distressed ceramic','768045',.47,.19,texture='Praetor.png')
        P.armour=m('Pauldron • scored plate','706d66',.45,.36,texture='Praetor.png')
    relief(P.grip,'grip-normal.png',1.58)
    return P

def smooth(v):
    t=max(0,min(1,v))
    return t*t*(3-2*t)

def sampled(keys,steps):
    # Piecewise cubic Hermite coordinates. End tangents are taken from nearby handles.
    a=np.array([keys[0]]+keys+[keys[-1]],float)
    rows=[]
    for i in range(1,len(a)-2):
        p,s,b,t=a[i],.5*(a[i+1]-a[i-1]),a[i+1],.5*(a[i+2]-a[i])
        for f in np.linspace(0,1,steps,endpoint=False):
            rows.append((1+2*f)*(1-f)**2*p+(f*f)*(3-2*f)*b+f*(1-f)**2*s-f*f*(1-f)*t)
    rows.append(b)
    return np.array(rows)

def casing():
    # Smooth contour from the centre of the electronics bay to the outer side of the palm.
    xys=sampled([(0,-23.4,0,46),(12,-23.4,9.2,46),(24,-23.4,18.4,46),
                 (30,-23.5,23.5,46),(33,-24.2,27.7,46),(37,-26.9,31.8,46),
                 (43,-33.4,36.5,45.9),(52,-44.7,41.3,45.6),(58,-50,45.4,44.95),
                 (61.5,-50.7,48.6,44.2),(66.5,-49.1,51.4,43.5),(71,-46,53.9,42.6),
                 (74.7,-40.3,56.2,41.1),(76.3,-33.2,58.5,38.85)],7)
    if cipher:
        # The toe bends up beyond the palm. The short tangent at the corner of the
        # shoulder is nearly vertical in the front view.
        xys[:,0]+=.82*np.exp(-((xys[:,0]-51)/9)**2)
        xys[:,1]-=.86*np.exp(-((xys[:,0]-69)/7)**2)
        xys[:,2]+=.57*np.exp(-((xys[:,2]-54)/5)**2)
        xys[:,3]+=.45*np.exp(-((xys[:,2]-44)/9)**2)
    z=np.linspace(0,1,101 if cipher else 88)[:,None]
    v=(np.sin((z-.5)*np.pi)*.62+(2*z-1)*.38)*.5+.5
    x0,y0,x1,y1=xys.T
    shift=4.2*(4*v*(1-v))*(1-v*.52)*(x0/76.3)**4
    x=x0*(1-v)+x1*v+shift
    y=y0*(1-v)+y1*v
    sq=x*0+1e6
    edge=np.r_[np.c_[x[0],y[0]],np.c_[x[1:,-1],y[1:,-1]],np.c_[x[-1,-2::-1],y[-1,-2::-1]]]
    for (a,b),(c,d) in zip(edge,edge[1:]):
        u=np.clip(((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2),0,1)
        sq=np.minimum(sq,(x-a-u*(c-a))**2+(y-b-u*(d-b))**2)
    dist=np.sqrt(sq)
    def sig(k):
        t=np.clip(k,0,1)
        return t*t*(3-2*t)
    def arc(k):
        t=np.minimum(1,k)
        return np.sqrt(t*(2-t))
    palm=sig((x-29)/24)
    heel=sig((9-y)/60)
    middle= -2.9 - (6.8+9*palm)*heel-2.3*sig((y-24)/21)
    backheight=-14.8-7.8*sig((y+8)/33)-palm*(9+7.1*heel)
    backheight+=5.4*sig((y-29)/17)
    frontheight=13.62-.24*(x/46)**2-2.5*sig((y-32)/14)-15*palm*heel
    zf=middle+(frontheight-middle)*arc(dist/(5.3+9*heel*palm))
    zb=middle+(backheight-middle)*arc(dist/(5.4+10*heel*palm))
    # Remove the central upper bezel from the shoulder region.
    recess=sig((y-(30.7+14.2*sig((x-12)/19)))/2.8)
    zf-=.9*recess*arc(dist/4)
    if cipher:
        zf-=arc(dist/7)*(.91*sig((x-38)/24)+1.46*sig((5-y)/32)*sig((x-26)/21))
        # Taper into the bumper moulding, keep the lens away from the
        # tapered face-button shoulders.
        zf+=arc(dist/4)*(.21*np.exp(-((x-24)/21)**2)-.83*sig((y-35)/10))
    # Embedded polyurethane inserts meet the upper shell along a diagonal edge.
    if elite:
        fa=x-31.25-np.clip((y+20.2)*.902,0,31.25)+6*sig((y-12)/26)
        fb=x-(30.2+6.5*sig((y-.1)/2.2)+19.2*sig((y-12.3)/5))
    else:
        fa=x-31.35-np.clip((y+20.6)*1.27,0,25.7)-2.35*sig((y+1)/27)
        fb=x-(30.5+19.85*sig((y-11)/5))
    for f,h,r in [(fa,zf,-1),(fb,zb,1)]:
        if f is fa and cipher:continue
        h+=r*.39*np.exp(-f*f/3.92)*arc(dist/3)
    for s in [-1,1]:
        if cipher:
            optic.surface(p,s,x,y,zf,middle,dist,SHELL)
            optic.tray(p,s,x,y,zb,zf,INSIDE)
        if elite:
            # Fine parting ridge where the lower mould meets the wraparound rubber.
            trim=Mill()
            pts=[]
            for r,c in ([(0,c) for c in range(39,x.shape[1])]+[(r,x.shape[1]-1) for r in range(1,len(x)-6)]):
                pts.append(Vector((s*x[r,c],y[r,c],middle[r,c])))
            rings=[]
            for j,c in enumerate(pts):
                tangent=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized()
                normal=tangent.cross(Vector((0,0,1))).normalized();b0=tangent.cross(normal)
                rings.append([tuple(c+normal*u+b0*v) for u,v in disc(.31,7)])
            trim.sweep(rings,p.black)
            trim.finish('Overmould seam • '+str(s),SHELL)
        for front,Z,E in [(True,zf,fa),(False,zb,fb)]:
            q=Mill()
            if cipher and front:continue
            # Split the quads on the exact seam. No staircase at material transitions.
            verts=np.stack((s*x,y,Z,E),axis=-1)
            split=cipher and not front
            boundary=np.maximum(x-47.6+y*.184,y-19.1)
            for selected in ([0,1,2] if split else [0,1]):
                if split:
                    clip=fb if selected==0 else np.minimum(fb,-boundary) if selected==1 else np.minimum(fb,boundary)
                    verts=np.stack((s*x,y,Z,clip),axis=-1)
                else:clip=E
                shape=q if selected==0 else Mill()
                m=(p.flange if selected==2 else p.armour if doom and front and selected else p.grip if selected else p.shell if front else p.rear)
                cache={}
                def vert(r,c):
                    key=(r,c)
                    if key not in cache:
                        a,b,h,e=verts[r,c]
                        uv=((a+.27*h)/11,(b+.4*h)/11) if selected and not (doom and front) else ((a+77)/154,(b+53)/106)
                        cache[key]=shape.loop([(a,b,h)],[uv])[0]
                    return cache[key]
                for r in range(len(x)-1):
                    for c in range(x.shape[1]-1):
                        f=[(r,c),(r,c+1),(r+1,c+1),(r+1,c)]
                        outside=[(clip[i,j]>0)!=bool(selected) for i,j in f]
                        if all(outside):continue
                        if any(outside):
                            out=[]
                            for j,key in enumerate(f):
                                if outside[j]!=outside[j-1]:
                                    u=verts[key];v0=verts[f[j-1]]
                                    a,b,h,e=u+(v0-u)*(u[3]/(u[3]-v0[3]))
                                    uv=((a+.27*h)/11,(b+.4*h)/11) if selected and not (doom and front) else ((a+77)/154,(b+53)/106)
                                    out.append(shape.loop([(a,b,h)],[uv])[0])
                                if not outside[j]:out.append(vert(*key))
                            ids=out
                        else:ids=[vert(*key) for key in f]
                        if (s<0)==front:ids=ids[::-1]
                        shape.face(ids,m,True)
                if shape.f:
                    side='L' if s<0 else 'R'
                    shape.finish(('Translucent lower flange' if selected==2 else 'Grip' if selected else 'Casing')+' • '+side+(' • obverse' if front else ' • reverse'),SHELL)

def vmat(ink,name='Dye'):
    return material(name,ink,.43)

def ring(q,x,y,h,profile,m,seg=48):
    loops=[[(x+a,y+b,h+z) for a,b in disc(r,seg)] for z,r in profile]
    q.sweep(loops,m,False,False)

def analog(q,l):
    x,y=(-39.7,23.8) if l else (20.55,-.3)
    h=13.35
    stem=p.steel if elite else p.cap
    outer=p.rubber
    lens=material('Polished bowl • steel' if n==0 else 'Stick • enamel',['bcbcc1','a81e1c','1947a3'][n],.196,.71 if n==0 else .27,coat=.41) if elite else p.cap
    if not elite:
        col=['7b2621','9d9ea5','1a4f6b','221f21' if l else '97181c'][n-3]
        outer=material('Stick • '+str(l),col,.51)
        lens=material('Ball • '+str(l),col if doom else ['cc0f18','bdbebf','0a78af'][n-3],.24,.16)
    surround=p.shell if not doom else vmat('87934f','Seating • stick')
    rim=p.joint if elite else p.corner
    if cipher:
        outer=p.cushion;lens=p.pivot;stem=p.cradle;rim=p.silver;surround=p.wall
    ring(q,x,y,h,[(-1.55,12.9),(.16,12.35),(.54,11.89),(.63,11.35),(.54,10.89),(.06,10.81)],[surround,surround,rim,rim,p.cove if cipher else p.black],80)
    q.turned((x,y,h),[(-1.13,10.86),(.33,10.92),(.36,10.2)],p.cove if cipher else p.dark,segments=56)
    pivot=9.34
    a=Mill()
    a.turned((0,0,0),[(3.2,10),(4.5,10.25),(5.6,9.8),(6.4,9.28),(7.6,7.86),(8.6,6.29),(9.15,4.9),(9.18,4.5)],lens,segments=56)
    a.turned((0,0,0),[(8.32,4.9),(9.43,4.08),(9.74,3.74),(13.53,3.55),(14.12,4.9)],stem,segments=48)
    a.turned((0,0,0),[(13.3,4.2),(13.9,6.37),(14.5,7.83),(14.8,8.25),(15.04,8.39)],outer if elite else lens,segments=48)
    # Hollowed thumb rest and rows of serrations around the lip.
    prof=[(14.96,8.31),(15.36,8.76),(16,8.92),(16.85,8.88),(17.28,8.64),(17.51,8.28),(17.61,7.93),(17.5,7.43),(17.19,6.94),(16.94,6.7),(16.66,6.5),(16.34,5.67),(16.05,4.34),(15.86,2.64),(15.73,.61)]
    if cipher:
        prof=[(14.96,8.31),(15.36,8.65),(16,8.81),(16.85,8.72),(17.28,8.61),
              (17.45,8.49),(17.52,8.32),(17.55,8.08),(17.48,7.91),(17.36,7.79),(17.18,7.68),
              (16.97,7.58),(16.75,7.42),(16.61,7.1),(16.42,6.54),(16.1,5.55),
              (15.89,4.59),(15.75,3.51),(15.69,2.5),(15.64,1.1),(15.63,.1)]
    a.turned((0,0,0),prof,outer,segments=104 if cipher else 88)
    if cipher:optic.grain(a,0,outer)
    for k in range(0 if cipher else 3):
        for j in range(78):
            t=(j+(k%2)/2)*pi/39
            h0,r0=[(15.71,8.86),(16.41,8.89),(17.02,8.69)][k]
            pts=[((r0+rr)*cos(t+dt),(r0+rr)*sin(t+dt),h0+dh) for dt,dh,rr in [(0,-.38,-.07),(.038,0,-.06),(0,.38,-.07),(-.038,0,-.06),(0,0,.155)]]
            f=a.loop(pts)
            for m in range(4):a.face([f[m],f[(m+1)%4],f[4]],outer)
    o=a.finish(('Left' if l else 'Right')+' • removable stick',C,(x,y,pivot))
    action(o,'stick','L' if l else 'R')

def direction(q):
    if cipher:
        return optic.control_plate(p,q,C)
    # Four independently pressable sectors. Each is further divided into planar facets.
    x,y=-20.45,-1.51
    q.turned((x,y,13.45),[(-.32,13.11),(.29,13.11),(.37,12.88)],p.black,segments=80)
    ring(q,x,y,13.45,[(-.63,13.75),(.14,13.54),(.35,13.07)],p.joint,72)
    if elite:
        for k in range(16):
            t=k*pi/8
            q.block((x+14.25*cos(t),y+14.25*sin(t),13.6),(1.95 if k%4==0 else 1.42,.19,.15),p.joint,.05,.035,2,rot=Matrix.Rotation(t,3,'Z'))
    if not elite:
        padcorner=material('Direction • recessed sectors',['a10d0d','80632e','06457d','49532b'][n-3],.32,.55 if not doom else .14)
    for k,label in enumerate(['→','↑','←','↓']):
        a=Mill()
        t=k*pi/2
        def pt(u,v,w):
            return (u*cos(t)-v*sin(t),u*sin(t)+v*cos(t),w)
        def face(vertices,m):
            a.face(a.loop([pt(*v) for v in vertices]),m)
        r=12.67 if elite else 11.82
        j=4.23 if elite else 3.96
        z=1.48
        corner=sqrt(r*r-j*j)
        def zt(u,v):
            if elite:return z+(max(0,u-j)+max(0,abs(v)-j))*.173
            return z+.88+max(0,u-j)*.155 if abs(v)<j+.0001 else z-.04+max(0,u-j)*.126
        def arcface(x0,x1,sign=1):
            pts=[]
            for i in range(8):
                v=sign*(x0+(x1-x0)*i/7)
                u=sqrt(r*r-v*v)
                pts.append((u,v,zt(u,v)))
            return pts
        centre=arcface(0,j,-1)[::-1]+arcface(0,j)[1:]
        face([(.005,0,z if elite else z+.88),(j,-j,zt(j,-j)),(j,j,zt(j,j))],p.d)
        face([(j,-j,zt(j,-j))]+centre+[(j,j,zt(j,j))],p.d)
        contour=[]
        for s in [-1,1]:
            pts=arcface(j,r*.70710678,s)
            if not elite:
                for i,(u,v,w) in enumerate(pts):pts[i]=(u,v,z-.14+max(0,u-j)*.126)
                face([(j,s*j,z-.14),(corner,s*j,pts[0][2]),(corner,s*j,zt(corner,s*j)),(j,s*j,zt(j,s*j))][::s],p.d)
            face([(j,s*j,z if elite else z-.14)]+pts[::s],p.d if elite else padcorner)
            if s<0:contour=pts[::-1]+centre
            else:contour+=pts
        for v1,v2 in zip(contour,contour[1:]):
            if elite and abs(v1[1]-v2[1])<1e-4:continue
            x1,y1,z1=v1;x2,y2,z2=v2
            if abs(y1-y2)<1e-4:continue
            face([(x1,y1,-1),(x2,y2,-1),(x2,y2,z2),v1],p.d)
        o=a.finish('D-pad • '+label,C,(x,y,13.49))
        action(o,'press',label,turn=(-sin(t),cos(t),0,.068))

def marks():
    # UV-isolate the Nexus and the debossed rear mark from the manufacturer's front/rear images.
    if elite:
        source=bake.read(b,'hero')
        sample=bake.rectified(source,bake.quad(938,289.6,995.6,345.6),192,192)
        w=bake.normal((sample.mean(axis=-1)-.45)*3.3)
        if n!=0:w=bake.normal((sample[:,:,0 if n==1 else 2]-.42)*3.2)
        dyes=np.array([[.97,.98,.96],[.99,.27,.25],[.26,.49,1.]])[n]
        art=.094+w[:,:,None]*(dyes[None,None,:]-.094)
        back=bake.read(b,'back' if n==2 else 'back_family')
        ml=bake.rectified(back,bake.quad(510,151,680,180),424,80).mean(axis=-1)
        bake.save(np.repeat((.886-.33*bake.normal((.946-ml)*7))[:,:,None],3,axis=2),b.path/'textures'/'deboss.png')
    elif doom:
        sample=bake.rectified(bake.read(b,'hero'),bake.quad(641.2,122.5,708.5,188.8),192,192)
        art=.38+.61*bake.normal((sample.mean(axis=-1)-.53)*3.5)
    else:
        source=bake.read(b,'hero')
        cx,cy,rx,ry,shear=[(601.6,228.8,35.1,42.4,10.12),(655.6,305.2,29.8,35.4,8.4),(671.31,242.42,29.3,35.3,9.1)][n-3]
        quad=[(cx+rx*i+shear*j,cy+ry*j) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        sample=bake.rectified(source,quad,192,192)
        art=sample.mean(axis=-1)
    if art.ndim==2:art=np.repeat(art[:,:,None],3,axis=2)
    if cipher:
        matte=bake.normal((art-[.33,.816,.57][n-3])*[4.6,14.8,5.4][n-3]);dye=np.array([[.81,.18,.14],[.61,.61,.62],[.07,.57,.86]])[n-3];art=dye+(1-dye)*matte
    bake.save(art,b.path/'textures'/'nexus.png')

def symbol(a,letter,h,m):
    # Raised ABXY outlines traced on the top-view reference.
    def profile(loop):
        if sum(loop[j-1][0]*y-loop[j-1][1]*x for j,(x,y) in enumerate(loop))<0:loop=loop[::-1]
        a.sweep([[(x,y,h+w) for x,y in loop] for w in [-.15,.21]],m)
    if letter=='X':
        profile([(-2.75,3.06),(-1.31,3.06),(0,1.04),(1.35,3.06),(2.77,3.06),(.72,.10),(2.91,-3.06),(1.43,-3.06),(0,-.91),(-1.46,-3.06),(-2.88,-3.06),(-.73,.08)])
    elif letter=='Y':
        profile([(-2.67,3.07),(-1.25,3.07),(.03,.67),(1.25,3.07),(2.65,3.07),(.61,-.32),(.61,-3.05),(-.62,-3.05),(-.62,-.32)])
    elif letter=='A':
        profile([(-2.87,-3.08),(-.61,3.09),(.62,3.09),(2.91,-3.08),(1.61,-3.08),(0,1.69),(-1.6,-3.08)])
        a.block((0,-.98,h+.06),(2.92,1.03,.27),m,.04,.02,1)
    elif letter=='B':
        a.block((-1.43,0,h+.05),(1.2,6.14,.32),m,.08,.04,2)
        for j in [0,1]:
            xc,yc=(.18,1.48) if j==0 else (.37,-1.36)
            rad=1.6 if j==0 else 1.71
            def curve(rr):
                return [(-1.2,yc-rr)]+[(xc+(rr+.04)*cos(pi*(k/12-.5)),yc+rr*sin(pi*(k/12-.5))) for k in range(13)]+[(-1.2,yc+rr)]
            profile(curve(rad)+curve(rad-1.02)[::-1])
    
def buttons(q):
    # Positions are measured on the orthogonal product fronts.
    for label,x,y in [('X',29.51,23.38),('Y',40.18,33.72),('B',50.82,23.16),('A',40.08,12.83),('View',-11.29,23.54),('Menu',11.29,23.54),('Xbox',0,36.74 if cipher else 39.23)]:
        hub=label=='Xbox';ab=len(label)==1
        r=5.78 if hub else 5.29 if ab else 3.33
        h=(12.45 if cipher else 11.11) if hub else 13.11 if y>30 else 13.47
        q.turned((x,y,h),[(-2.8 if cipher and hub else -1.3,r+.69),(.21,r+.45),(.28,r+.24)],p.cove if cipher else p.dark,segments=64 if cipher else 44)
        ring(q,x,y,h,[(-1.7,r+.91),(.23,r+.55),(.25,r+.39)],p.wall if cipher else p.joint if elite else p.corner,64 if cipher else 42)
        a=Mill()
        m=p.cap
        hh=3.18 if ab else 2.4
        if cipher and ab:
            m=p.lug
            # The visible portion around each button is a polished return, not a black gasket.
            ring(q,x,y,h,[(-1.96,r+1.49),(-.04,r+1.27),(.36,r+.99),(.51,r+.57),(.34,r+.29)],p.wall,72)
        if hub:m=p.lens if elite else material('Nexus • substrate','ececea',.28,.06)
        a.turned((0,0,0),[(-2.24,r-.04),(hh-.87,r),(hh-.35,r-.15),(hh-.12,r-.43),(hh,r-.69)],m,segments=48)
        if cipher and ab:
            ring(a,0,0,0,[(.74,r+.04),(hh-.82,r+.086),(hh-.38,r-.036),(hh-.12,r-.32)],p.wall,64)
        if hub:
            badge=material('Nexus • inlay','efefef',.18,.09,texture='nexus.png',led='nexus.png',brightness=.13,coat=.56)
            a.label((0,0,hh+.023),r*1.91,r*1.91,badge,r=r,steps=12)
        elif ab and not doom:
            ink=material('ABXY • injection',['ffffff','ff6657','5a8dff','e42e24','ffffff','34b8eb'][n],.34,.03,brightness=.126 if cipher else 0)
            symbol(a,label,hh+(.164 if cipher else .09),ink)
        elif ab:
            rune(a,label,hh)
        else:
            ink=material('Navigation • engraving',['8e8b8c','9b2121','174096','d12421','c8c8cb','2598c6','171719'][n],.47)
            if label=='View':
                for dx,dy,level in [(-.66,.56,.026),(.48,-.42,.08)]:
                    a.block((dx,dy,hh+level),(2.55,1.93,.08),ink,.15,.024,3)
                    a.block((dx,dy,hh+level+.042),(2.11,1.48,.024),p.cap,.04,.01,2)
            else:
                for k in (-1.06,0,1.06):a.block((0,k,hh+.02),(3.53,.29,.14),ink,.12,.05,3)
        if ab and not doom:
            a.turned((0,0,0),[(hh-.79,r+.04),(hh-.19,r-.11),(hh+.18,r-.31),(hh+.53,r-.85),(hh+.69,r-1.72),(hh+.81,r-3.65),(hh+.84,r-4.97)],p.clear,segments=88 if cipher else 48)
        action(a.finish('Key • '+label,C,(x,y,h)),'press',label,(0,0,-.00138 if ab else -.00091))
    a=Mill()
    h=15.36
    w,d=(7,3.32) if elite else (8.51,4.63)
    q.block((0,h,13.43),(w+.58,d+.58,.69),p.lens,d/2+.3,.11,5)
    a.block((0,0,1.06),(w,d,2.45),p.cap,d/2,.58,6)
    if not elite:
        c=material('Share icon',['e42e24','f2efeb','34b8eb','1c1c1d'][n-3],.46)
        for dx,dy,ww,dd in [(0,-.73,3.35,.25),(1.57,-.34,.24,1),(-1.57,-.34,.24,1),(0,.54,.29,1.59)]:a.block((dx,dy,2.3),(ww,dd,.1),c,.05,.03,1)
        a.sweep([[(-.79,.74,t),(.79,.74,t),(0,1.48,t)] for t in (2.25,2.36)],c,smooth=False)
    name='Profile' if elite else 'Share'
    action(a.finish('Key • '+name,C,(0,h,13.51)),'press',name,(0,0,-.00113))
    if elite:
        for k in range(3):q.block((0,-3.75+2.55*k,13.69),(3.47,.98,.38),p.lens,.49,.09,4)
        q.block((0,23.64,13.69),(1.04,1.04,.21),p.lens,.52,.05,5)

def shoulder(q):
    rx=Matrix.Rotation(-pi/2,3,'X')
    q.block((0,45.56,-8.6),(92.6,8.04,2.98),p.shoulders,3.9,.89,6,rot=rx)
    q.block((0,45.31,-3.63),(41.96,16.42,4.06),p.shoulders,2.89,.61,6,rot=rx)
    def port(x,z,w,d,y,side):
        rot=rx if side>0 else Matrix.Rotation(pi/2,3,'X')
        for a,b,c0,m in [(w+1.3,d+1.21,.02,p.joint),(w,d,.15,p.steel),(w-.67,d-.72,.31,p.dark),(w-2.91,.78,.43,p.black)]:
            q.block((x,y+side*c0,z),(a,b,.19),m,b/2,.065,4,rot=rot)
        for j in range(10):
            q.block((x+(j-4.5)*(w-3.9)/10,y+side*.55,z-.15),(.22,.31,.04),p.gold,.04,.012,1,rot=rot)
    port(0,-2.63,9.28,3.64,47.37,1)
    q.turned((11.65,47.34,-1.83),[(-.47,2.43),(.15,2.47)],p.dark,'Y')
    a=Mill()
    a.turned((0,0,0),[(-.12,2.18),(.86,2.18),(1,1.99)],p.shoulders,'Y')
    action(a.finish('Pair • Bluetooth',C,(11.65,47.28,-1.83)),'press','Pair',(0,-.00072,0))
    for j in range(3):q.block((15.08+.88*j,47.39,-1.93),(.31,1.81+j*.54,.16),p.joint,.12,.041,3,rot=rx)
    q.block((0,-23.16,-5.6),(21.15,7.79,1.07),p.rear,1.87,.34,5,rot=rx)
    port(-1.17,-5.46,13.46,4.86,-23.76,-1)
    q.turned((12.42,-23.4,-5.62),[(-.33,2.82),(.1,2.83),(.42,2.41)],p.joint,'-Y')
    q.turned((12.42,-23.4,-5.62),[(.39,1.91),(.51,1.91)],p.dark,'-Y')
    for s,name in [(-1,'L'),(1,'R')]:
        # Shoulder width and offset vary along z, keeping the shoulder crowned.
        a=Mill()
        loops=[]
        for z,x,w,y,d in [(-10,37,30,45.3,3.8),(-8,38,33.5,44.2,7.5),(-5,38.2,34.2,44.35,8.5),(-2,38.4,34.6,44.43,9),(1.5,38.8,35.45,44.44,9.8),(4.1,39.18,35.77,44.2,8.8),(6.2,41.8,29,44.6,6.5),(7.1,41.9,25,45.3,3.9)]:
            loops.append([(s*(x-39)+u,y-45+v-4.98*smooth((s*u+2.9)/22),z) for u,v in outline(w,d,min(4,d/2),7,6)])
        a.sweep(loops,p.shoulders)
        k=material('Shoulder • deboss',['aeadab','aa2321','1d4186','302120','bdb7b6','111c29','2a2827'][n],.51)
        typeface(a,name+'B',(-s*8.76,4.4,-.24),4.5,k,'Y',.1,spin=pi, width=5.7)
        action(a.finish('Bumper • '+name,C,(s*39,45,-1)),'press',name+'B',(0,-.00113,0))
        a=Mill()
        loops=[]
        for z,x,w,y,d in [(0,44,21,42,9),(-2,44.2,22,42,13.3),(-6,44.5,22.6,42.7,14.46),(-9,45.4,21,43.2,14.5),(-13,45.9,19.2,43,15.1),(-17,46.3,18.5,41.7,15.2),(-19.5,46.5,17.5,40.1,13.88),(-21,46.5,16.1,38.6,11.4),(-21.91,46,13.4,37.51,8.06),(-22.2,46,10.9,37.6,5.7)]:
            loops.append([(s*(x-44)+u,y-39+v-(s*u)*.17,z) for u,v in outline(w,d,d*.46,7,4)])
        a.sweep(loops[::-1],p.triggers)
        if cipher:optic.trigger_stipple(a,loops,p.hatch)
        action(a.finish('Trigger • '+name,C,(s*44,39,-8.5)),'press',name+'T',turn=(1,0,0,-.153))
        
def rear(q):
    def backz(x,y):
        h=smooth((9-y)/60)
        return -14.8-7.8*smooth((y+8)/33)-smooth((abs(x)-29)/24)*(9+7.1*h)+5.4*smooth((y-29)/17)
    if not elite:
        door(q,backz)
    if elite:
        brand=material('Moulded rear mark','fffdfb',.39,.01,texture='deboss.png')
        q.label((0,27,-22.787),26.1,4.52,brand,'-Z')
        for s in [-1,1]:
            z=backz(s*32.41,7.9)
            q.block((s*32.59,7.9,z-.22),(4.76,9.8,4.12),p.contrast,2.36,.64,5,tilt=-.429)
            a=Mill()
            a.turned((0,0,0),[(-.64,1.71),(1.42,1.84),(1.91,1.55)],p.black,'-Z')
            action(a.finish('Hair trigger stop • '+str(s),REAR,(s*32.59,10.6,z-3.59)),'press',('L' if s<0 else 'R')+' stop',(0,-.004,.0018))
            for j in range(3):
                y=11.4-3.88*j
                q.block((s*(27.76-.52*j),y,backz(27.76,y)-.09),(1.34+j*1.89,.97,.46),p.contrast,.47,.09,4,tilt=-.34)
            for j in [0,1]:
                y=-1.37-7.56*j; z=backz(24.85,y)
                typeface(q,'P'+str((3 if s<0 else 1)+j),(s*16.12,y,z-.29),2.49,p.contrast,'-Z',.217*(1-j),width=2.3)
                q.block((s*24,y,z-.12),(11.46,5.79,1.46),p.contrast,.66,.22,4,tilt=-.21*(1-j))
                q.block((s*24.09,y,z-.41),(11.08,5.35,1.22),p.rear,.41,.18,4,tilt=-.21*(1-j))
                q.block((s*20.52,y,z-.86),(3.03,4.32,1.24),p.contrast,.22,.11,3,tilt=-.21*(1-j))
                q.block((s*21.43,y,z-1.6),(3.91,1.61,.42),p.steel,.29,.11,3,tilt=-.21*(1-j))
                q.turned((s*26.14,y,z-.46),[(-.24,2.18),(1.1,1.78),(1.27,1.58)],p.steel,'-Z')
                q.turned((s*26.14,y,z-.46),[(1.19,1.53),(1.31,1.48)],p.rear,'-Z')
        for j in range(3):
            q.turned(((j-1)*4.73,5.3,backz(0,5.3)),[(-.51,1.04),(.22,.89),(.26,.46)],p.steel,'-Z')
        for j in [-1,1]:q.block((j*10.98,5.3,backz(0,5.3)-.17),(5.34,1.26,.65),p.contrast,.63,.09,3,tilt=-.34)
    q.block((0,-8.83,-14.81),(6.66,1.16,.48),p.contrast if elite else p.dark,.58,.11,4)
    
def build(index,board):
    global b,p,n,elite,cipher,doom
    n=index;b=board
    elite=n<=2;cipher=3<=n<=5;doom=n==6
    marks()
    if doom:plates()
    bake.grip(b)
    p=palette()
    casing()
    if cipher:optic.internals(p,INSIDE,b,n)
    q=Mill()
    analog(q,True);analog(q,False);direction(q);buttons(q)
    q.finish('Control bezels • seats',SHELL)
    q=Mill()
    shoulder(q);rear(q)
    q.finish('Connections • reverse',REAR)

def plates():
    img=bake.read(b,'hero')
    rad=5.745
    def rect(x,y,w,h,uw,vh):
        x0,y0=674.8+rad*x,382.4-rad*y
        return bake.rectified(img,bake.quad(x0-w*rad/2,y0-h*rad/2,x0+w*rad/2,y0+h*rad/2),uw,vh)
    data=rect(0,0,154,106,1540,1060)
    y,x=np.mgrid[:1060,:1540]
    y=53-(y+.5)*.1;x=(x+.5)*.1-77
    u=np.abs(x)
    # Clip the image at bearing centres and button holes. Preserve shell scratches, not cast shadows.
    for cx,cy,r in [(-39.7,23.8,10.9),(20.55,-.3,10.9),(-20.45,-1.51,12.26),(29.51,23.38,5.72),(40.18,33.72,5.65),(50.82,23.16,5.65),(40.08,12.83,5.93),(-11.29,23.54,3.81),(11.29,23.54,3.81),(0,39.23,6.17),(0,15.36,4.31)]:
        d=np.hypot(x-cx,y-cy)
        alpha=bake.normal((r+.93-d)*1.37)
        data+=alpha[:,:,None]*(bake.hsv('6f803e')-data)
    grey=np.abs(data[:,:,0]-data[:,:,1])<.07
    dark=(data.mean(axis=-1)<.087)&grey
    border=(u>50)|(y>44.4)|((y<-21)&(u>29))
    data=np.where((dark&border)[:,:,None],bake.hsv('645f5a'),data)
    green=np.clip((data[:,:,1]-data[:,:,2])*4,0,1)
    # Suppress low-frequency brightness ramps while preserving the two paints.
    tone=data.mean(axis=-1)
    gain=np.clip((.47+.06*green)/(tone+.075),.77,1.31)
    data=data*(.4+.56*gain[:,:,None])
    bake.save(data,b.path/'textures'/'Praetor.png')
    for label,cx,cy in [('X',29.1,23.63),('Y',39.7,33.93),('B',49.85,23.47),('A',39.63,12.94)]:
        art=rect(cx,cy,8.55,8.55,128,128)
        mark=bake.normal((art[:,:,1]-.14)*4.96)
        paint=bake.hsv('151412')+mark[:,:,None]*(bake.hsv('8a984d')-bake.hsv('151412'))
        bake.save(paint,b.path/'textures'/f'Rune-{label}.png')
def rune(a,label,h):
    m=material('Praetor • '+label,'889643',.48,.14,texture=f'Rune-{label}.png')
    a.label((0,0,h+.159),9.27,9.27,m,r=4.62,steps=12)
def door(q,d):
    shade=material('Battery cover • engraved',['3e1e21','a7a3a3','151e28','302d2b'][n-3],.42)
    rows=[]
    for y in np.linspace(3,40,60):
        w=25.79-1.81*(1-smooth((y-3)/3.32))
        pts=[(-w,.048),(-w+.127,.27),(-w+.22,.41),(-w+.47,.64),(-w+.94,.71),(w-.94,.71),(w-.47,.64),(w-.22,.41),(w-.127,.27),(w,.048)]
        rows.append(q.loop([(a,y,d(a,y)-.12-h*(.2+.8*smooth(min(y-3,40-y)/1.22))) for a,h in pts]))
    for r in range(1,len(rows)):
        for i in range(1,len(pts)):
            mat=shade if i in [1,2,8,9] or r in [1,59] else p.rear
            q.face([rows[r-1][i-1],rows[r][i-1],rows[r][i],rows[r-1][i]],mat,True)
    if not elite:
        typeface(q,'XBOX',(-3.71,26,-23.46),5.26,shade,'-Z',width=15.92,font='segoeuisl.ttf')
        q.label((8.08,26,-23.51),5.29,5.29,material('Door • centre mark','707073',.48,.08,texture='nexus.png'),'-Z',r=2.64,steps=8)
    for k in range(3):q.block((0,5.05+k*.78,d(0,5.05+k*.78)-.84),(3.46-.88*k,.41,.18),shade,.19,.044,3,tilt=-.36)
