from controls import *

def body_socket(p,left,half):
    d=-1 if left else 1
    side='l' if left else 'r'
    if oled:
        # Receiver channel has an open upper end and a positive lower stop.
        form(p,'Channel floor',(d*(half-2.84),.02,0),(8.8,96.6,1),.55,'rail',.14,side)
        for z in [-1,1]:
            form(p,'Rolled lip',(d*(half-1.18),-.43,z*3.87),(2.56,94.53,2.2),.62,'alloy',.23,side)
            form(p,'Slider key',(d*(half-.29),-.43,z*2.63),(.64,94.08,.44),.26,'metal',.11,side)
        for y in [-40,-14,14,40]:screw(p,(d*(half-2.34),y,0),.87,side,True)
        form(p,'Rail stop',(d*(half-1.34),-47.9,0),(7.05,2.08,2.43),.5,'rail',.19,side)
        for j in range(10):
            form(p,'Signal spring',(d*(half-1.45),-46.64,(j-4.5)*.477),(.265,1.56,.76),.126,'pogo',.069,side,4,2)
    else:
        # Main casting is already cut for this channel.
        form(p,'Magnet cavity',(d*(half-4.53),-.26,0),(8.67,107.7,.43),4.16,'cavity',.14,side)
        for y in (-29.7,29.7):
            form(p,'Magnetic keeper',(d*(half-4.21),y,0),(6.92,24.6,.36),2.68,'alloy',.12,side)
            for k in (-1,1):screw(p,(d*(half-4.04),y+k*9,0),.67,side,True)
        form(p,'Connector insert',(d*(half-4.11),.01,0),(5.45,14.7,.51),1.89,'rail',.13,side)
        for k in range(8):
            rail(p,'Pogo contacts',(d*(half-3.73),1.35*(k-3.5),0),.42,.61,'pogo',side,.066,16)
        for y in [-48,48]:screw(p,(d*(half-4.30),y,0),.88,side)
def tongue(p,left,w,half):
    d=1 if left else -1
    side='r' if left else 'l'
    x0=d*w/2
    def at(h,y=0,z=0):return (x0+d*h,y,z)
    if oled:
        form(p,'Slider neck',at(.32,-.1),(4.07,90.6,.83),.78,'rail',.129,side)
        form(p,'Guide flange',at(.86,-.1),(4.38,90.56,.66),.58,'metal',.125,side)
        form(p,'Slider face',at(1.19,-.1),(4.32,90.36,.37),.5,'rail',.077,side)
        for y in [40,-30,17]:screw(p,at(1.36,y),.66,side,True)
        form(p,'Slider catch',at(1.46,42),(2.6,2.1,.42),.3,'edge',.09,side)
        for j in range(10):
            form(p,'Charging pad',at(1.29,-45.22,(j-4.5)*.416),(.28,.86,.7),.105,'pogo',.07,side,4,2)
        base=1.37
    else:
        base=2.72
        form(p,'Magnetic rail',at(1.23),(7.88,105.1,2.99),3.76,'rail',.27,side,14)
        for y in [-46.4,46.4]:
            form(p,'Mouse skate',at(base+.19,y),(5.83,8.25,.54),2.84,'silicone',.19,side)
            screw(p,at(base,y-6.17*(1 if y>0 else -1)),.725,side,True)
        form(p,'Edge contacts',at(base,.05),(3.92,12.22,.22),1.37,'edge',.093,side)
        for k in range(8):
            rail(p,'Signal pad',at(base+.139,1.35*(k-3.5)),.46,.07,'pogo',side,.025,16)
        rail(p,'Optical well',at(base,11.37),2.42,.185,'cavity',side,.042)
        rail(p,'Mouse sensor',at(base+.117,11.37),1.07,.131,'glass',side)
        torus(p,'Optical bevel',at(base+.108,11.37),1.51,.104,'metal',side)
        for j in range(4):
            form(p,'Player LED',(x0-d*.53,(j-1.5)*3.96,3.76),(1.35,1.45,1.54),.155,'LED' if j==0 else 'edge',.116,side)
    for j in [-1,1]:
        y=j*(29.7 if sw2 else 20.38)
        label='SL' if d==j else 'SR'
        height=19.29 if sw2 else 9.41
        form(p,'Flank recess',at(base,y),(4.72 if sw2 else 3.65,height+.56,.21),1.37,'cavity',.062,side)
        a=press(p,label,at(base,y),f'{-d*.00051},0,0')
        form(a,'Side cap',(0,0,0),(4.48 if sw2 else 3.18,height,1.38),1.46,'face' if sw2 else 'gold',.24,side)
        caption(a,label,(d*.715,0,0),1.804 if sw2 else 1.53,'metal' if sw2 else 'brass',side,d*pi/2)
    ys=-11.65 if sw2 else -9.83
    rail(p,'Pairing recess',at(base,ys),1.33,.166,'cavity',side)
    a=press(p,'SYNC',at(base,ys),f'{-d*.00029},0,0')
    rail(a,'Sync key',(0,0,0),1.07,.85,'metal',side,.147)
    if oled:
        for j in range(4):
            form(p,'Player LED',at(base+.07,(j-1.5)*3.94),(.87,1.12,.2),.125,'LED' if j==0 else 'edge',.059,side,4,2)
def assemble(left):
    w=32.95 if oled else 35.12
    h=100.88 if oled else 115.22
    half=87.76 if oled else 100.61
    side='L' if left else 'R';d=-1 if left else 1
    p=node('Joy-Con '+('2 ' if sw2 else '')+side,at=(d*((121 if oled else 136)-w/2),-.47,0),part='left' if left else 'right')
    r=21.34 if oled else 28.39
    curve=[.94,r,r,.79] if left else [r,.94,.79,r]
    cast=('jadeL' if left else 'jadeR') if sw2 else 'gold'
    back=cast if sw2 else 'white'
    form(p,'Controller parting line',(0,0,.07),(w-.35,h-.27,.42),curve,'rail' if sw2 else 'alloy',.07,sub=18,n=2)
    form(p,'Controller face',(0,0,3.555),(w,h,6.79),curve,cast,(.22,2.94 if oled else 3.28),sub=20,n=9,face=paint('Joy '+side),lip=-d)
    form(p,'Controller grip',(0,0,-3.486),(w,h,6.928),[curve[i] for i in (1,0,3,2)],back,(.22,3.44),axis='b',sub=20,n=10,face=paint('Joy rear '+side),lip=d)
    front_controls(p,left)
    shoulders(p,left,w/2,h/2,r)
    if oled:
        for x,y in [(-13.53,46.81),(12.19,31.57),(10.47,-37.94),(-12.5,-45.28)]:
            screw(p,(x*d,y,-6.945),1.13)
        x=-12.59*d;y=38.36
        rail(p,'Eject recess',(x,y,-6.95),2.66,.23,'edge','b',.05)
        q=press(p,'Release '+side,(x,y,-6.95),'0,0,0.00069','release'+side)
        rail(q,'Lock key',(0,0,-.29),2.36,1.16,'key','b',.36)
        if not left:
            form(p,'IR surround',(-5.16,-50.17,0),(14.9,7.9,.75),2.18,'edge',.29,'d')
            form(p,'IR window',(-5.16,-50.54,0),(13.32,6.18,.15),1.61,'glass',.068,'d')
    else:
        x=-10.57*d;y=39.1
        form(p,'Eject recess',(x,y,-6.95),(9.28,8.01,.42),1.72,'cavity',.19,'b')
        q=press(p,'Release '+side,(x,y,-6.94),'0,0,0.00125','release'+side)
        form(q,'Eject paddle',(0,0,-1.94),(8.58,7.44,4.69),[2.11,1.06,1.06,2.11] if left else [1.06,2.11,2.11,1.06],'key',(.39,1.76),'b')
    tongue(p,left,w,half)
    return p
