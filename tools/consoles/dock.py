from handheld import *

def bay(p,w,bottom,top,far):
    h=top-bottom;y=(bottom+top)*.5
    surface='umber' if sw2 else 'rail'
    # Moulded cable channel and a second level carrying the actual side-facing sockets.
    form(p,'Bay bottom',(0,y,-20.22),(w-1.44,h,2.83),[26,26,1,1] if sw2 else [8.2,8.2,1,1],surface,(.43,.51),'b',14,4,paint('Dock imprint') if sw2 else None)
    for d in [-1,1]:
        form(p,'Edge return',(d*(w/2-1.2),y-(13 if sw2 else 4.3),-24.19),(1.5,h-(26 if sw2 else 8.6),12.72),.61,'graphite' if sw2 else 'white',.398)
    x=-2.1 if sw2 else -21.92
    center=x-31.04
    form(p,'I/O island',(center,.28 if sw2 else -10.71,-26.61),(62.08,109.23 if sw2 else 70.45,10.65),[2.44,1.29,.65,.81],surface,(.42,.96),'b',13,6,paint('Inside print') if sw2 else None)
    if sw2:
        for j in range(7):
            form(p,'Exhaust',(x-15.76-j*5.48,47.92,-31.987),(3.14,8.71,.31),.43,'edge',.12,'b',5,3)
        for u in [x-3.23,x-58.12]:screw(p,(u,24.65,-31.997),1.48)
        form(p,'Lid seam',(center,28.95,-31.998),(59.64,.35,.41),.16,'brass',.115,'b')
        form(p,'Latch housing',(74,43.48,-24.7),(14.3,18.87,8.12),2.01,'umber',2.71,'b')
        form(p,'Catch',(74,42.58,-28.81),(8.2,8.62,.27),.62,'cavity',.093,'b')
        form(p,'Latch catch',(-59.55,42.46,-31.99),(8.13,7.73,.38),.42,'cavity',.13,'b')
        for i in range(5):
            form(p,'Lower vents',(-29.96-5.76*i,bottom+8.12,-31.88),(3.37,15.26,.66),.49,'cavity',.124,'b',5,3)
    else:
        for u in [x-3.52,x-57.97]:screw(p,(u,20.04,-31.97),1.56)
    for i,(label,wd) in enumerate([('AC ADAPTER',11.51),('HDMI OUT',17.63),('LAN',17.96)]):
        cy=([6.84,-15.2,-42.37] if sw2 else [10.5,-8.26,-30.51])[i]
        frame=spun('r',pi/2)
        j=(x,cy,-26.85)
        form(p,'Connector sleeve',j,(wd+1.17,7.26 if i<2 else 9.62,1.23),.71,'metal',.23,frame)
        form(p,label,shift(j,(0,0,.67),frame),(wd,6.26 if i<2 else 8.63,.28),.71,'cavity',.112,frame)
        if i==0:port(p,shift(j,(0,0,.84),frame),frame)
        else:
            form(p,'Contact block',shift(j,(0,-2.33 if i==2 else 0,1.04),frame),(11.88,1.44,1.01),.38,'rail',.22,frame)
            n=8 if i==2 else 10
            for u in range(n):
                form(p,'Contact lead',shift(j,((u-(n-1)/2)*(1.41 if i==2 else 1.04),-2.33 if i==2 else 0,1.57),frame),(.48,1.27,.096),.132,'pogo',.025,frame,3,2)
        caption(p,label,(x-3.29-len(label)*1.01,cy,-31.974),2.87,'edge' if sw2 else 'ink','b')
    for i in range(17):
        xx=x+4.92+i*(5.31 if sw2 else 5.25)
        form(p,'Air channel',(xx,bottom+11,-21.89),(3.17,15.96,1.27),.44,'cavity',.109,'b',4,2)
    for xx in (4,87.12 if sw2 else 69.98):
        screw(p,(xx,-20.02,-21.665),1.54)
def divide(p,obj):
    # Only the service panel moves. The segment to the right of the seam stays on the housing.
    fixed=register(bpy.data.objects.new('Fixed USB return',obj.data.copy()),p,(0,0,0))
    fixed.location=obj.location
    carve(p,obj,[slot(p,(-95.05,0,-31.33),(60,144,30),.66)])
    carve(p,fixed,[slot(p,(34.516,0,-31.33),(200,144,30),.66)])
def cover(p,w,bottom,top,far):
    if oled:
        W=w-1.88
        h=77.49;y0=bottom+.26
        # Two concentric arcs leave the cable exit open, as on the physical lid.
        def arc(r):return [(-W/2+r*cos(j*pi/64),r*sin(j*pi/64)) for j in range(33)]
        pts=arc(44.57)+[(-W/2,h),(W/2,h),(W/2,0)]
        outline(p,'Cable bay cover',(0,y0,far+1.02),pts,2.02,paint('Dock rear'),'b',.39,lambda x,y:(.5+x/W,y/h))
        outline(p,'Exit insert',(0,y0,far+1.02),arc(28.05)+[(-W/2,0)],2.02,'white','b',.34)
        form(p,'Black intake',(0,top-12.55,far+6.52),(w-2.36,23.21,10.16),[8.34,8.34,.39,.39],'edge',.97,'b')
        for i in [-1,0,1]:
            screw(p,((w/2-9.3)*i,top-9.95,far+1.44),1.59)
    else:
        y0=bottom+18.92;h=top-y0
        cap=form(p,'Curved service panel',(0,y0+h/2,far+1.96),(w-.69,h,3.92),[28.95,28.95,.77,.77],'graphite',(.52,4.37),'b',19,9,paint('Dock rear'))
        divide(p,cap)
        form(p,'Cover split',(-65.26,y0+h/2-.72,far),(0.35,h-2.07,.145),.16,'edge',.068)
        form(p,'Cover split',(-65.26,bottom+9.36,far),(0.35,18.66,.145),.16,'edge',.068)
        form(p,'Release groove',(-93.47,y0+23.84,far+.74),(6.65,47.32,1.45),1.41,'rail',.65)
        shell=form(p,'Rear lower grille',(-24.03,bottom+9.48,far+1.73),(152.62,18.59,3.46),.6,'umber',.56,'b')
        holes=[slot(p,(-32.46-i*5.76,bottom+9.43,far+3.98),(2.3,10.14,8.72),1.084,'b') for i in range(5)]
        carve(p,shell,holes)
        divide(p,shell)
        form(p,'Grille backing',(-43.98,bottom+9.43,far+3.47),(33.1,13.76,.62),1.28,'cavity',.16,'b')
        form(p,'Rear grille surround',(76.41,bottom+2.08,far+4.65),(47.74,4.12,8.92),.65,'umber',.41,'b')
        form(p,'Rear grille',(76.16,bottom+11.57,far+5.35),(46.48,14.78,1.22),.55,'edge',.5,'b')
        for i in range(8):form(p,'Fin',(57.22+i*5.58,bottom+11.36,far+2.83),(2.38,14.86,5.19),.22,'rail',.18)
        caption(p,'HDMI',(40.02,bottom+6.3,far-.058),2.81,'rail','b')
def ventilation(p,y,w,z0):
    # Hole centres and foot positions, digitised from an underside view of the BEE dock.
    frame=form(p,'Perforated floor',(0,y-.429,z0),(w-.44,50.75,.973),[1.11,1.11,27.8,27.8],'umber',.255,'d',17,4)
    pits=[]
    for j,(first,last) in enumerate([(8,29),(4,29),(0,33),(0,33),(0,33),(0,33),(2,31),(2,31)]):
        for i in range(first,last+1):
            x=(i-16.5)*5.566
            z=z0+(j-3.5)*5.573
            if (i,j) in [(10,7),(23,7),(18,0)]:
                screw(p,(x,y-.951,z),1.19,'d')
            else:pits.append(lathe(p,'Vent cutter',(x,y-.31,z),[(1.78,-1.27),(1.78,1.27)],None,'d',16))
    carve(p,frame,pits)
    form(p,'Intake baffle',(0,y-.029,z0),(w-2.19,49.02,.119),[.89,.89,26.7,26.7],'edge',.054,'d')
    for d in [-1,1]:
        for x,z in [(d*79.61,z0-15.31),(d*89.71,z0+18.36)]:
            rail(p,'Rubber ring',(x,y-.943,z),5.24,.295,'rail','d',.123)
            rail(p,'Elastomer foot',(x,-56.77,z),4.104,1.45,'rubber','d',.315)
def round_bays(p):
    # Round the depth of each rear corner to match the perforated sole.
    # Bisect material domains first, keeping all shared seams aligned around the arc.
    import bmesh
    radius=27.6
    for obj in list(p.children):
        if obj.type!='MESH' or obj.name.split('.')[0] in ['Perforated floor','Rubber ring','Elastomer foot','Intake baffle']:continue
        globaloffset=obj.location*1000
        data=obj.data
        xx=[v.co.x*1000+globaloffset.x for v in data.vertices]
        zz=[v.co.y*1000+globaloffset.y for v in data.vertices]
        if max(zz)<9.35 or max(max(xx),-min(xx))<72.9:continue
        bm=bmesh.new();bm.from_mesh(data)
        for axis,range_values,values in [(0,[s*(72.94+radius*i/13) for s in [-1,1] for i in range(13)],xx),(1,[9.35+radius*i/13 for i in range(13)],zz)]:
            for pos in range_values:
                if min(values)+.021>=pos or max(values)-.021<=pos:continue
                n=Vector((1,0,0) if axis==0 else (0,1,0))
                bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-8,plane_co=n*((pos-globaloffset[axis])*.001),plane_no=n)
        for v in bm.verts:
            x=v.co.x*1000+globaloffset.x
            depth=v.co.y*1000+globaloffset.y
            a=max(0,abs(x)-72.9);b=max(0,depth-9.35)
            if not a*b:continue
            arcx=a*sqrt(max(0,1-.5*(b/radius)**2))
            arcz=b*sqrt(max(0,1-.5*(a/radius)**2))
            v.co.x+=(arcx-a)*(.001 if x>0 else -.001)
            v.co.y+=(arcz-b)*.001
        bm.normal_update()
        for f in bm.faces:
            if abs(f.normal.y)>.71:f.smooth=True
        bm.to_mesh(data);bm.free()
def build_dock():
    w=175 if oled else 201
    h=104 if oled else 115
    floor=-32.88 if oled else -35.03
    pos=-51.46-floor if oled else -58.61-floor
    p=node('Dock',at=(0,pos,-100),part='dock',docked='0,0,0.1')
    far=-36.57 if oled else -36.95
    near=14.13 if oled else 14.25
    shell='white' if oled else 'graphite'
    bottom=-h/2+(1.97 if oled else 2.903);top=h/2
    if sw2:ventilation(p,bottom,w,(near+far)/2)
    frontheight=top-bottom-(0 if oled else 18.91)
    # Assembly slot is open from above and both sides. Empty clearance is 15.8 mm.
    base=form(p,'Cradle',(0,(bottom+floor)/2,1.32),(w-.64,floor-bottom,19.18),.88,shell if oled else 'umber',.78)
    form(p,'Docking surface',(0,floor-.17,0),(w-1.26,.54,15.36),.27,'rail',.17)
    form(p,'Front support',(0,(top+floor)/2,9.68),(w-.58,top-floor,3.62),[8.92,8.92,.7,.7] if oled else [28.68,28.68,.69,.69],shell,.44)
    form(p,'Outer fascia',(0,top-frontheight/2,near-1.33),(w-.43,frontheight,2.66),[8.54,8.54,.65,.65] if oled else [28.93,28.93,.61,.61],shell,(.22,.47),'f',21,6,paint('Dock face'))
    if sw2:
        form(p,'Lower fascia',(0,bottom+9.47,near-.63),(w-.51,18.86,1.26),.56,'umber',.23,'f',10,4,paint('Dock band'))
    # The back support carries the side USB sockets.
    wall=form(p,'Charger block',(0,(bottom+top)/2,-14.59),(w,top-bottom,13.29),[8.84,8.84,1.05,1.05] if oled else [28.92,28.92,1.26,1.26],shell,.82)
    cut=[]
    for y in [-21.7,1.39]:
        cut.append(slot(p,(-w/2,y,-14.98),(5.91,14.26,4),.56,'l'))
        port(p,(-w/2+.81,y,-14.98),spun('l',pi/2),True)
    carve(p,wall,cut)
    for i in [-1,1]:
        x=i*(w*.457 if oled else w*.434)
        form(p,'Screen guide',(x,5.35,7.65),(2.68,46.3,.59),.84,'rubber',.22)
        form(p,'Back guide',(x,5.35,-7.66),(2.68,46.3,.59),.84,'rubber',.22)
        for z in ([near-7,far+13] if oled else []):
            rail(p,'Elastomer foot',(i*(w*.433),-h*.5+1.15,z),4.23,2.29,'rubber','d',.32)
            screw(p,(i*(w*.365),bottom,z),1.28,'d',True)
    form(p,'Dock connector carrier',(0,floor-.42,-.3),(35.44,1.16,9.35),.51,'edge',.26)
    form(p,'Type C shell',(0,floor+.63,-.3),(8.36,2.68,1.16),1.32,'steel',.19,'t')
    form(p,'Type C tip',(0,floor+1.19,-.3),(7.83,2.28,.115),1.06,'cavity',.036,'t')
    for j in range(12):form(p,'Contact spring',((j-5.5)*.472,floor+1.27,-.82),(.18,.079,.47),.037,'pogo',.023,'f',3,1)
    form(p,'Dock LED',(-w*.49,bottom+8.96,near-.018),(2.07,1.39,.065),.24,'silver',.069)
    bay(p,w,bottom,top,far)
    cover(p,w,bottom,top,far)
    if sw2:round_bays(p)
    lid=node('Cable cover',p,cover=True)
    portable={'Cable bay cover','Exit insert','Curved service panel','Rear lower grille','Mark HDMI','Grille backing'}
    for obj in list(p.children):
        if obj.name.split('.')[0] in portable:obj.parent=lid
    return p
