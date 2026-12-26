"""Millimetre construction primitives for the Xbox controllers & audio. Author in Three.js axes XYZ."""
import bpy
from math import pi,cos,sin,sqrt,atan
from mathutils import Vector,Matrix
from archive import *
import json
S=.001
Z=Vector((0,0,1))
X=Vector((1,0,0))
Y=Vector((0,1,0))
def rgb(s):
    if not isinstance(s,str):return (*s[:3],1)
    return tuple((c/255/12.92 if c<11 else ((c/255+.055)/1.055)**2.4) for c in bytes.fromhex(s))+(1.,)

def init(n):
    global B,N,LIB,MATS
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    B=BOARDS[n];N=n
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.scene.unit_settings.length_unit='MILLIMETERS'
    LIB={};MATS={}
    bpy.context.scene.view_settings.view_transform='Standard'
    bpy.context.scene.name=B.id
    return B

def material(name,col,rough=.36,metal=0,alpha=1,texture=None,led=None,brightness=0,coat=.0):
    if name in MATS:return MATS[name]
    m=bpy.data.materials.new(name);MATS[name]=m
    m.use_nodes=True
    m.diffuse_color=(*rgb(col)[:3],alpha)
    bs=m.node_tree.nodes.get('Principled BSDF')
    val=bs.inputs
    val['Base Color'].default_value=rgb(col)
    val['Metallic'].default_value=metal
    val['Roughness'].default_value=rough
    val['Alpha'].default_value=alpha
    val['Coat Weight'].default_value=coat
    val['Coat Roughness'].default_value=.17
    if alpha<1:
        m.surface_render_method='BLENDED'
        m.use_transparency_overlap=False
        m.use_backface_culling=True
    def plug(imgname,socket,y):
        tex=m.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image=bpy.data.images.load(str(B.path/'textures'/imgname),check_existing=True)
        tex.location=(-480,y)
        tex.extension='EXTEND'
        m.node_tree.links.new(tex.outputs['Color'],val[socket])
        if socket=='Base Color' and alpha<1 and imgname.endswith("-alpha.png"):
            m.node_tree.links.new(tex.outputs['Alpha'],val['Alpha'])
    if texture:plug(texture,'Base Color',350)
    if brightness:
        val['Emission Color'].default_value=rgb(col)
        val['Emission Strength'].default_value=brightness
        if led:plug(led,'Emission Color',-60)
    return m

def link(o,group='00 • Chassis',parent=None,at=(0,0,0)):
    if group not in LIB:
        LIB[group]=bpy.data.collections.new(group)
        bpy.context.scene.collection.children.link(LIB[group])
    LIB[group].objects.link(o)
    o.location=Vector((at[0],-at[2],at[1]))*S
    if parent:o.parent=parent
    return o

def action(o,kind,label,move=None,turn=None):
    o['action']=kind;o['label']=label
    if move:o['move']=','.join(map(str,move))
    if turn:o['turn']=','.join(map(str,turn))
    return o

def outline(w,d,r=0,steps=4,sub=1):
    a=w*.5;b=d*.5;r=min(a-.0001,b-.0001,r)
    if r<=0:return [(a,b),(-a,b),(-a,-b),(a,-b)]
    loop=[]
    for q,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        for i in range(steps+1):
            t=(q+i/steps)*pi/2
            loop.append(((a-r)*sx+r*cos(t),(b-r)*sy+r*sin(t)))
        x,y=loop[-1]
        for i in range(1,sub):
            if q%2==0:loop.append((x*(1-2*i/sub),y))
            else:loop.append((x,y*(1-2*i/sub)))
    return loop

def disc(r,seg=20):
    return [(r*cos(2*pi*i/seg),r*sin(2*pi*i/seg)) for i in range(seg)]

class Mill:
    def __init__(self):
        self.v=[]; self.uv=[]; self.f=[]; self.mat=[]; self.idx=[];self.sm=[];self.mapped=False
    def loop(self,points,uv=None):
        i=len(self.v)
        self.v.extend([(a*S,-c*S,b*S) for a,b,c in points])
        if uv:self.mapped=True
        self.uv.extend(uv if uv else [(0,0)]*len(points))
        return tuple(range(i,i+len(points)))
    def face(self,points,m,smooth=False):
        self.f.append(tuple(points))
        if m not in self.mat:self.mat.append(m)
        self.idx.append(self.mat.index(m))
        self.sm.append(smooth)
    def skin(self,lo,hi,m,smooth=True):
        assert len(lo)==len(hi)
        for q in range(len(lo)):
            self.face((lo[q-1],lo[q],hi[q],hi[q-1]),m,smooth)
    def sweep(self,rings,mat,top=True,base=True,smooth=True):
        prev=None
        for i,pts in enumerate(rings):
            v=self.loop(pts)
            m=mat[i-1] if isinstance(mat,list) else mat
            if prev:self.skin(prev,v,m,smooth)
            elif base:self.face(v[::-1],mat[0] if isinstance(mat,list) else mat)
            prev=v
        if top:self.face(prev,m)
        return prev
    def block(self,center,dim,m,r=.55,edge=.18,steps=3,tilt=0,rot=None):
        x0,y0,z0=center
        w,d,h=dim
        edge=min(edge,h*.42,w*.42,d*.42)
        rad=min(w*.5,d*.5,max(edge+.01,r))
        levels=[(-h/2,edge),(-h/2+edge,0),(h/2-edge,0),(h/2,edge)] if edge else [(-h/2,0),(h/2,0)]
        def pos(x,y,z):
            p=(x,y,z+tilt*y)
            if rot:p=rot@Vector(p)
            return (x0+p[0],y0+p[1],z0+p[2])
        return self.sweep([[pos(x,y,z) for x,y in outline(w-off*2,d-off*2,rad-off,steps)] for z,off in levels],m,smooth=steps>1)
    def turned(self,center,levels,m,axis='Z',segments=24,smooth=True):
        x0,y0,z0=center
        def point(u,v,w):
            x,y,z=axes(u,v,w,axis)
            return x0+x,y0+y,z0+z
        self.sweep([[point(x,y,h) for x,y in disc(rad,segments)] for h,rad in levels],m,smooth=smooth)
    def label(self,center,w,d,m,axis='Z',uv=(0,0,1,1),r=.01,steps=3):
        x0,y0,z0=center
        loop=outline(w,d,r,steps)
        a,b,c,e=uv
        tex=[(a+(c-a)*(.5+x/w),1-b-(e-b)*(.5-y/d)) for x,y in loop]
        self.face(self.loop([(x0+x,y0+y,z0+z) for x,y,z in (axes(u,v,0,axis) for u,v in loop)],tex),m)
    def finish(self,name,group='00 • Chassis',at=(0,0,0),parent=None):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.v,[],self.f)
        for m in self.mat:mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index',self.idx)
        mesh.polygons.foreach_set('use_smooth',self.sm)
        if self.mapped:
            uv=mesh.uv_layers.new(name='Artwork')
            coords=[c for f in self.f for i in f for c in self.uv[i]]
            uv.data.foreach_set('uv',coords)
        mesh.update()
        return link(bpy.data.objects.new(name,mesh),group,parent,at)

def axes(u,v,w,a):
    if a=='Z':return u,v,w
    if a=='-Z':return -u,v,-w
    if a=='X':return w,u,v
    if a=='-X':return -w,-u,v
    if a=='Y':return -u,w,v
    if a=='-Y':return u,-w,v
    raise ValueError(a)


def relief(m,filename,strength=.75):
    tex=m.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(B.path/'textures'/filename),check_existing=True)
    tex.image.colorspace_settings.name='Non-Color'
    tex.location=(-720,-410)
    node=m.node_tree.nodes.new('ShaderNodeNormalMap')
    node.inputs['Strength'].default_value=strength
    node.location=(-390,-410)
    m.node_tree.links.new(tex.outputs['Color'],node.inputs['Color'])
    m.node_tree.links.new(node.outputs['Normal'],m.node_tree.nodes.get('Principled BSDF').inputs['Normal'])

def hinge(name,at,kind,label,parent=None,move=None,turn=None,group='01 • Controls'):
    o=bpy.data.objects.new(name,None)
    o.empty_display_type='PLAIN_AXES';o.empty_display_size=.003
    return action(link(o,group,parent,at),kind,label,move,turn)

def typeface(q,string,at,size,m,axis='Z',tilt=0,spin=0,width=None,font='segoeui.ttf'):
    # Convert the local type specimen into outlines, so output needs no font installation.
    curve=bpy.data.curves.new('Stencil','FONT')
    curve.body=string
    if Path('C:/Windows/Fonts/'+font).exists():
        curve.font=bpy.data.fonts.load('C:/Windows/Fonts/'+font,check_existing=True)
    curve.align_x='CENTER';curve.align_y='CENTER';curve.resolution_u=5
    curve.size=size
    o=bpy.data.objects.new('Stencil',curve)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    mesh=o.to_mesh()
    pos=[]
    scale=width/max(1e-5,o.dimensions.x) if width else 1
    for v in mesh.vertices:
        a=v.co.x*scale;b=v.co.y
        u=a*cos(spin)-b*sin(spin);v=a*sin(spin)+b*cos(spin)
        x,y,z=axes(u,v,v*tilt,axis)
        pos.append((at[0]+x,at[1]+y,at[2]+z))
    loop=q.loop(pos)
    for f in mesh.polygons:
        if f.normal.z>0:q.face([loop[i] for i in f.vertices],m)
    o.to_mesh_clear()
    bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.curves.remove(curve)
