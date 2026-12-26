"""IQUNIX EV63 Ghost in the Shell, Shell Core silver. Layered anodized shell,
louvered mint back plate, split side rail and optical windows.
"""
from mill import *
import mill
from rog import transfer

def build(p):
    b=mill.B;w=b.width;d=b.depth
    q=Mill()
    silver=material('Extrusion • satin aluminum',b.main,.29,.59,coat=.09)
    vent=material('Teal • milled inlay','2bc4a6',.38,.27)
    jet=material('Gunmetal • milled channel','152623',.38,.43)
    # Machined sectional shell. Do not run solid geometry through the slots.
    def ring(cut,z):
        return [(x,y,deck(y)+z if z<=0 else z) for x,y in outline(w-12.11-2*cut,d-cut*2,1.72,1)]
    q.sweep([ring(1.62,1.41),ring(.32,2.39),ring(.164,-3.61),ring(.11,-3.19),ring(.02,-2.91),ring(0,-.74),ring(.76,0)],
            [silver,silver,p.lower,jet,silver,silver],smooth=False)
    q.block((0,-.96,deck(-.96)+.263),(286.31,96.71,.86),jet,1.71,.31,3,tilt=b.rise)
    q.block((0,-.96,deck(-.96)+.621),(285.47,95.88,.39),vent,1.13,.13,3,tilt=b.rise)
    # Front face extrusion, fine black split and two brand passes.
    q.block((0,-d/2+.33,9.71),(288.89,1.01,14.83),silver,.22,.17,1)
    q.block((0,-d/2-.04,3.64),(288.6,.47,.5),jet,.09,.048,2)
    q.block((0,-d/2-.13,15.74),(288.6,.32,.31),jet,.12,.051,2)
    q.label((0,-d/2-.335,9.74),76.19,10.11,transfer('Ghost',.29,.59),'-Y')
    q.finish('Silver extrusion • brushed rails and recessed plate')
    q=Mill()
    q.label((0,0,0),10.8,4.85,transfer('EV63',.29,.59))
    o=q.finish('Top rail • EV63',at=(137.46,53.97,deck(53.97)+.187))
    o.rotation_euler.x=atan(b.rise)
    clear=material('RGB • inset glass','0dbaa7',.118,.19,.86,brightness=.266,coat=.36)
    # Sideplates. The two characteristic stepped windows are individual solids.
    def wing(part,inside,outside,material,side):
        pt=[(y*side,z) for y,z in part]
        if sum(x*y1-y*x1 for (x,y),(x1,y1) in zip(pt,pt[1:]+pt[:1]))<0:pt.reverse()
        q.sweep([[(x*side,y*side,z) for y,z in pt] for x in (inside,outside)],material,smooth=False)
    for side in (-1,1):
        q=Mill()
        axis='X' if side>0 else '-X'
        shell=[(-62.61,2.8),(-61.34,1.03),(60.66,1.03),(62.58,3.17),(62.58,24.87),(60.14,27.53),(-60.19,18.52),(-62.61,16.1)]
        wing(shell,143.99,149.98,silver,side)
        trough=[(-12.23,2.44),(50.06,2.44),(53.81,6.36),(53.81,19.91),(50.14,22.93),(-11.81,18.56),(-14.58,14.95),(-14.58,5.33)]
        wing(trough,149.94,150.13,jet,side)
        for i in range(2):
            y=i*29.88-13.12
            for j in range(2):
                z=4.19+j*8.23
                p0=[(y,z),(y+19.41,z),(y+26.31,z+5.48),(y+31.47,z+5.48),(y+31.47,z+7.01),(y+23.11,z+7.01),(y+16.19,z+1.73),(y,z+1.73)]
                wing(p0,150.09,150.47,clear,side)
        for k in range(3):
            y=-20.82-4.71*k
            wing([(y,14.42),(y+.81,14.42),(y+3.08,18.24),(y+2.27,18.24)],149.92,150.23,jet,side)
        for y,z in [(-56.26,8.84),(58.16,21.13),(58.16,7.93)]:screw(q,p,(149.969*side,y,z),1.82,axis)
        q.label((side*150.16,-35.43,6.67),30.36,4.77,transfer('Ghost',.29,.59),axis)
        q.finish('Side extrusion • cyan channels '+axis)
    # Bottom vent grille and stamped inlay. The central drawing and approval
    # text are projected separately and have no shading from the photo shoot.
    q=Mill()
    q.block((0,26.34,1.488),(288.41,48.31,1.02),vent,.57,.14)
    q.label((0,26.34,.772),189.21,47.44,transfer('Cyborg',.38,.27),'-Z')
    q.label((0,-10.18,1.197),127.3,17.47,transfer('Partners',.29,.59),'-Z')
    q.label((0,-42.11,1.19),71.92,15.54,transfer('Data',.29,.59),'-Z')
    for side in (-1,1):
        cx=side*116.45
        y=26.34
        # Outline each opening individually and intersect every slat with its
        # polygon. This retains the four asymmetric vents on each end.
        cuts=[
            [(75,111),(78,106),(99,106),(134,136),(134,141),(80,166),(75,164)],
            [(76,188),(79,184),(108,174),(113,174),(139,216),(137,223),(79,223),(75,218)],
            [(129,167),(153,155),(156,155),(183,182),(183,187),(168,219),(163,222),(159,221),(129,172)],
            [(137,111),(141,106),(203,106),(208,109),(234,148),(234,153),(220,185),(216,187),(211,185),(138,117)]]
        for curve in cuts:
            points=[(cx+side*(155-u)*.317,y+(165-v)*.317) for u,v in curve]
            if side<0:points.reverse()
            q.sweep([[(u,v,zz) for u,v in points] for zz in (.591,.843)],jet,smooth=False)
            for j in range(-13,14):
                line=y+j*1.557
                span=[]
                for (u,v),(a,b0) in zip(points,points[1:]+points[:1]):
                    if (v<=line<b0) or (b0<=line<v):
                        span.append(u+(a-u)*(line-v)/(b0-v))
                if len(span)!=2 or abs(span[0]-span[1])<2:continue
                q.block((sum(span)*.5,line,.553),(abs(span[1]-span[0])-1.2,.93,.419),p.steel,.241,.17,2)
        for sy in (-1,1):
            q.block((132.14*side,55.41*sy,1.39),(16.23,6.58,.85),p.film,3.08,.32,5)
            q.block((132.14*side,55.41*sy,.623),(15.26,5.78,1.48),p.rubber,2.87,.51,5)
    jack(q,p,-99.11,13.48)
    q.finish('Bottom • cyborg engraving, vents, louvers and approvals','04 • Underside')
