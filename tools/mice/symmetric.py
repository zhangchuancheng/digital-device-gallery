"""Measured symmetry planes and adjustable shoulder sections for the Viper tooling."""
from assembly import *
from casing import *
from details import *
class Profile:
    hinge_x=14
    press=.0104
    key_skin=1.14
    split=.241
    rear_start=92
    extra_y=[]
    def extent(self,k,t):
        r=curve(self.plan,t)
        if t>self.length-2.1:
            rx=sqrt(max(0,self.last_radius*2*(self.length-t)))
            r=lerp(r,rx,ease(self.length-2.1,self.length-.63,t))
        return r*(1 if k else -1)
    def peak(self,t):
        if t>=self.length-.36:
            tip=getattr(self,'tip_height',self.toe_height)
            return tip+sqrt(max(0,(self.length-t)/.36))*(curve(self.dorsal,self.length-.36)-tip)
        return curve(self.dorsal,t)
    def button_x(self,k,t):return curve(self.key,t)
    def slot_drop(self,x,t):return 0
    def inset(self,x,t,s):return t<self.wheel_end+1.72 and abs(x)<self.front_gap+.6 and t>10
    def crown(self,x,t,shoulder,expo,groove):
        q=min(1.,abs(x)/max(.001,self.extent(1,t)))
        f=max(0,1-q**expo)**.5
        return self.toe_height+(self.peak(t)-self.toe_height)*(shoulder+(1-shoulder)*f)-groove*(sin(pi*q)**2)
    def key_dist(self,x,t):
        outer=self.button_x(1,t)
        rad=self.button_rad
        return hypot(max(0,abs(x)-outer+rad),max(0,t-self.key_back+rad))-rad
    def roof(self,s,y):
        t=y-self.sweep(s)*(1-ease(self.nose,self.nose+28,y))
        x=s*self.extent(1,t)
        d=self.key_dist(x,t)
        clearance=2.51*(1-ease(.35,1.05,d))
        return x,t,self.top(x,t)-clearance
    def side(self,k,y,u):
        x,t,z=self.roof(k,y)
        t0=y+(self.base_t-self.nose)*(1-ease(self.nose,62,y))
        w=self.wall(k,y,u)
        return x-k*w*min(1,(self.length-y)*.51),lerp(t0,t,u)-self.shoulder_lip*ease(self.length-4,self.length,y)*(1-u),lerp(self.plinth(t0),z,u)
    def side_x(self,k,t,z):
        y=t
        for _ in range(4):
            h=self.roof(k,y)[2]
            if z>h:break
            f=clamp((z-self.plinth(t))/(h-self.plinth(t)))
            l=self.side(k,y,f)
            y+=t-l[1]
        if z<=h:return l[0]
        lo=0.;hi=1.
        for _ in range(17):
            m=(lo+hi)*.5
            if self.roof(k*m,t)[2]>z:lo=m
            else:hi=m
        return self.roof(k*.5*(lo+hi),t)[0]
    def front_t(self,x,t,z,u):return t+.44*(1-ease(6.4,7.01,abs(x)))*sin(pi*u)
    def foot_uv(self,x,t,z):return (.5-x/68,1-t/136)
    def click_uv(self,x,t,z):return (.5+x/68,1-t/68)
    def body_uv(self,x,t,z):
        return (.5+x/78,1-(t-52)/78) if t>=52 else (.03,.989)
    def plinth(self,t):return self.toe_height

class Viper34(Profile):
    length=127.1
    height=39.9
    width=63.9
    hinge_y=59.49
    key_back=60.58
    nose=8.77
    base_t=17.83
    toe_height=2.79
    button_rad=5.36
    front_gap=4.61
    wheel_end=35.47
    last_radius=34.91
    shoulder_lip=1.07
    tip_height=5.15
    extra_y=[59.51,59.69,60.16,60.32,60.58,60.71,60.83,60.95,61.03,61.16,61.24,61.39,61.5,61.65,61.88]
    plan=[(0,29.92),(7,30.26),(11,30.96),(17,31.31),(25,31.31),(31,30.98),(40,30.41),(52,29.93),(60,29.92),(70,30.34),(84,31.4),(92.5,31.95),(98,31.74),(103,30.83),(109,28.54),(114,25.14),(119,20.55),(122,17.1),(125,11.56),(126.7,5.29),(127.1,0)]
    dorsal=[(0,14.57),(4,16.76),(9,19.58),(16,23.45),(23,26.98),(30,30.3),(36,32.84),(42,34.86),(50,37.13),(58,38.92),(64,39.68),(68.43,39.9),(75,39.56),(81,38.46),(88,36.33),(95,33.17),(102,29.39),(109,24.24),(116,18.21),(122,11.81),(125.5,8.19),(126.83,6.21),(127.1,5.16)]
    key=[(0,26.82),(8.5,27.07),(14,27.55),(23,27.7),(38,27.23),(48,26.81),(56,26.34),(61,26.03)]
    def __init__(self,edition):
        self.series=3 if edition=='viper3-eva02' else 4
        self.faker=edition=='viper4-faker'
        if self.series==3:
            self.front_gap=4.87;self.split=.363;self.toe_height=3.29;self.button_rad=6.25
            self.key_back=60.03;self.hinge_y=59.06;self.wheel_end=35.89
            self.key=[(0,26.74),(10.4,27.0),(17,27.26),(27,27.21),(38,27.02),(46,26.69),(58,26.07),(61,25.94)]
    def sweep(self,s):return (self.nose-1.64)*(1-abs(s)**1.25)
    def button_toe(self,k,x):
        d=max(0,x-4.55)
        return .03+.294*d+.00271*d*d
    def plinth(self,t):return 1.34+(self.toe_height-1.34)*ease(17.84,47,t)
    def wall(self,k,y,u):
        bow=1.65+.64*ease(19,46,y)-1.41*ease(64,92,y)
        return lerp((1-u)*(2.61+1.93*(1-ease(13,56,y)))+sin(pi*u)*bow,(1-u)**1.63*(2.42-.94*ease(93,109,y)),ease(76,106,y))
    def base_front(self,s):return 9.41+(self.base_t-9.41)*s*s+3.01*(1-ease(.215,.35,abs(s)))
    def top(self,x,t):
        lateral=.472+.128*(1-ease(31,85,t))-.324*ease(86,113,t)+.273*ease(118,127,t)
        exponent=3.62-.84*ease(41,94,t)-.71*ease(86,119,t)
        sculpt=(1.21 if self.series==4 else 1.46)*(1-ease(26,55,t))
        return self.crown(x,t,lateral,exponent,sculpt)
    def body_uv(self,x,t,z):
        if not self.faker or t<60:return (.5+x/78,1-(max(t,52.2)-52)/78)
        w=self.extent(1,t)
        shoulder=self.top(w,t)
        side=clamp((shoulder-z)/max(.5,shoulder-self.toe_height))
        blend=(1-ease(0,5.7,z-shoulder))*ease(59,68,t)*(1-ease(102,112,t))
        a=lerp(abs(x),w+side*6.56,blend)
        return (.5+(-a if x<0 else a)/78,1-(t-52)/78)

def pads(m,p,base):
    v4=p.series==4
    front=catloop([(-24.11,36.54),(-24.63,23.15),(-24.17,20.56),(-21.24,18.52),(-15.46,15.93),(-10.67,14.76),(-9.53,15.41),(-8.86,17.55),(-7.67,18.06),(0,17.65),(7.67,18.06),(8.86,17.55),(9.53,15.41),(10.67,14.76),(15.46,15.93),(21.24,18.52),(24.17,20.56),(24.63,23.15),(24.11,36.54),(23.24,38.78),(20.47,39.51),(13,39.49),(-13,39.49),(-20.47,39.51),(-23.24,38.78)],6)
    heel=catloop([(-25.23,104.54),(-25.06,100.25),(-23.81,99.19),(-20.87,98.94),(-11,98.94),(11,98.94),(20.87,98.94),(23.81,99.19),(25.06,100.25),(25.23,104.54),(22.51,110.72),(17.33,116.03),(11.52,119.06),(5.59,120.66),(0,121.06),(-5.59,120.66),(-11.52,119.06),(-17.33,116.03),(-22.51,110.72)],6)
    if not v4:heel=[(x*1.023,y+1.031) for x,y in heel]
    glide(m,'Nose',front);glide(m,'Heel',heel)
    if v4:sensor(m,base,0,61.64,14.7,14.7,True)
    else:sensor(m,base,0,61.98,13.34,15.43)
    switch(m,base,16.7,61.93,5.51,7.17)

def build(id):
    p=Viper34(id)
    m=Assembly(id,p.length,p.height)
    v4=p.series==4
    graph='1c1c20'
    body_color='e0e0e2' if p.faker else 'b5b6b6' if v4 else 'a20e18'
    key_color='e4e4e5' if p.faker else 'd7d7d9' if v4 else 'bd1b24'
    palm=m.mat('Case · paired graphics',body_color,.471,.23,'palm-ink','palm-finish')
    cap=m.mat('Switch plates · paired graphics',key_color,.512,.11,'click-ink','click-finish')
    p.cap_edge=m.mat('Switch plates · rolled edge',key_color,.491,.16)
    p.railmat=m.mat('Base · satin' if v4 else 'Base · gloss ABS',body_color if v4 else '101115',.487 if v4 else .217)
    sole=m.mat('Base · compliance marks','dcdce0' if v4 else '2a2b30',.51,.022,'underside-ink')
    if p.faker:thumb=hub=m.mat('Champion · champagne anodised gold','d4a461',.34,.749)
    elif v4:
        thumb=m.mat('Side keys · graphite silver','adb0b2',.488,.36)
        hub=m.mat('Wheel · neutral white','e8e8e8',.43)
    else:
        thumb=m.mat('Side keys · inset black','18191c',.426)
        hub=m.mat('Wheel · black rim',graph,.35)
    if v4:
        m.foot=m.mat('Viper V4 · glide','d7d8da',.552)
        m.rubber=m.mat('Wheel · silicone','e4e5e7',.693)
        m.treadmat=m.mat('Wheel · rib tips','eeeff1',.57)
        m.switchmat=p.railmat
    body=shell_volume(m,p,palm)
    m.layer('02 · Base and socket')
    base=base_rail(m,p,sole,p.base_t,124.7)
    usb(m,body,base,9.24,6.14,14.76,11.23)
    m.layer('03 · Glides and optics')
    pads(m,p,base)
    m.layer('04 · Primary switches')
    for k in [-1,1]:finger(m,p,k,cap)
    m.layer('05 · Thumb cluster')
    fore=[(41.84,21.19),(41.96,22.66),(43.41,23.63),(51.93,25.31),(58.23,26.11),(58.95,25.44),(59,21.07),(58.76,19.92),(55.37,19.51),(47.39,18.29),(44.49,18.47)]
    hind=[(61.78,26.27),(67.78,26.23),(75.25,25.18),(79.34,24.11),(79.71,22.85),(78.45,20.69),(75.67,19.19),(73.54,19.24),(68.49,19.91),(62.32,20.47),(61.75,20.91),(61.67,23.44)]
    if not v4:fore=[(a+.55,b+.43)for a,b in fore];hind=[(a+.28,b-.31)for a,b in hind]
    side_button(m,p,fore,thumb,5,1.21)
    side_button(m,p,hind,thumb,4,1.34)
    m.layer('06 · Optical encoder' if v4 else '06 · Scroll encoder')
    wheel(m,p,body,(0,25.51,20.16),12.61,7.86,hub,p.cap_edge,49 if v4 else 43)
    m.microfinish([cap,palm,p.cap_edge,p.railmat],'grain-normal',.361 if v4 else .482)
    m.save()
    return m
