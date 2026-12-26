"""Fabrication primitives in millimetres. (x, y, z) = right, down from shoulder, out of faceplate."""
import bpy, bmesh
from math import pi, sin, cos, sqrt, atan2, tau, acos, hypot
from mathutils import Vector
from pathlib import Path
import os, json
ROOT=Path(__file__).resolve().parents[2]
TRIAL=ROOT/'.checks/pads-cn'
TRIAL.mkdir(parents=True,exist_ok=True)
def clamp(a,lo=0,hi=1):return min(hi,max(lo,a))
def lerp(a,b,f):return a+(b-a)*f
def ease(a,b,t):
    f=clamp((t-a)/(b-a))
    return f*f*(3-2*f)
def curve(seq,t):
    if t<=seq[0][0]:return seq[0][1]
    for i in range(len(seq)-1):
        x0,y0=seq[i]; x1,y1=seq[i+1]
        if t<=x1:
            xa,ya=seq[max(i-1,0)];xb,yb=seq[min(i+2,len(seq)-1)]
            a=(y1-ya)/(x1-xa)*(x1-x0)
            b=(yb-y0)/(xb-x0)*(x1-x0)
            u=(t-x0)/(x1-x0)
            return y0+u*(a+u*(3*(y1-y0)-2*a-b+u*(a+b+2*(y0-y1))))
    return seq[-1][1]
def knots(a,b,n):
    return [lerp(a,b,i/n) for i in range(n+1)]
def clustered(a,b,n):
    return [lerp(a,b,.5-.5*cos(pi*i/n)) for i in range(n+1)]
def catloop(controls,n=5):
    nodes=[]
    for j in range(len(controls)):
        u,v,w,x=[controls[(j+k)%len(controls)] for k in [-1,0,1,2]]
        for i in range(n):
            t=i/n
            nodes.append(tuple(b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a))) for a,b,c,d in zip(u,v,w,x)))
    return nodes
def loop(w,d,r,n=8,cx=0,cy=0):
    points=[]
    r=min(w/2-.0001,d/2-.0001,r)
    for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(n):
            a=pi/2*(i+j/(n-1))
            points.append((cx+sx*(w*.5-r)+r*cos(a),cy+sy*(d*.5-r)+r*sin(a)))
    return points
def circle(r,n=64,cx=0,cy=0):
    return [(cx+r*cos(i*tau/n),cy+r*sin(i*tau/n)) for i in range(n)]
def loft(n,m,wrap=False):
    return [(i*n+j,i*n+(j+1)%n,(i+1)%m*n+(j+1)%n,(i+1)%m*n+j) for i in range(m if wrap else m-1) for j in range(n)]
def skin(rings,solid=True,wrap=False):
    n=len(rings[0])
    v=[p for row in rings for p in row];f=loft(n,len(rings),wrap)
    if solid and not wrap:
        f+=[tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))]
    return v,f
def local(v):return Vector((v[0]*.001,-v[2]*.001,-v[1]*.001))
def linear(v):
    a=int(v,16)/255.
    return a/12.92 if a<=.04045 else ((a+.055)/1.055)**2.4
def color(hex):
    hex=hex.lstrip('#')
    return tuple(linear(hex[i:i+2]) for i in [0,2,4])+(1,)
class Assembly:
    def __init__(self,id,length,height):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.id=id
        self.path=ROOT/'collections/controllers'/id
        for s in ['source','model','references','textures']:(self.path/s).mkdir(parents=True,exist_ok=True)
        self.scene=bpy.context.scene
        self.scene.name=id
        self.scene.unit_settings.system='METRIC'
        self.scene.unit_settings.length_unit='MILLIMETERS'
        self.scene.view_settings.view_transform='Khronos PBR Neutral'
        self.images={}
        self.mats={}
        self.center=(0,length/2,height/2)
        self.layers={}
        self.layer('01 · Housing')
        self.root=self.obj(id,None,None,self.center)
        self.root.empty_display_size=.002
        self.black=self.mat('Underlay · shadow','0e0e12',.5)
        self.polymer=self.mat('Carrier · graphite','222228',.4)
        self.ivory=self.mat('Opaque · ivory','f5f6f8',.38)
        self.steel=self.mat('Steel · satin','a2a3a8',.32,.85)
        self.rubber=self.mat('Rubber · tread','1b1c22',.67)
    def layer(self,name):
        if name not in self.layers:
            c=bpy.data.collections.new(name)
            self.scene.collection.children.link(c)
            self.layers[name]=c
        self.active=self.layers[name]
    def obj(self,name,data,parent=None,origin=None):
        o=bpy.data.objects.new(name,data);self.active.objects.link(o)
        o.parent=parent
        o.location=local(origin or self.center)-local(self.center)
        if parent is not None:o.location-=parent.location
        return o
    def empty(self,name,at,action=None,label=None,move=None,turn=None):
        item=self.obj(name,None,self.root,at)
        item.empty_display_type='ARROWS';item.empty_display_size=.0038
        if action:item['action']=action
        if label:item['label']=label
        if turn:item['turn']=turn
        if move:item['move']=move
        return item
    def image(self,tex,data=False):
        if tex not in self.images:
            file=self.path/'textures'/tex
            if not file.suffix:file=file.with_suffix('.png')
            im=bpy.data.images.load(str(file))
            if data:im.colorspace_settings.name='Non-Color'
            self.images[tex]=im
        return self.images[tex]
    def mat(self,name,hex,rough=.43,metal=.015,tex=None,coat=None,glow=0):
        if name in self.mats:return self.mats[name]
        m=bpy.data.materials.new(name)
        m.use_nodes=True;m.diffuse_color=color(hex)
        nt=m.node_tree
        p=nt.nodes.get('Principled BSDF')
        p.inputs['Base Color'].default_value=color(hex)
        p.inputs['Metallic'].default_value=metal
        p.inputs['Roughness'].default_value=rough
        if glow:
            p.inputs['Emission Color'].default_value=color(hex)
            p.inputs['Emission Strength'].default_value=glow
        if tex:
            node=nt.nodes.new('ShaderNodeTexImage');node.image=self.image(tex)
            node.location=(-730,280);node.label=tex
            nt.links.new(node.outputs['Color'],p.inputs['Base Color'])
        if coat:
            ntor=nt.nodes.new('ShaderNodeTexImage');ntor.image=self.image(coat,True)
            ntor.location=(-822,-62);ntor.label=coat
            sep=nt.nodes.new('ShaderNodeSeparateColor');sep.location=(-461,-61)
            nt.links.new(ntor.outputs['Color'],sep.inputs[0])
            nt.links.new(sep.outputs[1],p.inputs['Roughness'])
            nt.links.new(sep.outputs[2],p.inputs['Metallic'])
        self.mats[name]=m
        return m
    def microfinish(self,materials,texture,strength,scale=24):
        # Project a separate high-density UV channel on the shell only, so printed artwork keeps its own registration.
        for material in materials:
            nt=material.node_tree
            uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='Grain';uv.location=(-942,-518)
            node=nt.nodes.new('ShaderNodeTexImage');node.image=self.image(texture,True)
            node.location=(-729,-508)
            bump=nt.nodes.new('ShaderNodeNormalMap');bump.uv_map='Grain';bump.location=(-368,-495)
            bump.inputs['Strength'].default_value=strength
            nt.links.new(uv.outputs[0],node.inputs[0])
            nt.links.new(node.outputs[0],bump.inputs['Color'])
            nt.links.new(bump.outputs[0],nt.nodes.get('Principled BSDF').inputs['Normal'])
        for o in tuple(self.scene.objects):
            if o.type!='MESH' or not any(m in materials for m in o.data.materials):continue
            me=o.data
            if not me.uv_layers:me.uv_layers.new(name='Surface')
            grain=me.uv_layers.new(name='Grain')
            uv=[0.]*(len(me.loops)*2)
            for f in me.polygons:
                axis=max(range(3),key=lambda i:abs(f.normal[i]))
                for i in f.loop_indices:
                    v=(me.vertices[me.loops[i].vertex_index].co+o.location)*(1000./scale)
                    uv[i*2],uv[i*2+1]=[(v.y,v.z),(v.x,v.z),(v.x,v.y)][axis]
            grain.data.foreach_set('uv',uv)
            me.uv_layers.active_index=0
    def mesh(self,name,v,f,mat,parent=None,uv=None,origin=None,bev=0,shade=True,sharp=48,idx=None,recalc=True):
        object_center=origin or tuple((min(c)+max(c))*.5 for c in zip(*v))
        data=bpy.data.meshes.new(name)
        offset=local(object_center)
        data.from_pydata([local(p)-offset for p in v],[],f)
        data.update()
        if uv:
            attr=data.uv_layers.new(name='Surface')
            uvs=[uv(*p) for p in v] if callable(uv) else uv
            attr.data.foreach_set('uv',[j for l in data.loops for j in uvs[l.vertex_index]])
        for m in (mat if type(mat) in [list,tuple] else [mat]):data.materials.append(m)
        if idx:data.polygons.foreach_set('material_index',idx)
        if shade:data.polygons.foreach_set('use_smooth',[True]*len(f))
        if recalc or sharp:
            bm=bmesh.new();bm.from_mesh(data)
            if recalc:bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            bm.normal_update()
            if sharp:
                for e in bm.edges:
                    if e.is_manifold and e.calc_face_angle() > sharp*pi/180:e.smooth=False
            bm.to_mesh(data);bm.free()
        data.update()
        o=self.obj(name,data,parent or self.root,object_center)
        if bev:
            b=o.modifiers.new('Edge break','BEVEL');b.width=bev*.001
            b.limit_method='ANGLE';b.angle_limit=.49;b.segments=3;b.harden_normals=True
        return o
    def rings(self,name,rings,mat,wrap=False,**kwargs):
        v,f=skin(rings,True,wrap)
        return self.mesh(name,v,f,mat,**kwargs)
    def extrude(self,name,pts,height1,height2,mat,dim=2,**kwargs):
        def coord(x,y,h):
            return [(h,x,y),(x,h,y),(x,y,h)][dim]
        return self.rings(name,[[coord(x,y,h) for x,y in pts] for h in [height1,height2]],mat,**kwargs)
    def box(self,name,org,dims,mat,bev=.09,parent=None):
        x,y,z=org;a,b,c=[i*.5 for i in dims]
        return self.extrude(name,[(x-a,y-b),(x+a,y-b),(x+a,y+b),(x-a,y+b)],z-c,z+c,mat,bev=bev,parent=parent)
    def axle(self,name,org,profile,mat,parent,dim=0,n=80,wrap=True):
        return self.rings(name,[[tuple(a+b for a,b in zip(org,[(s,h,k),(h,s,k),(h,k,s)][dim])) for h,k in circle(r,n)] for s,r in profile],mat,wrap=wrap,parent=parent,sharp=52)
    def save(self):
        scene=self.scene
        for obj in scene.objects:
            if obj.type=='MESH' and 'Chassis · bevel' in obj.name:
                for f in obj.data.polygons:
                    if abs(f.normal.z)>.99999:f.use_smooth=False
        bpy.context.view_layer.update()
        bounds=[o.matrix_world @ Vector(v.co) for o in scene.objects if o.type=='MESH' for v in o.data.vertices]
        dims=[round((max(c)-min(c))*1000,3) for c in zip(*bounds)]
        print('MM envelope:',dims,'meshes',len(scene.objects),'textures',len(self.images),flush=True)
        for area in bpy.context.screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active;space.clip_start=.0001
                space.shading.type='SOLID';space.shading.color_type='TEXTURE'
                space.region_3d.view_distance=.183
                space.region_3d.view_rotation=Vector((.37,1.5,-.45)).to_track_quat('-Z','Y')
                space.region_3d.view_perspective='ORTHO'
                space.overlay.show_overlays=False
        bpy.ops.object.select_all(action='DESELECT')
        scene.world=bpy.data.worlds.new('Neutral grey')
        scene.world.color=(.35,.35,.35)
        scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=True
        f=self.path/'model/display.glb'
        bpy.ops.export_scene.gltf(filepath=str(f),export_format='GLB',export_apply=True,export_yup=True,export_normals=True,export_texcoords=True,export_extras=True,export_cameras=False,export_lights=False,export_animations=False,export_materials='EXPORT',export_image_format='AUTO')
        for im in self.images.values():
            im.pack()
            rel='//../textures/'+Path(im.filepath).name
            im.filepath_raw=rel
            for pf in im.packed_files:pf.filepath=rel
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(self.path/'source/master.blend'),relative_remap=False,compress=True)
        print('Saved',self.id,f.stat().st_size,flush=True)
