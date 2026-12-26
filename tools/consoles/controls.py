"""Handheld control stack, flexures and connectors. Parent frames use mm."""
from toolkit import *
pale=lite and not gold
button='warmwhite' if pale else 'key'
symbol='696c72' if pale else '08080b' if gold else 'b9b9bc' if sw2 else 'brightmark'
# Geometry is defined around the final pivots so display need only animate the roots.
def analog(p,x,y,side):
    r=8.7 if sw2 else 8.0
    rail(p,'Stick seat',(x,y,6.915),r+.37,.21,'silicone' if not pale else 'silver',edge=.085,n=64)
    lathe(p,'Stick bezel',(x,y,6.94),[(r+.43,-.13),(r+.46,.05),(r+.15,.22),(r-.05,.25),(r-.41,.08),(r-.48,-.08),(r-.48,-.13),(r+.43,-.13)],'pogo' if sw2 else ('white' if pale else 'metal'),n=72,closed=True)
    q=node('Thumbstick '+side,p,(x,y,5.48),action='stick',label='L' if side=='L' else 'R')
    rim='white' if pale else 'rubber'
    rubber=material('Stick elastomer','dedbd6' if pale else '2e2e31',.67,0,normal=.35)
    lathe(q,'Ball joint',(0,0,0),[(r-.45,.1),(r-.61,1.12),(r-1.17,1.86),(r-2,2.6),(r-3.3,3.17),(2.45,3.51),(2.32,3.75),(2.32,6.68)],button,n=56)
    lathe(q,'Flexible dust boot',(0,0,0),[(r-.19,1.46),(r-.48,1.62),(r-1.1,1.67),(r-1.25,1.83),(r-1.53,1.9),(r-1.9,1.74),(r-1.9,1.54),(r-.19,1.46)],rim,n=56,closed=True)
    z=9.36 if sw2 else 8.96
    lathe(q,'Undercap',(0,0,z),[(2.27,-4.27),(3.8,-4.09),(r-.83,-3.84),(r-.33,-3.5),(r-.18,-3.32),(r-.19,-2.86)],button,n=68)
    prof=[(r-.22,-3.03),(r-.07,-2.98),(r,-2.81),(r,-1.65),(r-.06,-1.16),(r-.22,-.71),(r-.42,-.38),(r-.72,-.16),(r-1.05,-.06),(r-1.42,0),(r-1.63,-.03),(r-1.73,-.25),(r-1.81,-.27),(r-1.93,-.12),(r-2.28,-.058),(4.56,-.07),(2.95,-.11),(1.2,-.16),(.45,-.16)]
    lathe(q,'Thumb pad',(0,0,z),prof,rubber,n=80)
    torus(q,'Grip groove',(0,0,z-.205),r-1.76,.066,rim,n=72)
    if sw2:
        torus(q,'Gold trim',(0,0,z-2.48),r,.094,'pogo',n=72)
    else:
        for i in range(4):
            t=pi*i/2
            form(q,'Radial grip notch',((r-1.01)*cos(t),(r-1.01)*sin(t),z-.142),(1.14,.30,.22),.135,rim,.067,spun('f',t),4,3)
def key(p,x,y,label,dir=None):
    r=3.63 if oled else 3.79 if sw2 else 3.65
    rail(p,'Key guide '+label,(x,y,6.92),r+.34,.22,'cavity' if not pale else '446566',edge=.075,n=40)
    a=press(p,label,(x,y,6.87))
    lathe(a,'Moulded cap',(0,0,0),[(r,-.68),(r,.97),(r-.025,1.13),(r-.12,1.34),(r-.28,1.49),(r-.56,1.56),(r-1.05,1.59)],button,n=48)
    if dir is None:
        caption(a,label,(0,0,1.608),2.94,symbol)
    else:
        outline(a,'Direction',(0,0,1.609),[(-1.34,-1.0),(1.34,-1),(0,1.26)],.042,'darkmark',spun('f',dir),.013)
def plus(p,x,y,right=True):
    q=press(p,'+' if right else '−',(x,y,6.81))
    for i,root in enumerate([p,q]):
        a=2.68+.20*(1-i);w=.92+.14*(1-i)
        pts=[(a,w),(w,w),(w,a),(-w,a),(-w,w),(-a,w),(-a,-w),(-w,-w),(-w,-a),(w,-a),(w,-w),(a,-w)]
        m=button if i else ('416966' if pale else 'cavity')
        at=(0,0,.49) if i else (x,y,6.953)
        h=1.43 if i else .121
        if right:outline(root,'Plus',at,pts,h,m,edge=.184 if i else .039)
        else:form(root,'Minus',at,(a*2,w*2,h),.28,m,.17 if i else .047,sub=5)
def utility(p,x,y,label):
    q=press(p,label,(x,y,6.88),'0,0,-0.00047')
    if label=='HOME':
        ring='silver' if not sw2 else 'face'
        rail(p,'Home surround',(x,y,6.97),4.49,.22,ring,n=56)
        torus(p,'Home ring',(x,y,7.075),4.22,.14,'brightmark' if not sw2 else 'metal',n=52)
        rail(q,'Home key',(0,0,-.21),3.89,1.66,button,edge=.31,n=52)
        outline(q,'House',(0,0,.645),[(-2.29,.15),(0,2),(2.29,.15),(1.7,.15),(1.7,-1.64),(-1.7,-1.64),(-1.7,.15)],.04,'darkmark' if not pale else 'ink',edge=.014)
        form(q,'Window',(0,-.54,.675),(1.39,1.31,.044),.083,button,.014,sub=4,n=1)
    else:
        form(p,label+' well',(x,y,6.945),(7.13,7.13,.145),1.2,'cavity' if not pale else '446566',.053)
        form(q,label+' cap',(0,0,-.1),(6.66,6.66,1.52),1.02,button,.27)
        if label=='C':caption(q,'C',(0,0,.675),2.9,'darkmark')
        else:
            rail(q,'Capture recess',(0,0,.67),2.21,.053,'pale' if pale else '25252b',edge=.014)
            torus(q,'Capture rim',(0,0,.695),2.135,.087,'ink' if pale else 'darkmark')
def dpad(p,x,y):
    for i in range(2):
        a=9.78+.28*(1-i);w=3.21+.18*(1-i)
        outline(p,'D-pad well' if not i else 'D-pad pivot',(x,y,6.95),[(a,w),(w,w),(w,a),(-w,a),(-w,w),(-a,w),(-a,-w),(-w,-w),(-w,-a),(w,-a),(w,-w),(a,-w)],.14+.98*i,'cavity' if not i else button,edge=.042+.28*i)
    for i,name in enumerate(['Right','Up','Left','Down']):
        t=pi*i/2
        q=node('D-pad '+name,p,(x,y,7.26),action='press',label='十字键 '+name,turn=f'{-sin(t)},{cos(t)},0,0.082')
        pts=[(0,0),(3.2,3.2)]+[(9.18+.59*cos(j*pi/14),2.61+.59*sin(j*pi/14)) for j in range(7,-1,-1)]+[(9.18+.59*cos(j*pi/14),-2.61+.59*sin(j*pi/14)) for j in range(0,-8,-1)]+[(3.2,-3.2)]
        outline(q,'Rocker arm',(0,0,.34),pts,.95,button,spun('f',t),.138)
        outline(q,'Arrow',(6.98*cos(t),6.98*sin(t),.839),[(-.93,1.48),(-.93,-1.48),(1.31,0)],.044,'ink' if pale else 'darkmark',spun('f',t),.013)
    rail(p,'D-pad cup',(x,y,8.083),2.17,.061,'pale' if pale else '25252b')
def front_controls(p,left):
    # In mm relative to the respective Joy-Con origin, or relative to the whole Lite.
    if lite:
        x0=(-85.65 if left else 85.65)
        sy,ky=(18.83,-9.04) if left else (-9.04,18.83)
        dx,dy=7.83,7.39
        aux=(-76.92 if left else 76.92,-29.81)
        sign=(-75.66 if left else 75.66,34.21)
    elif oled:
        x0=1.085 if left else -1.085
        sy,ky=(25.03,-2.9) if left else (-2.9,25.03)
        dx,dy=7.91,7.44
        aux=(6.57 if left else -6.57,-21.97)
        sign=(11.1 if left else -11.1,40.52)
    else:
        x0=.65 if left else -.65
        sy,ky=(28.84,-.81) if left else (-.81,28.84)
        dx,dy=8.42,8.22
        aux=(7.93 if left else -7.93,-21.62)
        sign=(11.15 if left else -11.15,44.95)
    analog(p,x0,sy,'L' if left else 'R')
    plus(p,*sign,not left)
    utility(p,*aux,'Capture' if left else 'HOME')
    if sw2 and not left:utility(p,aux[0],-33.24,'C')
    if lite and left:
        dpad(p,x0,ky)
    else:
        for i,(label,m,n) in enumerate(zip(['Up','Left','Down','Right'] if left else ['X','Y','B','A'],[0,-1,0,1],[1,0,-1,0])):
            key(p,x0+m*dx,ky+n*dy,label,i*pi/2 if left else None)
def shoulders(p,left,outer,top,radius):
    # Arc loft follows the casting corner. The rear trigger widens at its centre
    # so the fingertip can curl behind it. Locate the sweep in an outer corner.
    d=-1 if left else 1
    side='L' if left else 'R'
    center=outer-radius
    end=1.25 if not sw2 else 1.347
    t0=-.182 if sw2 else -.27 if not lite else -.22
    top-=.485 if sw2 else .167 if oled else .19
    col=button if pale else 'face'
    for k in range(4):
        deep=k>=2
        if not deep:
            z=1.22
            if k==1:
                section=[(-2.6,-2.28),(.03,-2.27),(.49,-2.14),(.89,-1.79),(1.07,-1.2),(1.07,1.21),(.9,1.76),(.57,2.07),(.06,2.23),(-2.6,2.23)]
            else:section=[(-2.65,-2.57),(.16,-2.57),(.36,-2.06),(.41,2.01),(.21,2.54),(-2.65,2.54)]
        else:
            z=-6.38
            section=[(-7.9,-.29),(-7.88,-1.46),(-7.41,-3.26),(-6.48,-4.63),(-5.18,-5.58),(-3.86,-6.33),(-2.67,-6.83),(-1.63,-6.72),(-.89,-6.27),(-.62,-4.84),(-.68,-1.27),(-1.55,.68)] if k==3 else [(-8.94,-.25),(-8.7,-2.48),(-7.68,-3.63),(-5.84,-4.13),(-2.02,-3.7),(-.67,-2.23),(-.52,.66),(-8,.65)]
        if k%2:
            q=press(p,('Z' if deep else '')+side,(d*center,top,z),'0,-0.00071,0' if not deep else '0,-0.00064,0.00035')
            m=col
        else:
            q=node('Shoulder housing '+str(k),p,(d*center,top,z))
            m=('silver' if pale else 'edge')
            if k==0 and oled:m='gold'
        verts=[]
        steps=41
        for i in range(steps):
            u=i/(steps-1)
            t=t0+(end-t0)*u
            rounding=min(1,min(u,1-u)*13)
            scale=.49+.51*sqrt(1-(1-rounding)**2)
            for a,b in section:
                if deep:
                    a=-3.5+(a+3.5)*scale*(1-.41*u**2)
                    b=b*(1-.71*u**2)*scale*(1.103 if not sw2 else 1.381)
                else:
                    a=(a+.9)*scale-.9;b*=scale
                if t<0:x,y=t*radius,a
                else:x,y=(radius+a)*sin(t),(radius+a)*cos(t)-radius
                verts.append((d*x,y,b))
        n=len(section)
        faces=bridge(n,steps)+[tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))]
        obj=mesh(q,'Trigger' if deep else 'Bumper',(0,0,0),verts,faces if not left else [tuple(reversed(f)) for f in faces],m,smooth=True)
        if k==1:caption(q,side,(d*1.02,1.106,0),1.88,'ink' if pale else 'metal','t')
        if k==3:
            # Tactile shoulder legend at the crown of the trigger.
            caption(q,'Z'+side,(d*.02,-2.62,-6.857*(1.103 if not sw2 else 1.381)),1.38,'ink' if pale else 'metal','b')
