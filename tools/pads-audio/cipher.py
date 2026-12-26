"""Shell tooling for the transparent Xbox Wireless line, millimetres.
Normal view: X right, Y toward USB, Z outward. The ribs and motor cover
approximate the visible injection moulding only, not the hidden electronics.
"""
from mill import *
import numpy as np
from math import sin,cos,sqrt,pi,exp
import bake

def lens(name,tint,rough,transmission,coat,ior=1.51):
    m=material(name,tint,rough,coat=coat)
    inputs=m.node_tree.nodes.get('Principled BSDF').inputs
    inputs['IOR'].default_value=ior
    inputs['Transmission Weight'].default_value=transmission
    inputs['Coat Roughness'].default_value=.16
    m.use_backface_culling=True
    return m

def palette(p,n):
    k=n-3
    tint=['ff3036','f9fafb','54ccff'][k]
    p.shell=lens('Cipher • moulded PC',tint,[.094,.075,.085][k],[.921,.937,.928][k],.29)
    p.flange=lens('Cipher • clear flange',tint,.086,.909,.31)
    p.wall=lens('Cipher • polished returns',['ff5554','fdfdfd','67daff'][k],.097,.75,.42)
    p.clear=lens('Cipher • letter lens',['ffc4bb','ffffff','cbedfd'][k],.031,.969,.37)
    p.tray=material('Carrier • satin silver',['cb1727','a9a9af','188ad5'][k],.37,.34)
    p.cradle=material('Seat • pearlescent',['e23539','d5d6d8','4fbbe7'][k],.285,.35,coat=.16)
    p.socket=material('Under sockets',['6a1015','62646a','0d476d'][k],.47,.19)
    p.rib=material('Edges • structural',['ff5255','e9ebeb','67d9fb'][k],.23,.28,coat=.17)
    p.lug=material('Web • injection',['c81b2a','707278','2199d3'][k],.36,.19)
    p.motor=material('Counterweight • brushed nickel',['bb3134','87888c','1b71a3'][k],.31,.65)
    p.cap=material('Doubled stem',['d3282a','85888d','1e9ad2'][k],.315,.15,coat=.18)
    p.d=material('Octants • plated cross',['fa2528','f4d9ae','009ce1'][k],.198,.83,coat=.14)
    p.dside=material('Octants • angled lands',['f11d22','d7be94','088fd0'][k],.245,.865,coat=.23)
    p.shine=material('Octants • milled bevel',['ff786c','fbe4b9','7cdaff'][k],.151,.78,coat=.16)
    p.triggers=material('Trigger • vacuum deposited',['f42024','e8c794','088edc'][k],.243,.76,coat=.19)
    p.hatch=material('Trigger • grip grain',['ed292b','edcfa2','299de1'][k],.308,.67)
    p.shoulders=material('Shoulder • satin',['bf2022','bcbdc0','1385bd'][k],.38,.06,coat=.16)
    p.rear=material('ABS • rear panel',['722026','dddcda','26384c'][k],.46)
    p.silver=material('Collar • cool satin',['ec4340','c2c3c7','158fc5'][k],.28,.34)
    p.cove=material('Socket • lining',['651216','696a70','183d63'][k],.48,.18)
    p.pivot=material('Pivot • polished',['e31f2a','c9cbcf','238cc5'][k],.27,.27,coat=.24)
    p.cushion=material('Thumb rest • TPE',['81161c','868890','155888'][k],.55)

def surface(p,s,x,y,zf,mid,dist,group):
    # The inner return follows the local normal rather than a scaled copy.
    # Clip each grid cell at the rim of each switch. Boundary edges bridge
    # the two sides, except where the LH/RH surfaces meet on the centreline.
    outer=np.stack((x*s,y,zf),axis=-1)
    n=np.cross(np.gradient(outer,axis=1),np.gradient(outer,axis=0))*s
    n=n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1.e-8)
    n[:,0,0]=0
    inner=outer-n*(1.42+.18*np.exp(-dist/2))[:,:,None]
    mask=np.full_like(zf,200.)
    for X,Y,r in ((-39.7,23.8,11.45),(20.55,-.3,11.45),(-20.45,-1.51,12.98),
            (29.51,23.38,5.58),(40.18,33.72,5.58),(50.82,23.16,5.58),(40.08,12.83,5.58),
            (-11.29,23.54,3.69),(11.29,23.54,3.69),(0,36.74,5.97)):
        mask=np.minimum(mask,np.hypot(x*s-X,y-Y)-r)
    mask=np.minimum(mask,np.hypot(np.maximum(0,x-1.93),y-15.36)-2.48)
    u=Mill()
    idx={};edges={}
    def point(i,j=None):
        key=(i,) if j is None else tuple(sorted((i,j)))
        if key in idx:return idx[key]
        a=outer[i];b=inner[i]
        if j is not None:
            v=mask[i]/(mask[i]-mask[j])
            a=a+(outer[j]-a)*v;b=b+(inner[j]-b)*v
        ix=u.loop([a,b])[0];idx[key]=ix
        return ix
    for r in range(x.shape[0]-1):
        for c in range(x.shape[1]-1):
            corners=((r,c),(r,c+1),(r+1,c+1),(r+1,c))[::s]
            polys=[]
            for i,k in enumerate(corners):
                l=corners[i-1]
                if (mask[l]>=0)!=(mask[k]>=0):polys.append(point(l,k))
                if mask[k]>=0:polys.append(point(k))
            if len(polys)<3:continue
            u.face(polys,p.shell,True)
            u.face([v+1 for v in reversed(polys)],p.flange,True)
            for i,b in enumerate(polys):
                a=polys[i-1]
                if (b,a) in edges:del edges[b,a]
                else:edges[a,b]=True
    for a,b in edges:
        if max(abs(u.v[a][0]),abs(u.v[b][0]))>1e-8:
            u.face([b,a,a+1,b+1],p.wall)
    u.finish('Front lens • '+('left' if s<0 else 'right'),group)
    # Mould parting line, thin longitudinal return and a second polished lip.
    route=np.r_[outer[0],outer[1:,-1],outer[-1,-2::-1]]
    corners=Mill()
    for d,radius,mat in [(.09,.25,p.wall),(.54,.23,p.silver)]:
        loops=[]
        for k,pt in enumerate(route):
            tangent=Vector(route[min(k+1,len(route)-1)]-route[max(0,k-1)]).normalized()
            across=tangent.cross(Z).normalized()
            along=tangent.cross(across).normalized()
            loops.append([tuple(Vector(pt)+across*(a-s*d)+along*(b+.08)) for a,b in disc(radius,9)])
        corners.sweep(loops,mat,False,False)
    corners.finish('Split line • '+str(s),group)

def tray(p,s,x,y,zb,zf,group):
    # The force feedback motors sit in open pockets at the shoulder of a
    # downward-curving chassis. The separate rear side liner carries screw wells.
    q=Mill();prev=None
    for a,b,h in zip(x,y,zb*.72+zf*.28):
        row=q.loop([(s*A*.952,B*.927,H) for A,B,H in zip(a,b,h)])
        if prev:
            for c in range(1,len(row)):
                q.face([prev[c-1],prev[c],row[c],row[c-1]][::s],p.lug,True)
        prev=row
    q.finish('Motor cradle • inner cup '+str(s),group)

def radial(q,x,y,h,edges,m,n=64):
    q.sweep([[(x+a,y+b,h+t) for a,b in disc(r,n)] for t,r in edges],m,False,False)
 
def carrier_mat(b,k):
    # Bake socket occlusion in the carrier's UV space. No baked lighting
    # on the transparent panels: highlights still follow the environment.
    y,x=np.mgrid[:640,:1152].astype('f')
    u=(x+.5)/9-64;v=46-(y+.5)/9
    shade=.93+np.zeros_like(u)
    for X0,Y0,r in [(-39.7,23.8,11.8),(20.55,-.3,11.8),(-20.45,-1.51,13.53),
                 (29.51,23.38,6.4),(40.18,33.72,6.4),(50.82,23.16,6.4),(40.08,12.83,6.4),
                 (-11.29,23.54,4.44),(11.29,23.54,4.44),(0,36.74,5.97),(0,15.36,3.6)]:
        d=np.hypot(u-X0,v-Y0)-r
        shade*=1-.54*np.exp(-np.maximum(0,d)/3.25)
    shade*=1-.33*np.exp(-np.maximum(0,42-v)*.14)
    shade*=1-.39*np.exp(-np.abs(v+19)*.25)
    shade*=1-.27*np.exp(-((np.abs(u)+.17*v-48)/3.8)**2)
    dye=bake.hsv(['ec2431','dadbdf','2899dd'][k])
    bake.save(shade[:,:,None]*dye,b.path/'textures'/'carrier.png')
    return material('Inner deck • socket contact falloff','eeeeec',.388,.272,texture='carrier.png')

def internals(p,group,b,n):
    # These visible layers are traced from the two packaging views.
    carrier=Mill();deck=carrier_mat(b,n-3)
    def rib(q,a,b,w,depth,m):
        v=Vector(b)-Vector(a)
        q.block((Vector(a)+Vector(b))*.5,(v.length+w,w,depth),m,min(.29,w*.42),min(.14,w*.22),3,rot=X.rotation_difference(v.normalized()).to_matrix())
    for s in [-1,1]:
        profile=[(0,-19.4),(28.8,-19.4),(32.4,-17.4),(41.6,-9.3),(47.4,-7.7),(53.9,-8.8),(55.2,-6.5),
                 (52.7,3.9),(57,9.3),(56,21),(52.8,30),(47,34.6),(34,39.7),(21,39.8),(19.8,42.8),(0,42.8)]
        loops=[]
        for z,t in [(-3,.98),(1,1),(3.1,.995),(4.5,.978)]:
            loops.append([(s*a*t,b*t,z-.00063*a*a) for a,b in profile[::s]])
        q=Mill();q.sweep(loops,deck)
        q.mapped=True
        q.uv=[((a*1000+64)*9/1152,1-(46-z*1000)*9/640) for a,_,z in q.v]
        q.finish('Carrier • formed deck '+str(s),group)
        for a,b,c,d in [(0,31,14.7,31),(13.4,29.7,17.6,40.2),(17.6,40.2,23,40.2),(21.8,34.4,28,29.8),
                        (0,23.9,6,31),(8.9,26.9,17.4,36.7),(13.9,27.4,22,29.3),(44.1,4.5,50.5,2.2),
                        (47,-4.2,53.1,-6.3),(53.1,-6.3,55.2,-2.9),(3.1,-17.6,9.4,-19.4),
                        (20.9,-17.6,31.3,-16.9),(44.8,31.6,48.6,38.6)]:
            height=4.42 if a>=40 else 6.35 if d>38 else 7.36
            rib(carrier,(s*a,b,height),(s*c,d,height),.83,4.94,p.rib)
        for j in range(4):
            x=s*(9.5+j*9.7)
            carrier.block((x,38.48,4.33),(.85,6.16,6.63),p.cradle,.34,.12,2)
        carrier.block((s*19.49,34.18,6.84),(4.15,13.13,4.5),p.cradle,.43,.25,4,rot=Matrix.Rotation(-.29*s,3,'Z'))
        for x,y,r in [(35.2,-6.6,.94),(45,3.55,.84),(5.75,-8.62,1.52),(40.65,-3.1,1.41)]:
            X0=x*s
            radial(carrier,X0,y,3.62,[(-1,r+.69),(.65,r+.35),(1.13,r+.31),(1.16,r),(.4,r-.05)],p.lug,32)
            carrier.turned((X0,y,4.15),[(-.68,r),(.043,r)],p.socket,segments=28)
        # Upright shoulder and flared gate toward the motor.
        rot=Matrix.Rotation(s*.237,3,'Z')
        carrier.block((s*52.28,11.46,-4.2),(14.44,30.55,11.55),p.tray,5.21,.94,6,rot=rot)
        carrier.block((s*53.33,9.85,3.4),(10.6,28.81,3.6),p.cradle,2.1,.53,5,rot=rot)
        for x,y in [(51.6,-3.35),(55.72,-2.26)]:
            carrier.block((x*s,y,4.93),(2.56,3.64,1.16),p.socket,.28,.09,3,rot=rot)
        # Two small rear wells visible through the narrow transparent strip.
        for x,y,z in [(55.62,6.8,-21.74),(61.8,-20.32,-22.48)]:
            radial(carrier,s*x,y,z,[(-.52,2.87),(-.5,4.12),(1.48,4.49),(4.13,5.1)],p.cradle,44)
            carrier.turned((s*x,y,z),[(-.1,3.07),(.58,2.97)],p.socket,'-Z',36)
            carrier.turned((s*x,y,z-.67),[(-.5,2.03),(.08,2.14)],p.motor,'-Z',28)
            carrier.turned((s*x,y,z-.78),[(-.13,1.52),(.05,1.19)],p.socket,'-Z',6,smooth=False)
        # Small moulded stiffeners lie inside the transparent perimeter.
        for j in range(13):
            y=23.61-j*4.64
            x=59.92-.234*y-.005*max(0,-y-18)**2
            h=4.86-.146*max(0,22-y)-.21*max(0,-y-2)
            carrier.block((s*x,y,h-2.15),(5.22,.65,4.61),p.lug,.2,.1,2,rot=rot)
            carrier.block((s*x,y,h+.28),(5.43,.38,.37),p.rib,.14,.07,3,rot=rot)
        for j in range(7):
            y=14.65-6.71*j
            x=56.18-.223*y+(3.62 if j%2 else -3.74)
            z=-18.7 if j>3 else -17.59
            carrier.block((s*x,y,z),(2.26,3.74,3.59),p.socket,.32,.2,3,rot=rot)
            carrier.block((s*x,y,z-1.92),(2.83,4.51,.61),p.tray,.37,.08,3,rot=rot)
        for x,y,z in [(56.65,21.66,7.2),(63.17,-34.38,-6.83)]:
            radial(carrier,s*x,y,z,[(-8,3.16),(.18,3.16),(.52,2.72),(.54,1.47),(-2.86,1.42)],p.silver,40)
            carrier.turned((x*s,y,z),[(-3,1.56),(-1.6,1.46)],p.socket,segments=28)
            carrier.turned((x*s,y,z),[(-1.8,1.08),(-1.42,.77)],p.lug,segments=6,smooth=False)
            rib(carrier,(x*s,y,z-1.48),((x-4.7)*s,y-1.7,z-1.42),.67,3.18,p.silver)
        # Motor axis leans inwards. Coloured boot, rolled can, shaft and D-shaped eccentric mass.
        v=Mill()
        def motor(t,u,w):
            return (s*52.37+u*cos(.245)-t*s*sin(.245),-11.97+s*u*sin(.245)+t*cos(.245),-6.48-w+t*.182)
        rings=[]
        for h,r in [(-18.4,1.32),(-10.55,1.32),(-10.46,4.1),(-9.01,4.41),(-8.97,8.47),(-8.56,8.9),(-8.03,8.93),(-7.94,8.71),(-4.8,8.71),(-4.52,9.42),(-.61,9.51),(-.36,8.7),(8.29,8.73),(8.52,8.91),(9.06,8.96),(10.12,7.94)]:
            rings.append([motor(h,x,y) for x,y in disc(r,56)])
        v.sweep(rings,[p.socket,p.socket,p.lug,p.motor,p.silver,p.motor,p.cradle,p.motor,p.rib,p.cradle,p.cradle,p.motor,p.rib,p.tray,p.lug])
        for k in range(3):
            arcs=[]
            for t,r in [(-16.94+k*1.87,.992),(-16.88+k*1.87,1),(-15.18+k*1.87,1),(-15.12+k*1.87,.992)]:
                arcs.append([motor(t,u*r,w*r) for u,w in [(-5.69,1.48),(-6.41,-.42)]+[(6.41*cos(.04+pi+j*(pi-.08)/24),6.41*sin(.04+pi+j*(pi-.08)/24)) for j in range(25)]+[(6.43,.12),(5.74,1.48)]])
            v.sweep(arcs,p.motor)
        v.finish('Motor • rolled cap and counterweight '+str(s),group)
    carrier.finish('Carrier • silver injection web',group)
    wells=Mill()
    for x,y,r in [(-39.7,23.8,11.86),(20.55,-.3,11.84),(-20.45,-1.51,13.6),(29.51,23.38,6.27),(40.18,33.72,6.21),(50.82,23.16,6.1),(40.08,12.83,6.33),(-11.29,23.54,4.1),(11.29,23.54,4.15),(0,36.74,6.02)]:
        h=6.03 if y>36 else 10.29 if y<=32 else 9.44
        radial(wells,x,y,h,[(-6 if y>36 else -8,r+(.4 if y>36 else 1.7)),(-.79,r+.56),(.39,r+.14),(.56,r-.45),(-1.91,r-.88)],[p.silver,p.tray,p.rib,p.cove],64)
        if x<0 and r>13:
            for k in range(8):
                t=(k+.5)*pi/4
                wells.block((x+(r+.68)*cos(t),y+(r+.68)*sin(t),9.4),(2.78,.62,3.83),p.rib,.15,.11,3,rot=Matrix.Rotation(t,3,'Z'))
    wells.finish('Chimneys • key collars',group)

def control_plate(p,q,group,elite=False):
    """Four joined rocking segments. Planar lands are inset along their real
    edges. The fillets describe the metal catching the light around each cut."""
    x,y=-20.45,-1.51
    h=13.49
    R=12.62 if elite else 11.97
    j=4.21 if elite else 4.03
    q.turned((x,y,h),[(-2.,13.1),(.23,13.07),(.44,12.91)],p.cove,segments=92)
    radial(q,x,y,h,[(-2,14.4),(.01,13.83),(.34,13.46),(.49,13.1),(.44,12.93),(.2,12.7)],
           [p.silver,p.wall,p.wall,p.silver,p.socket],96)
    for i,label in enumerate(('→','↑','←','↓')):
        a=Mill();t=i*pi/2
        def xyz(u,v,z):
            return (u*cos(t)-v*sin(t),u*sin(t)+v*cos(t),z)
        def band(sign):
            # Sloping diagonal starts below the cross. Avoid a constant radius
            # approximation along the straight flanks or a chord across the arc.
            pts=[]
            for k in range(17):
                v=j+(R/sqrt(2)-j)*k/16
                pts.append((sqrt(R*R-v*v),v*sign))
            return pts
        def arc(j,N=26):
            return [(sqrt(R*R-v*v),v) for v in np.linspace(-j,j,N)]
        z=2.04 if elite else 2.50
        ht=lambda u,v:z+.162*(u-j)
        def skin(levels,fill,side):
            first=None
            for k,pts in enumerate(levels):
                ids=a.loop(pts)
                if k:a.skin(first,ids,side[k-1] if isinstance(side,list) else side)
                first=ids
            a.face(first,fill)
        # Four inner triangles butt at the pivot. Sloping crosses meet an
        # inset chamfer along either flank. No radial ripple on straight edges.
        inner= [(0,0,z),(j-.13,-j+.13,z),(j-.13,j-.13,z)]
        a.face(a.loop([xyz(*v) for v in inner]),p.d)
        levels=[]
        for step,(off,dz) in enumerate([(-.019,-1.19),(0,-.23),(.029,-.112),(.083,-.041),(.13,0)]):
            width=j-off;radius=R-off
            span=[(j-.13,-width)]+[(sqrt(radius**2-v*v),v) for v in np.linspace(-width,width,26)]+[(j-.13,width)]
            levels.append([xyz(u,v,ht(u+.13,v)+dz) for u,v in span])
        skin(levels,p.d,[p.d,p.d,p.shine,p.shine])
        # Separate quadrants form the lower faces. Orient tangent planes of
        # neighbouring halves identically at the diagonal.
        for sign in (-1,1):
            levels=[]
            cut=.88 if not elite else 0
            for off,dz in [(0,-1.6),(0,-.116),(.05,-.04),(.113,0)]:
                rr=R-off
                pts=[(j-.175,sign*(j-.175))]+[(sqrt(rr*rr-w*w),sign*w) for w in np.linspace(j-.085,rr/sqrt(2),17)]
                levels.append([xyz(u,v,z-cut+dz+(u+abs(v)-2*j)*(.19 if elite else .112)) for u,v in pts[::sign]])
            skin(levels,p.dside,[p.dside,p.shine,p.shine])
        arcpts=band(-1)[::-1]+arc(j)[1:]+band(1)[1:]
        for k in range(1,len(arcpts)):
            u,v=arcpts[k-1];a1,b1=arcpts[k]
            a.face(a.loop([xyz(u,v,-.48),xyz(a1,b1,-.48),xyz(a1,b1,1.07),xyz(u,v,1.07)]),p.d)
        action(a.finish('D-pad • '+label,group,(x,y,h)),'press',label,turn=(-sin(t),cos(t),0,.068))

def grain(q,z0,material):
    # Staggered micro-knurl on the lip; top and base die into the rolled edge.
    serrations=106
    rows=[(15.16,8.59,.00),(15.42,8.79,.069),(15.7,8.91,.092),(15.98,8.98,.105),(16.26,8.99,.10),(16.54,8.95,.106),(16.82,8.89,.081),(17.09,8.75,.066),(17.28,8.62,.0)]
    for k,(h,r,a) in enumerate(rows):
        v=[]
        for i in range(serrations*2):
            rad=r+(a if (k+i)%2 else -.034)
            t=i*pi/serrations
            v.append((rad*cos(t),rad*sin(t),h+z0))
        v=q.loop(v)
        if k:
            for i in range(len(v)):
                lo=(prev[i-1],prev[i],v[i],v[i-1])
                if (i+k)%2:lo=lo[1:]+lo[:1]
                q.face(lo[:3],material,False)
                q.face((lo[2],lo[3],lo[0]),material,False)
        prev=v

def trigger_stipple(q,loops,m):
    # The polish breaks into a field of raised dimples only on the contact
    # patch. Interpolate the actual loft section to keep them on the trigger.
    for k in range(1,6):
        first=loops[k];other=loops[k+1]
        for row in range(5):
            a=(row+.25)/5
            pts=[Vector(p).lerp(Vector(t),a) for p,t in zip(first,other)]
            top=sorted((v for v in pts if v.y>1),key=lambda v:v.x)
            for j in range(20):
                x=(j-9.5)*.68+(row%2)*.34
                for v,w in zip(top,top[1:]):
                    if not v.x<=x<w.x:continue
                    c=v.lerp(w,(x-v.x)/(w.x-v.x))
                    if c.y<3.95:break
                    q.turned(tuple(c),[(-.124,.188),(-.015,.185),(.043,.147),(.074,.09),(.079,.04)],m,'Y',10)
                    break
