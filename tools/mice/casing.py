"""Longitudinal and transverse sections of the shell, independent left and right controls."""
from assembly import *
def shell_volume(mouse,p,material):
    # Sections vary along length. The forebody pinches the nose without pinching the finger scoops.
    length=p.length
    ys=knots(p.nose,p.rear_start,143)+knots(p.rear_start,length-1.1,61)[1:]+[length-.76,length-.49,length-.25,length-.08,length-.03,length-.007,length-getattr(p,"tail_epsilon",.001)]
    for s in p.extra_y:
        if min(abs(s-y) for y in ys)>.04:ys.append(s)
    ys.sort()
    left,right=range(2)
    V=[];F=[];U=[];ix=[]
    def at(x,t,z,u=None):
        V.append((x,t,z))
        U.append(u or p.body_uv(x,t,z))
        return len(V)-1
    def face(seq,k=0):F.append(tuple(seq));ix.append(k)
    # Full roof, from left flank to right. The moving key plates have a recessed chassis.
    ratios=[sin(q*pi/2) for q in knots(-1,1,getattr(p,"angular_density",80))]
    roof=[];lower=[]
    for i,y in enumerate(ys):
        row=[]
        section=p.roof_ratios(y,ratios) if hasattr(p,'roof_ratios') else ratios
        for j,s in enumerate(section):
            x,t,z=p.roof(s,y)
            row.append(at(x,t,z))
            if i>0 and j>0:
                face((roof[-1][j-1],roof[-1][j],row[-1],row[-2]),
                     1 if p.inset(x,t,s) else 0)
        roof.append(row)
        bottom=[]
        for s in [-1,1]:
            bottom.append(at(*p.side(s,y,0)))
        lower.append(bottom)
    # Chamfered side walls. Channel for right-side printing uses an independent UV island.
    sides=[];slope=getattr(p,'wall_profile',[0,.018,.05,.10,.20,.36,.52,.68,.81,.9,.95,.98,1])
    for k in [left,right]:
        sign=-1 if k==left else 1
        curve_rows=[]
        for i,y in enumerate(ys):
            line=[]
            for j,s in enumerate(slope):
                if j==0:line.append(lower[i][k])
                elif j==len(slope)-1:line.append(roof[i][0 if k==left else -1])
                else:line.append(at(*p.side(sign,y,s)))
                if i and j:
                    face((curve_rows[-1][j-1],curve_rows[-1][j],line[-1],line[-2]),0)
            curve_rows.append(line)
        sides.append(curve_rows)
    for i in range(1,len(ys)):
        face((*lower[i-1],*reversed(lower[i])),1)
    # The front closure follows local side-wall height and charging-port recess.
    for i in [0,-1]:
        bottom=[lower[i][left]]
        la,ra=[V[q] for q in lower[i]]
        rim=p.roof_ratios(ys[i],ratios) if hasattr(p,'roof_ratios') else ratios
        for j,s in enumerate(rim[1:-1]):
            bottom.append(at(lerp(la[0],ra[0],.5+.5*s),p.base_front(s) if i==0 else la[1],la[2]))
        bottom.append(lower[i][right])
        # Replace one base face with the new contour as a closed fan.
        if i==0:face([*bottom,*reversed(lower[1])],1)
        else:face([*bottom,*reversed(lower[-2])],1)
        old=len(ys)-1 if i!=0 else 1
        first=next(k0 for k0,f0 in enumerate(F) if set(f0)==set(lower[old-1]+lower[old]))
        F.pop(first);ix.pop(first)
        prev=bottom
        for j,l in enumerate(slope[1:],1):
            row=[sides[left][i][j]]
            for m,s in enumerate(rim[1:-1],1):
                a,b=V[bottom[m]],V[roof[i][m]]
                if j==len(slope)-1:row.append(roof[i][m])
                else:
                    x=lerp(a[0],b[0],l)
                    t=lerp(a[1],b[1],l)
                    z=lerp(a[2],b[2],l)
                    if i==0:t=p.front_t(x,t,z,l)
                    row.append(at(x,t,z))
            row.append(sides[right][i][j])
            for m in range(1,len(row)):face((prev[m-1],prev[m],row[m],row[m-1]),0)
            prev=row
    return mouse.mesh('Monocoque · sculpted grip',V,F,[material,mouse.black],uv=U,idx=ix,sharp=58)

def subtract(mouse,body,cutter):
    bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active=body
    body.select_set(True)
    mod=body.modifiers.new('Aperture','BOOLEAN')
    mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    body.select_set(False)
    bpy.data.objects.remove(cutter,do_unlink=True)
    if not body.data.polygons:raise RuntimeError('Empty boolean: '+body.name)

def finger(mouse,p,sign,mat):
    """Mould a moving lever over the chassis with a true wheel opening and rolled edges."""
    org=(sign*p.hinge_x,p.hinge_y,p.peak(p.hinge_y)-2.12)
    action=mouse.empty('L · Primary' if sign<0 else 'R · Secondary',org,'press','左键' if sign<0 else '右键',turn='1,0,0,-'+str(p.press))
    inner=p.split
    n=54
    col=clustered(0,1,n)
    row=knots(0,1,93)
    # Use a cutout side boundary with local fillets rather than a photograph of a slit.
    x0=p.front_gap; y0=p.wheel_end
    y1=p.key_back
    outline=[]
    def grid(y):
        return (p.button_x(sign,y),p.button_edge(sign,y))
    # Parametric sections by a moving inner edge. Rows are crowded near the axle cutout.
    times=[0,.08,.16,.27,.41,.58,.76,1.1,1.55,2.1,2.68]+knots(3.25,y0-1.45,54)
    times+=knots(y0-1.25,y0-.37,9)+knots(y0-.31,y0+.34,16)+knots(y0+.48,y0+1.32,8)
    times+=knots(y0+1.55,y1-3.8,51)+clustered(y1-3.59,y1,16)
    front_slot=getattr(p,"slot_start",0)
    if front_slot:times=sorted(set(times+knots(front_slot-1.6,front_slot+1.6,28)))
    V=[];U=[];F=[];idx=[]
    for i,q in enumerate(times):
        inner_x=x0-(x0-inner)*ease(y0-.23,y0+.23,q)
        if q<.55:inner_x+=.55-sqrt(max(0,.55**2-(q-.55)**2))
        if q>y1-.3:inner_x+=.3-sqrt(max(0,.3**2-(q-(y1-.3))**2))
        if abs(q-y0)<=1.5:
            inner_x=x0-(x0-inner)*(.68*ease(y0-.24,y0+.24,q)+.32*ease(y0-1.4,y0+1.4,q))
        if front_slot and q<front_slot+1.6:inner_x=lerp(inner,x0,.81*ease(front_slot-.36,front_slot+.36,q)+.19*ease(front_slot-1.6,front_slot+1.6,q))
        for j,f in enumerate(col):
            y=q
            for _ in range(2):
                outer_x=p.button_x(sign,y)
                rd=p.button_rad
                if q>y1-rd:outer_x-=rd-sqrt(max(0,rd*rd-(q-y1+rd)**2))
                if q<1.1:outer_x-=1.1-sqrt(max(0,1.1**2-(q-1.1)**2))
                ax=lerp(inner_x,outer_x,f)
                y=q+p.button_toe(sign,ax)*(1-ease(0,25,q))
            if hasattr(p,"key_end"):y+=(p.key_end(ax)-y1)*ease(39.1,y1,q)
            x=sign*ax
            z=p.top(x,y)-p.slot_drop(x,y)
            w=min(q,y1-q,(outer_x-inner_x)*min(f,1-f))
            if hasattr(p,'edge_radius'):
                # Quarter round, sampled in the true distance to the corner.
                r=p.edge_radius
                if q>y1-rd and abs(x)>p.button_x(sign,y)-rd:
                    w=min(y1-q,rd-hypot(abs(x)-p.button_x(sign,y)+rd,q-y1+rd))
                z-=r-sqrt(max(0.,r*r-min(r,max(0.,r-w))**2))
            else:z-=.315*(1-ease(0,.51,w))
            V.append((x,y,z));U.append(p.click_uv(x,y,z))
            if i and j:
                b=i*(n+1)+j
                F.append((b-n-2,b-n-1,b,b-1));idx.append(0)
    side0=list(range(n+1))
    side1=[i*(n+1)+n for i in range(1,len(times))]
    side2=[(len(times)-1)*(n+1)+j for j in range(n-1,-1,-1)]
    side3=[i*(n+1) for i in range(len(times)-2,0,-1)]
    boundary=side0+side1+side2+side3
    # Inner shell follows every section, supporting full press motion.
    top_count=len(V)
    for j,(x,y,z) in enumerate(V[:top_count]):
        V.append((x,y,z-p.key_skin));U.append(U[j])
    for f in F.copy():F.append(tuple(top_count+j for j in reversed(f)));idx.append(1)
    for j,b in enumerate(boundary):
        prev=boundary[j-1]
        F.append((prev,b,b+top_count,prev+top_count));idx.append(1)
    mouse.mesh('Moulded switch cap',V,F,[mat,getattr(p,'cap_edge',mouse.black)],parent=action,uv=U,idx=idx,sharp=38)
    # A separate seal follows the rolled edge of the cap below its collision travel.
    gasket=[]
    for d,offset in [(-.56,2.2),(.28,2.42),(.49,2.35),(.49,2.18),(.30,2.12),(-.56,2.11)]:
        frame=[]
        for j,b in enumerate(boundary):
            x,t,z=V[b]
            x0,t0,_=V[boundary[j-1]]
            x1,t1,_=V[boundary[(j+1)%len(boundary)]]
            a=atan2(t1-t0,sign*(x1-x0))
            edge=d*(.25+.75*ease(.05,1.34,abs(x)-p.split))
            e=sign*sin(a)*edge
            dt=-cos(a)*edge
            x+=e;t=max(.07,t+dt)
            lift=ease(37,46,t)*1.18 if getattr(p,"raised_seal",False) else 0
            frame.append((x,t,p.top(x,t)-p.slot_drop(x,t)-offset+lift))
        gasket.append(frame)
    if not getattr(p,'integral_seal',False):mouse.rings('Travel seal · rim',gasket,mouse.black,wrap=True,sharp=32)
    x,y=org[0],p.hinge_y-2.7
    mouse.box('Internal lever pad',(x,y,p.top(x,y)-2.219),(4.4,4.02,1.63),mouse.black,.18,action)
    return action

def side_ink(mouse,body,mat,y0,y1,z0,z1,sign=1):
    """Apply the UV chart to the actual side polygons. A second shell would
    intersect on the tighter lower radius and clip the front of the inscription."""
    mesh=body.data
    slot=len(mesh.materials)
    mesh.materials.append(mat)
    offset=local(mouse.center)+body.location
    uv=mesh.uv_layers.get('Surface')
    positions=[(v.co+offset)*1000 for v in mesh.vertices]
    for f in mesh.polygons:
        x,y,z=(f.center+offset)*1000
        y=-y
        if x*sign<16 or not y0-3<y<y1+3 or not z0-2.1<z<z1+3.1:continue
        if abs(f.normal.x)<.31:continue
        f.material_index=slot
        for idx in f.loop_indices:
            u,t,h=positions[mesh.loops[idx].vertex_index]
            a=clamp((-t-y0)/(y1-y0),.002,.998)
            uv.data[idx].uv=(1-a if sign>0 else a,clamp((h-z0)/(z1-z0),.002,.998))
    mesh.update()

def side_label(mouse,p,mat,y0,y1,z0,z1,sign=1):
    # Conformal print over the measured wall, projected front-to-back from the right-hand view.
    U=[];V=[];F=[];count=92
    for i,v in enumerate(knots(0,1,20)):
        for j,u in enumerate(knots(0,1,count)):
            y=lerp(y1,y0,u if sign>0 else 1-u)
            z=lerp(z1,z0,v)
            x=p.side_x(sign,y,z)
            V.append((x+.039*sign,y,z));U.append((u,1-v))
            if i and j:
                b=i*(count+1)+j
                F.append((b-count-2,b-1,b,b-count-1))
    mouse.mesh('Right-hand tampo' if sign>0 else 'Left-hand tampo',V,F,mat,uv=U,recalc=False)

def side_button(mouse,p,controls,cap,index,depth=1.84):
    outline=catloop(controls,6)
    cy=sum(y for y,z in outline)/len(outline)
    cz=sum(z for y,z in outline)/len(outline)
    pos=(p.side_x(-1,cy,cz),cy,cz)
    action=mouse.empty('Thumb · '+str(index),pos,'press','侧键 '+str(index),move='0.00046,0,0')
    def section(scale,base):
        points=[]
        for y,z in outline:
            t=lerp(cy,y,scale);h=lerp(cz,z,scale)
            x=p.side_x(-1,t,h)
            points.append((x-base,t,h))
        return points
    # Separate fixed gap, inner lever, gently bevelled key face.
    layers=[section(1.122,-.14),section(1.116,.046),section(1.092,.098),section(.934,.144),section(.922,-.13)]
    mouse.rings('Thumb · shadow line',layers,mouse.black,sharp=29,wrap=True)
    layers=[section(.95,-.41),section(.97,.185),section(1,depth-.88),section(.993,depth-.74),section(.959,depth-.56),section(.835,depth-.075)]
    for s in [.797,.772,.63,.46,.29,.17,.059]:layers.append(section(s,depth+.094-.181*s*s))
    mouse.rings('Thumb switch paddle',layers,cap,parent=action,sharp=61)
