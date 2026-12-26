"""CENTAURI. Faceted aluminum hull, perimeter optics, control module and model-specific etching."""
from mill import *
import mill

def polygon(w,d,cut):
    a=w/2;f=d/2;c=cut
    return [(a-c,f),(-a+c,f),(-a,f-c),(-a,c-f),(c-a,-f),(a-c,-f),(a,c-f),(a,f-c)]

def trim(q,w,d,zoff,slope,margin,m):
    inner=outline(w-2*margin,d-2*margin,1.26,4)
    outer=outline(w,d,1.26+margin,4)
    f=lambda pts:q.loop([(x,y,zoff+y*slope) for x,y in pts])
    q.skin(f(outer),f(inner),m,False)

def controls(p,n):
    c80=n<2
    a=Mill();metal=material('Control • billet',('cad2df','262361','d9b3af')[n],.275,.64,coat=.17)
    red=material('Hall button cap',('d93227','e52780','f08024')[n],.24,.446,coat=.21)
    x=157.95 if c80 else 144.84
    y=-19 if c80 else -9.43
    z=deck(y)+1.91
    a.block((3,0,0),(28.26,37.83,3.22),p.lower,2.48,.48,1)
    a.block((3,0,1.62),(27.93,37.53,1.43),metal,2.76,.354,1)
    a.block((0,-9.11,2.34),(18.48,15.91,1.13),p.void,2.93,.24,3)
    a.block((0,-9.11,2.894),(17.63,15.24,.69),p.shell,2.74,.24,3)
    for v in (-15.6,15.6):screw(a,p,(-8.47,v,2.44),1.05,'Z')
    for i in range(6):
        a.block((11.44+.784*i,0,2.34),(.52,31.85,.65),p.lower,.23,.1,2)
    for j in (-1,1):
        R=Matrix.Rotation(.57*j,3,'Z')
        a.block((12.83,j*5.26,3.11),(1.48,14.1,1.82),metal,.36,.31,2,rot=R)
    a.turned((0,8.79,2.24),[(0,8.63),(.34,8.84),(.91,8.11)],p.film)
    a.turned((0,-9.11,3.34),[(-.36,5.77),(.38,5.75)],p.lower)
    base=a.finish('Controller • bracket and recess','03 • Controls',(x,y,z))
    base.rotation_euler.x=atan(mill.B.rise)
    q=Mill()
    q.turned((0,0,0),[(0,6.56),(.58,7.11),(5.98,7.11),(6.42,6.84),(6.51,6.28),(6.21,5.98)],[metal]*5,segments=64)
    for i in range(56):
        phi=i*pi/28
        q.block((7.03*cos(phi),7.03*sin(phi),3.38),(.42,.48,5.31),metal,.131,.104,2,rot=Matrix.Rotation(phi,3,'Z'))
    q.face(q.loop([(-1.72,-2.71,6.226),(0,-5.2,6.226),(1.72,-2.71,6.226)]),p.void)
    q.face(q.loop([(-1.24,-2.96,6.235),(0,-4.73,6.235),(1.24,-2.96,6.235)]),p.steel)
    dial=q.finish('Rotary encoder • knurled grip','03 • Controls',(0,8.79,3.01),base)
    action(dial,'dial','旋钮')
    r=Mill()
    r.turned((0,0,0),[(0,5.29),(.42,5.47),(2.11,5.47),(3.04,5.11),(3.31,4.78),(3.44,4.08)],red,segments=48)
    r.turned((0,-2.49,3.418),[(0,.55),(.048,.43)],p.lower,segments=14)
    key=r.finish('Controller • action switch','03 • Controls',(0,-9.11,3.52),base)
    action(key,'press','功能键',(0,-.00145,0))
    if c80:
        # Separate optical window keeps the underlying art off when the display is dark.
        glass=material('OLED • glass','282a36',.103,.22,.079,coat=.27)
        display=material('OLED • powered','ffffff',.31,.036,1,'Screen.png','Screen.png',.26)
        s=Mill()
        y=15.55
        s.block((0,0,.71),(41.07,37.81,1.88),p.lower,1.46,.36,4)
        s.block((0,0,1.78),(40.55,37.35,.83),p.lens,1.31,.16,5)
        for off in (-17.4,-8.83):
            s.turned((-16.97,off-16.8,0),[(0,2.17),(.49,2.06),(.61,1.72)],p.steel)
            s.block((-16.97,off-16.8,.62),(2.3,.44,.11),p.lower,.08,.04,2,rot=Matrix.Rotation(.6,3,'Z'))
        mount=s.finish('OLED • bezel','03 • Controls',(142.86,y,deck(y)+.61))
        mount.rotation_euler.x=atan(mill.B.rise)
        f=Mill();f.label((0,0,2.407),39.9,36.55,display,r=.88,steps=5)
        act=f.finish('OLED • image','03 • Controls',parent=mount)
        action(act,'screen','屏幕')
        g=Mill();g.block((0,0,2.814),(40.26,36.97,.32),glass,1.14,.102,5)
        g.finish('OLED • front glass','03 • Controls',parent=mount)

def build(p):
    if mill.N==2:
        from centauri60 import machine60
        return machine60(p)
    if mill.N in (0,1):
        from centauri_unit import machine
        return machine(p)
    b=mill.B;n=mill.N
    w=b.width;d=b.depth;g=n<2
    q=Mill()
    # Eight-sided overlapping rails follow the sloping key field. Abrupt changes
    # of section form the crest, thin light guide and relief between upper halves.
    def ring(dw,dd,cut,z,floor=False):
        return [(x,y,z if floor else deck(y)+z) for x,y in polygon(w-dw,d-dd,cut)]
    q.sweep([ring(35,8,3.37,1.51,True),ring(31,5.2,4.11,2.09,True),ring(4.5,1.87,16.49,-10.41),ring(3,1.49,16.49,-9.91)],[p.shell,p.shell,p.lower],smooth=False)
    q.sweep([ring(3.1,1.74,16.53,-9.97),ring(1.03,1.14,16.96,-9.56),ring(.59,.51,17.17,-8.33),ring(1.18,.56,17.06,-8.17)],p.rgb if g else p.accent,smooth=False)
    q.sweep([ring(.92,.31,17.04,-8.17),ring(0,0,17.24,-7.77),ring(2.61,.42,16.04,-.99),
        ring(3.35,1.03,15.74,-.45),ring(4.1,11.95,14.73,.84),ring(4.87,12.77,14.55,.991)],[p.lower,p.shell,p.shell,p.shell,p.shell],smooth=False)
    # Perimeter joints and pocket chamfers surround the irregular keyboard field.
    for cy,cw,cd,cx in ([(48.82,19.69,20.01,-154.79),(48.82,76.75,20.01,-92.87),(48.82,76.75,20.01,-7.14),(48.82,76.75,20.01,78.56),(48.82,38.67,20.01,145.23),(9.85,287.03,58.33,-21.36),(-28.31,287.04,20.02,-21.43),(-28.31,19.49,20.02,135.89),(-48.97,263.8,20.45,-32.14),(-48.97,57.8,20.45,135.9)] if g else
                            [(28.61,306.29,39.06,0),(-9.54,286.42,38.94,-9.54),(-38.15,306.19,20.01,0)]):
        q.block((cx,cy,deck(cy)+1.042),(cw,cd,.46),p.lower,1.44,.15,3,tilt=b.rise)
        q.block((cx,cy,deck(cy)+1.15),(cw-.93,cd-.88,.324),p.film,1.17,.083,3,tilt=b.rise)
    q.finish('Faceted CNC body • upper and lower rails')
    q=Mill()
    # The removable bridge spans the top and rear edge. Matching front-facing
    # screws and indicator slot are separate pieces, as on the factory images.
    cx=-140.39 if g else -126.1
    finish=material('Bridge • anodized',('adbbca','282666','ce9a82')[n],.24,.68,coat=.17)
    if g:q.block((cx,d/2-18.76,deck(d/2-18.76)-.19),((9.23 if g else 28.12),37.75 if g else 15.82,5.34),finish,.77,.32,3,tilt=b.rise)
    if g:
        q.block((cx,d/2-1.3,deck(d/2)-13.02),(9.1,4.48,30.53),finish,.79,.26,3)
        q.block((cx,d/2-18.72,deck(d/2-18.72)+2.54),(1.82,17.98,.56),p.film,.9,.08,4,tilt=b.rise)
        for a in (-7.33,-.52,5.37):
            y=d/2-18.72+a
            q.turned((cx,y,deck(y)+2.82),[(0,.72),(.27,.68)],p.rgb)
        screw(q,p,(cx,d/2-32.34,deck(d/2-32.34)+2.65),1.42,'Z')
    else:
        q.block((cx,d/2-7.39,deck(d/2-7.39)+.93),(27.97,14.93,3.11),finish,1.18,.431,3,tilt=b.rise)
        q.block((cx,d/2-7.31,deck(d/2-7.31)+2.47),(23.53,8.67,2.03),p.lower,1.22,.4,2,tilt=b.rise)
        q.block((cx,d/2-7.14,deck(d/2-7.14)+3.42),(22.06,6.91,1.77),p.shell,1.31,.51,2,tilt=b.rise)
        for x in (-10.15,10.15):screw(q,p,(cx+x,d/2-13.46,deck(d/2-13.46)+2.84),1.05,'Z')
    q.finish('Upper bridge • clasp, fasteners and indicators','03 • Controls')
    controls(p,n)
    q=Mill()
    jack(q,p,-114.48 if g else -92.51,9.38,d/2+.18)
    if g:
        q.block((0,d/2-.96,16.11),(327.4,2.12,5.7),p.film,.69,.22)
        q.block((0,d/2+.025,16.11),(325.1,.26,4.98),p.rgb,.61,.087)
        for i in range(-89,90):
            q.block((i*1.806,d/2+.31,16.11),(.62,.66,5.23),p.lower,.24,.098,2,rot=Matrix.Rotation(.28 if i%2 else -.28,3,'Y'))
        for y in (-2.5,2.5):q.block((0,d/2+.244,16.11+y),(328.68,.93,.513),p.steel,.149,.1,2)
        q.block((126.41,d/2+.11,8.69),(43.73,1.04,6.41),finish,.47,.12,3)
        for x in (-18.41,18.41):screw(q,p,(126.41+x,d/2+.61,8.69),1.34,'Y')
    def decal(name,metal=.48):
        return material('Transfer • '+name,'ffffff',.27,metal,texture=name+'.png',coat=.19)
    q.label((w*.391,-d/2-.11,deck(-d/2)-4.91),37.14,4.49,decal('Partner'),'-Y')
    q.finish('Rear • grille, USB-C, and partner mark')
    q=Mill()
    q.label((0,0,0),4.06 if g else 3.52,48.71 if g else 49.14,decal('Sidewall'))
    title=q.finish('Left flank • Unit marking',at=(-w/2+5.76,-16.76 if g else -8.08,deck(-16.76 if g else -8.08)+1.24))
    title.rotation_euler.x=atan(b.rise)
    q=Mill()
    if g:
        f=material('Inscription • brushed bar','bdc2cd',.27,.53,coat=.18)
        q.block((0,3.89,1.665),(288.73,83.27,.85),p.lower,5,.12,1)
        q.block((0,3.89,1.38),(287.58,82.17,.76),p.shell,4.71,.16,1)
        q.block((0,-13.09,1.16),(284.13,50.9,.82),p.shell,3.76,.21,1)
        q.label((0,-13.09,.491),279.62,46.38,decal('Panel'),'-Z')
        q.label((0,-56.86,1.243),13.99,12.81,decal('Insignia'),'-Z')
        for side in (-1,1):
            q.block((side*85.68,-13.09,.655),(.161,46.96,.18),p.lower,.07,.04,1)
            screw(q,p,(side*147.55,-49.37,1.34),3.61)
        q.block((0,48.73,1.435),(330.54,17.67,.95),f,1.71,.26,1)
        q.label((0,48.73,.773),68 if n==1 else 49.6,8.1,decal('Signature',.53),'-Z')
        for side in (-1,1):
            for x in (53.3,157.8):screw(q,p,(x*side,65.63,1.441),1.91)
            screw(q,p,(124.35*side,42.63,.964),1.32)
            for y,w0,x0 in ((50.18,31.36,148.72),(-65.64,91.94,111.31)):
                q.block((x0*side,y,.654),(w0,5.17,1.42),p.accent,.89,.3,4)
    else:
        q.label((0,-9.21,1.157),256.29,67.59,decal('Signature'),'-Z')
        pads(q,p,115.81,49.66,57.24,6.47)
    q.finish('Base • signature bar, character engraving and pads','04 • Underside')
