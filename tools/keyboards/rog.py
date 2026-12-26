"""ROG chassis family. The HFX generations share the folding foot construction,
not their deck, upper ledge, touch bar assembly, connectors or controls.
"""
import mill
from mill import *

def transfer(name,rough=.4,metal=.2):
    return material('Pad print • '+name,'ffffff',rough,metal,texture=name+'.png')

def deck_rog(p):
    b=mill.B;n=mill.N;w=b.width;d=b.depth
    rx=n==6;lava=n==8
    q=Mill()
    core=material('PC/ABS • lower','b6b8b7' if rx else '41413e',.496,.045)
    frame=material('Upper deck • brushed aluminum',('d8d9d8' if rx else 'be141c' if lava else '393935'),.385,.57)
    def ring(dx,dy,r,h,static=False,step=5):
        return [(x,y,h if static else deck(y)+h) for x,y in outline(w-2*dx,d-2*dy,r,step)]
    case=[ring(2.87,2.08,2.96,1.52,True),ring(2.41,1.7,3.76,2.1,True),ring(1.43,1.48,5.93,-8.2),
        ring(.47,.46,6.49,-7.14),ring(.34,.34,6.7,-1.72),ring(.47,.43,6.57,-1.42)]
    q.sweep(case,[core,core,core,p.shell,p.shell])
    q.sweep([ring(.48,.49,6.47,-1.43),ring(.50,.49,6.52,-.88)],p.lower)
    q.sweep([ring(.32,.32,6.33,-.86),ring(0,0,6.21,-.26),ring(.6,.62,6.09,.35),ring(.98,1.02,5.95,.44)],[p.shell,frame,frame])
    q.finish('Upper • floating switch plate, shell and stepped seam')
    return core

def fold(p,core):
    b=mill.B;n=mill.N;w=b.width;d=b.depth
    rx=n==6;lava=n==8
    pos=d*.5-(16.04 if rx else 8.76 if n==5 else 6.02)
    span=150.3 if rx else 121 if lava else 115.69
    slot_w=38 if rx else 40.36
    length=25.4 if rx else 22.2 if n==5 else 24.67
    q=Mill();pair=Mill()
    for side in (-1,1):
        x=span*side
        q.block((x,pos-length/2,1.77),(slot_w+1.16,length+2.69,.96),p.lower if rx else p.void,.96,.15)
        q.block((x,pos-length/2,1.15),(slot_w-.66,length+.46,.65),core,.94,.13)
        for sign in (-1,1):
            xx=x+sign*(slot_w/2-.77)
            q.turned((xx,pos,.96),[(-1.39,1.29),(1.07,1.29)],core,'X')
            for inner in (False,True):
                mul=.682 if inner else 1
                center=x+sign*(slot_w/2-2.14)*mul
                pair.block((center,-length*.45*mul,.029),(2.97,length*.893*mul,1.268),core,.51,.218,3)
                if not rx:
                    pair.block((center-sign*2.51*mul,-length*.788*mul,.009),(2.35,8.91*mul,1.24),core,.69,.26,2,rot=Matrix.Rotation(-sign*.679,3,'Z'))
        for term in (1,.654):
            pair.block((x,.1-length*.936*term,0),(slot_w*term-3.28,3.45,1.42),core,.48,.192,2)
            pair.block((x,.1-length*.936*term,-.667),(slot_w*term-5.31,2.54,.73),p.rubber,.51,.197,2)
        if not rx:
            pair.block((x,-length*.17,.013),(slot_w*.532,2.35,1.324),core,.58,.16)
            for sign in (-1,1):
                pair.block((x+sign*11.16,-length*.31,0),(1.98,8.61,1.25),core,.38,.21,3,rot=Matrix.Rotation(sign*.621,3,'Z'))
        else:
            pair.block((x,-5.79,0),(12.45,13.18,1.09),core,.86,.29)
            q.block((x,pos+6.53,.919),(36.28,5.73,1.81),p.rubber,2.48,.37,5)
    h=pair.finish('Riser • nested pair and pivot','04 • Underside',(0,pos,1.04))
    action(h,'stand','后脚撑',turn=(1,0,0,1.52))
    q.finish('Feet • recesses and pivot pins','04 • Underside')

def base(p,core):
    n=mill.N;b=mill.B;w=b.width;d=b.depth
    rx=n==6;lava=n==8
    q=Mill()
    if rx:
        # The upper skirt on Scope incorporates a receiver garage and two folding legs.
        q.block((0,29.16,1.89),(355.22,64.68,1.52),core,4.96,.53,5)
        q.block((0,18.29,1.213),(149.34,24.21,.73),p.lower,2.43,.23,4)
        q.label((0,18.29,.681),146.14,22.84,transfer('Data'),'-Z',r=2.26)
        q.label((0,-24.37,1.279),365.43,45.7,transfer('Fluting'),'-Z',r=1.96)
        for x in (-164.29,0,164.29):
            q.block((x,-59.04,1.18),(36.48,5.86,1.16),p.lower,2.63,.42,5)
            q.block((x,-59.04,.54),(34.83,4.83,1.33),p.rubber,2.32,.39,5)
    else:
        rear_depth=36.39 if lava else 32.71
        cy=(d-rear_depth)/2
        q.block((0,cy,1.88),(w-13.32,rear_depth,1.64),core,2.21,.55,1)
        q.label((0,cy+.91,.844),72.96 if lava else 79.88,7.35,transfer('Emboss'),'-Z')
        dep=104.45 if lava else 70.98
        span=w-9.24
        cy=-d/2+(3.44 if lava else 9.61)+dep/2
        q.block((0,cy,1.626),(span+.45,dep+.45,.69),core,1.31,.22)
        q.label((0,cy,1.079),span,dep,transfer('Fluting'),'-Z',r=1.21)
        wtag=span*(1198 if lava else 1076)/3720
        # Triangular insert follows the screen-printed ID area, including the bevel.
        a=wtag;h=dep
        tri=[(-a/2,-h/2),(a/2,-h/2),(-a/2,h/2)]
        def tag(z):
            return q.loop([(span/2-a/2-u,cy+v,z) for u,v in tri],[(.5+u/a,.5+v/h) for u,v in tri])
        q.face(tag(.942),transfer('Data',.39,.11))
        if lava:
            red=material('Riser • red EPDM','d51c29',.69)
            for x in (-145.16,0,145.16):
                if x:q.block((x,56.69,.54),(4.92,23.82,1.49),red,2.27,.39,5)
                q.block((x,-66.08,.54),(23.82,4.92,1.49),red,2.25,.39,5)
        else:
            for x in (-115.69,115.69):
                q.block((x,53.13,.67),(39.66,5.01,1.62),p.rubber,2.47,.33,4)
            q.block((0,-51.26,.67),(305.38,5.67,1.55),p.rubber,2.59,.34,4)
    q.finish('Base • molded recesses, feet and laser-engraved ID','04 • Underside')
    fold(p,core)

def roller(p,x,y,z,width,r,white,axis='X'):
    q=Mill()
    color=material('Roller • tactile sleeve','e9e8ea' if white else 'b51319',.33,.23,coat=.12)
    q.turned((0,0,0),[(-width/2,r-.73),(-width/2+.61,r),(width/2-.61,r),(width/2,r-.73)],color,axis,48)
    for i in range(32):
        a=pi*i/16
        q.block((0,r*cos(a),r*sin(a)),(width-.393,.81,.53),color,.14,.119,3,rot=Matrix.Rotation(a-pi/2,3,'X'))
    o=q.finish('Analog roller • detented grip','03 • Controls',(x,y,z))
    action(o,'wheel','调节滚轮')

def scope(p):
    q=Mill();b=mill.B;w=b.width;d=b.depth
    rx=material('Receiver • white','dfdede',.414,.057)
    # Rear control strip: receiver, mode selector, USB-C.
    y=d/2
    q.block((0,y-.13,10.74),(335.74,1.18,10.81),rx,.47,.28,3)
    q.block((54.66,y+.39,10.5),(23.06,1.04,7.23),p.lower,.43,.208)
    q.block((54.66,y+.82,10.5),(15.24,1.06,5.61),p.void,.438,.208)
    q.block((54.66,y+1.41,10.5),(13.73,2.31,4.88),rx,.41,.14)
    q.block((-89.62,y+.56,10.85),(11.92,1.01,5.74),p.rubber,.42,.24,4)
    q.block((-88.64,y+1.32,10.85),(6.33,1.46,4.98),rx,.63,.34)
    jack(q,p,-108.12,10.74,y+.52)
    r=material('RGB • badge surround','ff6436',.281,.12,brightness=.74)
    x=157.46;y=51.52;z=deck(y)
    q.block((x+5.48,y,z+2.18),(47.61,20.46,3.79),p.lower,1.35,.28,4)
    q.block((x+5.48,y,z+3.83),(46.81,19.94,2.68),p.rubber,1.31,.38,4)
    q.block((x-3.28,y,z+4.83),(28.91,19.32,1.66),r,1.41,.37)
    q.turned((x+19.89,y,z+6.63),[(-8.84,3.44),(8.84,3.44)],p.lower,'X')
    roller(p,x+19.89,y,z+5.39,15.87,8.39,True)
    q.finish('Scope • tri-mode rail, roller mount, receiver and USB-C')
    badge=material('RGB • illuminated ROG key','ffffff',.354,.18,1,'Eye.png','EyeLED.png',1.17)
    key=Mill()
    key.block((0,0,0),(27.21,18.88,8.37),rx,2.27,1.15,5)
    key.label((0,0,4.371),20.83,13.81,badge,r=.93)
    o=key.finish('Media • illuminated ROG key','03 • Controls',(x-3.28,y,z+9.84))
    action(o,'press','多功能键',(0,-.00124,0))
    q=Mill()
    q.block((0,0,0),(5.92,57.87,.96),p.rubber,1.9,.17,4)
    q.label((0,0,.614),5.12,57.24,transfer('Functions'),r=1.79)
    o=q.finish('Lock indicators','03 • Controls',(104.41,7.48,deck(7.48)+1.12))
    o.rotation_euler.x=atan(b.rise)

def falchion(p):
    b=mill.B;n=mill.N;w=b.width;d=b.depth;lava=n==8
    q=Mill();y=d/2
    mid=material('Touch rail • satin','484845',.41,.23)
    red=p.shell if lava else p.lower
    height=deck(y)
    # Mitred end caps on the glass rail. The V2X version includes a recessed
    # transverse roller; the HFX generation has a second USB-C socket instead.
    d0=12.59 if lava else 12.73
    optic=material('RGB • engraved status bar','ffffff',.165,.116,1,'Optic.png','OpticLED.png',1.69,coat=.34)
    q.block((0,y-d0*.5,height+2.15),(w-1.7,d0,6.57),red,1.37,.61,1)
    q.block((0,y-d0*.5,height+5.41),(w-11.78,d0-1.42,.67),p.lens,1.01,.18)
    q.label((0,y-d0*.5,height+5.91),w-13.39,d0-1.82,optic,r=.74)
    if lava:
        q.block((114.82,y-4.83,height+6.09),(18.36,10.88,1.27),p.void,2.11,.36,1)
        roller(p,114.79,y-4.84,height+5.97,14,4.26,False)
    else:
        jack(q,p,-127.59,11.36,y+.24)
        jack(q,p,127.59,11.36,y+.24)
        q.block((0,y+.22,9.39),(14.83,1.65,6.23),p.void,.39,.21,2)
        q.block((1.66,y+1.87,9.39),(5.33,2.64,5.01),p.lower,.31,.15,3)
    # Machined rear insert and separate touch surface.
    if lava:jack(q,p,0,11.25,y+.24)
    area=118.36 if lava else 101.46
    for side in (-1,1):
        x=(area/2+12.15 if lava else 59.86)*side
        rot=Matrix.Rotation(-pi/2,3,'X')
        q.block((x,y+.19,13.11),(area+3.28,16.08,1.27),p.void,4.65,.42,1,rot=rot)
        q.block((x,y+.83,13.11),(area,13.96,1.27),mid,4.55,.42,1,rot=rot)
        if side==1:
            q.label((x,y+1.63,13.11),73.18 if lava else 58.58,7.19,transfer('RearMark'),'Y')
        else:
            for i in range(-8,9):
                t=i%4==0
                q.block((x+i*5.17,y+1.57,13.11),(.434 if t else .374,.26,6.72 if t else .45),p.void,.074,.08,2)
        z=11.87
        center=(w/2-12.26 if lava else w*.453)*side
        q.turned((center,y+.06,z),[(0,7.53),(.62,7.53),(.81,7.12)],p.void,'Y',32)
        if side>0:
            q.turned((center,y+.84,z),[(0,6.53),(1.62,6.51),(1.88,5.91)],red,'Y',32)
            q.block((center+2.67,y+3.14,z),(13.87,2.07,1.41),red,.47,.32)
            q.block((center+3.17,y+3.98,z+.05),(8.18,.89,.71),p.steel,.33,.215,3)
        else:
            cut=Mill()
            cut.turned((0,0,0),[(0,6.34),(.92,6.34),(1.54,5.84)],red if lava else mid,'Y',36)
            cut.label((0,1.69,0),8.92,6.61,transfer('Eye'),'Y')
            o=cut.finish('Rear • multifunction button','03 • Controls',(center,y+.82,z))
            action(o,'press','多功能键',(0,0,.00068))
    q.finish('Falchion • touch strip, trigger switch, connectors and rear panel','03 • Controls')

def build(p):
    core=deck_rog(p)
    base(p,core)
    if mill.N==6:scope(p)
    else:falchion(p)
