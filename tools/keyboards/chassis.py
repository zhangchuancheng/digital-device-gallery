from mill import *
import mill

def made(p):
    b=mill.B
    eva=mill.N==3
    q=Mill();r=Mill()
    # The aluminum upper rails and full-depth lower make a stepped seam.
    def rings(seq):
        return [[(x,y-5.024,(deck(y-5.024)+z if z<=0 else z)) for x,y in outline(w,d,r,4)] for w,d,r,z in seq]
    q.sweep(rings([(305,98,1.3,1.4),(311,103.4,.93,2.41),(312.9,104.55,.86,-5.18),
        (312.7,104.33,.62,-4.9)]),p.shell)
    q.block((0,-5.05,deck(-5.05)-3.74),(312.66,105.46,1.28),p.film,.98,.22,4,tilt=b.rise)
    q.block((0,-5.11,deck(-5.11)-.83),(312.35,105.72,2.63),p.shell,1.11,.32,4,tilt=b.rise)
    q.block((0,-5.50,deck(-5.50)+.13),(305.83,96.54,.94),p.film,1.11,.26,4,tilt=b.rise)
    q.block((0,-5.5,deck(-5.50)+.42),(304.92,95.39,.62),p.shell,1.02,.14,4,tilt=b.rise)
    q.block((0,45.7,deck(45.7)-11.78),(312.32,4.42,21),p.shell,.77,.25,3)
    q.finish('Billet • anodized tray, plate and gaskets')
    mach=material('Side plate • bevel','27262c' if eva else '7193bb',.31,.55)
    if eva:
        tag=material('Test Type • silkscreen','ffffff',.31,.55,texture='TestType.png')
        brand=material('NERV • licensed mark','ffffff',.27,.48,texture='Serial.png',coat=.19)
        head=material('EVA•01 • etching','ffffff',.408,.416,texture='Unit01.png')
        lens=material('RGB • NERV / emergency','ffffff',.16,.23,1,texture='Lens.png',led='LensIllumination.png',brightness=.776,coat=.299)
        feet=material('Foot • microtread','ffffff',.73,.014,texture='Footprint.png')
        bridge=material('RGB • Edge guide','ffffff',.103,.03,texture='Prism.png',led='PrismLight.png',brightness=.71,coat=.41)
    else:
        tag=material('DRG • Dragon Ranger','ffffff',.27,.41,texture='DragonRanger.png')
        brand=material('DRG • Dora etch','ffffff',.27,.43,texture='Dora.png')
        mark=material('DRG • metal inlay','ffffff',.24,.53,texture='Plate.png')
        lens=material('RGB • DRG • signed diffuser','ffffff',.18,.083,1,'Box.png','Box.png',.66,coat=.35)
    # Faceted side pieces, one unique solid on each face with machined undercut.
    for side in (-1,1):
        axis='X' if side==1 else '-X'
        a=Mill()
        sections=[(False,[(-57.85,3.47),(-57.85,4.41),(56.85,24.57),(56.85,2.32),(35.13,1.41),(-54.78,1.41)]),
                            (True,[(-57.85,4.59),(-57.85,15.71),(56.85,26.33),(56.85,24.72)])] if eva else [
            (False,[(-57.85,3.47),(-57.85,7.5),(-30,8.91),(-9.73,9.31),(20.37,16.2),(57.31,14.59),(57.31,2.32),(34.13,1.41),(-53.8,1.41)]),
            (True,[(-57.85,7.89),(-57.85,15.71),(57.31,26.33),(57.31,14.86),(20.14,16.59),(-9.41,9.71),(-30,9.25)])]
        for green,contour in sections:
            mat=(p.accent if green else mach) if eva else (p.shell if green else p.lower)
            vs=[(y*side,z) for y,z in contour]
            if side==1:vs.reverse()
            loops=[]
            for x,j in [(155.87,0),(158.86,0),(159.43,.034)]:
                loops.append([(x*side,y*side*(1-j*.16),z*(1-j)+j*13) for y,z in vs])
            a.sweep(loops,[mat,mat],smooth=False)
        if eva:
            badge=Mill()
            badge.label((0,0,0),43.24,3.55,tag,axis)
            o=badge.finish('Test Type 01 • transfer',at=(side*159.599,10.13,13.495))
            o.rotation_euler.x=.168
        else:
            badge=Mill()
            badge.label((0,0,0),28.16,6.22,tag,axis)
            o=badge.finish('Dragon Ranger • side plate',at=(side*159.599,0,16.33))
            o.rotation_euler.x=.074
            opt=Mill()
            opt.block((0,0,0),(.64,80.76,2.33),p.rgb,.29,.23,4)
            o=opt.finish('DRG • accent light','03 • Lighting',at=(side*159.36,-3.96,7.135))
            o.rotation_euler.x=.041
        for y,z in [(-51.4,11.85),(-51.4,5.11),(51.2,18.92),(51.2,6.11)]:
            screw(a,p,(side*159.461,y,z),1.42,axis)
        a.finish('End plate • '+('right' if side>0 else 'left'))
    # Full-length rear light guide, translucent skin, and independent upper lip.
    core=material('RGB • lightbox','5511b9' if eva else 'a6cdff',.279,.12,brightness=.61)
    acrylic=material('Rear acrylic','4812a5' if eva else '79caf9',.09,.026,.61,coat=.57)
    r.block((0,51.92,13.64),(311.46,8.32,23.56),core,1.34,.56,5)
    r.block((0,52.71,13.91),(312.31,11.42,24.39),acrylic,1.43,1.07,6)
    if eva:
        r.label((0,58.632,14.13),305.54,21.61,lens,'Y',r=1.12)
        # The dark sliding edge has a clear sidewall, separate from the printed face.
        r.block((0,52.36,25.998),(310.27,10.72,.6),p.lens,.761,.234,4)
        r.label((0,52.45,26.314),308.07,9.85,bridge,r=.64)
        for d in (-1,1):
            r.block((d*154.79,52.73,14.26),(1.42,10.54,23.39),p.lens,.54,.43,4)
            r.block((d*154.843,52.44,26.086),(1.14,8.18,.38),p.steel,.51,.139,4)
            for i in [33.2,88.7,139.3]:
                r.block((i*d,57.4,26.128),(4.34,1.41,.48),acrylic,.27,.12,3)
            r.block((0,52.4+4.76*d,26.346),(306.4,.254,.117),p.lens,.096,.043,3)
    else:
        r.block((0,52.61,26.111),(307.88,8.53,.57),p.rgb,1.22,.21,4)
        r.label((0,58.645,14.13),306.31,17.28,lens,'Y',r=.9)
        r.label((0,52.61,26.582),304.19,8.56,lens,r=.77)
    r.finish('Tail • light guide and slide cover','03 • Lighting')
    q=Mill()
    jack(q,p,-115 if eva else -136.31,16.07 if eva else 5.61,58.585)
    q.block((0,-5.21,1.38),(308.4,101.38,.69),p.shell,.93,.22,4)
    if eva:
        inset=material('Etched black panel','342f3c',.408,.416)
        q.block((0,21.77,1.129),(286.66,48.9,.53),inset,4.2,.19,2)
        for side in (-1,1):
            q.block((side*143.45,22.57,1.01),(.19,39.52,.084),p.void,.072,.016,2)
    else:
        q.block((0,3.45,1.381),(286.66,61.6,.81),p.shell,2.31,.19,1)
        q.label((42.19,3.47,.727),185.91,53.61,brand,'-Z')
        q.block((-132.34,32.53,.903),(29.99,12.97,.83),p.lower,.94,.29,4)
        q.label((-132.34,32.53,.209),29.12,11.91,mark,'-Z')
    if eva:q.block((0,0.83,.847),(282.24,.179,.083),p.void,.065,.03,1)
    q.block((0,-53.5,1.029),(301,.221,.101),p.lower,.058,.012,1)
    if eva:
        q.label((0,-26.83,.836),67,40.93,brand,'-Z')
        q.label((0,23.01,.696),72.4,41.5,head,'-Z')
        tones=[material('Hex etch '+str(i),col,.47,.14) for i,col in enumerate(['262530','2b2833','302b38','342f3c'])]
        for side in (-1,1):
            for ix in range(15):
                for iy in range(7):
                    x=side*(139.51-ix*6.15);y=.96+iy*6.98+(ix%2)*3.49
                    if y>42.56:continue
                    for i,rad in enumerate((3.92,3.34,2.76,2.19,1.61,1.05)):
                        if i>5-ix//2:continue
                        tone=tones[min(3,int(ix/6+i*.24))]
                        o1=q.loop([(x+u,y+v,.805) for u,v in disc(rad,6)])
                        o2=q.loop([(x+u,y+v,.805) for u,v in disc(rad-.081,6)])
                        q.skin(o2,o1,tone,False)
        for x in (-141.63,141.63):
            for y in (-44,39.89):
                q.block((x,y,.9),(21.22,10.24,.68),p.void,1.2,.16,4)
                q.block((x,y,.586),(20.64,9.76,1.15),p.rubber,.63,.27,4)
                q.label((x,y,-.016),19.99,9.18,feet,'-Z',r=.55)
    else:pads(q,p,142.31,42.59,20.23,9.51)
    for i in (-1,1):
        for y in (-3,4.27):screw(q,p,(149.51*i,y,1.021),1.08)
    q.finish('Undertray • inserts, engraved panel, USB-C and feet','04 • Underside')

def construct(p):
    if mill.B.family in ('made','made2'):made(p)
    elif mill.N<3:
        import centauri
        centauri.build(p)
    elif mill.N in (5,6,8):
        import rog
        rog.build(p)
    elif mill.N==7:
        import iqunix
        iqunix.build(p)
    else:raise ValueError(mill.B.id)
