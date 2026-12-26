"""Model-specific metalwork and controls for the CENTAURI 80 donor."""
from centauri_cnc import *
import mill
from math import atan2

def top_stock(p,w,d,cy,wing,front,bevel,wells):
    # Two angled datums measured perpendicular to the switch plate. Keep the
    # top edge of each machined opening intact after triangulation to glTF.
    def ring(W,D,c,h):
        return [(x,y,deck(y)+h) for x,y in octagon(W,D,c,cy)]
    q=Mill()
    q.sweep([ring(w-1.32,d-.53,bevel-.19,-8.273),ring(w,d,bevel,-7.86),
        ring(w,d,bevel,-7.65),ring(w-2*wing,d-2*front,1.154,5.8),
        ring(w-2*wing-.482,d-2*front-.484,1.026,6.04)],
        [p.ridge,p.bright,p.shell,p.ridge],smooth=False)
    q.idx[-1]=q.mat.index(p.shell)
    if mill.N==1:
        p.face08=material('Pearl • rose facet','ffdeec',.448,.032,coat=.19)
        q.mat.append(p.face08)
        for i,points in enumerate(q.f):
            if q.mat[q.idx[i]]==p.shell and all(q.v[j][1]<-.061 for j in points):
                q.idx[i]=len(q.mat)-1
    blank=q.finish('Upper • CNC blank and countersunk switch banks')
    die=Mill();floor=Mill()
    for pocket in wells:
        # Floor and lip have their own material and do not share a transparent face.
        die.sweep([[(x,y,deck(y)+dz) for x,y in pocket] for dz in (.084,7.36)],p.deck,smooth=False)
        floor.face(floor.loop([(x,y,deck(y)+.162) for x,y in pocket]),p.deck)
    cut(blank,die.finish('Switch die'))
    bm=bmesh.new();bm.from_mesh(blank.data)
    edges=[e for e in bm.edges if e.is_manifold and e.calc_face_angle()>.35 and all(
        abs(v.co.z/S-deck(v.co.y/S)-6.04)<.002 and abs(v.co.x/S)<169.56 and abs(v.co.y/S)<65.7 for v in e.verts)]
    if edges:
        bmesh.ops.bevel(bm,geom=edges,offset=.169*S,segments=3,affect='EDGES',clamp_overlap=True)
    bm.normal_update();bm.to_mesh(blank.data);bm.free()
    blank.data.update()
    floor.finish('FR4 • inset beds','01 • Switches')
    # Continuous injection-moulded perimeter diffuser, satin lip and dark reveal.
    q=Mill()
    q.sweep([ring(w-3.19,d-1.919,bevel-1.186,-10.107),ring(w-1.51,d-1.32,bevel-.6,-9.907),
         ring(w-1.086,d-1.016,bevel-.501,-9.716),ring(w-1.21,d-.95,bevel-.455,-8.548),
         ring(w-1.63,d-1.085,bevel-.771,-8.304),ring(w-1.87,d-1.203,bevel-.86,-8.226)],
         [p.guide,p.pipe,p.pipe,p.pipe,p.guide],smooth=False)
    q.finish('PC • perimeter diffuser and cut-off')
    def plane(q,w,h,project,mat):
        pts=outline(w,h,.083,2)
        q.face(q.loop([project(u,v) for u,v in pts],[(.5+u/w,.5+v/h) for u,v in pts]),mat)
    def side(u,v):
        x=-w/2+7.67+v;y=-22.72-u
        return (x,y,deck(y)-7.65+(x+w/2)/wing*13.45+.005)
    def face(u,v):
        x=139.7+u;y=cy-d/2+front/2+v
        return (x,y,deck(y)-7.65+(y-cy+d/2)/front*13.45+.008)
    q=Mill()
    plane(q,53.44,3.8*cos(atan(13.45/wing)),side,printmat('Sidewall',normal='SideEtch',strength=.45))
    plane(q,38.24,3.83*cos(atan(13.45/front+mill.B.rise)),face,printmat('Partner'))
    q.finish('EVA • inscriptions on cut faces')

def lower80(p):
    w,d,c,cy=375,148.5,17.67,-.64
    def ring(W,D,cut,h,b=False):
        return [(x,y,h if b else deck(y)+h) for x,y in octagon(W,D,cut,cy)]
    # The rear face is parallel to the USB opening. The underside is flat
    # while the diagonals taper to meet the lit skirt at the front.
    q=Mill()
    q.sweep([ring(319.26,139.74,2.02,1.82,True),ring(321.3,140.61,2.918,2.23,True),
      [(x,y,2.606 if y<0 else 3.881) for x,y in octagon(324.76,145.92,3.13,cy)],
      [(x,y,deck(y)-10.898) for x,y in octagon(w-5.727,145.92,c-1.477,cy)],
      ring(w-3.3,d-2.101,c-1.201,-10.028)], [p.satin,p.ridge,p.lower,p.ridge],smooth=False)
    q.idx[0]=q.mat.index(p.lower)
    lower=q.finish('Lower • port bore and tapered return')
    x,y,z=-114.61,72.32,8.66
    cutter=Mill();cutter.block((x,y-1.5,z),(11.19,5.36,9.932),p.void,2.276,0,9,rot=Matrix.Rotation(-pi/2,3,'X'))
    cut(lower,cutter.finish('Receptacle die'))
    q=Mill()
    port(q,p,x,y,z)
    q.finish('USB-C • recessed shell, contact tongue and pin rows')
    q=Mill();grille(q,p,y+.09,18.43,321.45)
    q.finish('Rear • pierced metal and diffusing strip')
    q=Mill()
    # Offset rear tag on the opposite end to the port. The enclosure slopes
    # inward below the ventilation screen.
    R=Matrix.Rotation(-pi/2,3,'X')
    x=125.14;h=8.446
    q.block((x,y+.474,h),(43.16,7.914,1.294),p.satin,1.123,.297,4,rot=R)
    q.block((x,y+1.139,h),(42.65,7.514,.785),p.plate,.879,.198,4,rot=R)
    if mill.N==1:q.label((x,y+1.541,h),27.07,1.498,printmat('Tag',.413,.291,coat=.083),'Y')
    else:q.label((x,y+1.56,h),28.34,2.354,printmat('Tag',.713,.136,coat=.22),'Y')
    for s in (-1,1):
        fastener(q,p,(x+s*17.855,y+1.56,h),1.844,'Y')
        fastener(q,p,(s*159.03,y+.19,10.701),1.534,'Y',True)
        q.block((s*153.04,y+.132,12.483),(17.85,.65,1.845),p.ridge,.226,.17,3)
    q.finish('Tag • rear ID and hex recesses')

def base80(p):
    q=Mill()
    # Three perforated planes at different heights. The two fine lines pass
    # between artwork elements, following the breaks visible on the reverse.
    q.block((0,0,1.724),(291.8,92.71,.573),p.satin,5.003,.173,6)
    q.block((0,1.001,1.592),(290.873,91.961,.526),p.lower,4.98,.126,5)
    q.block((0,-13.35,1.491),(285.83,48.905,.785),p.ridge,3.786,.243,6)
    q.block((0,-13.35,1.085),(282.82,47.7,.8),p.shell,2.523,.313,7)
    q.label((0,-13.35,.678),281,46.83,printmat('Panel',normal='PanelEtch',strength=.59),'-Z',r=2.37,steps=8)
    for s in (-1,1):
        x=s*83.53
        q.block((x,-13.35,.653),(.243,46.82,.09),p.satin,.054,.017,3)
        q.block((x+s*.174,-13.35,.649),(.149,46.89,.11),p.bright,.046,.023,2)
        q.block((s*143.44,-13.41,1.048),(.62,45.547,.667),p.bright,.23,.087,4)
        q.block((s*146.691,-48.58,1.619),(11.59,8.41,.684),p.ridge,3.33,.234,6)
        slot(q,p,(s*146.835,-48.67,1.37),3.167,'-Z',-.64*s)
    q.block((0,-39.98,1.423),(277.01,4.176,.364),p.lower,.989,.161,3)
    q.label((0,-39.98,1.235),54.3,1.98,printmat('Cast',.17,.421,'CastEtch',.32,.065),'-Z')
    q.block((0,28.115,1.314),(286.275,14.672,.439),p.shell,1.704,.162,5)
    q.label((0,28.115,1.088),27.04,7.79,printmat('Maker',normal='MakerEtch',strength=.51),'-Z')
    q.label((0,13.694,1.322),12.74,3.739,printmat('Khara',.17,.421,coat=.065),'-Z')
    q.label((0,-56.17,1.813),11.425,11.715,printmat('Insignia',.17,.421,coat=.065),'-Z')
    q.finish('Back • character insert, dividers and NERV mark')
    q=Mill()
    q.block((0,49.67,1.53),(318.246,15.641,.982),p.ridge,1.439,.266,5)
    q.block((0,49.71,1.169),(317.62,14.731,.809),p.satin,1.441,.204,5)
    q.block((0,45.949,1.257),(264.264,11.87,.861),p.satin,4.937,.21,6)
    sizing=(66.18,7.469) if mill.N==1 else (48.61,9.851)
    q.label((0,48.767,.76),*sizing,printmat('Signature',.394,.337,'SignEtch',.652,.106),'-Z')
    for x in (-159.38,-53.13,53.13,159.38):
        fastener(q,p,(x*.962,63.27,1.81),2.01,'-Z',True)
    for s in (-1,1):
        fastener(q,p,(s*126.808,43.641,.78),1.122,'-Z',True)
        for x,y,length,h,depth in [(s*145.08,50.28,30.751,5.932,.78),(s*110.42,-65.841,92.488,5.134,1.81)]:
            q.block((x,y,depth+.064),(length+.705,h+.697,.493),p.screw,1.59,.122,5)
            q.block((x,y,depth/2),(length,h,depth),p.pad,1.137,.185,5)
            if length>80 and mill.N==0:
                q.label((x,y,-.006),28.72,2.012,printmat('Footprint',.012,.6,coat=0),'-Z')
                for end in (-1,1):
                    for i in range(4):
                        q.block((x+end*(length*.5-2.117-i*1.037),y,.026),(.193,3.393,.133),p.pad,.068,.042,2)
    q.finish('Satin • signature strip, sockets and silicone grip pads')

def bridge80(p):
    x=-138.115;y=53.496
    clasp=p.trim if mill.N==1 else p.satin
    rails=p.trim if mill.N==1 else p.screw
    q=Mill()
    q.block((0,0,.122),(10.037,34.468,1.055),p.ridge,.942,.279,4)
    q.block((0,0,1.23),(9.696,34.12,2.074),clasp,.711,.194,4)
    q.block((0,12.51,2.273),(9.46,.313,.084),p.screw,.121,.028,3)
    q.label((0,7.891,2.275),7.739,4.449,printmat('Latch',.394,.337,coat=.106))
    for t in range(3):
        q.turned((0,2.243-t*4.724,2.25),[(-.37,1.488),(.036,1.489),(.202,1.28),(.209,1.147),(.08,1.008),(.08,.861)],
            [p.trim,p.plate,p.trim,p.void,p.screw] if mill.N==1 else [p.ridge,p.bright,p.screw,p.void,p.lens],segments=32)
    fastener(q,p,(0,-13.092,2.29),1.573,'Z')
    top=q.finish('WARNING • latch, light windows and fastening','00 • Chassis',(x,y,deck(y)+6.028))
    top.rotation_euler.x=atan(mill.B.rise)
    q=Mill()
    # Flat stock bent around the back. Its two openings are visible from the
    # port view, and the two rails meet the plate and the lower socket.
    def rail(coords,width,cx,material):
        for (u,v),(s,t) in zip(coords,coords[1:]):
            a,b=s-u,t-v
            q.block((cx,(u+s)*.5,(v+t)*.5),(width,sqrt(a*a+b*b)+.429,1.127),material,.215,.17,3,
                rot=Matrix.Rotation(atan2(b,a),3,'X'))
    spine=[(69.62,40.407),(73.491,40.96),(74.22,40.21),(74.22,35.08),(74.22,28.89),(74.22,23.597),(72.96,12.894),(72.93,3.671),(70.38,2.221)]
    for s in (-1,1):rail(spine,1.068,x+s*4.18,rails)
    for a,b in [(0,2),(3,4),(6,8)]:rail(spine[a:b+1],7.761,x,clasp)
    fastener(q,p,(x,73.52,8.08),1.824,'Y')
    q.finish('Latch • open return to rear support')
    
def screen80(p):
    x,y=144.79,14.76
    # 448 x 368 active rectangle. The bezel identification plate stays visible
    # when the display sleeps. Only the portrait emits light.
    rim=material('OLED • ceramic mask','07090e',.135,.081,coat=.19)
    glass=material('OLED • glass','282a36',.103,.22,.057,coat=.27)
    display=material('OLED • powered','ffffff',.31,.036,1,'Screen.png','Screen.png',.223)
    q=Mill()
    q.block((0,0,-.084),(42.384,38.942,.933),p.ridge,1.34,.193,5)
    q.block((0,0,.291),(42.111,38.569,.474),p.void,1.173,.144,7)
    q.block((0,0,.491),(41.949,38.236,.354),rim,.882,.123,6)
    text=(28.79,1.623) if mill.N==1 else (21.347,2.134)
    q.label((0,-16.157,.721),*text,printmat('Bezel',.081,.135,coat=.19))
    for v in (-23.713,-33.048):slot(q,p,(-17.49,v,.019),2.118,'Z',.77 if v<-32 and mill.N==1 else -.771)
    base=q.finish('OLED • permanent surround and service slots','03 • Controls',(x,y,deck(y)+6.035))
    base.rotation_euler.x=atan(mill.B.rise)
    q=Mill()
    q.label((0,1.092,.741),34.985,28.738,display,r=4.528,steps=14)
    panel=q.finish('OLED • active portrait','03 • Controls',parent=base)
    action(panel,'screen','屏幕')
    q=Mill()
    q.block((0,0,.969),(41.802,38.14,.316),glass,.943,.103,8)
    q.finish('OLED • optical window','03 • Controls',parent=base)

def truss(q,p,dx,length,slant=0.823):
    # Narrow relief below the triangular openings, angled support rails
    # and a metal skin sloping away from the knob.
    h=length*.5
    rib=p.shell if mill.N==1 else p.satin
    for j in range(10):
        x=dx+.627+j*.929
        z=1.136-(x-dx)*slant
        q.block((x,0,z),(.968,length-.609,1.034),rib,.14,.111,2,rot=Matrix.Rotation(atan(slant),3,'Y'))
        q.block((x+.26,0,z+.467),(.33,length-.651,.384),p.ridge,.155,.052,2,rot=Matrix.Rotation(atan(slant),3,'Y'))
    def bar(ax,ay,bx,by,rad):
        a,b=bx-ax,by-ay
        c=-a*slant
        along=Vector((a,b,c)).normalized()
        n=Vector((slant,0,1)).normalized()
        R=Matrix((along,n.cross(along),n)).transposed()
        q.block((dx+(ax+bx)/2,(ay+by)/2,3.478-(ax+bx)*.5*slant),(sqrt(a*a+b*b+c*c)+.467,rad,1.875),p.trim,.331,.224,4,rot=R)
    for j in (-1,1):
        bar(.047,(h-.615)*j,9.709,(h-.615)*j,1.29)
        bar(.043,(h-.63)*j,9.214,.037,1.421)
    bar(9.34,-h+.17,9.34,h-.17,1.31)
    bar(.164,-h+.26,.164,h-.26,1.406)
    for j in range(16):
        q.turned((dx+10.261,-h+1.18+j*(length-2.36)/15,-6.051),[(-.319,.434),(.035,.472),(.148,.384),(.158,.274)],p.screw,segments=14)

def control(p,x,y,spread=16.282):
    # Both control centres are measured from the supporting plane to avoid
    # projecting the rotary dial into the adjoining screen.
    ya=spread*.5;yb=-ya
    q=Mill()
    q.block((0,-.115 if mill.N==1 else 0,.126),(21.481,35.025 if mill.N==1 else 35.29,1.967),p.trim if mill.N==1 else p.ridge,2.132 if mill.N==1 else 1.353,.306,5)
    q.block((0,-.059 if mill.N==1 else 0,1.097),(21.199,34.733 if mill.N==1 else 35.03,1.097),p.shell,2.043 if mill.N==1 else 1.177,.218,5)
    if mill.N==1:
        # Machined cut at top left and an offset extension towards the upper
        # open brace. These match the two diagonal corners on the Mari plate.
        shape=[(10.832,19.11),(7.55,19.11),(5.637,17.493),(-9.181,17.493),
               (-10.832,15.78),(-10.832,-1.158),(10.832,-1.158)]
        rounded(q,shape,1.348,3.934,p.trim)
    else:q.block((0,ya,2.487),(21.664,18.975,2.895),p.trim,1.117,.268,4)
    # Only print the right-hand arc of the SETTING mark. The square of printed
    # transfer film would cover a retaining screw and the dial well.
    q.label((7.44,ya,3.943),5.93,15.3,printmat('Dial',.277,.309,coat=.096),uv=(.7141,.1338,.998,.8662))
    q.turned((0,ya,3.942),[(-.681,7.462),(.126,7.449),(.246,7.239),(.272,6.946),(.181,6.731)], [p.trim,p.plate,p.trim,p.void] if mill.N==1 else [p.satin,p.bright,p.ridge,p.film],segments=80)
    border(q,(0,yb,0),[(21.639,18.55,1.134,1.114),(21.62,18.544,1.168,3.638),(21.122,18.037,1.133,3.923),
        (16.289,14.52,2.51,3.923),(15.816,14.022,2.415,3.729),(15.813,14.022,2.413,1.795),(15.424,13.572,2.371,1.571)],p.trim,n=7)
    q.turned((0,yb,0),[(1.313,5.983),(1.691,5.941),(1.834,5.768),(1.933,5.217),(1.95,4.983),(1.744,4.701)],[p.shell,p.ridge,p.bright,p.ridge,p.film] if mill.N==1 else [p.satin,p.ridge,p.bright,p.screw,p.film],segments=52)
    for j in (-1,1):fastener(q,p,(-8.622,j*15.142,3.955),1.369,'Z',True)
    truss(q,p,10.49,34.482)
    base=q.finish('Controller • socket and milled truss','03 • Controls',(x,y,deck(y)+6.017))
    base.rotation_euler.x=atan(mill.B.rise)
    r=Mill()
    # Lamellar knurl follows the circumference. Each cut has a narrow flat
    # and two reflective shoulders, with a recessed pointer on the crown.
    coords=[(i+j)*pi/30 for i in range(60) for j in (0,.215,.628,.814)]
    def rim(radius,z,notch=0):
        return [((radius-notch*(j%4==0))*cos(t),(radius-notch*(j%4==0))*sin(t),z) for j,t in enumerate(coords)]
    r.sweep([rim(5.929,0),rim(6.279,.187),rim(6.478,.344,.169),rim(6.478,4.322,.169),
          rim(6.316,4.49),rim(5.846,4.581),rim(5.817,4.919),rim(5.657,5.071),rim(5.215,5.105)],
          [p.plate,p.trim,p.knob,p.trim,p.knob,p.knob,p.plate,p.knob] if mill.N==1 else
          [p.screw,p.bright,p.knob,p.bright,p.knob,p.knob,p.bright,p.knob],smooth=False)
    for h,s,mat in ((5.121,1,p.void if mill.N==1 else p.screw),(5.147,.746,p.knob if mill.N==1 else p.satin)):
        r.face(r.loop([(x1*s,y1*s-3.225,h) for x1,y1 in [(-1.281,.767),(0,-1.164),(1.281,.767)]]),mat)
    dial=r.finish('Rotary encoder • sixty flutes','03 • Controls',(0,ya,4.312),base)
    action(dial,'dial','旋钮')
    r=Mill()
    r.turned((0,0,0),[(0,4.181),(.107,4.268),(1.243,4.324),(2.593,4.284),(2.752,4.237),(2.839,4.103),(2.873,3.882)],p.button,segments=80)
    shade=material('Action • tick','972056' if mill.N==1 else '8e1c23',.397,.179)
    for j in range(3):
        t=j*2*pi/3
        r.block((3.038*sin(t),-3.038*cos(t),2.878),(.289,.93,.046),shade,.091,.016,4,rot=Matrix.Rotation(t,3,'Z'))
    button=r.finish('Action • three index marks','03 • Controls',(0,yb,3.281),base)
    action(button,'press','功能键',(0,-.00124,0))

def machine(p):
    p=finish(p,mill.N)
    top_stock(p,375,148.5,-.64,16.7,7.25,17.67,fixture80(p))
    lower80(p);base80(p);bridge80(p)
    screen80(p)
    control(p,157.86,-23.59)
