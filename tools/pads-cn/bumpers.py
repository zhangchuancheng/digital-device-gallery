from controls import *

class Bumpers(Pad):
    def upper(self):
        self.layer('05 · Shoulders / travel stops')
        G=self.g=='gs'
        self.extrude('Crown · I/O housing',loop(50 if G else 46,19,3.37,10,0,-2.8),2.68,9.55,self.socket,1,bev=.63)
        self.port(0,2.64,-3.13)
        if G:
            for s in (-1,1):
                self.extrude('Support · slide',loop(3.91,15.21,.77,9,s*8.81,-2.37),2.54,3.06,self.black,1,bev=.17)
                self.extrude('Support · tongue',loop(1.41,12.29,.55,8,s*8.61,-2.41),2.42,2.94,self.steel,1,bev=.11)
            self.extrude('Reset · channel',circle(1.23,36,0,3.5),2.3,3.29,self.black,1,bev=.13)
        for i,s in enumerate([-1,1]):
            name='LB' if s<0 else 'RB'
            p=self.switch(name,s*38,5.6,2,'0,-0.00103,0')
            edge=catloop([(20.4,2.9),(22.1,.8),(29,.1),(39,.69),(48,2.57),(53.58,6.1),(55.3,11.7),(51.3,12.1),(37,9.43),(25.93,8.55)],6)
            if not G:edge=[(x-1.83,y) for x,y in edge]
            def beam(k,d):return [(s*(38+k*(x-38)),y+.36*(1-k),d-.039*(x-35)) for x,y in edge]
            self.rings(name+' · carriage',[beam(1,-4.85),beam(1,-3.35)],self.black,bev=.4)
            self.rings(name+' · rocker',[beam(.949,-4.19),beam(.988,-3.66),beam(1,-3.21),beam(1,6.4),beam(.99,6.91),beam(.96,7.42)],self.shoulder,parent=p,sharp=62)
            label='L5' if i==0 else 'R5'
            if not G:label='L4' if i==0 else 'R4'
            x=s*(25.33 if G else 24.45)
            q=self.switch(label,x,5.93,-7.41,'0,-0.00098,0')
            b=catloop([(-5.1,-2.96),(3.55,-2.99),(5.08,-1.45),(5.66,1.87),(4.61,2.94),(-4.03,2.94),(-5.27,2.05),(-5.8,-1.94)],5)
            b=transformed(b,x,-7.59)
            self.extrude('Aux · clearance',b,.91,6,self.black,1,bev=.25)
            self.extrude(label+' · auxiliary',b,.53,5.01,self.extra,1,bev=.38,parent=q)
            def label_plate(xx,yy,zz,j,father,width,height):
                pts=[(u,yy,v) for u,v in loop(width,height,.42,8,xx,zz)]
                uv=[(j%4*.25+.125+(u-xx)/width*.25,1-j//4*.25-.125-(v-zz)/height*.25) for u,_,v in pts]
                self.mesh('Laser · legend',pts,[tuple(range(len(pts)))],self.atlas,parent=father,uv=uv)
            label_plate(x,.505,-7.59,10+i,q,8.89,4.37)
            name='LT' if i==0 else 'RT'
            start=(41.1 if G else 39.81)
            p=self.switch(name,s*start,14.2,-5.36,turn='1,0,0,.216')
            stop=-30.61 if G else -32.43
            profile=[(-4.51,1.04,31.16,54.71,18.37),(-6,.71,31.13,54.39,18.58),(-9,.93,31.55,54.17,19.3),(-14,1.44,32.51,53.9,19.9),(-21,1.89,33.8,53.76,20.9),(stop+4,2.4,34.5,53.55,21.17),(stop+2.6,2.71,35,53.22,20.64),(stop+1.02,3.76,36,52.51,19.81),(stop+.32,5.6,37.2,51.08,18.2),(stop,7.11,38.99,49.54,16.52)]
            rows=[]
            for z,t,x1,x2,y2 in profile:
                pts=loop(x2-x1,y2-t,min((y2-t)*.5,(x2-x1)*.5)*.628,13,(x1+x2)/2,(t+y2)/2)
                rows.append([(s*(x-1.04*(not G)),y+.075*(x-41),z) for x,y in pts])
            self.rings(name+' · curved shoe',rows,self.trigger,parent=p,sharp=61)
            # Emboss the texture in the moving shell's tangent frame.
            verts=[];faces=[]
            for j in range(18):
                z=-8.05-j*1.013
                y=curve([(-q[0],q[1])for q in profile],-z)
                for k in range(14):
                    x=(k-6.5)*.872+43.82
                    if abs(x-44)>5.06 and j>13:continue
                    n=len(verts)
                    for dx,dz in circle(.239,6):verts.append((s*(x+dx-1.04*(not G)),y+.075*(x+dx-41)+.044,z+dz))
                    verts.append((s*(x-1.04*(not G)),y+.075*(x-41)-.149,z))
                    faces.extend((n+6,n+j,n+(j+1)%6) for j in range(6))
            self.mesh(name+' · knurl',verts,faces,self.trigger,parent=p)
    def slider(self,label,x,y,dist=3.29,axis=0,mat=None):
        z=self.B(x,y)
        self.extrude('Slider · slot',transformed(loop(8.24,4.1,2.03,10),x,y,axis),z+1.6,z-.41,self.black,bev=.19)
        u=x-cos(axis)*dist/2
        v=y-sin(axis)*dist/2
        q=self.switch(label,u,v,z,move(dist*cos(axis),-dist*sin(axis),0))
        self.disk('Slider · cap',u,v,z-.19,1.85,-1.54,mat or self.polymer,q,.26)
        for t in [-.63,0,.63]:
            self.box('Cap · rib',(u+t,v,z-1.68),(.21,1.75,.22),mat or self.polymer,.063,q)
    def lowbutton(self,name,x,y,z,mat,side=1,count=2):
        self.disk(name+' · slot',x,y,z-side,3.71,1.12*side,self.black,bevel=.22)
        p=self.switch(name,x,y,z,move(0,0,-.91*side))
        self.disk(name+' · cap',x,y,z-side,3.41,2.57*side,mat,p,.416)
        if count is not None:
            self.label(name+' · mark',x,y,z+side*1.59,5.84,5.84,self.details,(count*.25,0,.25,.25),p,side=side,outline=circle(2.92,64,x,y))
        return p
    def tab(self,name,x,y,w,h,j,mat=None):
        z=self.Z(x,y)+.23
        p=self.pill(name,x,y,w,h,0,mat or self.extra,d=1.33)
        self.label(name+' · mark',x,y,z+1.397,w-1,h-1,self.details,(j*.25,0,.25,.25),p,rr=h/2-.5)
        return p
