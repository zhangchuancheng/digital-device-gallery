from controls import *

class Fly(Pad):
    def __init__(self,id,g):
        super().__init__(id,g)
        self.capRadius=9.42
        self.slug=self.mat('Cap · blackened screws','4f4d51',.43,.48)
        self.shaft=self.mat('Pivot · gunmetal','6f7274',.27,.76)
        self.grip=self.mat('Grips · elastomer','1a1a20',.63)
        self.grain.append(self.grip)
        self.trigger=self.shoulder
        self.wing=self.control
        self.bumper=self.control
        self.brand=self.details
        self.keyR=5.18
        self.aux=False
    def insignia(self,x,y,z,w=14.4,h=13.04):
        # Die-cut outline follows the Flydigi shield.
        pts=[(-.47,-.47),(-.04,-.31),(.005,-.24),(.06,-.32),(.47,-.47),(.32,-.12),(.12,.14),(.015,.47),(-.04,.47),(-.17,.13),(-.32,-.13)]
        self.label('Insignia',x,y,z,w,h,self.brand,(0,464/1024,482/1024,447/1024),outline=[(x+u*w,y+v*h) for u,v in pts])
    def deck(self):
        self.layer('02 · Instrument panel')
        p=pair([(0,6.5),(22,6.5),(29,6.73),(32.2,8.8),(33.1,12.7),(31.7,15.9),(11.1,42),(8.3,44.59),(5.69,44.88),(0,44.88)])
        self.insert('Instrument · satin',catloop(p,7),self.fascia,.35)
        h=self.Z(0,18)+.53
        self.insignia(0,16.2,h)
        for s in [-1,1]:
            self.pill('SELECT' if s<0 else 'START',s*21.7,17.8,12.4,4.62,-s*.887,self.sel,int(s>0),z=self.Z(s*21.7,17.8)+.56)
        self.lcd(0,31.53,self.Z(0,31.53)+.46,22.96,11.88)
        for j in range(2):
            self.pill('○' if j==0 else 'HOME',(-1 if j==0 else 1)*5.92,74.57,10.46,3.87,0,self.control,2+j,d=1.12)
        for x,y,a in [(-23.9,32,.56),(41.3,59,-.7)]:self.screw(x,y,1.83,1,a)
    def shoulders(self):
        self.layer('05 · Bumpers / force triggers')
        self.extrude('Shoulder · spine',loop(48,19,4,10,0,-1.8),3.0,8.6,self.outer,1,bev=.66)
        self.port(0,3.03,-2)
        if self.g in ('a4','v4'):
            for s in (-1,1):
                cx=s*(10.73 if self.g=='v4' else 16.55)
                self.extrude('Bracket · rail',loop(3.6,15,1,7,cx,-1.59),2.84,3.31,self.black,1,bev=.13)
                self.extrude('Bracket · land',loop(1.85,11.2,.72,7,cx,-1.65),2.74,2.96,self.rear if self.g=='v4' else self.polymer,1,bev=.085)
        for s,i in [(-1,0),(1,1)]:
            name='LB' if i==0 else 'RB'
            p=self.switch(name,s*36,5.5,3,'0,-0.00109,0')
            contour=catloop([(20,6.5),(23,4.7),(30,.91),(35,.1),(42,1.47),(50,4.1),(54.7,7.42),(56.07,13.3),(54.7,15.3),(42,11),(34,8),(25,8.4)],5)
            def top(x,y):return 10.63-2.8*ease(35,58,abs(x))
            def coord(x,y,k):return (x*s,y,top(x,y)*k-(1-k)*3.75)
            a=mirror(contour,s)
            self.rings(name+' · carrier',[[(x,y+.44,-5.05) for x,y in a],[(x,y+.44,-3.04) for x,y in a]],self.black,bev=.46)
            self.rings(name+' · beam',[[coord(x,y,f) for x,y in contour] for f in [0,1]],self.bumper,parent=p,bev=.88)
            # Curved leading face, actuator emboss and grip dots.
            def leading(x,z):return curve([(20,6.5),(23,4.7),(30,.91),(35,.1),(42,1.47),(50,4.1),(54.7,7.42)],abs(x))
            x=s*35
            q=[];uvs=[];faces=[]
            for j,u in enumerate(knots(x-4.4,x+4.4,28)):
                for v in (1.15,6.15):
                    q.append((u,leading(u,v)-.46,v))
                    uvs.append(((6+i)%4*.25+.125+(u-x)*.25/8.8,.625-(v-3.65)*.25/5))
                if j:faces.append((j*2-2,j*2-1,j*2+1,j*2))
            self.mesh('Shoulder legend',q,faces,self.atlas,parent=p,uv=uvs)
            name='LT' if i==0 else 'RT'
            x=41.3
            stop=-34.9 if self.hk else -30.1
            p=self.switch(name,s*x,15,-5,turn='1,0,0,.207')
            course=[(-4.2,x,9.17,19,11.1),(-5.8,x,9.4,20,12.4),(-10,x,9.8,20,13.7),(-17,x+.4,10.4,19.2,13.9),(-24,x+1.1,11.5,17.95,15.5),(-29,x+1.62,12.3,16.36,17.1),(stop+2.86,x+1.79,12.76,14.9,17.6),(stop+1.24,x+1.9,12.6,12.3,15.24),(stop+.29,x+1.91,12.63,9.71,11.87),(stop,x+2,12.59,6.19,8.66)]
            rows=[]
            for z,xx,yy,w,d in course:
                rows.append([(s*(u+xx),v+yy+.195*u,z) for u,v in loop(w,d,min(w,d)*.429,12)])
            self.rings('Trigger · boot',[[(u,v+.32,z+.37) for u,v,z in row] for row in rows[:2]],self.black)
            self.rings(name+' · swept shoe',rows,self.trigger,parent=p,sharp=64)
            dots=[];faces=[]
            for j in range(16):
                for k in range(14):
                    u=(k-6.5)*.67
                    z=-12.21-j*.81
                    if abs(u)>4.36-.23*max(j-11,0):continue
                    a=curve([(-z,q) for z,q,t,w,d in course],-z)
                    b=curve([(-z,t-d*.5) for z,q,t,w,d in course],-z)
                    r=.181;t=len(dots)
                    for xx,yy in circle(r,6):dots.append(((a+u+xx)*s,b+.195*(u+xx)+.11+.07*max(0,abs(u)-2.9)**2,z+yy))
                    dots.append(((a+u)*s,b+.195*u-.15+.07*max(0,abs(u)-2.9)**2,z))
                    faces.extend((t+6,t+q,t+(q+1)%6) for q in range(6))
            self.mesh('Trigger · micro studs',dots,faces,self.trigger,parent=p)
            if self.aux:
                name='L' if s<0 else 'R'
                self.aux_key(name,s)
    def aux_key(self,name,s):
        p=self.switch(name+'4',s*23,5,-6,'0,-0.00084,0')
        self.extrude(name+'4 · crown',loop(8.4,8.55,1.8,8,s*24,-6.9),1.6,8,self.trim,1,parent=p,bev=.55)
    def grips(self):
        self.layer('06 · Handles')
        for s in [-1,1]:
            p=catloop([(27,78),(27,61),(28,51.6),(33,47),(43,42),(55,35),(64,31),(69,43),(74.4,62),(76.42,78),(74.69,92.6),(70.6,99.2),(61,103.47),(56.82,102.17),(47,92.7),(35,81.44)],6)
            self.insert('Grip · injection',mirror(p,s),self.grip,.245,-1,uvback)
            path=polyline([(44,8.8),(46,21),(50,41),(54.5,59),(60,80),(61,97),(60.7,103.7)],12)
            self.trace('Grip · split',mirror(path,s),self.black,.237,.17,-1,closed=False)
    def rear_panel(self):
        self.layer('07 · Rear / quick switches')
        self.hatch(0,42.3,45.2,19.8)
        if self.g=='a4' and not self.wukong:
            z=self.B(0,39.3)
            self.disk('Service detent',0,39.3,z,1.71,-.46,self.black,bevel=.12)
            self.disk('Recess',0,39.3,z-.42,1.37,-.07,self.polymer,bevel=.02)
        x,y=0,62
        self.extrude('Power channel',loop(6.93,5.39,2.68,12,x,y),self.B(x,y)+1,self.B(x,y)-.39,self.black,bev=.21)
        p=self.switch('电源开关',x,y,self.B(x,y),'0.00177,0,0')
        self.disk('PWR',-1,y,self.B(x,y)-.25,2.12,-1.6,self.paddles,p,.39)
        self.box('PWR · index',(-1,y,self.B(x,y)-1.81),(.33,2.3,.24),self.black,.088,p)
        for s in [-1,1]:
            for i,x in enumerate([16,36.5]):
                q=catloop([(-5,-3.16),(-4,-4.35),(3.6,-4.29),(5.18,-2.7),(4.95,3.17),(3.62,4.47),(-4.71,4.25),(-5.55,2.37)],5) if not i else catloop([(-4,-4.3),(-3.3,-5.4),(2.4,-4.1),(3.7,-2.66),(3.46,4.65),(2.3,5.16),(-3.34,3.36),(-4.2,2)],5)
                a=mirror(transformed(q,x,y+i*1.8),s)
                self.rearbutton('M'+str((1 if s<0 else 2)+i*2),a,self.paddles)
    def rearbutton(self,name,a,mat,height=2.1,side=-1):
        x=sum(q[0] for q in a)/len(a);y=sum(q[1] for q in a)/len(a)
        z=self.Z(x,y,side)
        p=self.switch(name,x,y,z,move(0,0,-side*.98))
        def row(k,h):return [(x+(u-x)*k,y+(v-y)*k,self.Z(x+(u-x)*k,y+(v-y)*k,side)+h*side) for u,v in a]
        self.rings(name+' · sleeve',[row(1.16,-.89),row(1.15,.57),row(.98,.77),row(.83,.59)],self.black)
        self.rings(name+' · paddle',[row(1,-.43),row(1,.76),row(.95,height-.41),row(.89,height-.14),row(.78,height)],mat,parent=p)
        return p

class ApexIV(Fly):
    def __init__(self,id):
        super().__init__(id,'a4')
        wk=self.wukong
        self.dpad=self.mat('D · frosted champagne','c4aa71' if wk else 'd6b18a',.401,.585)
        self.fascia=self.face if wk else self.mat('Wing · tinted glass','26262c',.335,.093)
        self.grain.extend([self.dpad,self.fascia])
        self.outer=self.mat('Skirt · satin','17181e',.45,.081)
        self.bumper=self.dpad if wk else self.polymer
        self.trigger=self.dpad if wk else self.mat('Trigger · deep teal','204347',.237,.11)
        self.paddles=self.dpad if wk else self.polymer
        self.stick=self.mat('Stick · rubber','1e1e22' if wk else '777774',.595)
        self.grain.append(self.stick)
        self.scale=self.mat('Scale · black nickel','343339',.337,.38)
        self.sel=self.dpad if wk else self.control
        self.key=self.mat('ABXY · aged gilt','c7ae76',.35,.57) if wk else self.mat('ABXY · smoke resin','626268',.278,.09)
        self.gate=self.mat('Bearing · gloss','121216',.26,.16)
        self.rstick=12.12
        self.rdir=13.85
    def decoration(self):
        self.layer('08 · Decorative inset')
        if self.wukong:
            # Scales pressed into grip inserts. Grid stagger follows the cast rim on both handles.
            for s in [-1,1]:
                border=catloop([(31.8,79.65),(34.5,76.5),(44.6,67.61),(47.8,67.75),(58,77.4),(68,87),(74.43,95.3),(70,100.3),(60.3,104.27),(57,103.68),(51,97),(40,85.8),(36,82)],5)
                panel=mirror(border,s)
                self.insert('Scale · panel',panel,self.outer,.22)
                v=[];f=[]
                sites=[(s*(29+4.79*j+(i%2)*2.35),69.6+3.86*i) for i in range(10) for j in range(11)]
                for (x,y),d in zip(sites,boundary(panel,sites)):
                    if d<1.6:continue
                    p=catloop([(-2.45,-1.51),(-1.66,-1.71),(0,-.75),(1.66,-1.71),(2.45,-1.51),(1.62,.16),(0,1.53),(-1.62,.16)],3)
                    rows=[]
                    for k,h in [(1,.22),(.83,.51),(.64,.79),(.38,.95)]:
                        rows.append([(x+s*k*(a+b)*.707,y+k*(b-a)*.707,self.Z(x+s*k*(a+b)*.707,y+k*(b-a)*.707)+h) for a,b in p])
                    v1,f1=skin(rows);f.extend(tuple(j+len(v) for j in t) for t in f1);v+=v1
                self.mesh('Scale · stamped bosses',v,f,self.scale)
        else:
            led=self.mat('RGB · parchment','ffe2a2',.35,.01,glow=2.07)
            for s in [-1,1]:
                p=transformed(loop(20.75,1.74,.86,14),s*59,80,-s*.29)
                self.trace('Lightpipe · rim',p,self.black,.08,.35)
                self.patch('RGB · handle',p,led,.31,step=.55)
    def build(self):
        self.hull();self.deck();self.sticks_and_keys();self.shoulders();self.grips();self.rear_panel();self.decoration();self.done()
