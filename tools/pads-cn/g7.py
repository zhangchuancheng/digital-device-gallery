from bumpers import *

class G7(Bumpers):
    def __init__(self,id):
        super().__init__(id,'gs')
        self.gold=gold=id.endswith('xiaohai')
        self.outer=self.rear=self.mat('Body · black pearl','171b24' if gold else '153340',.464,.079)
        self.handle=self.mat('Grips · molded','171b24' if gold else '122e38',.618)
        self.grain.extend([self.outer,self.handle,self.stick])
        self.socket=self.mat('I/O · dark','12141c',.39)
        self.dpad=self.mat('Disk · anodized','d4b059' if gold else 'd8bc82',.369,.618)
        self.gate=self.mat('Gimbal · friction reducer','151920' if gold else '193442',.266,.12)
        self.shaft=self.mat('Stem · coated','d6b263' if gold else '232535',.29,.44)
        self.key=self.mat('Action · dark','181d27',.362)
        self.shoulder=self.dpad if gold else self.rear
        self.trigger=self.mat('Trigger · smoke','252b35' if gold else '1c3945',.353)
        self.extra=self.mat('Menu · keycaps','d9b469' if gold else '292b35',.428,.16)
        self.paddles=self.mat('Paddles · black','212834' if gold else '1a3948',.47)
        self.sticks=[(-41,26.8),(21,51)]
        self.cross=(-21,51);self.rdir=12.44
        self.letters=(41,26.8,10.6)
        self.rstick=11.76;self.capRadius=9.37
        self.keyR=5.29
        self.strip=self.mat('Inlay · gold trim','d4b877',.378,.56)
    def front_keys(self):
        self.layer('02 · Faceplate / shortcuts')
        for s in [-1,1]:
            self.lowbutton('视图' if s==-1 else '菜单',s*19,11.96,self.Z(s*19,11.96)+.184,self.extra,count=int(s>0))
            border=polyline([(60.9,19),(62.2,26.23),(58,36.83),(49.7,50),(41.37,63.54),(33.7,75.48)],12)
            border=mirror(border,s)
            self.trace('Grip · lip',border,self.black,.097,.177,closed=False)
            if self.gold and s==-1:
                path=polyline([(-59.6,35.3),(-50.7,50.8),(-41.16,66.2),(-36.19,74.5)],14)
                self.trace('Grip · stripe',path,self.strip,.1,.41,closed=False)
        self.tab('截图',0,27.1,9.28,4.79,3)
        self.tab('M',0,62,8.94,4.87,2)
        h=self.Z(0,15)+.25
        x,y=0,15
        self.disk('Guide · sink',0,15,h-1.46,6.33,1.63,self.black,bevel=.31)
        if self.gold:
            v=[];f=[];idx=[];palette=[]
            for k,col in enumerate(['687aff','bc63ff','f392ff','f4d977','8be9cd','39d4e2','6ed7e8','75ace3']):
                palette.append(self.mat('RGB · zone %02d'%k,col,.38,glow=.735))
                pts=[]
                for a in knots(k*pi/4,(k+1)*pi/4,12):
                    pts.append([(cos(a)*r,sin(a)*r+15,h+z) for z,r in [(.08,5.02),(.33,5.18),(.49,5.44),(.38,5.78),(.14,5.91)]])
                start=len(v)
                v.extend(q for row in pts for q in row)
                f.extend(tuple(i+start for i in face) for face in loft(5,len(pts)))
                idx.extend([k]*(5*(len(pts)-1)))
            self.mesh('RGB · Home',v,f,palette,idx=idx)
        p=self.switch('GameSir' if self.gold else 'Xbox',0,15,h,move(0,0,-1.12))
        r=4.94 if self.gold else 5.85
        self.disk('Home · cap',x,y,h-.58,r,2.37,self.key if self.gold else self.ivory,p,.51)
        self.label('Guide · emblem',x,y,h+1.814,2*r-1.09,2*r-1.09,self.details,(0,.253,.375,.362),p,outline=circle(r-.57,63,x,y))
    def goldpad(self,p,x,y,z,r):
        self.axle('Direction · rocker',(x,y,z),[(-1.19,r-.69),(-.71,r),(.74,r),(2.16,r-.15),(2.56,r-.48),(2.98,r-.99),(3.13,r-1.42)],self.dpad,p,2,104,False)
        for a in [0,pi/2,pi,1.5*pi]:
            u=x+9.12*cos(a);v=y+9.12*sin(a)
            self.axle('Raised · directional dot',(u,v,z),[(3.07,.67),(3.27,.62),(3.5,.5),(3.66,.24)],self.dpad,p,2,32,False)
        if self.gold:
            self.label('Champion · insignia',x,y,z+3.149,17.02,17.02,self.details,(0,633/1024,389/1024,389/1024),p,outline=circle(8.49,80,x,y))
    def reverse(self):
        self.layer('06 · Lower bridge')
        for i,s in enumerate([-1,1]):
            path=mirror(polyline([(52.7,16.6),(51.37,29.5),(47.03,43.32),(42.85,52.75),(39.15,65.74),(35.34,75.83)],9),s)
            self.trace('Rear · grip joint',path,self.black,.11,.168,-1,closed=False)
            x=s*39.62;y=60.13
            self.slider('左扳机行程锁' if s<0 else '右扳机行程锁',s*27.33,28.07)
            self.slider('左背键锁' if s<0 else '右背键锁',s*21,60.53)
            a=catloop([(29,61.6),(30.2,56.7),(33.24,50.16),(37.8,49.61),(41.01,50.53),(44.77,56.41),(46.54,63.4),(44.61,67.04),(39.32,69.02),(35.22,68.24)],6)
            b=mirror(a,s)
            self.trace('Rear · switch seam',b,self.black,.222,.522,-1)
            self.patch('Rear · switch liner',b,self.black,.259,-1,step=.93)
            p=self.switch('L4' if s<0 else 'R4',x,y,self.B(x,y),move(0,0,1.04))
            def row(s,h):return [(x+(u-x)*s,y+(v-y)*s,self.B(x+(u-x)*s,y+(v-y)*s)-h)for u,v in b]
            self.rings('Rear · paddle',[row(.954,-.43),row(.964,.51),row(.92,1.64),row(.83,1.99),row(.72,2.11)],self.paddles,parent=p)
        self.hatch(0,40.42,31.4,20.02)
        self.contacts(0,67.5,4)
        self.slider('连接模式',0,60.5)
        # The 8K PC edition has a dedicated microphone mute and the Xbox model has its own lower bridge.
        z=-2.42;t=76.22
        self.extrude('Audio · 3.5 mm sleeve',circle(3.11,52,0,z),t-.51,t+.51,self.black,1,bev=.28)
        self.axle('Audio · ferrule',(0,t,z),[(.36,2.38),(.54,2.34),(.57,2.1),(.49,1.9),(.39,1.94)],self.steel,None,1,72)
        for s in [-1,1]:
            if not self.gold and s<0:continue
            x=s*11.36
            name='麦克风静音' if s>0 else '音频'
            p=self.switch(name,x,t,z,'0,0.00077,0')
            self.extrude('Audio · key',circle(2.62,44,x,z),t-.65,t+.92,self.key,1,parent=p,bev=.26)
            if s>0:
                c=self.mat('Mute · red','d52d2c',.536)
                self.extrude('Mute · capsule',loop(.86,1.75,.43,7,x,z+.44),t+.883,t+.94,c,1,parent=p)
                self.box('Mute · stem',(x,t+.929,z-.75),(.31,.042,.95),c,.011,p)
                self.box('Mute · foot',(x,t+.929,z-1.22),(1.4,.042,.27),c,.011,p)
    def build(self):
        self.hull();self.front_keys();self.sticks_and_keys();self.upper();self.reverse();self.done()
