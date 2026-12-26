"""RZ01-05330600-R3A1, with section offsets calibrated against the operator manual's three views."""
from assembly import *
from casing import *
from details import *
from inserts import buttons
class DA:
    length=128
    width=68
    height=44
    hinge_x=14.95
    hinge_y=62.51
    press=.0109
    split=.187
    edge_radius=.269
    integral_seal=True
    angular_density=104
    wall_profile=[0,.011,.028,.052,.09,.142,.221,.32,.423,.526,.63,.71,.77,.817,.86,.899,.927,.95,.968,.982,.991,.997,1]
    nose=8.6
    front_gap=5.17
    wheel_end=36.1
    key_back=63.31
    key_skin=.947
    button_rad=4.73
    rear_start=96
    extra_y=[61.7,62.71,63.21,63.33,63.52,63.63,63.74,63.85,63.99,64.14,64.39,64.78,65.28]
    toe_height=4.53
    # Width, crest and switch boundaries in millimetres, from the official top and side projections.
    silhouettes=[
        [(0,-31),(9,-31.91),(15,-31.78),(26,-30.95),(38,-29.98),(47,-29.28),(58,-28.82),(68,-29.47),(78,-30.96),(87,-32.95),(95,-33.95),(101,-33.79),(109,-31.91),(116,-27.43),(121,-21.8),(124,-16.13),(126.5,-11.15),(127.42,-7.91),(128,-2.57)],
        [(0,29.6),(9,31.31),(14,31.92),(25,31.6),(38,30.71),(46,31.12),(59,32.25),(70,33.61),(79,34.02),(89,33.29),(96,31.71),(103,29.23),(110,25.39),(116,20.97),(120,16.64),(124,11.32),(126,7.47),(127.2,3.82),(128,-2.57)]
    ]
    crest=[(0,15.86),(3.2,17.41),(10,22.54),(17,26.92),(24,30.68),(32,34.49),(39,37.74),(48,40.9),(55,42.64),(61,43.51),(64,43.81),(66.6,44),(73,43.48),(80,41.72),(89,38.18),(96,34.24),(102,29.54),(110,23.95),(117,17.83),(123,11.7),(126,8.31),(127.37,7.48),(127.78,6.64),(128,4.58)]
    # Split the longitudinal runs around each corner of the movable plates.
    # The four closest lines follow the edge itself to avoid triangular steps.
    def roof_ratios(self,y,original):
        if y<13 or y>75:return original
        mix=ease(13,22,y)*(1-ease(64.19,75,y))
        half=(len(original)-1)//2
        lo,hi=self.extent(0,y),self.extent(1,y)
        result=[]
        for direction,limit in [(-1,-lo),(1,hi)]:
            radius=self.button_rad
            height=clamp(y-self.key_back+radius,0,radius+1.13)
            a=self.button_x(direction,y)-radius
            focal=a+sqrt(max(0,(radius+.68)**2-height*height))
            a1=max(a-1.46,focal-3.1)
            a2=min(limit-.06,max(focal+1.59,a+sqrt(max(0,(radius+1.31)**2-height*height))))
            xs=knots(0,a1,24)[:-1]+knots(a1,a2,20)[:-1]+[a2+(limit-a2)*sin(q*pi/2) for q in knots(0,1,half-44)]
            if direction<0:xs=list(reversed(xs[1:]))
            result.extend([(2*direction*x-hi-lo)/(hi-lo) for x in xs])
        return [lerp(a,b,mix) for a,b in zip(original,result)]
    def peak(self,t):
        dist=max(0,128-t)
        arc=3.84+2.46*sqrt(dist)+.475*dist
        return lerp(curve(self.crest,t)-.56*ease(30,59,t)*(1-ease(80,99,t)),arc,ease(115,124,t))
    def extent(self,k,t):
        x=curve(self.silhouettes[k],t)
        if t>109:
            d=max(0,128-t)
            radius=66.6-1.076*d if k==0 else 63.1-.892*d
            x=lerp(x,-2.57+(-1 if k==0 else 1)*sqrt(d*radius),ease(109,116.5,t))
        return x
    def button_x(self,k,t):
        return curve([(0,29.11),(7,28.86),(16,28.87),(25,27.91),(41,26.06),(55,24.64),(63,24.06)],t) if k<0 else curve([(0,29.17),(7,28.97),(20,28.92),(32,28.36),(46,27.6),(57,27.09),(64,26.91)],t)
    def button_toe(self,k,x):
        x=max(0,x-5.6)
        return .022+x*.192+x*x*(.0025 if k<0 else .00568)
    def slot_drop(self,x,t):return 0
    def top(self,x,t):
        sign=0 if x<0 else 1
        L=self.extent(0,t);R=self.extent(1,t)
        peak=self.peak(t)
        center=lerp(-1.0,(R+L)/2,ease(59,106,t))
        s=(x-center)/max(.0001,R-center if x>center else center-L)
        s=clamp(s,-1,1)
        cap=clamp((128-t)/35)
        q=3.39-1.085*ease(42,102,t)
        shape=max(0,1-abs(s)**q)**.495
        bank=.079*(1-ease(36,119,t))*x-.036*ease(30,59,t)*max(0,-x)*(1-ease(59,111,t))
        scoop=1.51*pow(sin(pi*abs(s)),2.8)*(1-ease(31,58,t))
        end=ease(95,126,t)
        floor=lerp(self.toe_height,3.782,end)
        shoulder=lerp(.526,.235,end)
        return floor+(peak-floor)*(shoulder+(1-shoulder)*shape)-bank-scoop
    def roof(self,s,y):
        q=1-ease(8.59,36,y)
        t=y-q*(6.92-6.87*abs(s)**1.42)
        l=self.extent(0,t);r=self.extent(1,t)
        x=lerp(l,r,.5+.5*s)
        outer=self.button_x(-1 if x<0 else 1,t)
        stop=self.key_back+.52
        z=self.top(x,t)
        # The shell rises into the palm behind the twin isolated plates.
        d=hypot(max(0,abs(x)-outer+self.button_rad),max(0,t-self.key_back+self.button_rad))-self.button_rad
        shelf=ease(.18,.756,d)
        clearance=1.906+.54*(1-ease(8,23,t))-.661*ease(outer+.17,outer+1.97,abs(x))
        z-=(1-shelf)*clearance
        return x,t,z
    def inset(self,x,t,s):
        return t<40 and abs(x)<6.04 and t>10
    def side(self,k,y,u):
        x,t,z=self.roof(k,y)
        y0=y+(17.32-self.nose)*(1-ease(8.6,56,y))
        rise=lerp(self.plinth(y0),z,u)
        y1=lerp(y0,t,u)
        rolloff=1-.84*ease(.74,1.,u)
        taper=(1-u)*(1.74+2.37*(1-ease(31,72,y)))
        if k<0:taper+=2.48*ease(11,41,t)*(1-ease(60,86,t))*sin(pi*u)
        if k>0:taper+=1.15*ease(12,32,t)*(1-ease(57,96,t))*sin(pi*u)
        x-=k*taper*rolloff*min(1,(128-y)*.29)
        return x,y1-.25*ease(124,128,y)*(1-u),rise
    def side_x(self,k,t,z):
        # Inverse wall profile for registered side controls and tampography.
        h=self.roof(k,t)[2]
        if z<=h:
            u=clamp((z-4.53)/(h-4.53))
            tj=t
            for _ in range(6):
                tj+=t-self.side(k,tj,u)[1]
                u=clamp((z-4.53)/(self.roof(k,tj)[2]-4.53))
            return self.side(k,tj,u)[0]
        lo=0;hi=1
        for _ in range(14):
            m=(lo+hi)*.5
            if self.roof(k*m,t)[2]>z:lo=m
            else:hi=m
        return self.roof(k*.5*(lo+hi),t)[0]
    def plinth(self,t):return 1.53+3.0*ease(17.32,40,t)-.748*ease(83,116,t)
    def base_front(self,s):
        return 10.36+6.96*s*s+2.95*(1-ease(.229,.332,abs(s)))
    def front_t(self,x,t,z,l):return t+.55*(1-ease(6.9,7.66,abs(x)))*sin(pi*l)
    def body_uv(self,x,t,z):
        u=(224.27+x*5.217-45)/358.
        # Keep the leading polygon of the engraved area from interpolating
        # between opposite sides of the atlas across the right-hand grip.
        return (u,clamp(1-(20.58+t*5.228-312)/395.,.004,.996))
    def click_uv(self,x,t,z):
        return ((224.27+x*5.217-45)/358.,1-(20.58+t*5.228-12)/358.)
    def foot_uv(self,x,t,z):return (.5-x/68,1-t/136)
def make():
    p=DA()
    m=Assembly('deathadder4-eva01',p.length,p.height)
    violet=m.mat('Satin violet · flake','73519c',.41,.275)
    palm=m.mat('EVA-01 · metallic palm','73519c',.41,.275,'palm-ink','palm-finish')
    thumb=m.mat('Chartreuse · switches','adc93b',.349,.018)
    roller=m.mat('Anodised wheel · lime','b5e23b',.329,.043)
    cap=m.mat('EVA-01 · black key shells','252830',.46,.055,'click-ink','click-finish')
    skirt=m.mat('EVA-01 · flank ink','73519c',.41,.275,'side-inscription')
    sole=m.mat('Dark graphite · padprint','22222a',.537,.024,'underside-ink')
    p.tyre_inlay=(12,m.mat('Silicone · diamond rows','212129',.58))
    p.cap_edge=m.mat('Mould lip · graphite','1c1b23',.412,.068)
    body=shell_volume(m,p,palm)
    m.layer('02 · Chassis')
    base=base_rail(m,p,sole,front=17.32,tail=123.8)
    usb(m,body,base,9.06,6.23,14.14,10.59,m.polymer)
    m.layer('03 · Contact and engraved details')
    side_ink(m,body,skirt,25.7,58.51,6.11,14.79)
    glides_da(m,p,base)
    m.layer('04 · Primary switches')
    for k in [-1,1]:finger(m,p,k,cap)
    m.layer('05 · Thumb switches')
    # Fit the uninterrupted slope under the left shoulder in cn3.jpg.
    # At rest both thumb pieces sit slightly proud of the shell, following
    # its longitudinal curve rather than copying its side-wall crease.
    from functools import lru_cache
    @lru_cache(None)
    def eave(y):
        return [p.side_x(-1,y,z) for z in (21.6,25.9,30.2)]
    def surface(y,z):
        # Fit a smooth quadratic through three depths of the shoulder.
        # The lower bevel returns toward the narrow waist, so a rear view
        # cannot see the side walls of the switch through the key gap.
        t=(z-25.9)/4.3
        a,b,c=eave(y)
        return b+(c-a)*.5*t+(.5*(a+c)-b)*t*t-.756
    buttons(m,p,body,[(38.62,25.82),(38.63,26.99),(40.02,27.98),(44.62,29.26),
        (50.36,30.03),(55.44,30.13),(56.4,29.86),(56.56,28.94),(56.55,23.11),
        (56.26,22.16),(55.27,22.13),(49.42,22.19),(44.35,21.98),(42.47,22.38),
        (40.23,23.95)],thumb,5,surface,seam=.458,crown=.48)
    buttons(m,p,body,[(58.86,30.38),(60.11,30.46),(65.79,29.94),(72.05,28.79),
        (76.67,27.14),(77.52,26.06),(77.27,24.66),(75.95,23.26),(73.09,21.6),
        (71.09,21.33),(65.63,22.01),(60.12,22.16),(58.81,22.37),(58.63,23.35),
        (58.68,28.49)],thumb,4,surface,seam=.464,crown=.48)
    m.layer('06 · Encoder')
    wheel(m,p,body,(0,24.91,22.41),13.28,8.33,roller,violet,54)
    m.microfinish([violet,palm,skirt],'grain-normal',.55,16.85)
    m.microfinish([cap,thumb],'grain-normal',.292,17.25)
    m.save()
    return m
