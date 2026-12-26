"""Each cap has a cylindrical dish, profiled rows, bevel, skirting and a switch stem."""
from mill import *
import mill

def mold(k,shade,isClear,paint):
    n=mill.N
    if n==3:
        # Cast PC: dense colour in the long, drafted path, diffuse on the top.
        cold=shade in ('45439f','3a3390','6359c8')
        clear={'ff8b17':'ffaf49','ed811d':'ff9447','333137':'5f5653','1ba25b':'3be881','45439f':'6056ba','6359c8':'7162d1','3a3390':'5645b7'}[shade]
        wall=material('PC • drafted shell '+shade,clear,.124,.015,1,coat=.37)
        rim=material('PC • polished lip '+shade,clear,.082,.031,1,coat=.55)
        for part,trans in ((wall,.78 if cold else .851),(rim,.634)):
            inputs=part.node_tree.nodes.get('Principled BSDF').inputs
            inputs['IOR'].default_value=1.575
            inputs['Transmission Weight'].default_value=trans
            inputs['Coat Roughness'].default_value=.129
            part.use_backface_culling=True
        wide=k.label=='Space'
        face=material('RGB • Crown • UV-printed'+(' / bar' if wide else ''),'ffffff',.428,.008,.93,
            'LongKey.png' if wide else 'Crown.png','LongKeyLight.png' if wide else 'Shine.png',.68,coat=.061)
        return wall,rim,face
    t=.3 if isClear else .464
    wall=material('RGB • PC • '+shade if isClear else 'PBT • '+shade,shade,.15 if isClear else .354,.036,.534 if isClear else 1,brightness=.31 if isClear else 0,coat=.33 if isClear else .065)
    rim=material('Rolled rim • '+shade,shade,t,.04,1,coat=.3)
    has_led=n!=7
    face=material(('RGB • ' if has_led else '')+'Crown • UV-printed','ffffff',.262 if isClear else .415,.031,.73 if n<5 else 1,'Crown.png','Shine.png' if has_led else None,(.95 if n in (5,6,8) else 1.15) if has_led else 0,coat=.15)
    return wall,rim,face

def key(k,at,uv,paint):
    b=mill.B;n=mill.N
    is_clear=n<5 or n==7 and uv[-1]=='149f95'
    mx=k.w*b.column-1.07;my=k.h*b.row-1.12
    space=k.label=='Space'
    dx=mx-(3.12 if space else 4.18 if is_clear else 4.24)
    dy=my-(3.06 if is_clear else 2.77)
    H=([9.25,9.28,8.81,8.36,8.98,9.51][k.row] if n<5 else [8.27,8.27,7.91,7.44,7.91,8.32][k.row] if n==7 else [7.96,7.86,7.48,7.11,7.58,7.95][k.row])
    incline=[.072,.066,.032,-.012,-.054,-.094][k.row]
    if space:incline=-.007
    def height(x,y):
        t=1-(2*x/dx)**2
        if space:return H+.21*(1-(2*y/dy)**2)
        return H+incline*y-(.49 if k.w<=1.25 else .41)*t-.087*(1-(2*y/dy)**2)
    if n==3:
        # The photographed crown is narrower than the foot. Preserve the
        # nearly flat long modifiers instead of extending the single-key dish.
        dx=mx-(3.90 if space else 5.12)
        dy=my-3.68
        incline=[0,.078,.045,.003,-.033,-.073][k.row] if not space else -.004
        H=[0,9.09,9.03,8.49,8.89,9.43][k.row]
        def height(x,y):
            u=2*x/dx;v=2*y/dy
            if space:return H+.31*(1-v*v)-.04*u*u
            return H+incline*y-(.412 if k.w<=1.25 else .239)*(1-u*u)-.061*(1-v*v)
    a,t,c,e=uv[:4]
    wall,rim,face=mold(k,uv[4],is_clear,paint)
    q=Mill()
    def edge(w,d,r,z=None,dep=0):
        outer=outline(w,d,r,6 if n==3 else 5,(10 if space else 6) if n==3 else (6 if space else 4))
        coords=[(a+(c-a)*(.5+x/dx),1-t-(e-t)*(.5-y/dy)) for x,y in outer]
        return q.loop([(x,y,height(x,y)-dep if z is None else z) for x,y in outer],coords)
    lo=edge(mx-.53,my-.53,1.043,-.62)
    mid=edge(mx,my,1.31,-.19)
    q.skin(lo,mid,rim)
    previous=mid
    if is_clear:
        inner=edge(mx-1.88,my-1.88,.85,-.61)
        q.skin(inner,lo,rim)
        if n==3:
            # The open underside returns to a thin shell below the frosted face.
            # Inward normals stay separate from the outer bevel's normals.
            shade=uv[4]
            liner=material('PC • inside '+shade,shade,.27,.012,.295,coat=.107)
            ledge=edge(mx-1.65,my-1.65,1.,-.24)
            skirt=edge(dx-.33,dy-.33,.82,dep=1.71)
            mould=edge(dx-1.39,dy-1.39,.70,dep=1.16)
            q.skin(ledge,inner,liner)
            q.skin(skirt,ledge,liner)
            q.skin(mould,skirt,liner)
            q.face(mould[::-1],liner)
    else:q.face(lo[::-1],wall)
    levels=((1.151,1.73,1.32),(.728,1.66,.66),(.398,1.54,.21),(0,1.36,0))
    if n==3:levels=((1.64,1.123,1.396),(.965,1.02,.502),(.68,.948,.174),(.361,.871,.034),(0,.805,0))
    for i,(w,r,z) in enumerate(levels):
        cur=edge(dx+w,dy+w,r,dep=z)
        q.skin(previous,cur,wall if i<2 else rim)
        previous=cur
    for sc in ((.91,.732,.526,.316,.147) if n==3 else (.78,.54,.28)):
        cur=edge(dx*sc,dy*sc,1.36*sc)
        q.skin(previous,cur,face)
        previous=cur
    center=q.loop([(0,0,height(0,0))],[((a+c)/2,1-(t+e)/2)])[0]
    for i in range(len(previous)):q.face((previous[i-1],previous[i],center),face,True)
    if n==3:
        # Spring sockets, cap-mounted cross and paired space-bar stabilisers.
        socket=material('PC • diffused insert '+uv[4],uv[4],.375,.008,.517,coat=.13)
        for x in ([-49.9,0,49.9] if space else [-11.91,0,11.91] if k.w>=2 else [0]):
            # Hollow collar with a dark cross visible underneath the crown.
            q.sweep([[(x+u,v,z) for u,v in disc(r,24)] for z,r in
                ((.52,2.35),(.49,2.53),(.71,2.67),(H-2.18,2.81),(H-1.57,3.19),(H-1.52,2.33))],
                socket,False,False)
            for dx0,dy0 in [(4.24,1.24),(1.24,4.24)]:
                q.block((x,0,H-2.7),(dx0,dy0,1.83),paint.film,.16,.084,2)
        if space:
            for x in [-35.4,-16.8,16.8,35.4]:q.block((x,0,H-2.45),(.59,11.59,2.12),socket,.18,.061,2)
    elif is_clear:
        # Polycarbonate injection ribs and the stem stay attached during travel.
        q.turned((0,0,0),[(1,2.81),(2,2.91),(H-1.7,3.04),(H-1.32,3.7)],wall,segments=12)
        q.block((0,0,H-2.47),(4.64,1.47,2.45),rim,.12,.074,2)
        q.block((0,0,H-2.47),(1.47,4.64,2.45),rim,.12,.074,2)
    o=q.finish(f'K{k.index+1:03} • {k.label}',f'02 • Keys / R{k.row}',at)
    o.rotation_euler.x=atan(b.rise)
    action(o,'press',k.label,(0,-round(b.key_travel*S,6),-round(b.key_travel*b.rise*S,7)))

def install(p):
    b=mill.B;n=mill.N
    if n in (0,1,2):
        import centauri_caps
        return centauri_caps.install(p)
    keys,U,V=switches(b)
    coord=json.loads((b.path/'textures'/'uv.json').read_text())
    plate=Mill();guide=Mill();sled=Mill()
    clear=material('Nylon • switch housing','312b46' if n==3 else '353039' if n in (2,5,8) else '4b5f78' if n in (0,1) else '657485',.283,.066,.471 if n in (6,8) else 1,coat=.1)
    slider=material('Magnet • slider',['608196','9b527b','f55339','45288d','5090d7','47474b','ea6332','29a6b2','dfd9c9'][n],.33)
    lever=material('HFX V2X • stabilizer','b32b33',.34,.67)
    for k in keys:
        x=(k.x-U/2)*b.column
        y=(V/2-k.y)*b.row+b.offset
        z=deck(y)
        # Locating clips, switch body, LED lens and stem. Only the crown moves.
        plate.block((x,y,z+.59),(14.86,14.86,1.89),p.film,.98,.15,2,tilt=b.rise)
        guide.block((x,y,z+2.35),(13.74,13.74,2.26),clear,1.06,.31,2,tilt=b.rise)
        if n in (6,8):
            # RX and HFX V2X use a guided square stem. Two crossed linkages
            # are visible through the housing. V2X also accepts cross mounts.
            for dx in (-1,1):
                plate.block((x+dx*3.11,y,z+3.49),(.89,6.99,3.17),slider,.21,.133,2)
                plate.block((x,y+dx*3.11,z+3.49),(5.38,.89,3.17),slider,.21,.133,2)
                for side in (-1,1):
                    if n==8:
                        plate.turned((x+dx*2.92,y+side*2.94,z+4.89),[(0,.487),(.244,.49)],p.void,segments=10)
                    plate.block((x+dx*4.64,y,z+2.41),(.66,9.27,.81),lever if side==1 and n==8 else p.black,.21,.11,2,rot=Matrix.Rotation(.294*side,3,'X'))
        else:plate.block((x,y,z+3.37),(6.67,6.67,2.04),slider,1.06,.27,2)
        if n!=6:plate.block((x,y,z+4.61),(1.37,4.49,2.49),slider,.19,.097,1)
        if n!=6:plate.block((x,y,z+4.61),(4.49,1.37,2.49),slider,.19,.097,1)
        for d in (-1,1):
            plate.block((x+d*6.9,y,z+2.1),(.67,4.13,1.6),p.steel,.29,.11,1)
        if n<5 or n==7:
            light=coord[str(k.index)][4]
            if n==3:
                prism=material('Light well • lip','0e1123',.62)
                plate.block((x,y-6.88,z+2.98),(10.28,2.07,.96),prism,.52,.17,2,tilt=b.rise)
                light='47fb91' if k.x<6.2 or light in ('1ba25b','ff8b17','ed811d') else '7675fe' if k.x<11 else '9adc4c'
                led=material('RGB • diffuser '+light,light,.246,.03,brightness=2.05)
            else:led=material('RGB • diffuser '+light,light,.205,.061,brightness=1.71)
        else:led=p.rgb
        sled.block((x,y-6.87,z+3.26),(9.17,1.46,1.37),led,.55,.23,2)
        if max(k.w,k.h)>=2:
            for side in (-1,1):
                j=side*(49.9 if k.w>5 else 11.91)
                sx=x+(j if k.w>1 else 0)
                sy=y+(j if k.h>1 else 0)
                plate.block((sx,sy,z+1.3),(6.32,11.69,3.34),p.film,.55,.25,2,tilt=b.rise)
                guide.block((sx,sy,z+3.91),(4.78,4.78,3.45),clear,.58,.25,2)
            if k.w>1:plate.block((x,y+5.99,z+2.39),(abs(j)*2,.96,1.25),p.steel,.39,.36,2)
        if n<5:
            for j in (-1,1):
                guide.block((x+j*5.8,y,z+3.51),(.59,7.1,.48),p.steel,.16,.039,2,tilt=b.rise)
                sled.block((x+j*4.95,y-2.5,z+3.54),(.93,3.64,.5),led,.24,.17,2)
            if n!=3:sled.turned((x,y,z+5.32),[(.17,2.23),(.5,2.23),(.87,1.99)],led,segments=16)
        key(k,(x,y,z+(5.71 if n<3 else 4.99 if n<5 else 5.24 if n==7 else 4.82)),coord[str(k.index)],p)
    plate.finish('Switch plate • clips, sliders and stabilizers','01 • Switches')
    guide.finish('Nylon switch housings','01 • Switches')
    sled.finish('Directional LED lenses','01 • Switches')
