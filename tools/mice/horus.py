"""MelGeek HORUS. Independent upper control surfaces, vented lower carrier and printed encoder."""
from symmetric import *

class Horus(Profile):
    height=39.
    width=66.
    length=124.
    nose=7.66
    base_t=10.36
    toe_height=4.26
    tip_height=5.34
    shoulder_lip=.77
    last_radius=33.44
    key_back=54.04
    hinge_y=53.07
    key_skin=1.12
    press=.0111
    button_rad=4.92
    front_gap=4.48
    wheel_end=34.61
    slot_start=12.59
    printed_band=True
    raised_seal=True
    tail_epsilon=.00002
    angular_density=123
    extra_y=knots(52.85,55.3,16)
    plan=[(0,25.16),(7.6,29.86),(11,30.22),(17,30.71),(24,31.24),(31,31.49),(38,31.58),(45,31.49),(52,31.17),(60,30.73),(65,30.54),(71,30.82),(79,31.81),(88,32.99),(93,32.97),(99,31.95),(104,30.22),(110,26.62),(116,20.88),(120,15.63),(123,8.51),(124,0)]
    dorsal=[(0,11.83),(5,15.24),(11,18.84),(20,23.29),(27,26.83),(34,29.84),(42,32.59),(49,35.09),(55,36.84),(64,38.51),(71,39),(75,38.93),(81,38.1),(86,36.95),(92,34.91),(98,32.11),(104,28.18),(110,23.23),(117,15.42),(122.72,8.07),(123.72,6.27),(124,5.34)]
    key=[(0,26.31),(7,27.36),(17,28.09),(23,28.5),(30,28.77),(39,28.83),(45,28.49),(54,27.45)]
    def sweep(self,s):return 2.7*(1-abs(s)**1.21)
    def button_toe(self,k,x):return .03+.00736*x*x
    def top(self,x,t):return self.crown(x,t,.571-.378*ease(50,109,t),3.53-1.34*ease(44,109,t),.71*(1-ease(18,46,t)))
    def wall(self,k,y,u):
        return lerp((1-u)*(.79+2.04*(1-ease(8,26,y)))+sin(pi*u)*(.83+.51*ease(6,47,y)),1.58*(1-u)**1.61,ease(61,100,y))
    def base_front(self,s):return 1.64+(self.base_t-1.64)*abs(s)**1.67
    def plinth(self,t):return 2.53+1.73*ease(28,106,t)
    def inset(self,x,t,s):return abs(x)<4.91 and t>11.5 and t<35.62
    def foot_uv(self,x,t,z):return (.5-x/68,1-t/136)

def port(m,p,body):
    # The nose exposes a broad black vent with a central recessed type-C socket.
    point=[(-27.12,.87),(27.12,.87),(24.89,7.84),(22.22,11.86),(7.41,10.12),(0,11.24),(-7.41,10.12),(-22.22,11.86),(-24.89,7.84)]
    subtract(m,body,m.extrude('Vent cutter',point,-4,13.79,m.black,dim=1))
    m.extrude('Fore vent · grille back',point,12.47,13.72,m.black,dim=1)
    m.extrude('Fore vent · foot rail',[(-25.64,8.61),(-13.43,3.23),(-3.06,1.78),(3.06,1.78),(13.43,3.23),(25.64,8.61),(24.09,14.31),(-24.09,14.31)],1.56,2.67,m.polymer,bev=.171)
    for k in (-1,1):
        for x in [7.2,20.42]:
            low=4.12 if x<10 else 7.02
            m.rings('Fore vent · diagonal brace',[
                [(k*(x-.36),low,2.58),(k*(x+.36),low,2.58),(k*(x+.36),12.7,2.58),(k*(x-.36),12.7,2.58)],
                [(k*(x-.36),low+3.16,10.86),(k*(x+.36),low+3.16,10.86),(k*(x+.36),12.7,10.86),(k*(x-.36),12.7,10.86)]],m.polymer,bev=.069)
    for k in [-1,1]:
        m.mesh('Baffle · tapered strut',[(k*x,t,z)for x,t,z in [(7.47,4.44,2.51),(18.22,6.94,2.53),(17.68,10.57,10.29),(7.56,8.81,10.34),(8.43,7.24,2.45),(18.86,9.49,2.48),(17.96,12.14,10.28),(8.52,10.29,10.4)]],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m.polymer,shade=False,bev=.095)
    m.extrude('Type C · panel',loop(13.82,8.37,1.6,9,0,6.53),9.76,12.95,m.polymer,dim=1,bev=.24)
    origin=(0,6.33)
    m.rings('Type C · ferrule',[[(x,t,z) for x,z in loop(w,h,h*.499,12,*origin)]for w,h,t in [(9.31,3.62,9.79),(9.31,3.62,8.85),(9.12,3.43,8.78),(8.83,3.13,8.78),(8.7,3.01,8.91),(8.7,3.01,9.81)]],m.steel,wrap=True,sharp=36)
    m.extrude('Type C · recess',loop(8.71,3.03,1.49,12,*origin),9.65,9.97,m.black,dim=1)
    m.extrude('Type C · contact tongue',loop(6.42,.86,.38,12,*origin),9.05,9.66,m.polymer,dim=1,bev=.068)

def lower(m,p,base,marker):
    # Register the structural webs against the underside photograph (265, 42), 4.59 px/mm.
    def mm(px,py):return ((159.-px)/4.59,(py-4.)/4.59)
    def triangle(pts,rad=.58):
        v=[mm(*point) for point in pts];out=[]
        for i,(x,t) in enumerate(v):
            a,b=v[i-1],v[(i+1)%len(v)]
            def inward(p):return (x+(p[0]-x)*rad/hypot(p[0]-x,p[1]-t),t+(p[1]-t)*rad/hypot(p[0]-x,p[1]-t))
            u,v0=inward(a),inward(b)
            out.extend([tuple((1-s)**2*c0+2*s*(1-s)*c1+s*s*c2 for c0,c1,c2 in zip(u,(x,t),v0)) for s in knots(0,1,4)])
        return out
    def reflect(pts,k):return [(159.+k*(x-159.),y)for x,y in pts]
    bronze=m.mat('Shield · bronze','a88b66',.411,.41)
    board=m.mat('Sensor PCB · charcoal','21232a',.591,.036)
    rim=m.mat('Cross braces · graphite','37383d',.394,.039)
    for k in [-1,1]:
        for j,coords in enumerate([
            [(43,153),(140,153),(101,191),(43,165)],[(151,157),(151,214),(110,196)],
            [(48,185),(91,207),(48,256)],[(53,265),(103,211),(139,229)],
            [(44,306),(133,348),(102,363)],[(43,316),(91,368),(35,398)],
            [(36,419),(99,381),(144,430),(36,430)],[(110,376),(150,359),(150,424)]]):
            a=triangle(reflect(coords,k),1.07)
            subtract(m,base,m.extrude('Core relief',a,-.2,2.671,m.black))
            ma=bronze if j in (2,3)else board if j in (0,1,4,5) else m.polymer
            m.extrude('Internal shielding',a,2.46,2.574,ma,shade=False)
            if j in (2,3):
                cx,cy=(sum(c)/len(c) for c in zip(*a))
                m.extrude('PCB · silkscreen border',[(lerp(cx,x,.942),lerp(cy,t,.942))for x,t in a],2.212,2.471,bronze,shade=False)
                if j==2:m.extrude('PCB · exposed core',[(lerp(cx,x,.762),lerp(cy,t,.762))for x,t in a],2.08,2.33,m.black,shade=False)
            # Real bevelled lip, inset below the PTFE glide plane.
            cx,cy=(sum(c)/len(c) for c in zip(*a))
            m.rings('Injected vent · rim',[[(lerp(cx,x,v),lerp(cy,t,v),z) for x,t in a]for v,z in [(1.09,.56),(1.06,.442),(1.012,.437),(.995,.585),(.995,1.63),(1.019,1.63)]],rim,wrap=True,sharp=48)
        for px,py in [(48,161),(145,209),(47,256),(128,230),(123,345),(44,383),(46,424),(146,425)]:
            x,t=mm(159+k*(px-159),py)
            m.extrude('Moulding · locating boss',circle(.4,16,x,t),.444,.59,rim,bev=.059)
    top=catloop([(-25.78,17.32),(-25.2,8.62),(-24.01,6.54),(-16.35,3.55),(-8.41,2.08),(0,1.45),(8.41,2.08),(16.35,3.55),(24.01,6.54),(25.2,8.62),(25.78,17.32),(24.58,19.34),(18.22,19.63),(0,19.68),(-18.22,19.63),(-24.58,19.34)],6)
    tail=catloop([(-27.29,96.92),(-23.08,96.49),(-13.31,96.48),(13.31,96.48),(23.08,96.49),(27.29,96.92),(27.58,100.39),(24.18,106.61),(18.93,112.33),(13.69,115.48),(8.03,117.52),(0,118.62),(-8.03,117.52),(-13.69,115.48),(-18.93,112.33),(-24.18,106.61),(-27.58,100.39)],6)
    glide(m,'Front',top);glide(m,'Rear',tail)
    sensor(m,base,0,61.87,15.31,15.31,True)
    # Board perforations and fasteners visible through the structural webs.
    for side in [-1,1]:
        for col in range(4):
            for row in range(5-col):
                x=side*(8.67+1.07*row+.07*col)
                m.extrude('Board · via',circle(.118,8,x,48.56+col*.737-row*.411),2.161,2.31,m.black,shade=False)
        for y in [69.71,73.45,78.24]:
            xc=side*19.47
            m.extrude('PCB · component',loop(2.05,2.44,.19,5,xc,y),1.888,2.466,m.black,bev=.042)
            for k in [-1,1]:m.box('PCB · terminal',(xc+k*1.041,y,2.18),(.15,.91,.346),m.steel,.038)
    for y,x in [(33.43,13.87),(71.68,-17.25)]:
        m.axle('PCB · fastener',(x,y,2.23),[(-.45,.38),(-.45,.91),(-.31,1.07),(.3,1.07),(.3,.38)],m.steel,None,dim=2,n=32)
        m.extrude('PCB · drive socket',circle(.412,6,x,y),1.814,2.24,m.black)
    x=-15.34;t=61.86
    def hexagon(radius):return circle(radius,6,x,t)
    subtract(m,base,m.extrude('DPI hex socket',hexagon(3.77),-.33,2.48,m.black))
    m.extrude('DPI hex recess',hexagon(3.76),2.16,2.43,m.black)
    key=m.empty('Hexagonal DPI', (x,t,.943),'press','电源 / DPI',move='0,0.00047,0')
    m.extrude('DPI · six-facet key',hexagon(3.28),.647,2.14,marker,bev=.294,parent=key)
    label=m.mat('Regulatory plate','18181b',.546,.03,'compliance-ink')
    m.extrude('Serial plate · public markings',loop(51.24,6.89,1.42,12,0,25.13),.438,.562,label,uv=lambda x,t,z:(.5-x/52,1-(t-19.74)/8.84),bev=.043)

def build(id):
    p=Horus()
    rei=id.endswith('rei')
    m=Assembly(id,p.length,p.height)
    paint='e0dedc' if rei else 'b21018'
    metal='73aace' if rei else 'e39248'
    line=m.mat('Upper plates · NERV and pilot artwork',paint,.516 if rei else .471,.061 if rei else .168,'click-ink')
    bodymat=m.mat('Palm · signature and model graphic',paint,.5,.096,'palm-ink','palm-finish')
    p.cap_edge=m.mat('Rolled edge',paint,.479,.116)
    marker=m.mat('Hardware · tone matched',metal,.343,.41)
    skirt=m.mat('EVA · right-side lettering',paint,.516 if rei else .471,.061 if rei else .168,'side-inscription')
    logo=m.mat('MelGeek · left-side lettering',paint,.516 if rei else .471,.061 if rei else .168,'side-brand')
    sole=m.mat('Black structural base','202025',.519,.02,'underside-ink')
    m.treadmat=m.mat('Printed wheel tape',metal,.442,.205,'wheel-ink')
    body=shell_volume(m,p,bodymat)
    m.layer('02 · Black chassis and open grille')
    base=base_rail(m,p,sole,p.base_t,121.46)
    port(m,p,body)
    m.layer('03 · Braced undertray and optics')
    lower(m,p,base,marker)
    m.layer('04 · Main levers')
    for k in [-1,1]:finger(m,p,k,line)
    m.layer('05 · Accent buttons')
    side_button(m,p,[(43,19.84),(44,21.71),(47.72,22.92),(56.93,24.92),(57.96,24.34),(58.14,20.32),(57.21,19.53),(50.14,18.82),(45.88,18.05)],marker,5,1.25)
    side_button(m,p,[(60.78,25.02),(70.53,25.88),(74.74,25.38),(75.73,24.31),(75.47,22.31),(73.52,20.82),(67.44,20.42),(61.19,20.02),(60.37,20.67),(60.41,23.92)],marker,4,1.2)
    side_label(m,p,skirt,11.44,40.48,4.41,9.55)
    side_label(m,p,logo,12.56,25.03,3.86,7.09,-1)
    m.layer('06 · Lettered encoder')
    wheel(m,p,body,(0,24.67,19.36),12.28,7.63,m.black,None,41)
    m.microfinish([line,bodymat,skirt,logo,p.cap_edge],'grain-normal',.446)
    m.save()
    return m
