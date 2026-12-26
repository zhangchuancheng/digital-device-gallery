"""Smooth projected shell with changing cross-sections and independent functional hardware."""
from toolkit import *
from mathutils import geometry
from coating import np

sony=sku.startswith(('dual','edge'))
edge=sku.startswith('edge')
second=sku.startswith('pro2-')
ps30=sku.endswith('-30')
astro=sku.endswith('joyful')
wilds=sku.endswith('wilds')
yotei='yotei-' in sku
chroma=sku.split('-')[-1] in ('teal','pearl','indigo')
zelda=sku=='pro2-zelda40'
requiem=sku=='pro2-requiem'
smash=sku=='pro-smash'
splatoon=sku=='pro-splatoon3'
totk=sku=='pro-totk'
W=164 if sony else 156
H=110
# Anchors on the right silhouette, in millimetres. Top edge through the outer
# waist, palm heel and return to the centre of the bottom bridge.
ps_contour=[(0,49.8),(12,49.65),(24,49.1),(34.6,48.3),(37.7,47.7),(38,48.6),(40.4,48.4),(49.2,47.4),(58,46.0),(60.1,45.4),(62.5,44.6),(66,37.6),(71.3,23.3),(75.2,9),(77.7,-4),(79.6,-19),(79.9,-27.5),(79.1,-36),(77.8,-41.4),(75.1,-46.2),(70.2,-50.5),(66.7,-51.8),(59.4,-52.9),(56.9,-50.5),(53,-41.2),(48.1,-29),(44.2,-21.3),(39.8,-17.4),(34.6,-15.8),(29.8,-15.9),(23.5,-16.4),(12,-16.4),(0,-16.4)]
ns2_contour=[(0,49.13),(12,48.91),(26,48.48),(36,47.5),(44,46.31),(52.5,43.2),(58.4,40.5),(61.8,35.4),(64.6,25.3),(67.3,12.3),(70.4,-3.5),(72.6,-18),(74,-31.1),(73.5,-40.9),(71.2,-46.2),(67.2,-50.1),(62,-52.2),(57.2,-52.4),(52.7,-50.7),(48.8,-46.5),(43,-35.6),(37.5,-24.9),(34,-22.5),(29,-22),(16,-22),(0,-22)]
ns1_contour=[(0,49.24),(16,48.97),(32,48.22),(43,46.5),(53,44.7),(59.8,41.7),(63.7,36.6),(66.5,25),(69.3,10.4),(72.3,-4.2),(74.8,-18),(76,-31),(75.6,-40.6),(73.2,-46.7),(68.6,-50.9),(63.1,-52.8),(57.4,-52.9),(53.1,-50.9),(48.7,-45.8),(41.2,-31.7),(37.5,-25.4),(33,-21.72),(25,-21.64),(0,-21.64)]
contour=ps_contour if sony else ns2_contour if second else ns1_contour
def sample(knots,ds=.8,closed=False):
    """Centripetal Hermite interpolation with arc-length weighted tangent estimates."""
    a=np.array(knots,dtype='f')
    vectors=np.roll(a,-1,axis=0)-a
    lengths=np.linalg.norm(vectors,axis=1)
    direct=vectors/lengths[:,None]
    tangents=(direct+np.roll(direct,1,axis=0))*.5
    if not closed:
        tangents[0]=direct[0]
        tangents[-1]=direct[-2]
    out=[]
    for i,d in enumerate(lengths):
        j=(i+1)%len(a)
        if j==0 and not closed:break
        t=np.arange(math.ceil(d/ds),dtype='f')[:,None]/math.ceil(d/ds)
        out.extend((1-t)**2*((1+2*t)*a[i]+t*d*tangents[i])+t**2*((3-2*t)*a[j]+(t-1)*d*tangents[j]))
    if not closed:out.append(a[-1])
    return np.array(out)
rim=sample(contour,.86)
def step(t):
    k=np.clip(t,0,1)
    return k*k*(3-2*k)
def project(x,y,back=False):
    return (.5+(-x if back else x)/W,.5+y/H)
def signed(x,y,trace=rim):
    x,y=np.broadcast_arrays(np.abs(x),y)
    d=np.full(x.shape,1e5,dtype='f')
    cx=np.zeros(x.shape,dtype='f')
    cy=np.zeros(x.shape,dtype='f')
    for (a,b),(ax,by) in zip(trace,trace[1:]):
        abx,aby=ax-a,by-b
        t=np.clip(((x-a)*abx+(y-b)*aby)/(abx*abx+aby*aby),0.,1.)
        dx=x-a-t*abx;dy=y-b-t*aby
        d2=dx*dx+dy*dy
        adv=d2<d
        cx=np.where(adv,abx,cx);cy=np.where(adv,aby,cy)
        d=np.minimum(d2,d)
    return np.sqrt(d)
def shellfields(x,y,d=None):
    """Face heights, rear heights and mould split. Z includes grip rake."""
    x=np.abs(np.asarray(x,dtype='f'))
    y=np.asarray(y,dtype='f')
    if d is None:d=signed(x,y)
    if sony:
        handle=step((x-28)/27)
        shoulder=step((y-27)/16)
        fall=step((-y+9)/64)
        front=18.2-.00030*x*x-0.009*np.maximum(y-24,0)**1.53-21.5*fall*handle
        rear=-15.15-.00026*x*x-7.8*handle-8.5*fall*handle
        front+=.72*np.exp(-((x-49)**2+(y-20)**2)/210)
        split=1.15-9.7*handle*fall-2.1*handle+6.2*shoulder*handle
        radius=4.15+10.95*handle-11.5*shoulder*handle
        radius_back=7.8+10.9*handle-7.4*shoulder*handle
    else:
        handle=step((x-28)/29)
        shoulder=step((y-24)/24)
        fall=step((-y+19)/70)
        front=17.82-.00026*x*x-0.008*np.maximum(y-25,0)**1.75-23.57*fall*handle
        rear=-14.88-7.85*handle-8.96*fall*handle
        split=.45-12.38*handle*fall-1.5*handle
        radius=5.4+10.95*handle-5.91*shoulder*handle
        radius_back=5.92+11.68*handle-8.05*shoulder*handle
    def roundoff(r):
        # Elliptic squircle section with a tangent at the centre of the mould.
        u=np.clip(1-d/r,0,1)
        return np.maximum(0,1-u**2.3)**(1./2.3)
    f=split+(front-split)*roundoff(radius)
    b=split+(rear-split)*roundoff(radius_back)
    return f,b,split
def face(x,y,rear=False):return float(shellfields(x,y)[int(rear)])
def orient(x,y,rear=False):
    e=.24
    u=face(x+e,y,rear)-face(x-e,y,rear)
    v=face(x,y+e,rear)-face(x,y-e,rear)
    n=Vector((-u,-v,2*e)).normalized()
    if rear:n=-n
    h=Vector((0,1,0)).cross(n).normalized()
    return Matrix([h,n.cross(h).normalized(),n]).transposed()
def surface_materials():
    material('Stick elastomer','242530',.71,.03,normal=.33)
    material('Contact finish','d6be80',.24,.73)
    material('Bore','090a10',.55)
    material('Baffle','15151c',.43,.11)
    material('Rim','41424b',.33,.16)
    material('Bright','dadde6',.27,.25)
    material('Pearl','95969b',.295,.32)
    material('Chrome','777983',.19,.84)
    material('LED bezel','08091b',.17,.12)
    material('RGB • player','f8f8fc',.28,.0,lit=.55)
    material('RGB • bar','1449ff',.24,.04,lit=1.62)
    material('RGB • home','498ae3',.27,.15,lit=.65)
    material('RGB • channel','8bfb54',.36,.03,lit=.66)
    for name,strength in [('Face',.19),('Back',.44)]:
        mat=material(name,tex=name+'.png',pbr=name+'-ORM.png',normal=strength)
        if (art/(name+'-N.png')).exists():
            img=mat.node_tree.nodes.get('Normal Map').inputs['Color'].links[0].from_node
            img.image=bpy.data.images.load(str(art/(name+'-N.png')),check_existing=True)
            img.image.colorspace_settings.name='Non-Color'
            mat.node_tree.links.remove(img.inputs['Vector'].links[0])
            mat.node_tree.nodes.get('Normal Map').inputs['Strength'].default_value=.63
        if chroma:
            shader=mat.node_tree.nodes.get('Principled BSDF')
            shader.inputs['Coat Weight'].default_value=.34
            shader.inputs['Coat Roughness'].default_value=.17
            shader.inputs['Thin Film Thickness'].default_value={'teal':379.,'indigo':325.,'pearl':430.}[sku.split('-')[-1]]
            shader.inputs['Thin Film IOR'].default_value=1.38
def shell(p):
    """Trace CAD-like halves around a common perimeter with one fitted UV per side."""
    ring=np.concatenate((rim,rim[-2:0:-1]*[-1.,1.]),axis=0).astype('f')
    ring=ring[::-1]
    norm=np.roll(ring,-1,axis=0)-np.roll(ring,1,axis=0)
    norm=norm[:,::-1]*[-1,1];norm=norm/np.linalg.norm(norm,axis=1)[:,None]
    n=len(ring)
    # Dense tangent rows at the split preserve a smooth edge around the heel.
    layers=[ring+norm*d for d in (.0,.055,.202,.49,.92,1.57,2.43,3.54)]
    a,b=np.mgrid[-80:81:1.48,-53:53:1.32]
    a[:,::2]+=.74
    close=signed(a,b)>4.25
    candidates=np.stack((a[close],b[close]),axis=1)
    seq=np.concatenate(layers+[candidates],axis=0)
    verts,edges,tri,_,_,_=geometry.delaunay_2d_cdt([Vector(tuple(v)) for v in seq],[],[list(range(n))],1,.0001)
    # Blender retains sampled points outside CDT's selected contour as loose
    # vertices. Drop those and preserve the ordered perimeter for the split.
    connected=sorted({i for t in tri for i in t})
    assert connected[:n]==list(range(n))
    key={a:i for i,a in enumerate(connected)}
    tri=[tuple(key[v] for v in t) for t in tri]
    arr=np.array([verts[i] for i in connected],dtype='f')
    x,y=arr.T
    d=signed(x,y)
    d[:n]=0
    f,b,split=shellfields(x,y,d)
    for rear,z,material_name in [(False,f,'Face'),(True,b,'Back')]:
        z=z.copy()
        z+=(-1 if rear else 1)*(.105+.045*step(d/.27))
        points=list(zip(x,y,z))
        uv=[project(a,b,rear) for a,b in zip(x,y)]
        faces=[tuple(reversed(t)) for t in tri] if rear else list(tri)
        obj=mesh(p,'Underbody • textured grip' if rear else 'Upper moulding',(0,0,0),points,faces,material_name,uv,True)
        if rear:back=obj
        else:front=obj
    pts=[(x[i]-norm[i,0]*.002,y[i]-norm[i,1]*.002,split[i]+dz) for dz in [-.112,.112] for i in range(n)]
    mesh(p,'Housing parting line',(0,0,0),pts,bridge(n,2),'Baffle',smooth=True)
    return front,back

def conduit(p,name,pts,r,m,sections=8,closed=False):
    """Constant-width piping with a parallel frame on a curved exterior."""
    vertices=[];faces=[]
    n=len(pts)
    direction=Vector((0,0,1))
    for i,c in enumerate(pts):
        t=(Vector(pts[(i+1)%n if closed else min(i+1,n-1)])-Vector(pts[i-1 if closed else max(i-1,0)])).normalized()
        u=t.cross(direction).normalized()
        if u.length<.1:u=t.cross(Vector((0,1,0))).normalized()
        direction=u.cross(t).normalized()
        vertices.extend([Vector(c)+r*(cos(j*tau/sections)*u+sin(j*tau/sections)*direction) for j in range(sections)])
    faces=bridge(sections,n)
    if closed:
        for j in range(sections):
            i=(n-1)*sections
            faces.append((i+j,i+(j+1)%sections,(j+1)%sections,j))
    else:faces+=[tuple(reversed(range(sections))),tuple(range((n-1)*sections,n*sections))]
    return mesh(p,name,(0,0,0),vertices,[tuple(reversed(t)) for t in faces],m,smooth=True)
def seam(p,marks,r=.137,mat='cavity',back=False):
    line=sample(marks,.52)
    z=shellfields(*line.T)[int(back)]
    pts=[(x,y,h+(-.137 if back else .137)) for (x,y),h in zip(line,z)]
    return conduit(p,'Parting line',pts,r,mat,6)
def joystick(p,side,x,y,base='graphite',ring='alloy',thumb='Stick elastomer'):
    z=face(x,y)+.17
    size=1 if sony else 1.015
    # Flared seat, separate low-friction race and a swivel centred inside the boot.
    lathe(p,'Stick • flared well',(x,y,z),[(14,-3.37),(13.77,-1),(13.22,.13),(12.73,.61),(11.1,3.37),(10.79,3.55),(10.19,3.6),(9.66,3.4),(9.54,3.21),(9.54,1.16)],base,n=68)
    torus(p,'Low friction ring',(x,y,z+3.39),9.83,.23,'Rim' if sony and not (edge or wilds) else ring,n=60)
    rail(p,'Socket',(x,y,z+1.2),9.65,.32,'cavity',edge=.04,n=60)
    pivot=node(side+'3',p,(x,y,z-5.8),action='stick',label=side)
    lathe(pivot,'Ball joint',(0,0,0),[(12.12*cos(a),12.12*sin(a)) for a in np.linspace(.24,1.23,16)],ring,n=56)
    lathe(pivot,'Stem',(0,0,0),[(5.25,10.53),(4.83,10.88),(4.62,11.24),(4.62,14.13),(5.58,14.31),(7.04,14.53)],ring,n=52)
    if sony:
        profile=[(6.2,13.64),(8.3,13.95),(8.91,14.29),(9.25,14.91),(9.27,15.47),(9.06,16.31),(8.6,17.33),(8.1,17.89),(7.21,18.08),(6.72,18.04),(6.08,17.83),(5.47,17.52),(4.84,17.04),(4.23,16.9),(3.44,16.88),(2.2,16.87),(.18,16.86)]
    else:
        profile=[(6,13.6),(8.27,13.83),(8.96,14.1),(9.13,14.39),(9.13,15.46),(8.93,16.19),(8.63,16.58),(8.22,16.85),(7.77,16.98),(7.39,17.01),(6.57,16.87),(5.77,16.61),(4.83,16.49),(3,16.44),(1,16.41)]
        for k,h in enumerate([16.93,16.99,17.,16.965,16.9]):
            torus(pivot,'Thumb ridge',(0,0,h),7.065+k*.234,.079,'silicone',n=62,segments=6)
    lathe(pivot,'Thumb pad',(0,0,0),profile,thumb,n=76)

def usbc(p,at,ax='t'):
    form(p,'USB opening',at,(9.78,3.5,3.5),1.74,'Bore',.13,ax)
    form(p,'Type C • shield',shift(at,(0,0,1.67),ax),(9.28,3.12,.29),1.55,'metal',.055,ax)
    form(p,'Port interior',shift(at,(0,0,1.818),ax),(8.81,2.73,.08),1.36,'cavity',.025,ax)
    form(p,'USB tongue',shift(at,(0,0,1.928),ax),(6.46,.76,.33),.265,'graphite',.062,ax)
    for i in range(12):
        form(p,'USB contact',shift(at,((i-5.5)*.457,.195,2.083),ax),(.19,.27,.031),.04,'Contact finish',.01,ax,2,1)
def audio(p,at,ax='d'):
    rail(p,'TRRS ● 3.5',at,2.895,1.75,'rim' if 'rim' in mats else 'Rim',ax,.1,42)
    rail(p,'Jack sleeve',shift(at,(0,0,.9),ax),2.5,.19,'cavity',ax,.043,42)
    torus(p,'Jack • shield',shift(at,(0,0,.961),ax),1.88,.137,'metal',ax,n=44)
