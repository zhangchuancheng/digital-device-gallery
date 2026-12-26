"""Nondestructive fitted shells. Local axes in mm: right, down, toward player."""
from assembly import *
import numpy as np
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector
from math import exp,floor
from functools import lru_cache

def pair(p):
    return p+[(-x,y) for x,y in p[-2:0:-1]]
def mirror(p,s):
    return [(x*s,y) for x,y in p]
def points_at(p,z):
    return [(x,y,z(x,y) if callable(z) else z) for x,y in p]
def transformed(p,x,y,a=0):
    return [(u*cos(a)-v*sin(a)+x,v*cos(a)+u*sin(a)+y) for u,v in p]
def uvfront(x,y,z):return (.5+x/174,1-(y+4)/116)
def uvback(x,y,z):return (.5-x/174,1-(y+4)/116)
def rectuv(x,y,w,h,a=0,back=False,rect=(0,0,1,1)):
    X,Y,W,H=rect
    def t(u,v,z):
        u,v=u-x,v-y
        return (X+W*(.5+(u*cos(a)+v*sin(a))/w*(-1 if back else 1)),1-Y-H*(.5+(v*cos(a)-u*sin(a))/h))
    return t
def boundary(curve,p):
    xy=np.asarray(curve,dtype=np.float64)
    q=np.asarray(p,dtype=np.float64)
    a,b=xy.T
    u,v=(np.roll(xy,-1,axis=0)-xy).T
    d=np.maximum(1.e-10,u*u+v*v)
    def sub(z):
        x,y=z[:,0,None]-a,z[:,1,None]-b
        s=np.clip((x*u+y*v)/d,0,1)
        r=np.sqrt(((x-u*s)**2+(y-v*s)**2).min(axis=1))
        odd=np.count_nonzero(((y>0)!=(y>v))&((u*y)/(v+1e-15)>x),axis=1)%2
        return r*(2*odd-1)
    return np.concatenate([sub(q[i:i+640]) for i in range(0,len(p),640)])
def field(curve,step,holes,edge=False):
    X,Y=zip(*curve)
    p=[(x,y) for j,y in enumerate(np.arange(min(Y)+step*.5,max(Y),step*.866)) for x in np.arange(min(X)+step*(.5*(j%2)+.25),max(X),step)]
    if p:
        d=boundary(curve,p)
        p=[q for q,t in zip(p,d) if t>step*.31]
    if edge:
        for mag in [.11,.45,1.05]:
            r=[]
            for j,(x,y) in enumerate(curve):
                u,v=curve[(j+1)%len(curve)];a,b=curve[j-1]
                l=max(1.e-6,hypot(u-a,v-b))
                r.append((x-mag*(v-b)/l,y+mag*(u-a)/l))
            p.extend(q for q,t in zip(r,boundary(curve,r)) if t>mag*.78)
    v=list(curve)
    poly=[list(range(len(curve)))]
    for x,y,r in holes:
        c=circle(r,84,x,y)
        p=[(a,b) for a,b in p if hypot(a-x,b-y)>r+.16]
        poly.append(list(range(len(v),len(v)+len(c))))
        v+=c
    v+=p
    vs,_,fs,_,_,_=delaunay_2d_cdt([Vector(q) for q in v],[],poly,1,.00001,False)
    out=[tuple(p) for p in vs]
    if holes:
        def outside(face):
            cx=sum(out[i][0] for i in face)/len(face);cy=sum(out[i][1] for i in face)/len(face)
            return all(hypot(x-cx,y-cy)>.9997*r for x,y,r in holes)
        fs=[q for q in fs if outside(q)]
    return out,list(fs)
def ellipse(rx,ry,x=0,y=0,n=64):
    return [(x+rx*cos(i*tau/n),y+ry*sin(i*tau/n)) for i in range(n)]
def polyline(path,n=5):
    p=[path[0]]+list(path)+[path[-1]]
    return catloop(p,n)[n:n*(len(p)-2)]+[path[-1]]

class Body(Assembly):
    def __init__(self,id,shape):
        self.g=shape
        self.hk=shape in ('a4','a5','a6','v4')
        self.width,self.height,self.depth={'gs':(152,103,58),'bd':(147,103,61.3)}.get(shape,(155,105,65))
        super().__init__(id,self.height,-1)
        self.half={
        'a4':[(0,4),(18,4.2),(33,4.3),(44,7),(54,10.7),(60,15.2),(63,20.5),(68,34),(73.8,53),(77.2,72),(77.1,88),(75.1,96.8),(69,102.1),(60,104.9),(56.6,104.2),(51,98.5),(37,84.3),(31.5,81),(25,80.5),(0,80.5)],
        'a5':[(0,4),(19,4),(32,4.3),(46,7.4),(56.8,11.3),(61,16),(64,24),(69.2,38),(74.6,55),(77.35,73),(76.6,89),(73.9,97.8),(66,103.2),(59.5,105),(56,103),(49,95),(36,82),(30,79.9),(23,79.6),(0,79.6)],
        'a6':[(0,4),(21,4),(35,4.3),(47,7.9),(57,11.2),(61.6,16.4),(64.7,23.8),(70,39),(74.8,55),(77.3,74),(76.4,90.6),(72,98.8),(65,103),(59,105),(54,102),(49,96),(36.2,83),(30,80.4),(23,80),(0,80)],
        'v4':[(0,4),(19,4),(31,4.2),(44,7),(55,11),(60,15),(63,21),(68,34),(74,53),(77.25,72),(77,88),(74,98),(66,103.2),(60,105),(56,103.5),(50,97.3),(36,83),(30,80.8),(25,80.5),(0,80.5)],
        'gs':[(0,4),(15,4),(30,4.2),(41,6),(52,10),(58.5,15),(62.8,23),(68,38),(73,56),(75.9,72),(74.9,87),(71.6,96.3),(66,101),(59,103),(54.5,101.5),(50.2,96),(40,82),(33,76.9),(24,76),(0,76)],
        'bd':[(0,2.55),(18,2.55),(32.1,2.67),(44.74,5.23),(55.48,9.51),(61.6,13.95),(65.39,20.1),(68.81,30.09),(71.54,48.7),(73.36,68),(73.18,82.1),(70.94,94.18),(65.27,99.67),(57.41,102.89),(53.18,102.3),(49.41,96.42),(39.41,78.71),(33.7,72.1),(28,70.34),(18.4,70.1),(0,70.1)]}[shape]
        dense=catloop(pair(self.half),23)
        self.outline=[dense[0]]
        for p in dense[1:]:
            if hypot(p[0]-self.outline[-1][0],p[1]-self.outline[-1][1])>.58:self.outline.append(p)
        self.zones={}
        self.grain=[self.rubber]
        self.outer=self.mat('Housing skirt','232329',.49)
        self.rear=self.mat('Lower case','19191d',.55)
        self.fascia=self.mat('Screen mask','14151a',.32)
        self.trim=self.mat('Accent · plated','98816a',.34,.55)
        self.lens=self.mat('Keytop · polished','313037',.3)
        self.shaft=self.steel
        self.stick=self.rubber
        self.gate=self.polymer
        self.dpad=self.trim
        self.key=self.lens
        self.shoulder=self.trim
        self.paddles=self.trim
        self.seat=self.black
        self.sel=self.key
        self.handle=self.rubber
        self.face=self.mat('Face · pad print','44444a',tex='front',coat='finish')
        self.grain.extend([self.rear,self.face])
        self.led=None
        self.sticks=[(-44,32),(21,59)]
        self.letters=(44,32,11.5)
        self.cross=(-21,59)
        self.holes=[]
        self.rstick=11.4 if shape=='a4' else 11.8
        self.deep=0
    def profile(self,x,y,r,side):
        x=abs(x)
        k=ease(24,60,x)
        yq=ease(40,116,y)
        tail=ease(58,107,y)
        if self.g=='bd':yq=ease(43,122,y)
        base=12.2+1.*ease(24,57,x)-1.0*ease(54,83,y)-18.2*k*yq
        if self.g=='gs':base-=1
        if self.g=='bd':base-=1.3
        left=ease(16,60,x)
        mid=ease(13,43,x)*ease(6,41,y)
        back=-16.2-2*left-7.3*mid-3.2*tail
        if self.g=='gs':back+=2
        if self.g=='bd':back+=.4
        seam=(base+back)/2
        if side==0:return seam
        radius=min((base-back)/2-2.1,(6+7*left+2*tail) if side<0 else (4.5+6.1*left+2.3*tail))
        if side<0:base=back
        d=clamp(r,0,radius)
        return base+side*(sqrt(d*(2*radius-d))-radius)
    def prime(self,p):
        missing=[q for q in p if q not in self.zones]
        if missing:self.zones.update(zip(missing,boundary(self.outline,missing)))
    def Z(self,x,y,side=1):
        if (x,y) not in self.zones:self.prime([(x,y)])
        return self.profile(x,y,self.zones[x,y],side)
    def B(self,x,y):return self.Z(x,y,-1)
    def hull(self):
        self.layer('01 · Body / side parting')
        for side,material,label,uv in [(1,self.face,'Crown · compound front',uvfront),(-1,self.rear,'Back · bridge and grips',uvback)]:
            holes=[(x,y,self.rstick) for x,y in self.sticks]+self.holes if side==1 else []
            n=len(self.outline)
            def inset(mag):
                row=[]
                for i,(x,y) in enumerate(self.outline):
                    a,b=self.outline[i-1];u,w=self.outline[(i+1)%n];l=hypot(u-a,w-b)
                    row.append((x-mag*(w-b)/l,y+mag*(u-a)/l))
                return row
            interior=inset(.83)
            p,f=field(interior,1.45,holes)
            lookup={(round(x,4),round(y,4)):j for j,(x,y) in enumerate(p)}
            edge=[lookup.get((round(x,4),round(y,4))) for x,y in interior]
            for j,i in enumerate(edge):
                if i is None:edge[j]=min(range(n),key=lambda i:hypot(p[i][0]-interior[j][0],p[i][1]-interior[j][1]))
            self.prime(p)
            v=points_at(p,lambda x,y:self.Z(x,y,side))
            for mag in [.39,.1,0]:
                k=len(p)
                for j,(x,y) in enumerate(inset(mag)):
                    p.append((x,y));v.append((x,y,self.profile(x,y,mag,side)))
                    i=(j+1)%n;f.append((edge[j],edge[i],k+i,k+j))
                edge=list(range(k,k+n))
            ind=[0]*len(f)
            for d,shrink in [(1,.0),(.35,.08),(.19,.24),(.11,.6)]:
                z=len(v)
                for i,(x,y) in enumerate(self.outline):
                    a,b=self.outline[i-1];u,w=self.outline[(i+1)%n];l=hypot(u-a,w-b)
                    mid=self.profile(x,y,0,0)
                    v.append((x-shrink*(w-b)/l,y+shrink*(u-a)/l,mid+side*d))
                for j,i in enumerate(edge):
                    k=(j+1)%n
                    f.append((i,edge[k],z+k,z+j));ind.append(int(side==1))
                edge=list(range(z,z+n))
            # Normals fixed to outside on an open, continuous surface.
            o=self.mesh(label,v,f,[material,self.outer],idx=ind,uv=uv,sharp=57)
            if sum(a.normal.y*a.area for a in o.data.polygons)*side>0:o.data.flip_normals()
            # Analytic shell normals avoid pinching along a compound, rolled lip.
            normals=[]
            p0=[(x,y) for x,y,z in v]
            derivatives=[]
            for dx,dy in [(.13,0),(-.13,0),(0,.13),(0,-.13)]:
                ps=[(x+dx,y+dy) for x,y in p0]
                derivatives.append(np.asarray([self.profile(x,y,d,side) for (x,y),d in zip(ps,boundary(self.outline,ps))]))
            dx,dy=(derivatives[0]-derivatives[1])/.26,(derivatives[2]-derivatives[3])/.26
            for j,(x,y) in enumerate(p0):
                if j>=len(p):
                    a,b=self.outline[(j-len(p))%n-1];u,w=self.outline[(j-len(p)+1)%n]
                    q=Vector((w-b,0,u-a))
                else:q=Vector((float(dx[j])*side,-side,-float(dy[j])*side))
                normals.append(q.normalized())
            for face in o.data.polygons:face.use_smooth=True
            o.data.normals_split_custom_set_from_vertices(normals)
        self.waist('Perimeter gasket',-.42,.42,.39,self.black)
    def waist(self,name,lo,hi,inset,mat):
        n=len(self.outline)
        def rim(offset,delta):
            row=[]
            for i,(x,y) in enumerate(self.outline):
                a,b=self.outline[i-1];u,w=self.outline[(i+1)%n]
                l=hypot(u-a,w-b);q=(inset+delta)/l
                row.append((x-q*(w-b),y+q*(u-a),self.profile(x,y,0,0)+offset))
            return row
        return self.rings(name,[rim(lo,1),rim(lo,0),rim(hi,0),rim(hi,1)],mat,wrap=True)
    def patch(self,name,border,mat,z=.2,side=1,uv=uvfront,parent=None,step=1,holes=None):
        p,f=field(border,step,holes or [])
        if not callable(z):self.prime(p)
        v=points_at(p,z if callable(z) else lambda x,y:self.Z(x,y,side)+z*side)
        # Body axes have negative handedness after projecting into Blender.
        o=self.mesh(name,v,f,mat,parent=parent,uv=uv,recalc=False,sharp=0)
        if sum(a.normal.y*a.area for a in o.data.polygons)*side>0:o.data.flip_normals()
        return o
    def trace(self,name,p,mat,z=.12,r=.17,side=1,parent=None,closed=True,uv=None):
        self.prime(p)
        sections=[]
        for j,(x,y) in enumerate(p):
            a,b=p[j-1] if j or closed else p[j]
            c,d=p[(j+1)%len(p)] if j+1<len(p) or closed else p[j]
            length=max(.001,hypot(c-a,d-b))
            h=z(x,y) if callable(z) else self.Z(x,y,side)+z*side
            sections.append([(x+u*(b-d)/length,y+u*(c-a)/length,h+v) for u,v in circle(r,10)])
        return self.rings(name,sections,mat,wrap=closed,parent=parent,uv=uv)
    def insert(self,name,p,mat,z=.25,side=1,uv=uvfront):
        self.trace(name+' · hairline',p,self.black,.06,.245,side)
        self.patch(name,p,mat,z,side,uv)
        self.trace(name+' · radius',p,mat,z-.01,.103,side,uv=uv)
    def switch(self,name,x,y,z,move='0,0,-0.001',turn=None):
        return self.empty(name,(x,y,z),'press',name,move if turn is None else None,turn)
    def disk(self,name,x,y,z,r,w,mat,parent=None,bevel=.2,n=64):
        return self.extrude(name,circle(r,n,x,y),z,z+w,mat,parent=parent,bev=bevel)
    def decal(self,name,points,height,mat,parent,uv):
        return self.mesh(name,points_at(points,height),[tuple(range(len(points)-1,-1,-1))],mat,parent=parent,uv=uv,recalc=False)
    def done(self):
        self.microfinish(self.grain,'grain-normal',.35,16)
        self.save()
