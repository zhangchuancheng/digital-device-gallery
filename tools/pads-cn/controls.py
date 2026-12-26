"""Moving parts and surface-fit machining, shared only by products with matching hardware."""
from body import *

def tile(n):return (n%4*.25,(n//4)*.25,.25,.25)
def move(ax,dy=0,dz=0):return f'{ax*.001},{dy*.001},{dz*.001}'
def ellipse_arc(cx,cy,r,a,b,n):return [(cx+r*cos(t),cy+r*sin(t)) for t in knots(a,b,n)]
class Pad(Body):
    def __init__(self,id,g):
        super().__init__(id,g)
        self.atlas=self.mat('Two-shot · legends','303034',.39,.08,tex='keys')
        self.details=self.mat('Imprint · service','303034',.46,.05,tex='details')
        self.foil=self.mat('Plaque · identification','19191d',.46,.17,tex='data')
        self.lightmetal=self.mat('Contacts · Au','d7b25c',.3,.71)
        self.control=self.mat('Keys · graphite','323237',.41)
        self.keyR=5.15
        self.rdir=13.8
        self.capRadius=9.19
        self.ring=None
        self.dial=False
        self.wukong=id.endswith('wukong')
    def label(self,name,x,y,z,w,h,mat,rect,parent=None,a=0,side=1,rr=.7,outline=None):
        p=outline or transformed(loop(w,h,rr,9),x,y,a)
        uv=rectuv(x,y,w,h,a,side<0,rect)
        if side>0:return self.decal(name,p,z,mat,parent,uv)
        return self.mesh(name,points_at(p,z),[tuple(range(len(p)))],mat,parent=parent,uv=uv,recalc=False)
    def round_key(self,name,x,y,r,mat,n=None,top=3.9,side=1,sink=.87,z=None):
        if z is None:z=self.Z(x,y,side)+side*.18
        jitter=max(side*(self.Z(u,v,side)-z) for u,v in circle(r,24,x,y))
        z+=side*max(0,jitter)
        self.axle(name+' · liner',(x,y,z),[(a*side,r+b) for a,b in [(-3.2,-.5),(-3.2,.7),(-.08,.7),(.07,.39),(.04,-.51)]],self.seat,None,dim=2)
        p=self.switch(name,x,y,z,move(0,0,-side*sink))
        end=z+side*top
        course=[(-2,r-.28),(.15,r-.23),(top-1.25,r-.24),(top-.71,r-.35),(top-.34,r-.56),(top-.13,r-.94),(top,r-1.41)]
        self.rings(name+' · resin',[[(*q,z+side*d) for q in circle(rad,72,x,y)] for d,rad in course],mat,parent=p)
        if n is not None:
            a=r-1.435
            self.label(name+' · type',x,y,end+side*.012,2*a,2*a,self.atlas,tile(n),p,side=side,outline=circle(a,72,x,y))
        return p
    def pill(self,name,x,y,w,h,a,mat,index=None,side=1,d=1.36,sink=.66,corner=None,z=None):
        if z is None:z=self.Z(x,y,side)+.28*side
        r=corner or h/2
        p=self.switch(name,x,y,z,move(0,0,-side*sink))
        self.extrude(name+' · seam',transformed(loop(w+.82,h+.82,r+.46),x,y,a),z-2*side,z,self.black,bev=.18)
        self.extrude(name+' · cap',transformed(loop(w,h,r),x,y,a),z-1.5*side,z+side*d,mat,parent=p,bev=min(.5,d*.44))
        if index is not None:
            self.label(name+' · glyph',x,y,z+side*(d+.011),w-1,h-1,self.details,(index%2*.5,index//2*224/1024,.5,224/1024),p,a,side,min(h*.5-.51,r-.46))
        return p
    def sticks_and_keys(self):
        self.layer('03 · Hall modules / thumbsticks')
        for i,(x,y) in enumerate(self.sticks):self.thumb(i,x,y)
        self.layer('04 · Face switches')
        x,y,e=self.letters
        for i,(a,b) in enumerate(((0,e),(e,0),(-e,0),(0,-e))):
            self.round_key('ABXY'[i],x+a,y+b,self.keyR,self.key[i] if isinstance(self.key,list) else self.key,i,top=3.88 if self.hk else 3.49,sink=.83 if self.g!='a6' else .56)
        self.directional()
    def thumb(self,i,x,y):
        h=self.Z(x,y)
        r=self.rstick
        name='左摇杆' if not i else '右摇杆'
        self.axle('Spherical well',(x,y,h),[(-10,r+.1),(-9,r+.77),(.11,r+.77),(.38,r),(-.34,r-.57),(-8,r-1.11)],self.black,None,2,96,False)
        size=1.32 if self.hk else .86
        if self.g=='v4':size=2.1
        rim=self.gate
        self.axle('Bearing · collar',(x,y,h),[(-1.4,r+size+.35),(-.06,r+size+.35),(.29,r+size+.2),(.82,r+size-.33),(1.12,r-.12),(1.05,r-.52),(.67,r-.91),(-.49,r-.91)],rim,None,2,112)
        if self.dial:
            self.axle('Tension · index ring',(x,y,h),[(-.45,r+size+1.52),(.09,r+size+1.48),(.59,r+size+.70),(.69,r+size+.49),(.2,r+size+.24)],self.trim,None,2,104)
            rows=[];faces=[]
            for j in range(82):
                phi=j*tau/82
                a=r+size+.76;b=r+size+1.34
                t=len(rows)
                for u,r0,z in [(-.012,a,.59),(.012,a,.59),(.012,b,.195),(-.012,b,.195)]:rows.append((x+cos(phi+u)*r0,y+sin(phi+u)*r0,h+z))
                faces.append((t+3,t+2,t+1,t))
            self.mesh('Dial · graduations',rows,faces,self.black)
        if self.ring:
            self.axle('RGB · optic',(x,y,h),[(.17,r+1.01),(.89,r+.97),(1.17,r+.87),(1.32,r+.57),(1.34,r-.58),(1.24,r-.97),(.97,r-1.15),(-.32,r-1.14)],self.ring,None,2,104)
        self.axle('Anti-friction · lip',(x,y,h),[(.42,r-.8),(.92,r-.78),(1.16,r-.45),(1.17,r-.37),(1.06,r-.17),(.72,r-.15)],self.steel if self.hk else self.polymer,None,2,112)
        z=h-6.6
        p=self.empty(name,(x,y,z),'stick',name)
        self.axle('Ball · carrier',(x,y,z),[(a,b) for a,b in [(-1,11.8),(1.03,11.88),(3.12,11.35),(4.79,10.71),(6.07,9.95),(7.8,8.71),(9.15,7.29),(10.3,5.65),(10.87,3.89)]],self.shaft,p,2,104,False)
        self.axle('Keyed · shaft',(x,y,z),[(9.6,4.16),(11.32,4.28),(11.9,3.65),(17.4,3.46),(17.6,4.37),(18.1,4.9)],self.steel if self.hk else self.polymer,p,2,72,False)
        peak=30.1 if self.hk else 27.4 if self.g=='gs' else 28.8
        capz=peak+(0 if not i else -.37)
        R=self.capRadius
        self.axle('Thumb · core',(x,y,capz),[(-6.43,4.73),(-6.1,5.3),(-5.26,R-1.62),(-4.9,R-.53),(-4.5,R-.28),(-3.54,R-.14),(-3.17,R-.38)],self.stick,p,2,88,False)
        profile=[(-3.78,R-.48),(-3.44,R-.05),(-2.9,R+.02),(-1.87,R+.05),(-.92,R-.19),(-.31,R-.74),(-.05,R-1.42),(0,R-2.38),(-.17,R-3.01),(-.39,R-3.38),(-.65,R-3.72),(-.99,4.19),(-1.23,2.47),(-1.3,.86)]
        contour=[]
        ridges=48 if self.g=='a4' and not self.wukong else 64
        for dz,r0 in profile:
            row=[]
            f=ease(R-3.8,R-1.5,r0)
            for j in range(ridges*4):
                a=j*tau/(ridges*4)
                dr=(.117 if ridges==48 else .046)*cos(a*ridges)*f
                row.append((x+cos(a)*(r0+dr),y+sin(a)*(r0+dr),capz+dz+dr))
            contour.append(row)
        self.rings('Thumb · knurl',contour,self.stick,parent=p,sharp=63)
        if self.wukong or self.g=='a6':
            self.patch('Medallion · thumbstick',circle(4.67,80,x,y),self.mat('Emboss · joystick','1d1d21',tex='thumb'),lambda u,v:capz-1.225+.022*((u-x)**2+(v-y)**2),uv=rectuv(x,y,10,10,rect=(i*.5,0,.5,1)),parent=p,step=.6)
    def directional(self):
        x,y=self.cross
        r=self.rdir
        z=max(self.Z(q,w) for q,w in circle(r,40,x,y))+.2
        self.disk('D · skirt',x,y,z-3,r+.68,3.1,self.seat,bevel=.31)
        if self.g=='bd':
            loop0=catloop([(3,-11),(3.4,-4),(4,-3.38),(11,-3.21),(11.27,0),(11,3.21),(4,3.38),(3.4,4),(3,11),(0,11.3),(-3,11),(-3.4,4),(-4,3.38),(-11,3.21),(-11.27,0),(-11,-3.21),(-4,-3.38),(-3.4,-4),(-3,-11),(0,-11.3)],4)
            p=self.switch('方向键',x,y,z)
            self.extrude('D · cruciform',transformed(loop0,x,y),z-1,z+3.58,self.dpad,parent=p,bev=.5)
            return
        points=[(cos(tau*j/128),sin(tau*j/128)) for j in range(128)]
        p=self.switch('方向键',x,y,z,move(0,0,-.75))
        if self.g=='gs':
            self.goldpad(p,x,y,z,r)
            return
        def rise(a,b,rr):
            a,b=abs(a)*rr,abs(b)*rr
            q=max(a,b);w=min(a,b)
            f=1.45+.75*(rr/r)**2
            if self.g in ('a5','a6'):return f+1.48*ease(7.5,13,q)*ease(q+.2,q-2,w)
            return f+ease(4.63,3.77,w)*(.72+.91*ease(1,10,q))
        rows=[]
        for rad,base,a in [(r-.4,-.94,False),(r,-.32,False),(r,.71,False),(r,.95,False),(r-.09,-.44,True),(r-.22,-.11,True),(r-.46,.0,True)]+[(j*.44,.0,True) for j in reversed(range(1,int((r-.45)/.44)))]:
            rows.append([(x+u*rad,y+v*rad,z+base+(rise(u,v,rad) if a else 0)) for u,v in points])
        self.rings('D · eight-way rocker',rows,self.dpad,parent=p,sharp=56)
    def lcd(self,x,y,z,w=23,h=11.5):
        self.extrude('IPS · black matrix',loop(w+1.34,h+1.19,1.47,9,x,y),z-.52,z+.017,self.black,bev=.16)
        m=self.mat('IPS · emissive panel','111112',.33,.012,tex='screen')
        tree=m.node_tree;p=tree.nodes.get('Principled BSDF')
        tex=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
        tree.links.new(tex.outputs[0],p.inputs['Emission Color'])
        p.inputs['Emission Strength'].default_value=.72
        o=self.label('IPS · live display',x,y,z+.04,w,h,m,(0,0,1,1),rr=.88)
        o['action']='screen';o['label']='显示屏'
    def hatch(self,x,y,w,h,mat=None):
        a=loop(w+.41,h+.41,1.65,11,x,y)
        self.trace('Rear · insert seam',a,self.black,.15,.21,-1)
        self.patch('Rear · label',loop(w,h,1.53,11,x,y),mat or self.foil,.27,-1,rectuv(x,y,w,h,back=True),step=1)
    def screw(self,x,y,r=1.8,side=1,a=.2):
        z=self.Z(x,y,side)+.2*side
        self.disk('Recess',x,y,z-side,r+.55,1.13*side,self.black,bevel=.13)
        self.disk('Retention · steel',x,y,z,r,side*.37,self.steel,bevel=.1)
        self.extrude('Slot',transformed(loop(2*r-.72,.54,.19),x,y,a),z+side*.32,z+side*.43,self.black,bev=.031)
    def contacts(self,x,y,n=3):
        for j in range(n):
            u=x+(j-(n-1)*.5)*4.22
            h=self.B(u,y)
            self.disk('Pogo · ferrule',u,y,h+.22,1.26,-.52,self.black,bevel=.11)
            self.disk('Pogo · Au',u,y,h-.24,.92,-.21,self.lightmetal,bevel=.09)
    def port(self,x=0,y=3,z=-2):
        self.extrude('Type C · port housing',loop(14.2,8.4,2.1,8,x,z),y+.39,y-.26,self.black,1,bev=.26)
        rows=[]
        for t,w,h in [(y-.28,10.2,4.4),(y-.49,10.2,4.4),(y-.57,9.9,4.12),(y-.57,9.04,3.33),(y-.49,8.97,3.24),(y-.26,8.97,3.24)]:
            rows.append([(a,t,b) for a,b in loop(w,h,h*.5,15,x,z)])
        self.rings('Type C · metal return',rows,self.steel,wrap=True)
        self.box('Type C · tongue',(x,y-.38,z),(6.68,.2,.73),self.polymer,.082)
        for i in range(12):self.box('Type C · contact',(x+(i-5.5)*.47,y-.479,z+.19),(.17,.027,.23),self.lightmetal,.008)
