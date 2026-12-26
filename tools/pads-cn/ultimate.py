from bumpers import *

class Ultimate(Bumpers):
    def __init__(self,id):
        super().__init__(id,'bd')
        self.sticks=[(-44.23,25.73),(20.98,49.57)]
        self.cross=(-20.97,50.17)
        self.letters=(43.4,26.18,10.48)
        self.keyR=5.36;self.rdir=12.99
        self.outer=self.socket=self.rear=self.mat('Rear · oxblood','741c21',.49,.086)
        self.trigger=self.shoulder=self.extra=self.paddles=self.mat('Triggers · dark cacao','372123',.445,.081)
        self.key=self.mat('Action · lacquer','211015',.304)
        self.dpad=self.mat('Compass · brown','3c2124',.422,.106)
        self.stick=self.mat('Thumb · maroon','67151c',.542,.018)
        self.shaft=self.mat('Ball · smoked garnet','331419',.426,.065)
        self.grain.extend([self.stick,self.outer,self.dpad,self.paddles])
        self.rstick=11.21;self.capRadius=8.53
        self.gate=self.mat('Thumb · burnished','8e2d21',.364,.35)
        self.ring=self.mat('RGB · ember','ff7311',.339,glow=2.34)
        self.control=self.mat('Keys · deep crimson','841c25',.427)
    def deck(self):
        self.layer('02 · Select / player indicators')
        for j,(x,y) in enumerate([(-19.7,13.2),(19.7,13.2),(-10.34,24.38),(10.34,24.38)]):
            self.lowbutton(['−','+','方形键','星标键'][j],x,y,self.Z(x,y)+.16,self.control,count=j)
        x,y=0,12.97
        z=self.Z(x,y)+.11
        self.disk('Guide · bezel',x,y,z-1.6,5.26,1.73,self.black,bevel=.39)
        self.axle('RGB · halo',(x,y,z),[(0,4.16),(.34,4.16),(.43,4.31),(.41,4.77),(.28,4.91),(-.21,4.91)],self.mat('RGB · white','fff0e7',.37,glow=.81),None,2,96)
        p=self.switch('8BitDo',x,y,z,move(0,0,-.93))
        self.disk('Guide · home',x,y,z-1.47,4.07,3.27,self.control,p,.457)
        self.label('8BitDo · pixel badge',x,y,z+1.812,6.24,6.24,self.details,(0,276/1024,374/1024,374/1024),p,outline=circle(3.08,65,x,y))
        self.pill('配置切换',0,36.7,7.48,4.18,0,self.control,d=1.28)
        for y in [24.38,46.54,49.57,52.6]:
            self.disk('Indicator · lens',0,y,self.Z(0,y)-.38,.924,.62,self.mat('Indicator · unlit','43232a',.289),bevel=.118,n=32)
    def directional(self):
        x,y=self.cross;z=max(self.Z(u,v)for u,v in circle(13,48,x,y))+.14
        arm=ellipse_arc(2.91,-11.47,.961,-pi*.5,0,7)+ellipse_arc(4.79,-4.79,.919,pi,pi*.5,7)+ellipse_arc(11.47,-2.91,.961,-pi*.5,0,7)
        q=[point for j in range(4) for point in transformed(arm,0,0,j*pi*.5)]
        p=self.switch('方向键',x,y,z)
        self.extrude('D · recess',[(x+u*1.065,y+v*1.065)for u,v in q],z-2.8,z+.137,self.black,bev=.42)
        def row(k,h):
            return [(x+u*k,y+v*k,z+h+(.38*ease(2.7,11,hypot(k*u,k*v))if h>0 else 0))for u,v in q]
        self.rings('D · cross',[row(1,-.52),row(1,1.95),row(.989,2.41),row(.966,2.66),row(.916,2.79),row(.73,2.76),row(.623,2.71),[(x+u*2.71/hypot(u,v),y+v*2.71/hypot(u,v),z+2.66)for u,v in q],[(x+u*2.24/hypot(u,v),y+v*2.24/hypot(u,v),z+2.35)for u,v in q],[(x+u*1.22/hypot(u,v),y+v*1.22/hypot(u,v),z+2.13)for u,v in q]],self.dpad,parent=p)
        for j in range(4):
            a=j*pi*.5
            self.extrude('D · arrow',transformed([(-2.33,-6.47),(0,-10.91),(2.33,-6.47)],x,y,a),z+2.83,z+3.19,self.mat('Mark · cocoa','321619',.382),parent=p,bev=.09)
    def rear_controls(self):
        self.layer('06 · Back / profile')
        self.contacts(0,61.84,3)
        self.hatch(0,37.71,37.9,15.01)
        self.slider('无线模式',0,54.61,3.31,0,self.trigger)
        self.extrude('Pairing · sleeve',circle(2.04,48,9.29,-2.96),2.33,3.47,self.black,1,bev=.109)
        p=self.switch('配对',9.29,2.13,-2.96,'0,-0.00085,0')
        self.extrude('Pairing · key',circle(1.74,48,9.29,-2.96),1.68,3.12,self.control,1,parent=p,bev=.19)
        for s in [-1,1]:
            self.slider('左扳机锁' if s<0 else '右扳机锁',s*25.39,21.18,3.61,0,self.lightmetal)
            q=mirror(catloop([(27.1,47.8),(29.64,43.6),(38.23,42.6),(43.2,46.21),(46.68,53.84),(46.59,60.37),(42.51,63.5),(38.53,62.3),(34.13,57.97),(28.34,55.91)],6),s)
            x=37*s;y=52.66
            self.trace('Paddle · undercut',q,self.black,.211,.371,-1)
            p=self.switch('PL' if s<0 else 'PR',x,y,self.B(x,y),move(0,0,1.21))
            def row(k,d):return [(x+(u-x)*k,y+(v-y)*k,self.B(x+(u-x)*k,y+(v-y)*k)-d)for u,v in q]
            self.rings('Paddle · swept lever',[row(1,-.64),row(1,1.52),row(.962,1.95),row(.89,2.25),row(.621,2.44),row(.23,2.42)],self.paddles,parent=p)
            self.extrude('Shoulder · port detail',loop(3.15,1.57,.76,10,s*14.41,-3.15),2.45,3.72,self.dpad,1,bev=.157)
    def build(self):
        self.hull();self.deck();self.sticks_and_keys();self.upper();self.rear_controls();self.done()
