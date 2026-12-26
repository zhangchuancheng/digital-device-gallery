"""PRO X SUPERLIGHT, original first-generation shell with a Micro-B cable well and circular receiver door."""
from symmetric import *
class GPro(Profile):
    length=125.
    width=63.5
    height=40.
    nose=12.3
    base_t=12.54
    toe_height=5.59
    key_back=56.31
    hinge_y=55.24
    button_rad=2.77
    slot_start=15.14
    split=.298
    key_skin=1.49
    front_gap=4.62
    wheel_end=34.84
    last_radius=31.58
    tip_height=6.56
    shoulder_lip=.57
    transverse=True
    extra_y=knots(55.43,57.79,17)
    # Both contours are extracted from the official orthographic press material.
    plan=[(0,26.11),(10,29.17),(13,30.42),(17,30.87),(25,30.79),(33,30.64),(42,30.14),(52,29.38),(60,29.18),(70,29.66),(81,31.01),(90,31.74),(95,31.67),(100,30.94),(108,27.82),(114,23.78),(119,18.38),(122,13.1),(124.51,5.44),(125,0)]
    dorsal=[(0,14.11),(5,17.62),(10,20.81),(16,24.47),(24,29.29),(30,32.41),(37,35.29),(45,37.79),(54,39.37),(63,39.96),(67,40),(72,39.79),(80,38.81),(90,36.56),(96,34.26),(102,31.49),(108,27.52),(116,20.49),(122,12.36),(124.74,7.94),(125,6.56)]
    key=[(0,27.09),(10,27.35),(21,27.27),(31,26.81),(41,26.03),(52,25.11),(57,24.68)]
    def sweep(self,s):return (self.nose-2.53)*(1-abs(s)**1.76)
    def button_toe(self,k,x):return .018+.0105*x*x+.000084*x*x*x
    def top(self,x,t):
        return self.crown(x,t,.491-.295*ease(70,114,t),3.61-1.66*ease(48,109,t),.51*(1-ease(11,38,t)))
    def wall(self,k,y,u):return (1-u)**1.65*(1.64+2.11*(1-ease(17,54,y)))+sin(pi*u)*(.46+.86*ease(12,42,y))*(1-ease(56,95,y))
    def base_front(self,s):return 9.49+3.05*s*s
    def plinth(self,t):return 1.84+3.75*ease(28,118,t)
    def front_t(self,x,t,z,u):return t+2.35*ease(1,4,abs(x))*(1-ease(5,11,abs(x)))*(1-ease(6,11,z))
    def inset(self,x,t,s):return abs(x)<4.9 and t>13.1 and t<36

def micro_b(m,body,base,mat):
    # A broad, keyed rectangular recess surrounds the much smaller trapezoid of the actual Micro-B socket.
    z=5.52
    for part in [body,base]:
        cutter=m.extrude('Cable recess',loop(13.69,8.03,1.21,10,0,z),-1,14.38,m.black,dim=1)
        subtract(m,part,cutter)
    m.extrude('Cable stop · dark insert',loop(13.41,7.87,1.11,10,0,z),14.17,14.36,m.black,dim=1)
    contour=[(-3.68,-1.49),(3.68,-1.49),(3.86,-1.25),(3.86,.37),(2.78,1.49),(-2.78,1.49),(-3.86,.37),(-3.86,-1.25)]
    def path(y,a):return [(x*a,y,z+h*a) for x,h in contour]
    m.rings('Micro-B · crimped shield',[path(13.99,1),path(11.88,1),path(11.73,.964),path(11.73,.827),path(11.87,.8),path(13.99,.8)],m.steel,wrap=True,sharp=31)
    m.box('Micro-B · central tongue',(0,13.23,z+.32),(5.34,2.03,.57),m.polymer,.09)
    pin=m.mat('Micro-B · plated terminals','c89f57',.313,.78)
    for x in [-1.32,-.66,0,.66,1.32]:m.box('Micro-B · spring contact',(x,13.35,z+.027),(.24,1.42,.06),pin,.019)

def lower(m,p,base):
    nose=catloop([(-24.96,39.16),(-24.63,28.47),(-23.08,21.16),(-18.36,16.47),(-10.55,14.01),(0,13.02),(10.55,14.01),(18.36,16.47),(23.08,21.16),(24.63,28.47),(24.96,39.16),(24.43,40.42),(21.68,40.79),(13.34,40.8),(-13.34,40.8),(-21.68,40.79),(-24.43,40.42)],6)
    glide(m,'Full-width nose',nose)
    # Polar centreline with half-round terminals for the original horseshoe-shaped rear skate.
    x=0;cy=93.98
    a0=-.475;a1=pi+.475
    def sector(r,a):return r*cos(a),cy+r*sin(a)
    def endpoint(a,sign):
        x,y=sector(21.58,a)
        return [(x+3.16*cos(a+theta),y+3.16*sin(a+theta)) for theta in knots(0,sign*pi,18)[1:-1]]
    shape=[sector(24.74,a) for a in knots(a0,a1,94)]+endpoint(a1,1)+[sector(18.42,a) for a in knots(a1,a0,94)]+list(reversed(endpoint(a0,-1)))
    glide(m,'Horseshoe glide',shape)
    sensor(m,base,0,57.11,16.51,18.66,True)
    hole=loop(8.12,9.16,3.94,16,-17.5,57.02)
    subtract(m,base,m.extrude('Power aperture',hole,-.35,2.91,m.black))
    m.extrude('Power · well',hole,2.65,2.9,m.black)
    accent=m.mat('Power · travel indicator','306b83' if p.white else 'ac3244',.42)
    m.extrude('Power · travel indicator',loop(6.95,8.54,3.36,12,-17.5,57.02),1.73,2.18,accent,bev=.08)
    move=m.empty('Slide switch',(-17.5,56.49,1.12),'press','电源滑钮',move='0,0,0.00106')
    m.extrude('Slide · textured switch',circle(3.39,52,-17.5,56.49),.563,1.91,m.polymer,parent=move,bev=.19)
    bumps=[];faces=[]
    for j in range(-5,6):
        for i in range(-5,6):
            u=(i+j%2*.5)*.65;v=j*.54
            if u*u+v*v>8.4:continue
            q=len(bumps)
            bumps.extend([(-17.5+u+x,56.49+v+y,z) for r,z in [(.314,.64),(.19,.46)] for x,y in circle(r,6)])
            for f in [*loft(6,2),tuple(range(6)),tuple(range(6,12))]:faces.append(tuple(q+n for n in f))
    m.mesh('Slide · diamond grip',bumps,faces,m.black,parent=move,shade=False)
    cutter=m.extrude('Receiver cover socket',circle(17.36,110,0,cy),-.11,2.04,m.black)
    subtract(m,base,cutter)
    black=m.mat('Receiver door · moulded G','28282a',.47,.033,'cover-ink')
    m.extrude('Receiver bay · dark step',circle(17.31,110,0,cy),1.64,2,m.black)
    m.extrude('Receiver cover · magnetic disc',circle(16.91,110,0,cy),.551,1.93,black,uv=lambda x,t,z:(.5-x/38,.5-(t-cy)/38),bev=.205,shade=False)
    for x in [-2.26,0,2.26]:m.extrude('Cover · tactile dot',circle(.58,18,x,cy+13.11),.341,.586,m.polymer,bev=.085)

def build(id):
    p=GPro();p.white=id.endswith('white')
    m=Assembly(id,p.length,p.height)
    c='e5e5e6' if p.white else 'ce164f'
    shell=m.mat('Body · satin enamel',c,.51,.076,'palm-ink','palm-finish')
    cap=m.mat('Upper paddles',c,.53 if p.white else .505,.033 if p.white else .08)
    p.cap_edge=cap
    flank=m.mat('Right skirt · SUPERLIGHT',c,.53 if p.white else .505,.033 if p.white else .08,'side-inscription')
    sole=m.mat('Base · PRO X SUPERLIGHT','242425',.566,.027,'underside-ink')
    m.foot=m.mat('Uncoloured PTFE','d4d4d4',.42)
    body=shell_volume(m,p,shell)
    m.layer('02 · Lower casing and Micro-B receptacle')
    base=base_rail(m,p,sole,p.base_t,120.63)
    micro_b(m,body,base,cap)
    m.layer('03 · Power, sensor and magnetic receiver cover')
    lower(m,p,base)
    m.layer('04 · Keyplates')
    for side in [-1,1]:finger(m,p,side,cap)
    m.layer('05 · Side assemblies')
    side_label(m,p,flank,20.28,49.99,4.89,10.34)
    fore=[(39.49,18.34),(39.52,20.22),(41.07,21.56),(47.18,23.12),(54.01,24.31),(55.31,24.11),(57.52,20.13),(57.27,19.45),(52.89,18.93),(45.18,17.13),(41.78,16.74)]
    hind=[(58.81,24.9),(66.53,25.17),(73.32,24.84),(75.19,23.64),(75.63,21.53),(74.42,20.04),(71.22,19.95),(65.85,20.07),(61.92,19.93),(61.22,20.48)]
    side_button(m,p,fore,cap,5,1.24);side_button(m,p,hind,cap,4,1.29)
    m.layer('06 · Mechanical wheel and indicator')
    wheel(m,p,body,(0,26.69,21.35),12.36,7.63,m.foot,None,89)
    lens=m.mat('Status · green diffuser','57c16d',.32,.06,glow=.31)
    for r,ma,z in [(.712,m.polymer,.022),(.548,lens,.058)]:
        m.rings('Status · lightpipe',[[(x,t,p.top(x,t)+a)for x,t in circle(r,48,0,63.81)] for a in [-.6,z]],ma)
    m.microfinish([shell,cap,flank],'grain-normal',.436)
    m.save()
    return m
