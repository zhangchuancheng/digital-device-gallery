from assembly import *
from casing import subtract

def base_rail(m,p,mat,front,tail):
    top=[];bottom=[]
    front_points=knots(-1,1,72)
    times=knots(p.nose,p.rear_start,94)[1:]+[p.rear_start+(p.length-p.rear_start)*sin(j*pi/122) for j in range(1,62)]
    for s in front_points:
        l,r=p.side(-1,p.nose,0),p.side(1,p.nose,0)
        x=lerp(l[0],r[0],(s+1)*.5)
        top.append((x,p.base_front(s)))
        bottom.append((x*.856,p.base_front(s)+1.61))
    for sign,ys in [(1,times),(-1,list(reversed(times[:-1])))]:
        for y in ys:
            x,t,h=p.side(sign,y,0)
            top.append((x,t))
            bottom.append((x*(.856+.038*ease(p.nose,p.rear_start,t)),lerp(front+1.61,tail,(t-front)/(p.length-front))))
    layers=[]
    for a,b,z in [(0,.995,.55),(0,1,.685),(.045,1,.932),(.905,1,4.23),(.974,1,4.45),(.974,.999,4.53),(.95,.999,4.70)]:
        layers.append([(lerp(l,x,a)*b,lerp(s,t,a),z if not hasattr(p,'plinth') else .55+(z-.55)*(p.plinth(t)-.55)/3.98) for (x,t),(l,s) in zip(top,bottom)])
    n=len(top)
    v,f=skin(layers)
    idx=[0 if i<len(f)-2 else 1 for i in range(len(f))]
    edge=getattr(p,'railmat',None) or m.mat('Plinth · polished ABS','14131a',.253,.02)
    return m.mesh('Chassis · bevel and base plate',v,f,[edge,mat],uv=p.foot_uv,idx=idx,sharp=41)

def usb(m,body,base,t,z,w,h,lip=None):
    # Cut the receptacle into both halves of the casing. Its back wall has a second socket.
    inlet=loop(w,h,min(w,h)*.27,12,0,z)
    for part in [body,base]:
        cutter=m.extrude('Charging channel cutter',inlet,-5,t+6.4,m.black,dim=1,shade=False)
        subtract(m,part,cutter)
    axis=t+4.46
    inside=loop(9.65,3.68,1.8,12,0,z-.41)
    def ring_plane(points,y):return [(u,y,v) for u,v in points]
    liner=[ring_plane(loop(w-.11,h-.11,2.26,12,0,z),t),
          ring_plane(loop(w-.037,h-.037,2.36,12,0,z),t+5.1),
          ring_plane(loop(10.42,4.91,2.285,12,0,z-.41),t+5.12),
          ring_plane(inside,axis),
          ring_plane(inside,t+6.32)]
    v,f=skin(liner,False)
    m.mesh('USB-C · housing inner lip',v,f,m.black,sharp=29)
    m.rings('USB-C · stainless ferrule',[ring_plane(loop(w,d,d*.49,16,0,z-.41),y) for w,d,y in [
        (9.65,3.66,axis+.08),(9.58,3.59,axis),(9.13,3.13,axis),(9.02,3.02,axis+.07),(9.02,3.02,t+6.21),(9.65,3.66,t+6.21)]],m.steel,wrap=True,sharp=43)
    m.extrude('USB-C · dark recess',loop(9.4,3.23,1.58,12,0,z-.41),t+6.22,t+6.3,m.black,dim=1)
    m.extrude('USB-C · centre tongue',loop(6.78,.83,.37,12,0,z-.41),axis+.51,t+6.23,m.polymer,dim=1,bev=.05)
    if lip is not None:
        # Short stepped throat and a polymer surround around the inner ferrule.
        m.rings('USB-C · moulded shoulder',[ring_plane(loop(a,b,r,14,0,z-.41),y0) for a,b,r,y0 in
            [(12.8,6.53,2.17,axis+.33),(12.63,6.4,2.12,axis-.34),(12.34,6.09,1.97,axis-.49),
             (10.32,4.22,2.05,axis-.49),(9.89,3.83,1.87,axis-.28),(9.78,3.8,1.84,axis+.47)]],lip,wrap=True,sharp=43)
    gold=m.mat('Contact fingers · gold','b68b45',.25,.86)
    for i in range(12):
        m.box('USB-C · plated pad',((i-5.5)*.49,axis+1.22,z+.012),(.19,.81,.027),gold,.008)

def glides_da(m,p,base):
    # jp34, cn10 and cn11. Sample arcs by distance so the long straight
    # die cut cannot pull the adjoining corners into loops.
    def outline(points,res):
        samples=[]
        def unit(a,b):
            x,y=b[0]-a[0],b[1]-a[1]
            length=hypot(x,y)
            return (x/length,y/length),length
        def corner(a,b,c):
            s,l=unit(a,b)
            e,d=unit(b,c)
            xy=unit((0,0),(s[0]+e[0],s[1]+e[1]))[0]
            return tuple(t*min(.43*min(l,d),1.74) for t in xy)
        for i,b in enumerate(points):
            a,c,d=points[i-1],points[(i+1)%len(points)],points[(i+2)%len(points)]
            u,v=corner(a,b,c),corner(b,c,d)
            for t in knots(0,1,max(res,int(unit(b,c)[1]*2.4)))[:-1]:
                r=1-t
                samples.append(tuple((r**3+3*t*r*r)*x+3*t*r*r*dx+(t**3+3*t*t*r)*y-3*t*t*r*dy
                                     for x,y,dx,dy in zip(b,c,u,v)))
        return samples
    def mould(label,edge):
        normals=[]
        for i in range(len(edge)):
            a,b=edge[i-1],edge[(i+1)%len(edge)]
            dx,dy=b[0]-a[0],b[1]-a[1]
            length=hypot(dx,dy)
            normals.append((dy/length,-dx/length))
        def ring(delta,z):
            return [(x+u*delta,y+v*delta,z) for (x,y),(u,v) in zip(edge,normals)]
        # Perpendicular offsets maintain a narrow dark seat even at the USB notch.
        m.rings(label+' · skate recess',[ring(.313,.56),ring(.264,.481),ring(.145,.437),ring(-.013,.438)],m.black,sharp=46)
        m.rings(label+' · skates',[ring(-.034,.463),ring(0,.382),ring(0,.261)]+[
            ring(.255*(cos(a)-1),.261-.261*sin(a)) for a in knots(0,pi*.5,7)[1:]],m.foot,sharp=49)
    front=outline([(-23.91,31.54),(-23.95,26.4),(-23.86,22.72),(-22.89,21.32),(-18.37,18.25),(-12.66,15.57),(-9.64,14.61),(-8.36,14.97),(-8.06,16.57),(-7.31,17.22),(-2.94,16.92),(2.94,16.92),(7.31,17.22),(8.06,16.57),(8.36,14.97),(9.64,14.61),(13,15.9),(19.6,19.15),(23.66,22.37),(24.17,23.82),(24.04,31.55),(23.2,32.7),(21.85,33.07),(15.45,33.13),(-15.57,33.13),(-21.8,33.11),(-23.22,32.76)],6)
    rear=outline([(-26.91,105.03),(-25.41,103.92),(-22.88,103.76),(18.72,103.76),(21.5,103.86),(22.67,104.74),(22.77,106.42),(20.57,110.64),(15.66,116.11),(9.96,119.87),(.58,122.52),(-8.34,122.07),(-15.67,119.5),(-21.45,115.37),(-25.51,109.86),(-27.03,106.68)],6)
    for label,shape in [('Nose',front),('Heel',rear)]:mould(label,shape)
    sensor(m,base,0,64.26,13.6,15.46)
    switch(m,base,16.84,64.14,6.32,7.24)

def glide(m,label,shape):
    c=tuple(sum(q)/len(q) for q in zip(*shape))
    def ring(a,z):return [(lerp(c[0],x,a),lerp(c[1],y,a),z) for x,y in shape]
    m.rings(label+' · skate recess',[ring(1.03,.54),ring(1.017,.445),ring(1,.424)],m.black)
    m.rings(label+' · skates',[ring(1,.53),ring(1,.28),ring(.997,.139),ring(.99,.057),ring(.977,.009),ring(.958,0)],m.foot,sharp=50)

def sensor(m,base,x,y,w,h,roundring=False):
    def profile(width,depth,z):
        pts=[]
        for j,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
            r=min(.497*width,.497*depth) if sy<0 or roundring else .25*min(width,depth)
            for i in range(17):
                a=pi/2*(j+i/16)
                pts.append((x+sx*(width*.5-r)+r*cos(a),y+sy*(depth*.5-r)+r*sin(a),z))
        return pts
    aperture=loop(w*.471,h*.55,2.6,12,x,y-.11)
    cutter=m.extrude('Optics cutter',aperture,-1.1,4.21,m.black)
    subtract(m,base,cutter)
    m.rings('Optical skate · recessed border',[profile(w+.67,h+.67,.52),profile(w+.27,h+.27,.43),profile(w*.58,h*.606,.46),profile(w*.58,h*.61,.55)],m.black,wrap=True)
    m.rings('Optical skate · die-cut ring',[
        profile(w,h,.536),profile(w,h,.28),profile(w-.1,h-.1,.121),profile(w-.44,h-.44,.02),profile(w-.84,h-.84,.006),
        profile(w*.66,h*.664,.012),profile(w*.62,h*.621,.086),profile(w*.6,h*.61,.21),profile(w*.6,h*.61,.53)],m.foot,wrap=True)
    m.rings('Optics · blackened baffle',[
        profile(w*.609,h*.619,.44),profile(w*.594,h*.604,.303),
        profile(5.44,7.06,.301),profile(5.1,6.72,.424),profile(4.95,6.57,2.56),profile(w*.615,h*.63,2.56)],m.polymer,wrap=True)
    m.extrude('Optics · light trap',loop(5.98,7.85,2.42,10,x,y),2.3,3.6,m.black)
    opt=m.mat('Optical stack · smoked glass','2c3643',.086,.38)
    for j,size in enumerate([1.55,1.29]):
        m.rings('Optics · aspheric lens',[[(x+dx,y+(-1.39 if j==0 else 1.47)+dy,z) for dx,dy in circle(size*s,48)] for s,z in [(1,2.386),(1,2.01),(.98,1.865),(.821,1.611),(.51,1.473),(.11,1.427)]],opt,sharp=48)

def switch(m,base,x,y,w,h):
    outline=loop(w+.95,h+.95,w/2+.26,12,x,y)
    cutter=m.extrude('Power relief',outline,-.4,3.48,m.black)
    subtract(m,base,cutter)
    m.rings('Power · recessed shoulder',[[(a,b,z) for a,b in loop(w+delta,h+delta,(w+delta)/2-.14,12,x,y)] for delta,z in [(1.33,.53),(.92,.45),(.44,.8),(.25,1.09),(.25,3.42),(1.34,3.42)]],m.black,wrap=True)
    press=m.empty('Power · DPI',(x,y,1.87),'press','电源 / DPI',move='0,0.00051,0')
    m.extrude('DPI · button',loop(w-.32,h-.36,w/2-.32,12,x,y),.815,2.67,getattr(m,'switchmat',m.polymer),bev=.22,parent=press)
    small=[]
    for j in range(-5,6):
        for i in range(-5,6):
            dx=(i*.595)+(j%2)*.298;dy=j*.487
            if (dx/2.32)**2+(dy/2.76)**2<1:small.append((dx,dy))
    v=[];f=[]
    for dx,dy in small:
        o=len(v)
        for z,r in [(.85,.302),(.704,.185)]:
            v.extend([(x+dx+a,y+dy+b,z) for a,b in circle(r,6)])
        f.extend([tuple(o+i for i in face) for face in loft(6,2)])
        f.extend([tuple(o+i for i in reversed(range(6))),tuple(o+6+i for i in range(6))])
    m.mesh('DPI · stipple',v,f,getattr(m,'switchmat',None) or m.mat('Micro knurl','393b42',.47),parent=press,shade=False)
def wheel(m,p,body,org,r,w,hub,bridge,count):
    x,y,z=org
    end=getattr(p,'channel_end',p.wheel_end)
    start=getattr(p,'slot_start',11.47)
    insert=getattr(p,'tyre_inlay',None)
    if insert:
        start=min(start,y-r-.39)
        end=max(end,y+r+.39)
    channel=loop(p.front_gap*2-.28,end-start,1.08,14,0,lerp(start,end,.5))
    bottom=z-r-.51 if insert else 11.98
    cutter=m.extrude('Encoder relief',channel,bottom,z+r+8,m.black)
    subtract(m,body,cutter)
    sleeve=[[(u,t,h) for u,t in channel] for h in ([bottom+.01,bottom+.147] if insert else [12.12,13.61])]
    m.rings('Scroll · inner fender',sleeve,m.black)
    if insert:
        shaft=m.extrude('Axle bearing bore',circle(1.729,52,y,z),-w*.715,w*.715,m.black,dim=0,shade=False)
        subtract(m,body,shaft)
    # Short fixed bridge in front of the moving tyre.
    v=[];f=[];nx=20;ny=25
    for layer in [0,1]:
        for i,a in enumerate(knots(0,1,ny)):
            for j,u in enumerate(knots(-1,1,nx)):
                xx=u*(p.front_gap-.38)
                t=lerp(2.56+.38*u*u,min(11.48,y-r-.388) if insert else 11.48,a)
                zz=p.top(xx,t)-1.061-.14*abs(u)**7
                v.append((xx,t,zz-2.07*layer))
                if i and j:
                    j0=len(v)-1
                    f.append((j0-nx-2,j0-nx-1,j0,j0-1))
    end=(nx+1)*(ny+1)
    indices=list(range(nx+1))+[i*(nx+1)+nx for i in range(1,ny+1)]+list(range(end-2,end-nx-2,-1))+[i*(nx+1) for i in range(ny-1,0,-1)]
    for i,k in enumerate(indices):
        a=indices[i-1]
        f.append((a,k,end+k,end+a))
    if bridge is not None:m.mesh('Front bridge',v,f,bridge,bev=.087,sharp=38)
    mark=loop(3.61,1.24,.56,12)
    zc=p.top(0,6.66)
    for a,b,scale,ma in [(-1.16,-.96,1.22,m.black),(-1,-.91,1,m.mat('Status · white diffuser','dbdfeb',.29,.05,glow=.21))]:
        if bridge is not None and not getattr(p,'rear_led',False):m.rings('Status window',[[(u*scale,t*scale+6.66,p.top(u*scale,t*scale+6.66)+q) for u,t in mark]for q in [a,b]],ma)
    o=m.empty('Wheel · X axle',org,'wheel','滚轮')
    m.axle('Wheel · axle',org,[(-w*.7,1.62),(w*.7,1.62)],m.black,o,wrap=False)
    if insert:
        from inserts import roll
        return roll(m,org,r,w,hub,o,count,insert[0],insert[1])
    rim=[(-w*.5,r-1.14),(-w*.5,r-.46),(-w*.5+.143,r-.23),(-w*.5+.362,r-.134),(w*.5-.362,r-.134),(w*.5-.143,r-.23),(w*.5,r-.46),(w*.5,r-1.14),(w*.5-.18,r-1.36),(-w*.5+.18,r-1.36)]
    m.axle('Wheel · dyed rim',org,rim,hub,o,n=96)
    m.axle('Wheel · hub cap',org,[(-2.74,3.09),(-2.48,3.32),(2.48,3.32),(2.74,3.09),(2.74,1.5),(-2.74,1.5)],hub,o)
    for k in range(6):
        a=k*tau/6
        def spoke(t,b):return (y+t*cos(a)-b*sin(a),z+t*sin(a)+b*cos(a))
        pts=[spoke(t,b) for t,b in [(2.98,-1.02),(3.72,-.81),(r-2.35,-.77),(r-1.12,-1.11),(r-1.12,1.11),(r-2.35,.77),(3.72,.81),(2.98,1.02)]]
        m.extrude('Wheel · radial rib',pts,-.79,.79,hub,dim=0,bev=.176,parent=o)
    tw=w-1.62
    if getattr(p,'printed_band',False):
        band=loop(w-1.07,1.11,.327,8,0,r-.31)
        v=[];f=[];uv=[]
        n=len(band)
        for j,a in enumerate(knots(-pi,pi,192)):
            for i,(u,rad) in enumerate(band):
                v.append((x+u,y+rad*sin(a),z+rad*cos(a)))
                uv.append((.5+u/(w-1.07),1-j/192))
                if j:
                    q=n*j
                    f.append((q+i,q+(i+1)%n,q+(i+1)%n-n,q+i-n))
        m.mesh('Wheel · printed band',v,f,m.treadmat,parent=o,uv=uv)
        return
    m.axle('Wheel · silicone tyre',org,[(-tw/2,r-.2),(-tw/2,r-.074),(-tw/2+.22,r+.038),(tw/2-.22,r+.038),(tw/2,r-.074),(tw/2,r-.2)],m.rubber,o,n=count*3)
    # Each transverse row contains a line of raised anti-slip pyramids.
    v=[];f=[]
    for k in range(count):
        a=k*tau/count
        for j in range(10):
            ax=(j-4.5)*(tw-.4)/10
            idx=len(v)
            for s,q in [(1,r+.008),(.43,r+.183)]:
                for m0 in range(4):
                    tx=ax+[-1,1,1,-1][m0]*.297*s
                    th=a+[-1,-1,1,1][m0]*.334*s/r
                    v.append((x+tx,y+q*sin(th),z+q*cos(th)))
            for b in [*loft(4,2),(3,2,1,0),(4,5,6,7)]:f.append(tuple(q+idx for q in b))
    if not getattr(p,'transverse',False):
        m.mesh('Wheel · tactile ribs',v,f,getattr(m,'treadmat',None) or m.mat('Knurled rubber','24252a',.569),parent=o,shade=False)
    else:
        v=[];f=[]
        for i in range(count):
            at=tau*i/count
            start=len(v)
            for a,b in [(r-.018,.278),(r+.163,.145)]:
                for ax,delta in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                    angle=at+delta*b/r
                    v.append((x+ax*(tw-.1)/2,y+sin(angle)*a,z+cos(angle)*a))
            f.extend([tuple(start+i for i in face) for face in [*loft(4,2),(3,2,1,0),(4,5,6,7)]])
        m.mesh('Wheel · raised transverse grip',v,f,getattr(m,'treadmat',m.rubber),parent=o,shade=False)
