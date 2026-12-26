"""Viper V2 Pro (white). The series remains pending owner verification."""
from symmetric import *

class Viper2(Profile):
    length=126.7
    height=37.8
    width=66.2
    hinge_y=56.15
    key_back=69.24
    nose=8.8
    base_t=15.57
    toe_height=2.35
    button_rad=1.14
    front_gap=5.28
    wheel_end=41.74
    channel_end=32.34
    angular_density=164
    raised_seal=True
    last_radius=34.32
    shoulder_lip=1.14
    tip_height=4.86
    rear_led=True
    split=.344
    extra_y=knots(50.14,53.43,17)+knots(64.41,70,22)
    plan=[(0,29.86),(8.8,30.9),(13.7,31.53),(22,31.89),(29,31.72),(42,30.72),(56,29.99),(64,29.87),(69,29.98),(76,30.74),(87,32.68),(93,33.1),(100,32.53),(107,30.68),(113,27.27),(119,21.93),(123,15.78),(126,7.18),(126.7,0)]
    dorsal=[(0,13.8),(4,16.31),(9,19.11),(15,22.49),(23,26.38),(31,29.85),(36,31.72),(44,34.52),(53,36.56),(61,37.57),(68,37.8),(74,37.35),(83,35.45),(91,32.91),(100,28.72),(109,22.53),(117,15.56),(123,9.78),(126.12,6.62),(126.7,4.89)]
    key=[(0,27.27),(8,28.03),(19,29.16),(28,29.3),(42,28.38),(52,28.21),(59,27.88),(62,26.89),(66,24.49),(69.24,21.94)]
    def key_end(self,x):return curve([(0,51.38),(4.62,51.39),(5.99,52.21),(11.2,60.97),(11.77,63.44),(14.9,65.25),(21.1,69.37),(23.7,69.28)],x)
    def key_dist(self,x,t):
        h=self.key_end(abs(x))
        return max(abs(x)-self.button_x(1,t),t-h)
    def roof(self,s,y):
        x,t,z=super().roof(s,y)
        d=self.key_dist(x,t)
        if t>40:z=self.top(x,t)-2.32*(1-ease(.48,1.37,d))
        return x,t,z
    def sweep(self,s):return (self.nose-.97)*(1-abs(s)**1.14)
    def button_toe(self,k,x):
        return .03+max(0,x-5.23)*.353
    def slot_drop(self,x,t):return .79*ease(61,68,t)*ease(18,21.3,abs(x))
    def plinth(self,t):return 1.16+1.19*ease(15.57,49,t)
    def wall(self,k,y,u):
        return lerp((1-u)*(1.68+2.97*(1-ease(12,44,y)))+sin(pi*u)*(1.13+.91*ease(14,37,y)),1.31*(1-u)**1.62,ease(67,110,y))
    def base_front(self,s):return 9.14+6.43*s*s+2.88*(1-ease(.215,.36,abs(s)))
    def top(self,x,t):
        return self.crown(x,t,.615-.429*ease(37,114,t),3.82-1.69*ease(38,106,t),1.39*(1-ease(25,56,t)))

def build(id):
    p=Viper2()
    m=Assembly(id,p.length,p.height)
    main=m.mat('V2 · white shell','e3e4e6',.521,.04,'palm-ink')
    cap=m.mat('V2 · switches','e9eaea',.511,.037)
    p.cap_edge=cap
    p.railmat=m.mat('V2 · bottom chamfer','b7b9bc',.443)
    sole=m.mat('V2 · base plate','e0e1e4',.511,.098,'underside-ink')
    foil=m.mat('V2 · label','e9eaeb',.422,.071,'compliance-ink')
    m.foot=m.mat('V2 · low-friction PTFE','c7c8cb',.46,.03)
    m.switchmat=m.mat('V2 · power key','d8d9db',.58,.029)
    body=shell_volume(m,p,main)
    m.layer('02 · Lower moulding')
    base=base_rail(m,p,sole,p.base_t,125.13)
    usb(m,body,base,9.63,6.07,13.63,10.02)
    m.layer('03 · Contact surfaces')
    a=catloop([(8.47,21.81),(8.24,19.76),(10.39,16.39),(12.67,15.02),(16.48,15.32),(22.94,17.21),(25.52,19.31),(26.18,21.51),(25.34,23.93),(22.46,25.65),(19.3,25.38),(11,23.09)],5)
    for s in [-1,1]:glide(m,'Nose '+str(s),[(s*x,y) for x,y in a])
    tail=catloop([(-25.81,105.51),(-25.43,101.99),(-22.8,100.51),(-19.97,100.58),(-17.38,102.35),(-13.66,107.32),(-8.61,110.28),(0,112.21),(8.61,110.28),(13.66,107.32),(17.38,102.35),(19.97,100.58),(22.8,100.51),(25.43,101.99),(25.81,105.51),(22.67,111.84),(15.76,118.01),(8.56,121.49),(0,122.54),(-8.56,121.49),(-15.76,118.01),(-22.67,111.84)],6)
    glide(m,'Horseshoe',tail)
    sensor(m,base,0,62.85,13.62,15.73)
    switch(m,base,16.25,62.08,5.17,6.41)
    label=catloop([(-23.1,30.56),(-20.51,28.72),(-12.26,25.52),(-6.81,23.42),(0,22.64),(6.81,23.42),(12.26,25.52),(20.51,28.72),(23.1,30.56),(23.34,36.71),(22.88,47.34),(21.77,49.28),(19.68,50.28),(10.61,50.57),(6.61,50.19),(0,49.07),(-6.61,50.19),(-10.61,50.57),(-19.68,50.28),(-21.77,49.28),(-22.88,47.34),(-23.34,36.71)],6)
    m.extrude('Label · inset surround',[(x*1.011,(t-37)*1.016+37)for x,t in label],.512,.56,p.railmat)
    m.extrude('Label · silver ink',label,.451,.531,foil,uv=lambda x,t,z:(.5-x/52,1-(t-20)/36),shade=False)
    m.layer('04 · Independent primary levers')
    for side in [-1,1]:finger(m,p,side,cap)
    m.layer('05 · Thumb pair')
    a=[(43.36,20.37),(44.16,21.32),(48.16,22.44),(56.48,23.85),(60.32,24.1),(60.78,23.86),(60.72,19.91),(60.17,19.37),(53.21,18.48),(49.38,17.76),(47.24,18.16)]
    b=[(61.83,24.17),(69.43,24.18),(76.44,23.46),(79.93,22.43),(79.38,21.36),(76.09,18.23),(73.58,18.11),(68.01,18.91),(61.98,19.28),(61.56,19.88),(61.52,23.69)]
    side_button(m,p,a,cap,5,1.13);side_button(m,p,b,cap,4,1.23)
    m.layer('06 · Scroll and status island')
    hub=m.mat('V2 · wheel flanges','e5e6e8',.349,.21)
    wheel(m,p,body,(0,22.24,19.41),10.41,8.64,hub,cap,46)
    for n,q,ma in [('Island',0,cap),('Indicator',.11,m.mat('Status · green lens','69bf45',.21,.06,glow=.53))]:
        outline=loop(9.61,11.68,1.44,12,0,35.67) if n=='Island' else circle(.61,40,0,38.53)
        def edge(off):return [(x,t,p.top(x,t)-.96+off) for x,t in outline]
        m.rings(n,[edge(q-1.82),edge(q)],ma,sharp=42)
    m.microfinish([main,cap],'grain-normal',.424)
    m.save()
    return m
