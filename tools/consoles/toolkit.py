"""Millimetre design space, X right, Y up, Z towards viewer. Files store metres."""
import sys, bpy, math, json
from math import cos, sin, pi, tau, sqrt, atan2
from mathutils import Vector, Matrix
from pathlib import Path

root=Path(__file__).resolve().parents[2]
check=root/'.checks'/'consoles'
sku=sys.argv[sys.argv.index('--')+1]
directory=root/'collections'/'consoles'/sku
art=directory/'textures'
refs=directory/'references'
oled=sku=='switch-oled-totk'
sw2=sku=='switch2-zelda40'
lite=not oled and not sw2
gold=sku=='lite-hyrule'
sides={'f':((1,0,0),(0,1,0),(0,0,1)),'b':((-1,0,0),(0,1,0),(0,0,-1)),
       'l':((0,0,1),(0,1,0),(-1,0,0)),'r':((0,0,-1),(0,1,0),(1,0,0)),
       't':((1,0,0),(0,0,-1),(0,1,0)),'d':((1,0,0),(0,0,1),(0,-1,0))}
def xyz(v):return Vector((v[0],-v[2],v[1]))*.001
def oriental(axis):
    if type(axis)!=str:return axis
    return Matrix(sides[axis]).transposed()
def shift(p,d,axis='f'):return tuple(Vector(p)+oriental(axis)@Vector(d))
def spun(axis='f',angle=0):return oriental(axis)@Matrix.Rotation(angle,3,'Z')

def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC'
    scene.unit_settings.length_unit='MILLIMETERS'
    scene.view_settings.view_transform='Khronos PBR Neutral'
    scene.world=bpy.data.worlds.new('Soft neutral studio')
    scene.world.color=(.38,.38,.38)
    scene.name=sku
    scene.render.engine='CYCLES'
    scene.cycles.samples=9;scene.cycles.use_denoising=True
    bpy.context.preferences.filepaths.save_version=0
    return scene

def linear(color):
    if isinstance(color,(tuple,list)):return color
    def channel(i):
        t=int(color[i:i+2],16)/255
        return t/12.92 if t<=.04045 else ((t+.055)/1.055)**2.4
    return tuple(channel(i) for i in (0,2,4))+(1,)

mats={}
def material(name,hexcolor='ffffff',rough=.42,metal=0,tex=None,pbr=None,lit=0.,alpha=1.,normal=0.):
    if name in mats:return mats[name]
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=linear(hexcolor)
    tree=m.node_tree
    shader=tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=linear(hexcolor)
    shader.inputs['Roughness'].default_value=rough
    shader.inputs['Metallic'].default_value=metal
    shader.inputs['Alpha'].default_value=alpha
    if alpha<1:m.surface_render_method='BLENDED'
    if name in ('AR glass','glass','Self-lit display'):
        shader.inputs['Coat Weight'].default_value=.68 if name=='Self-lit display' else .43
        shader.inputs['Coat Roughness'].default_value=.079
        shader.inputs['IOR'].default_value=1.63
    if lit:
        shader.inputs['Emission Strength'].default_value=lit
        shader.inputs['Emission Color'].default_value=linear(hexcolor)
    def image(name,location,data=False):
        node=tree.nodes.new('ShaderNodeTexImage')
        node.location=location
        node.image=bpy.data.images.load(str(art/name),check_existing=True)
        if data:node.image.colorspace_settings.name='Non-Color'
        node.extension='EXTEND'
        node.label=name
        return node
    if tex:
        albedo=image(tex,(-530,400))
        tree.links.new(albedo.outputs['Color'],shader.inputs['Base Color'])
        if lit:tree.links.new(albedo.outputs['Color'],shader.inputs['Emission Color'])
    if pbr:
        channel=tree.nodes.new('ShaderNodeSeparateColor')
        channel.location=(-340,-12)
        packed=image(pbr,(-635,-50),True)
        tree.links.new(packed.outputs['Color'],channel.inputs['Color'])
        tree.links.new(channel.outputs['Green'],shader.inputs['Roughness'])
        tree.links.new(channel.outputs['Blue'],shader.inputs['Metallic'])
    if normal:
        micro=tree.nodes.new('ShaderNodeNormalMap');micro.location=(-249,-391)
        micro.inputs['Strength'].default_value=normal
        grain=image('Microfinish.png',(-582,-426),True)
        grain.extension='REPEAT'
        coords=tree.nodes.new('ShaderNodeTexCoord');coords.location=(-1085,-426)
        tiling=tree.nodes.new('ShaderNodeMapping');tiling.location=(-849,-426)
        tiling.inputs['Scale'].default_value=(1,2.3,1) if name.startswith('Joy') else (1,1,1) if name=='Stick elastomer' else (3.8,1.77,1)
        tree.links.new(coords.outputs['UV'],tiling.inputs['Vector'])
        tree.links.new(tiling.outputs['Vector'],grain.inputs['Vector'])
        tree.links.new(grain.outputs['Color'],micro.inputs['Color'])
        tree.links.new(micro.outputs['Normal'],shader.inputs['Normal'])
    mats[name]=m
    return m
def paint(name):
    return material(name,tex=name+'.png',pbr=name+'-ORM.png',normal=.31 if name in ('Joy L','Joy R') else .19 if name in ('Hylian crest','Hyrule') else .083)
def swatch(number):
    if type(number)==str:return mats[number] if number in mats else material(number,number)
    return number

def register(obj,p,at):
    col=p.users_collection[0] if p else bpy.context.scene.collection
    col.objects.link(obj)
    obj.parent=p
    obj.location=xyz(at)
    return obj
def node(name,p=None,at=(0,0,0),**props):
    if not p:
        col=bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
        o=bpy.data.objects.new(name,None)
        col.objects.link(o);o.location=xyz(at)
    else:o=register(bpy.data.objects.new(name,None),p,at)
    o.empty_display_size=.002
    for k,v in props.items():o[k]=v
    return o
def mesh(p,name,at,points,faces,m,uv=None,smooth=False):
    geo=bpy.data.meshes.new(name)
    geo.from_pydata([xyz(v) for v in points],[],faces)
    geo.update()
    if uv is not None:
        uvl=geo.uv_layers.new(name='Measured')
        uvl.data.foreach_set('uv',[k for loop in geo.loops for k in uv[loop.vertex_index]])
    if m:geo.materials.append(swatch(m))
    if smooth:geo.polygons.foreach_set('use_smooth',[True]*len(faces))
    return register(bpy.data.objects.new(name,geo),p,at)
def bridge(n,layers):
    faces=[]
    for i in range(layers-1):
        for j in range(n):
            a,b=i*n+j,i*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
    return faces
def loop(w,h,r,sub=10):
    if type(r) in (int,float):r=[r]*4
    for a,(x,y) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        rad=max(.002,min(r[a],w*.499 if max(r)<=w*.5 else w*.985,h*.499))
        for j in range(sub+1):
            angle=pi/2*(a+j/sub)
            yield x*(w*.5-rad)+rad*cos(angle),y*(h*.5-rad)+rad*sin(angle)
def form(p,name,at,size,r,m,edge=.12,axis='f',sub=9,n=4,face=None,rect=None,lip=None):
    """Rounded contour loft with independent front/back bevels and anisotropic lips."""
    w,h,depth=size
    if type(edge) in (int,float):edge=(edge,edge)
    back,front=[min(e,depth*.498,w*.45,h*.45) for e in edge]
    shape=[r]*4 if type(r) in (float,int) else list(r)
    coords=[];uv=[]
    mat=oriental(axis)
    for sign,amount in [(-1,back),(1,front)]:
        turns=range(n,-1,-1) if sign<0 else range(n+1)
        if not amount:turns=[0]
        for j in turns:
            angle=j/n*pi*.5
            fix=amount*(1-cos(angle))
            z=sign*(depth*.5-amount*(1-sin(angle)))
            # Reduce inset at the straight rail edge of a Joy-Con.
            dx=0;wid=w-2*fix
            if lip is not None:
                dx=lip*fix*.405;wid=w-1.19*fix
            points=list(loop(wid,h-2*fix,[max(.009,a-fix) for a in shape],sub))
            for x,y in points:
                x+=dx
                coords.append(mat@Vector((x,y,z)))
                u,v=(x/w+.5,y/h+.5)
                if rect:
                    x0,y0,x1,y1=rect;u=x0+u*(x1-x0);v=y0+v*(y1-y0)
                uv.append((u,v))
    num=len(points)
    faces=bridge(num,len(coords)//num)+[tuple(reversed(range(num))),tuple(range(len(coords)-num,len(coords)))]
    obj=mesh(p,name,at,coords,faces,m,uv if rect or face or (m and not type(m)==str) else None,True)
    obj.data.polygons[-2].use_smooth=False;obj.data.polygons[-1].use_smooth=False
    if face:
        obj.data.materials.append(swatch(face))
        for poly in list(obj.data.polygons)[-2-(n if front else 0)*num:-2]:poly.material_index=1
        obj.data.polygons[-1].material_index=1
    return obj
def machining(obj,width=.085,segs=3):
    bevel=obj.modifiers.new('Machined edge','BEVEL')
    bevel.width=width*.001;bevel.segments=segs
    bevel.harden_normals=True;bevel.limit_method='ANGLE';bevel.angle_limit=.41
    return obj
def outline(p,name,at,pts,depth,m,axis='f',edge=.068,uvfn=None):
    mat=oriental(axis)
    if sum(pt[0]*nxt[1]-pt[1]*nxt[0] for pt,nxt in zip(pts,pts[1:]+pts[:1]))<0:pts=list(reversed(pts))
    verts=[mat@Vector((x,y,z)) for z in [-depth/2,depth/2] for x,y in pts]
    n=len(pts);faces=bridge(n,2)+[tuple(reversed(range(n))),tuple(range(n,n*2))]
    uvs=[uvfn(x,y) for x,y in pts]*2 if uvfn else None
    obj=mesh(p,name,at,verts,faces,m,uvs)
    if edge:machining(obj,edge,3)
    return obj
def lathe(p,name,at,profile,m,axis='f',n=44,closed=False):
    mat=oriental(axis)
    verts=[mat@Vector((rad*cos(tau*j/n),rad*sin(tau*j/n),z)) for rad,z in profile for j in range(n)]
    faces=bridge(n,len(profile))
    if not closed:faces+=[tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))]
    tex=None
    if name=='Thumb pad':
        span=2*max(rad for rad,z in profile)
        tex=[(.5+rad*cos(tau*j/n)/span,.5+rad*sin(tau*j/n)/span) for rad,z in profile for j in range(n)]
    obj=mesh(p,name,at,verts,faces,m,tex,True)
    if not closed:obj.data.polygons[-2].use_smooth=False;obj.data.polygons[-1].use_smooth=False
    return obj
def rail(p,name,at,r,h,m,axis='f',edge=.05,n=36):
    e=min(h*.475,r*.75,edge)
    return lathe(p,name,at,[(r-e,-h/2),(r,-h/2+e),(r,h/2-e),(r-e*.23,h/2-e*.25),(r-e,h/2)],m,axis,n)
def torus(p,name,at,r,w,m,axis='f',n=44,segments=8):
    return lathe(p,name,at,[(r+w*cos(a*tau/segments),w*sin(a*tau/segments))for a in range(segments+1)],m,axis,n,True)
def caption(p,s,at,height,m,axis='f',angle=0,width=None):
    font=bpy.data.curves.new(s,'FONT');font.body=s
    font.align_x='CENTER';font.align_y='CENTER'
    font.size=height*.001*1.45;font.resolution_u=6
    font.extrude=.000009
    obj=register(bpy.data.objects.new('Mark '+s,font),p,at)
    obj.data.materials.append(swatch(m))
    orient=oriental(axis)@Matrix.Rotation(angle,3,'Z')
    obj.rotation_euler=(Matrix.Rotation(pi/2,3,'X')@orient).to_euler()
    if width:
        bpy.context.view_layer.update()
        if obj.dimensions.x>width*.001:obj.scale[0]*=width*.001/obj.dimensions.x
    return obj
def screw(p,at,r=.98,axis='b',cross=False):
    rail(p,'Screw seat',at,r*1.27,.105,'cavity',axis,.028,24)
    lathe(p,'Recessed steel screw',shift(at,(0,0,.019),axis),[(r,-.02),(r,.063),(.83*r,.112),(.57*r,.12)],'metal',axis,24)
    count=4 if cross else 3
    pts=[]
    for j in range(count):
        for a,k in [(-.22,.2),(-.197,.69),(.12,.69),(.24,.21)]:
            t=tau*j/count+(.0 if cross else .41)+a
            pts.append((r*k*cos(t),r*k*sin(t)))
    outline(p,'Screw drive',shift(at,(0,0,.151),axis),pts,.025,'cavity',axis,0)
def press(p,name,at,move='0,0,-0.00072',action='press'):
    return node(name,p,at,action=action,label=name,move=move)
def carve(p,obj,cutters):
    """Difference operation on a group of disjoint cutters in model space."""
    if not cutters:return
    bpy.context.view_layer.update()
    verts=[];faces=[]
    for cutter in cutters:
        mat=cutter.matrix_local.copy()
        count=len(verts)
        verts.extend([mat@point.co for point in cutter.data.vertices])
        faces.extend([tuple(count+i for i in f.vertices) for f in cutter.data.polygons])
        bpy.data.objects.remove(cutter,do_unlink=True)
    data=bpy.data.meshes.new('Cut path')
    data.from_pydata(verts,[],faces)
    cutter=register(bpy.data.objects.new('Cutters',data),p,(0,0,0))
    mod=obj.modifiers.new('Port openings','BOOLEAN');mod.operation='DIFFERENCE'
    mod.object=cutter;mod.solver='EXACT'
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter,do_unlink=True)
    if len(obj.data.polygons)<8:raise ValueError('Invalid cut '+obj.name)
def slot(p,at,size,r,axis='f'):
    return form(p,'Cut',at,size,r,None,0,axis,6)
def materials():
    for name,base,rough,metal in [
      ('metal','505159',.37,.57),('steel','9c9fa4',.29,.77),('alloy','383a41',.36,.52),
      ('pogo','dfad4c',.28,.73),('glass','12151c',.068,.068),('cavity','07090b',.66,0),
      ('rail','24262b',.35,.46),('face','282931',.45,.03),('graphite','33353a',.42,.1),
      ('silicone','252629',.66,.01),('rubber','1a1b1d',.75,.02),('white','ebeae6',.44,.045),
      ('silver','c4c4c0',.4,.15),('key','303035',.43,.07),('darkmark','0b0a0d',.54,0),
      ('brightmark','e9e9eb',.46,.035),('ink','b3b3b5',.5,0),('gold','e2bc70',.39,.29),
      ('brass','aa8c59',.44,.25),('turquoise','00b3b6',.48,.02),
      ('jadeL','426f5a',.39,.24),('jadeR','77ad92',.4,.29),('umber','766344',.44,.23),
      ('warmwhite','f0eee7',.39,.05),('edge','14161a',.36,.21),('pale','dedbd6',.6,.03)]:
        material(name,base,rough,metal)
    material('LED','a0e989',.55,.04,lit=.24)
    material('AR glass','334354',.06,.26,alpha=.091)
