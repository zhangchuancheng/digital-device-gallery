import bpy,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from legends import *
def dye(tone,mask,paint):
    alpha=normal(mask)[:,:,None]
    return (hsv(tone) if isinstance(tone,str) else tone)*(1-alpha)+hsv(paint)*alpha
def eva():
    b=BOARDS[3]
    out=b.path/'textures'
    import subprocess
    subprocess.run(['node',str(Path(__file__).with_name('edge-3.cjs')),str(WORK)],check=True)
    a=transfer.read_raster(WORK/'side3.png')[:,:,0]
    save(dye('27262c',a,'d7d6d8'),out/'TestType.png')
    pad=transfer.read_raster(WORK/'pads3.png')[:,:,0]
    y,x=np.mgrid[:pad.shape[0],:pad.shape[1]]
    grip=np.exp(-((np.sin(x*.216+y*.259)+np.sin(x*.226-y*.259))/1.06)**2)
    rubber=hsv('202125')+(.039*grip)[:,:,None]
    save(dye(rubber,pad,'0d0e11'),out/'Footprint.png')
    src=read(b,'plate')
    a=rectified(src,[(196,725),(645,561),(742,836),(292,995)],1050,644)
    bmark=normal((a[:,:,1]-.344)*2.461)
    save(dye('563f91',bmark,'f1eee8'),out/'Serial.png')
    a=rectified(src,[(64,334),(586,146),(692,471),(173,661)],1024,600)
    f=a.mean(axis=2)
    # Radially fading contour rings stop at the unobserved middle portion.
    # The photographed artwork is only cropped to the visible part.
    y,x=np.mgrid[:f.shape[0],:f.shape[1]]
    fade=normal(np.minimum.reduce([x*.029,y*.023,(1024-x)*.013,(600-y)*.024]))
    relief=normal((blur(f,39)-blur(f,3)-.0026)*60.)*fade
    save(dye('342f3c',relief,'14131c'),out/'Unit01.png')
    mask=transfer.read_raster(WORK/'edge3.png')[:,:,0]
    mask[18:218,1436:1636]=rectified(np.repeat(bmark[:,:,None],3,axis=2),quad(388,280,664,556),200,200)[:,:,0]
    y,x=np.mgrid[:236,:3072]
    light=np.exp(-((y-151)/73.)**2)*normal(np.minimum(x,3072-x)/158.)
    ribbon=np.zeros_like(mask)
    for j in range(10):
        ribbon+=np.exp(-((y-129-np.sin((x-148)/64.8+j*.279)*81.8)/1.52)**2)
    led=light*(1.-.82*normal(ribbon))
    unlit=hsv('130b37')+light[:,:,None]*hsv('392767')*.67
    save(dye(unlit,mask,'efeeff'),out/'Lens.png')
    glow=hsv('25117c')+led[:,:,None]*hsv('c587fc')*.79
    save(dye(glow,mask,'ecebff'),out/'LensIllumination.png')
    # Narrow, dark returns and interrupted highlights at the sliding catches.
    y,x=np.mgrid[:99,:3072]
    edge=np.exp(-((y-57)/15.3)**2)
    catches=(np.abs((x+165)%475-238)<43)&((y<19)|(y>83))
    glints=.7+.26*np.cos((x-1544)/110.)**2
    dye_layer=hsv('0d0820')+edge[:,:,None]*hsv('161348')*.61
    save(dye(dye_layer,catches*.72,'4e4294'),out/'Prism.png')
    save(hsv('182a9d')*((.16+.84*edge)*glints)[:,:,None],out/'PrismLight.png')

def centauri(n):
    if n in (0,1,2):
        import subprocess
        subprocess.run(['node',str(Path(__file__).with_name(f'edge-{n}.cjs'))],check=True)
        return
    b=BOARDS[n];out=b.path/'textures'
    rear=read(b,'back')
    if n==2:
        src=rectified(rear,quad(1304,130,1712,236),2292,595)
        decal=dye(b.main,(src[:,:,1]-.271)*2.1,'f1dabb')
        save(dye(decal,(.555-src[:,:,0])*3.7,'221217'),out/'Signature.png')
        edge=read(b,'edge')
        part=rectified(edge,quad(1472,150,1690,190),782,146)
        save(dye(b.main,(part[:,:,1]-.29)*2.15,'fef8eb'),out/'Partner.png')
        a=rectified(read(b,'top'),quad(483,664,520,997),130,1031)
        save(dye(b.main,(a.min(axis=2)-.27)*2.42,'f9ddcf'),out/'Sidewall.png')
        return
    if n==0:
        screen=rectified(read(b,'screen'),quad(382,262,1062,876),984,894)
        panel=rectified(rear,quad(365,458,1232,596),2466,412)
        emblem=rectified(rear,quad(770,630,830,680),325,282)
        script=rectified(rear,quad(724,318,896,349),839,150)
        side=rectified(read(b,'top'),quad(232,808,253,970),138,1032)
        save(dye(b.main,(.738-side.mean(axis=2))*3.72,'474658'),out/'Sidewall.png')
        save(dye(b.main,(.869-panel.mean(axis=2))*5.21,'383a4a'),out/'Panel.png')
        save(dye(b.main,(.865-emblem.mean(axis=2))*3.33,'555565'),out/'Insignia.png')
        save(dye('bdc2cd',(.72-script.mean(axis=2))*5.2,'343237'),out/'Signature.png')
        edge=rectified(read(b,'top'),quad(1191,1014,1309,1031),950,127)
        save(dye(b.main,(.562-edge.mean(axis=2))*4.31,'2b2d35'),out/'Partner.png')
    else:
        screen=rectified(read(b,'screen'),quad(464,842,806,1151),984,894)
        panel=rectified(rear,[(256,190),(939,190),(931,274),(268,274)],2466,412)
        emblem=rectified(rear,quad(845,667,902,721),325,282)
        script=rectified(read(b,'detail'),quad(654,41,1110,118),839,150)
        side=rectified(read(b,'angle'),[(65,486),(75,482),(112,562),(101,568)],138,1032)
        save(dye(b.main,(side.min(axis=2)-.654)*4.74,'fff0fe'),out/'Sidewall.png')
        # Replace the small overview's engraving with the corresponding detail photograph.
        pc=rectified(rear,quad(613,436,1136,617),1426,391)
        panel[:391,519:1945]=pc
        pc=rectified(rear,quad(115,410,537,722),475,391)
        panel[:391,11:486]=pc
        save(dye(b.main,(.574-panel.mean(axis=2))*4.24,'572440'),out/'Panel.png')
        save(dye(b.main,(.543-emblem.mean(axis=2))*5.4,'71324c'),out/'Insignia.png')
        save(dye('bdc2cd',(.575-script.mean(axis=2))*6.1,'343237'),out/'Signature.png')
        edge=rectified(read(b,'angle'),[(682,432),(758,411),(759,423),(682,441)],950,127)
        save(dye(b.main,(edge.min(axis=2)-.733)*5.84,'fff4f3'),out/'Partner.png')
    # Suppress unwanted reflections in the black bezel while retaining the printed name.
    screen[:49]=hsv('0c0d0e')
    screen[:707,:62]=hsv('0c0d0e')
    screen[:707,-62:]=hsv('0c0d0e')
    screen[755:]=dye('0c0d0e',(screen[755:].min(axis=2)-.5)*3.4,'d6d7dd')
    save(screen,out/'Screen.png')

def drg():
    b=BOARDS[4];out=b.path/'textures'
    back=read(b,'back')
    art=rectified(back,[(221,377),(497,258),(564,330),(288,446)],1621,466)
    intensity=art.mean(axis=2)
    mask=(blur(intensity,24)-intensity-.009)*15
    mask[:33]=0;mask[-36:]=0
    mask[:,-192:]=0
    save(dye(b.main,mask,'495c6d'),out/'Dora.png')
    case=rectified(read(b,'case'),[(x*1080/646,y*1396/834) for x,y in [(267,455),(370,510),(365,539),(261,481)]],908,202)
    c=(.404-case.mean(axis=2))*4.8;c[159:]=0
    save(dye(b.main,c,'0b1423'),out/'DragonRanger.png')
    strip=rectified(read(b,'strip'),quad(31,486,290,501),2185,125)
    save(dye('d5f4ff',(.944-strip[:,:,0])*4.11,'3876b3'),out/'Box.png')
    plate=rectified(back,[(139,629),(184,610),(199,627),(153,645)],483,188)
    save(dye('768ca1',(plate.mean(axis=2)-.616)*6.3,'e7fafd'),out/'Plate.png')

if __name__=='__main__':
    for i in sys.argv[sys.argv.index('--')+1:]:
        n=int(i)
        if n<3:centauri(n)
        if n==3:eva()
        if n==4:drg()
