"""The transparent OEM profile used by CENTAURI. Millimetres, right / back / up."""
from mill import *
import mill
from centauri_print import FINISH,field
from math import atan2,hypot

FOOT=5.035
def span(b,k,U,V):
    return (k.x-U/2)*b.column,(V/2-k.y)*b.row+b.offset

def anchors(k):
    # Three collars per long key, including the two independent slide guides.
    if k.w>5:return [-49.96,0,49.96]
    if k.w>=2:return [-11.91,0,11.91]
    return [0]

def frost(face,bar):
    # Repeated mould grain in tangent space, only on the frosted crown.
    # Scale follows the physical print pitch despite the two atlas sizes.
    nt=face.node_tree
    if nt.nodes.get('Frost film'):return
    uv=nt.nodes.new('ShaderNodeTexCoord');uv.location=(-1180,-352)
    uvmap=nt.nodes.new('ShaderNodeMapping');uvmap.location=(-967,-352)
    uvmap.inputs['Scale'].default_value=(10.19,1.581,1) if bar else (16.82,5.263,1)
    tex=nt.nodes.new('ShaderNodeTexImage');tex.location=(-733,-352)
    tex.image=bpy.data.images.load(str(mill.B.path/'textures'/'Frost.png'),check_existing=True)
    tex.image.colorspace_settings.name='Non-Color'
    tex.extension='REPEAT'
    nrm=nt.nodes.new('ShaderNodeNormalMap');nrm.name='Frost film';nrm.location=(-337,-352)
    nrm.inputs['Strength'].default_value=.116 if bar else .138
    nt.links.new(uv.outputs['UV'],uvmap.inputs['Vector'])
    nt.links.new(uvmap.outputs['Vector'],tex.inputs['Vector'])
    nt.links.new(tex.outputs['Color'],nrm.inputs['Color'])
    nt.links.new(nrm.outputs['Normal'],nt.nodes.get('Principled BSDF').inputs['Normal'])

def surfaces(k,code):
    n=mill.N
    top,col,lit,opacity,trans,inner=FINISH[n][code]
    bar=k.label=='Space'
    satin=(.093,.298) if n==1 else (.109,.247)
    if n==2:
        wall=material('PC • drafted shell '+code+' RGB',col,.041,.004,led='Lens-'+code+'.png',brightness=.94 if code=='carbon' else 1.418,coat=.258)
        inputs=wall.node_tree.nodes.get('Principled BSDF').inputs
        inputs['Emission Color'].links[0].from_node.label='South-facing diffuser'
        # Tint the illumination with the PC body colour in a dedicated
        # emission texture. The upper print stays on a different material.
        inputs['Specular IOR Level'].default_value=.401
    else:wall=material('PC • drafted shell '+code,col,satin[0],.006,coat=satin[1])
    lip=material('PC • polished lip '+code,col,.081,.017,coat=.49)
    for part,v in [(wall,trans),(lip,trans*.736)]:
        inp=part.node_tree.nodes.get('Principled BSDF').inputs
        inp['Transmission Weight'].default_value=v
        inp['Coat Roughness'].default_value=.099
        inp['IOR'].default_value=1.58
        part.use_backface_culling=True
    inside=material('PC • inside '+code,inner,.259,.011,.224 if n==1 else .273,coat=.092)
    socket=material('PC • diffused insert '+code,inner,.323,.018,.673,coat=.14)
    face=material('RGB • Crown • UV-printed'+(' / bar' if bar else ''),'ffffff',.413 if bar else .384,
        .003,.972,'LongKey.png' if bar else 'Crown.png','LongKeyLight.png' if bar else 'Shine.png',.948 if bar else 1.013 if n==1 else .831,coat=.067)
    if n==2:
        frost(face,bar)
        # Rough diffusion film sits on top of the clear moulding. Restrict
        # the broad white specular lobe to the edges of the bare PC.
        bs=face.node_tree.nodes.get('Principled BSDF').inputs
        bs['Coat Weight'].default_value=.016
        bs['Specular IOR Level'].default_value=.283
        bs['Roughness'].default_value=.461
        bs['Emission Strength'].default_value=1.247 if bar else 1.326
        for layer,opacity0 in ((inside,.197),(socket,.683)):
            layer.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=opacity0
    return wall,lip,inside,socket,face

def collar(q,x,z,poly,stem):
    # Closed cross-shaped opening in a rounded clear sleeve. The sliding white
    # cross and its pedestal are mobile. Their carrier, lens and plate are fixed.
    a,b=2.177,.695
    cross=[(a,b),(b,b),(b,a),(-b,a),(-b,b),(-a,b),(-a,-b),(-b,-b),(-b,-a),(b,-a),(b,-b),(a,-b)]
    fine=[]
    for j,(u,v) in enumerate(cross):
        r,s=cross[(j+1)%12]
        fine.extend([(u,v),((u+r)/2,(v+s)/2)])
    def arc(r,h):
        def radius(u,v):
            # Rounded cruciform shoulder visible through the Unit 02
            # frost film. Keep enough stock around the four 2.177 mm ends.
            if mill.N!=2 or h<z-1.625:return r
            lobes=((u*u-v*v)/(u*u+v*v))**2
            return r*(.79+.21*lobes)
        return [(x+radius(u,v)*u/hypot(u,v),radius(u,v)*v/hypot(u,v),h) for u,v in fine]
    def upright(t,h):
        return [(x+u*t,v*t,h) for u,v in fine]
    rings=[arc(2.47,.094),arc(2.619,.236),arc(2.708,z-1.62),arc(3.01,z-.67),arc(3.08,z-.12),
           upright(1.,z-.12),upright(1.,.21),upright(1.044,.094)]
    rings.append(rings[0])
    q.sweep(rings,poly,False,False)
    q.sweep([upright(.92,-.99),upright(.952,z-.37),upright(.886,z-.193)],stem,smooth=False)
    q.block((x,0,-.513),(4.49,4.49,.982),stem,.78,.094,2)

def crown(k,at,uv,stem):
    b=mill.B;n=mill.N
    wall,rim,inner,socket,ink=surfaces(k,uv[4])
    x0,y0,x1,y1=uv[:4]
    bar=k.label=='Space'
    # Section measured at F1, tilde, Tab, Caps, left Shift, Ctrl in profile.jpg.
    # The head is a compact rounded rectangle and the foot has tighter corners.
    w=k.w*b.column-.87
    d=k.h*b.row-.75
    dx=w-(4.43 if bar else 5.79)
    dy=d-(4.85 if bar else 4.44)
    pitch=[.072,.078,.039,-.009,-.062,-.093][k.row]
    H=[8.97,9.035,8.504,8.212,8.904,9.286][k.row]
    if bar:H=9.366
    if n==2:
        # The photographed profile rises from the space bar to the Escape
        # key without a raised F bank. Measurements refer to the plate datum.
        pitch=[0.,.077,.029,-.028,-.078,-.102][k.row]
        H=9.918 if bar else [0.,11.225,9.782,9.033,9.765,9.981][k.row]
        dy=d-(5.146 if bar else 4.702)
        if not bar and k.w<=1.25:dx=w-5.318
    def top(x,y):
        u,v=x*2/dx,y*2/dy
        if bar:return H+.317*(1.-v*v)-.047*(u*u)-.032*y
        return H+pitch*y-(.469 if k.w<=1.25 else .255)*(1-u*u)-.041*(1-v*v)
    q=Mill()
    def loop(mx,my,r,h=None,z=0):
        # Sharper lower corners of the transparent Unit 02 skirts reflect
        # a narrow diagonal at the four ends of the frosted upper fillet.
        if n==2 and h is not None:r*=.491
        pts=outline(mx,my,r,5,11 if bar else 6)
        return q.loop([(x,y,h if h is not None else top(x,y)-z) for x,y in pts],
            [(x0+(x1-x0)*(.5+x/dx),1-y0-(y1-y0)*(.5-y/dy)) for x,y in pts])
    # Start under the crown. Wind the inner wall inward. The minimum thickness
    # is set across the real shoulder, independent of crown dish and key width.
    edge=loop(dx-1.159,dy-1.159,.79,z=1.1)
    q.face(edge[::-1],inner)
    for mx,my,r,h,dep,mat in [
        (dx-.5,dy-.5,.915,None,1.65,inner),(w-1.93,d-1.93,.63,-.29,0,inner),
        (w-1.881,d-1.881,.589,-.47,0,inner),(w-1.62,d-1.62,.651,-.647,0,rim),
        (w-.336,d-.336,.857,-.647,0,rim),(w-.087,d-.087,.924,-.55,0,rim),
        (w,d,.95,-.329,0,wall),(w-.09,d-.09,.98,.027,0,wall),
        (dx+1.14,dy+1.14,1.239,None,1.246,wall),(dx+.928,dy+.928,1.216,None,.671,wall),
        (dx+.744,dy+.744,1.163,None,.303,rim),(dx+.548,dy+.548,1.131,None,.118,rim),
        (dx+.264,dy+.264,1.021,None,.031,rim),(dx,dy,.948,None,0,rim)]:
        nxt=loop(mx,my,r,h,dep)
        if n==2 and mat==wall:
            # The clear lower shell has its own projection. UV height
            # runs from the foot to the shoulder on each side. Avoid
            # contaminated samples from the adjacent printed crown.
            for i in edge+nxt:
                u0,v0,t0=(coord/S for coord in q.v[i])
                height=min(.984,max(.016,(t0+.647)/(H-.226)))
                q.uv[i]=(.5+min(.497,max(-.497,u0/14.92)),.5*height+(.5 if v0>0 else 0))
        q.skin(edge,nxt,mat);edge=nxt
    for t in (.924,.79,.599,.391,.211,.08):
        nxt=loop(dx*t,dy*t,.948*t)
        q.skin(edge,nxt,ink)
        edge=nxt
    pt=q.loop([(0,0,top(0,0))],[((x0+x1)*.5,1-(y0+y1)*.5)])[0]
    for i in range(len(edge)):q.face((edge[i-1],edge[i],pt),ink,True)
    for x in anchors(k):collar(q,x,top(x,0)-1.017,socket,stem)
    if bar:
        for x in [-38.2,-20.4,20.4,38.2]:
            q.block((x,0,H-2.11),(.421,10.47,1.912),inner,.146,.054,2)
    cap=q.finish(f'K{k.index+1:03} • {k.label}',f'02 • Keys / R{k.row}',at)
    tilt=atan(b.rise)
    cap.rotation_euler.x=tilt
    action(cap,'press',k.label,(0,-round(b.key_travel*cos(tilt)*S,7),-round(b.key_travel*sin(tilt)*S,7)))

def window(q,center,seq,mat):
    # A real hole in each switch housing, not a black square below the cross.
    x,y,z=center
    rings=[[(x+u,y+v,z+h) for u,v in outline(w,d,r,3)] for w,d,r,h in seq]
    q.sweep(rings+[rings[0]],mat,False,False)

def install(p):
    b=mill.B;n=mill.N
    keys,U,V=switches(b)
    uv=json.loads((b.path/'textures'/'uv.json').read_text())
    carrier=Mill();guide=Mill();optics=Mill()
    mount=material('FR4 • aperture edge','c38e99' if n==1 else 'c7b497',.408,.319,coat=.065)
    clear=material('PC • switch housing','f2e1e5' if n==1 else 'deeaed',.327,.01,.534 if n==1 else .654,coat=.226)
    top=material('Nylon • white rails','faf0f3' if n==1 else 'd7e1e3',.448,.011)
    stem=material('Magnetic • white cross','fffafa' if n==1 else 'f1f2ef',.319,.007)
    stop=material('Clip • return','87898a',.533,.086)
    fog=material('Internal bounce • well','8c979f',.677,.01)
    if n==2:
        mount=material('FR4 • gold exposed edge','dabe9d',.385,.465,coat=.09)
        clear=material('PC • clear switch housing','fffbf4',.218,.012,.491,coat=.242)
        top=material('Nylon • ivory upper','f8eee8',.412,.016)
        stem=material('Flip King • magnetic white','fffef8',.361,.004)
        lens=material('Lens • moulded facets','fff5ec',.237,.014,.453,coat=.098)
    caprot=Matrix.Rotation(atan(b.rise),3,'X')
    def place(q,start,at):
        base=Vector(at)*S
        for i in range(start,len(q.v)):
            q.v[i]=tuple(base+caprot@(Vector(q.v[i])-Vector((0,0,FOOT*S))))
    for k in keys:
        x,y=span(b,k,U,V);z=deck(y)+FOOT
        t0,t1,t2=[len(q.v) for q in (carrier,guide,optics)]
        code=field(n,k)
        color=FINISH[n][code][2]
        led=material('RGB • PC • diffusing bar '+color,color,.252,.028,brightness=1.473,coat=.139)
        # Each frame is edge-lit from its south side. The actual switch close-up
        # shows a pale FR4 plate, copper window, flat slider and white stem.
        window(carrier,(0,0,0),[(16.21,16.11,1.23,.29),(16.05,15.99,1.13,.51),
              (14.33,14.33,.921,.525),(14.31,14.31,.91,.23)],mount)
        window(carrier,(0,0,0),[(14.58,14.58,1.04,.18),(14.58,14.58,1.04,1.51),
               (13.88,13.98,.94,1.674),(7.91,7.91,.72,1.71),(7.91,7.91,.72,.183)],top)
        carrier.block((0,0,.299),(7.93,7.93,.28),fog,.75,.08,2)
        window(guide,(0,0,0),[(14.79,14.79,1.27,1.41),(14.77,14.77,1.226,1.77),
                (12.039,12.039,.86,3.61),(11.74,11.74,.806,3.76),(7.76,7.76,.83,3.78),
                (7.67,7.67,.81,1.46)],clear)
        window(carrier,(0,0,0),[(8.302,8.302,.612,1.713),(8.302,8.302,.612,3.788),
               (8.129,8.129,.582,3.886),(6.24,6.24,1.12,3.88),(6.066,6.066,1.114,1.68)],top)
        for s0 in [-1,1]:
            carrier.block((s0*6.66,1.91,1.85),(.792,4.16,.947),stop,.232,.081,2)
            guide.block((s0*5.32,.52,3.24),(.625,6.243,.57),clear,.195,.11,1)
        optics.block((0,-6.409,3.141),(8.498,1.547,1.433),led,.417,.204,2)
        if n==2:
            # Side rails and the serrated southern diffuser visible with Z
            # removed in stem.webp. Staggered hooks leave the stem unobstructed.
            for dx in (-1.,1.):
                guide.block((dx*6.135,-5.873,2.27),(1.579,2.013,1.791),clear,.265,.152,2)
                carrier.block((dx*4.676,-7.138,1.441),(1.832,1.457,1.134),top,.125,.131,3)
                guide.block((dx*5.113,-3.884,3.24),(1.216,2.312,.941),lens,.159,.081,1)
            for step in range(-8,9):
                guide.block((step*.412,-6.616,3.963),(.17,.854,.241),lens,.057,.047,1)
        if k.label=='Space' and n in (0,2):
            red=material('RGB • PC • space return','ff2013',.271,.01,brightness=1.412) if n==2 else led
            for sign in (-1,1):
                optics.block((sign*22.94,0,1.114),(4.312,3.709,1.434),red,.418,.24,3)
                guide.block((sign*22.94,0,1.806),(4.978,4.651,.543),clear,.884,.194,4)
        for a in anchors(k):
            if not a:continue
            window(carrier,(a,0,0),[(7.18,11.62,.93,.34),(7.16,11.52,.89,2.31),
                   (6.53,6.53,.78,2.46),(6.37,6.35,.88,.33)],stop)
            window(guide,(a,0,0),[(6.912,7.91,.52,2.34),(6.884,7.68,.44,4.314),
                  (6.279,6.346,.48,4.41),(6.23,6.25,.48,2.32)],top)
        if k.w>=2:
            carrier.block((0,6.872,1.14),(2*max(anchors(k))+.638,.866,.867),p.steel,.339,.19,3)
        for q,t in ((carrier,t0),(guide,t1),(optics,t2)):place(q,t,(x,y,z))
        crown(k,(x,y,z),uv[str(k.index)],stem)
    carrier.finish('Switch plate • FR4 apertures, clips and guides','01 • Switches')
    guide.finish('White magnetic switches • translucent shrouds','01 • Switches')
    optics.finish('Diffusers • south row','01 • Switches')
