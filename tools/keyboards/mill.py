"""Millimetre construction primitives for the keyboard family. Closed loops are CCW."""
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
        if socket=='Base Color' and alpha<1 and imgname in ('Crown.png','LongKey.png'):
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
    o.location=Vector(at)*S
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
        self.v.extend([(a*S,b*S,c*S) for a,b,c in points])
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

def deck(y=0):
    return B.front+(B.depth/2+y)*B.rise

def palette():
    m=material
    class Paint:
        shell=m('Ceramic finish • upper',B.main,.27,.48 if B.family!='rx' else .13,coat=.19)
        lower=m('Lower shell',B.frame,.34,.38 if B.family!='rx' else 0)
        accent=m('Machined contrast',B.accent,.29,.49,coat=.24)
        void=m('Inside the port','080910',.85)
        rubber=m('Silicone • feet','29282f' if N!=6 else 'b5b1ac',.78)
        black=m('Black oxide fasteners','1f1f22',.32,.76)
        film=m('Damping sheet','171722' if N!=6 else 'acaab2',.71)
        steel=m('Satin stainless','a8aab6',.23,.84)
        gold=m('Contact • Au','da9e3f',.21,.91)
        lens=m('Tinted optical glass','131621',.11,.21,coat=.53)
        rgb=m('RGB • diffuser',B.glow,.2,.13,brightness=1.47)
    return Paint()

def screw(q,p,center,r=1.57,axis='-Z'):
    q.turned(center,[(-.17,r*1.24),(0,r*1.24),(.06,r*1.11)],p.void,axis)
    q.turned(center,[(.01,r),(.22,r),(.33,.91*r),(.37,r*.67)],p.black,axis)
    q.turned(center,[(.34,.49*r),(.38,.49*r)],p.void,axis,6,False)

def jack(q,p,x,z,y=None):
    # Recessed port mounted inside a stepped aluminum bezel. Positive Y = back.
    y=B.depth/2 if y is None else y
    R=Matrix.Rotation(-pi/2,3,'X')
    q.block((x,y-.03,z),(14.7,7.69,.31),p.lower,1.8,.1,4,rot=R)
    q.block((x,y+.11,z),(13.7,6.76,.22),p.void,1.58,.06,5,rot=R)
    q.block((x,y+.23,z),(9.64,3.8,.38),p.steel,1.8,.095,6,rot=R)
    q.block((x,y+.34,z),(9.2,3.41,.25),p.void,1.7,.07,6,rot=R)
    q.block((x,y+.45,z),(6.6,.83,.26),p.lower,.31,.05,4,rot=R)
    for i in range(12):
        q.block((x+(i-5.5)*.46,y+.6,z),( .24,.39,.035),p.gold,.03,0,1,rot=R)

def pads(q,p,x,y,w,d,light=False):
    for sx in (-x,x):
        for sy in (-y,y):
            q.block((sx,sy,1.34),(w+.84,d+.84,.55),p.film,1.61,.19,4)
            q.block((sx,sy,.66),(w,d,1.32),p.rubber,1.37,.2,4)
            for i in range(-8,9):
                q.block((sx+w/19*i,sy,-.048),(.28,d*.76,.122),p.rubber,.13,.053,2)
