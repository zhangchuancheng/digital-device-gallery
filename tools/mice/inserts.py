"""Control inserts. All loops are in the mouse's measured millimetre sections."""
from assembly import *
from casing import subtract

def buttons(m,p,body,boundary,mat,number,surface,stroke=.46,seam=.33,crown=.64):
    # The thumb pieces have their own tooling surface independent of the tangent
    # discontinuities at the case waist. Cut an actual cavity for the switch.
    # Unequal segments at the two inside corners must not make the offset
    # cutter fold over itself. Limit the tangent by the shorter chord.
    def handle(a,b,c):
        l=hypot(b[0]-a[0],b[1]-a[1])
        r=hypot(c[0]-b[0],c[1]-b[1])
        return tuple(.171*min(l,r)*((v-u)/l+(w-v)/r) for u,v,w in zip(a,b,c))
    outline=[]
    for i,b in enumerate(boundary):
        a,c,d=boundary[i-1],boundary[(i+1)%len(boundary)],boundary[(i+2)%len(boundary)]
        u,v=handle(a,b,c),handle(b,c,d)
        for t in knots(0,1,9)[:-1]:
            r=1-t
            outline.append(tuple((r*r*r+3*t*r*r)*x+3*t*r*r*dx+(t*t*t+3*t*t*r)*y-3*t*t*r*dy for x,y,dx,dy in zip(b,c,u,v)))
    cy=sum(y for y,z in outline)/len(outline)
    cz=sum(z for y,z in outline)/len(outline)
    action=m.empty('Thumb · '+str(number),(surface(cy,cz),cy,cz),'press','侧键 '+str(number),move=str(stroke*.001)+',0,0')
    normals=[]
    for i,(y,z) in enumerate(outline):
        a=outline[i-1];b=outline[(i+1)%len(outline)]
        dy=b[1]-a[1];dz=a[0]-b[0]
        d=hypot(dy,dz)
        if (y-cy)*dy+(z-cz)*dz<0:d=-d
        normals.append((dy/d,dz/d))
    def offset(amount):
        return [(y+ny*amount,z+nz*amount) for (y,z),(ny,nz) in zip(outline,normals)]
    lip=offset(seam)
    # Leave room behind the key for its measured travel and the stop.
    depth=max(p.side_x(-1,y,z) for y,z in lip)+1.62
    cut=m.extrude('Thumb lever clearance',lip,-42,depth,m.black,dim=0,shade=False)
    subtract(m,body,cut)
    v,f=skin([[(depth-.06,y,z) for y,z in lip],
              [(p.side_x(-1,y,z)+.194,y,z) for y,z in offset(seam-.058)],
              [(p.side_x(-1,y,z)+.054,y,z) for y,z in offset(seam-.028)]],False)
    f.append(tuple(reversed(range(len(lip)))))
    m.mesh('Inset · inner rim '+str(number),v,f,m.black,sharp=31)
    # A fixed-size radius on the long edges, with a separate machined bevel
    # and a broad, continuous finger pad. No stretched concentric zigzags.
    layers=[]
    layers.append([(depth-.87,y,z) for y,z in offset(-.07)])
    for distance,back in ((-.016,crown+.412),(0,crown+.185),(-.02,crown+.113),(-.08,crown+.048),(-.146,crown)):
        layers.append([(surface(y,z)+back,y,z) for y,z in offset(distance)])
    for shrink,back in ((.064,crown*.76),(.113,crown*.40),(.148,crown*.136),(.167,crown*.038),(.188,.003),(.20,0),(.235,0),(.362,0),(.52,0),(.665,0),(.793,0),(.914,0),(.976,0)):
        ring=[]
        for y,z in outline:
            yy=lerp(y,cy,shrink*.823 if shrink<.236 else .193+(shrink-.235)*1.05)
            zz=lerp(z,cz,shrink)
            ring.append((surface(yy,zz)+back,yy,zz))
        layers.append(ring)
    wall=m.mat('Thumb · return shadow','47611a',.535,.028)
    v,f=skin(layers)
    m.mesh('Thumb switch paddle '+str(number),v,f,[mat,wall],idx=[1 if i<2*len(outline) or i==len(f)-2 else 0 for i in range(len(f))],parent=action,sharp=56)
    return action

def roll(m,org,r,w,hub,o,count=54,lanes=11,accent=None):
    # Turned side lip, recessed bead seat and two shoulders on the rubber belt.
    x,y,z=org
    a=w*.5
    r1=r-1.77
    side=[(-a+.28,r1),(-a+.065,r1+.12),(-a,r1+.31),(-a,r-.721),(-a+.033,r-.546),
          (-a+.123,r-.38),(-a+.26,r-.251),(-a+.442,r-.165),(-a+.715,r-.165),(-a+.871,r-.352),(-a+1.015,r-.42)]
    m.axle('Wheel · machined cheek',org,side+[(-u,v) for u,v in reversed(side)],hub,o,n=144)
    m.axle('Wheel · floating boss',org,[(-2.54,2.13),(-2.54,3.01),(-2.42,3.27),(-2.28,3.31),(2.28,3.31),(2.42,3.27),(2.54,3.01),(2.54,2.13)],hub,o)
    for sign in (-1,1):
        m.axle('Wheel · centre detent',org,[(sign*2.62,1.57),(sign*2.67,2.08),(sign*2.58,2.48),(sign*2.52,2.44),(sign*2.43,1.57)],m.black,o)
    # Web only where visible in the photographs. Recessed dark hub remains
    # visible behind it instead of a bright strip of the studio background.
    for k in range(6):
        t=tau*k/6
        pts=[(y+u*cos(t)-v*sin(t),z+u*sin(t)+v*cos(t)) for u,v in
            [(3.08,-1.19),(4.1,-.92),(r1-1.12,-.85),(r1+.08,-1.39),(r1+.08,1.21),(r1-1.2,.94),(4.05,.99),(3.08,1.22)]]
        m.extrude('Wheel · radiused web',pts,-1.12,1.12,hub,dim=0,bev=.26,parent=o)
    m.axle('Wheel · recessed shadow',org,[(-.16,3.18),(-.105,r1+.03),(.105,r1+.03),(.16,3.18)],m.black,o,n=112)
    belt=accent or m.rubber
    tw=w-1.36
    left=[(-tw/2,r-.40),(-tw/2,r-.152),(-tw/2+.075,r-.043),(-tw/2+.22,r+.010),(-tw/2+.481,r+.033)]
    m.axle('Wheel · silicone tyre',org,left+[(0,r+.05)]+[(-u,v) for u,v in reversed(left)],belt,o,n=count*4)
    # Individual rounded diamond ridges follow the tyre and turn with its axle.
    v=[];f=[]
    for i in range(count):
        ang=tau*i/count
        for j in range(lanes):
            x0=(j-(lanes-1)*.5)*(tw-.31)/lanes
            start=len(v)
            for size,rr in ((1,r-.03),(.94,r+.063),(.62,r+.158),(.418,r+.203)):
                for dx,dt in ((-.76,-1),(.76,-1),(1,-.65),(1,.65),(.76,1),(-.76,1),(-1,.65),(-1,-.65)):
                    tx=x0+dx*(tw-.34)/lanes*.489*size
                    d=ang+dt*.328*size/r
                    radius=rr-.072*(tx*2/tw)**4
                    v.append((x+tx,y+radius*sin(d),z+radius*cos(d)))
            f.extend([tuple(b+start for b in face) for face in [*loft(8,4),tuple(reversed(range(8))),tuple(range(24,32))]])
    m.mesh('Wheel · raised microgrip',v,f,belt,parent=o,sharp=37)
