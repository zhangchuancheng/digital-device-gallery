import bpy,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from markings import *
def rog(n):
    b=BOARDS[n];out=b.path/'textures'
    back=read(b,'back');top=read(b,'top');white=n==6
    if n==5:
        panel=quad(152,1026,2238,1510)
        name=quad(919,863,1488,919)
        bar=quad(161,897,2234,964)
        port=[(430,1067),(685,1136),(659,1195),(406,1118)]
        logo=[(1601,1444),(1679,1460),(1680,1524),(1606,1503)]
    if n==8:
        panel=quad(315,1009,2082,1604)
        name=quad(983,856,1412,914)
        bar=quad(305,822,2094,884)
        port=quad(534,1251,1025,1303)
        logo=quad(1973,824,2080,887)
    if n==6:
        panel=quad(144,1005,2256,1268)
        plate=rectified(back,quad(781,803,1623,933),1878,302)
        # Keep the manufacturer's generic plate; do not create owner's identifiers.
        save(dye('b4b4b4',(plate.min(axis=2)-.704)*4.12,'fcfefe'),out/'Data.png')
        logo=quad(2020,864,2134,938)
        info=rectified(top,quad(1784,988,1814,1306),126,1052)
        save(info,out/'Functions.png')
    if n in (5,8):
        title=rectified(back,name,1040,106)
        save(dye('41413e',(.098-title.max(axis=2))*13,'030303'),out/'Emboss.png')
        src=rectified(top,bar,3628,125)
        glow=normal((src.max(axis=2)-.309)*2.19)
        if n==8:
            glow[:,3069:3344]=0
        save(dye('19191f',glow,'7f7a78'),out/'Optic.png')
        save(src*glow[:,:,None],out/'OpticLED.png')
        rear=rectified(read(b,'edge' if n==5 else 'rear'),port,956,146)
        low=rear.mean(axis=2)
        save(dye('484845',(blur(low,27)-low)*11,'101010'),out/'RearMark.png')
    # The manufacturer-provided triangular name field is extracted separately
    # from the textured surface, to keep distinct material and normal response.
    raw=rectified(back,panel,3720,465 if white else 1260 if n==8 else 918)
    l=raw.mean(axis=2)
    if white:
        artwork=dye('babbbc',(.81-l)*3.17,'858589')
    else:
        artwork=dye('41413f',(.123-l)*7.7,'0e0e0e')
        width=1198 if n==8 else 1076
        plaque=raw[:,:width]
        save(normal(plaque*1.08),out/'Data.png')
        # The insert is black under the laser-etched mark, not a reflected photograph.
        artwork[:,:width]=dye(artwork[:,:width],(l[:,:width]-.169)*2.14,'d2d0cf')
    save(artwork,out/'Fluting.png')
    badge=rectified(read(b,'edge') if n==5 else top,logo,528,401)
    m=badge[:,:,0]
    if white:
        a=normal((.81-badge[:,:,1])*1.74)
    elif n==8:a=normal((m-.262)*1.75)
    else:a=normal((m-.412)*4.5)
    save(dye('f1f0ee' if white else 'dd1012' if n==8 else '464748',a,'e25221' if white else '19191f' if n==8 else 'ababaa'),out/'Eye.png')
    if white:save(dye('000000',a,'ff6411'),out/'EyeLED.png')
def ghost():
    b=BOARDS[7];out=b.path/'textures'
    rear=read(b,'back');edge=read(b,'edge')
    def r(x,y,w,h,wt,ht):
        return rectified(rear,quad(x,y,w,h),wt,ht)
    panel=r(391,312,1054,498,2272,608)
    mask=normal((.581-panel[:,:,1])*4.59)
    save(dye('2bc4a6',mask,'0f2321'),out/'Cyborg.png')
    logo=r(472,516,976,588,1671,225)
    info=r(571,638,863,706,1304,274)
    for name,stamp in [('Partners',logo),('Data',info)]:
        save(dye(b.main,(.63-stamp.mean(axis=2))*2.37,'1d2020'),out/(name+'.png'))
    strip=rectified(edge,[(x/.76+166,y/.76+357) for x,y in [(266,273),(457,256),(457,294),(269,310)]],1327,258)
    save(dye(b.main,(.69-strip.mean(axis=2))*2.32,'111517'),out/'Ghost.png')
    text=rectified(read(b,'top'),quad(1495,318,1545,341),520,236)
    save(dye(b.main,(.21-text.mean(axis=2))*6.28,'172c28'),out/'EV63.png')
    # The same front lettering is stencilled on the side extrusion.
if __name__=='__main__':
    for k in sys.argv[sys.argv.index('--')+1:]:
        if k=='7':ghost()
        else:rog(int(k))
