"""Reconstruct the ink layers in the material domain. Input is a scale reference,
not a plane attached to the product. Each plate has colour, roughness and metal."""
from toolkit import *
import numpy as np

def read(stem):
    image=bpy.data.images.load(str(refs/(stem+('.webp' if stem=='sz3' else '.jpg'))))
    w,h=image.size
    data=np.empty(h*w*4,dtype=np.float32)
    image.pixels.foreach_get(data)
    body=data.reshape(h,w,4)[::-1,:,:3]
    bpy.data.images.remove(image)
    return 255*body
def write(stem,rgb):
    h,w=rgb.shape[:2]
    image=bpy.data.images.new(stem,w,h,alpha=False)
    image.colorspace_settings.name='Non-Color'
    rgba=np.ones((h,w,4),dtype='f')
    rgba[:,:,:3]=np.clip(rgb[::-1]/255,0,1)
    image.pixels.foreach_set(rgba.reshape(-1))
    image.filepath_raw=str(art/(stem+'.png'))
    image.file_format='PNG'
    image.save()
    bpy.data.images.remove(image)
def rectify(img,corners,w,h):
    # Flat studio plate photographed close to normal incidence, bilinear corner fit.
    y,x=np.indices((h,w),dtype='f');x=x/(w-1);y=y/(h-1)
    vals=[]
    for tl,tr,br,bl in zip(*corners):
        vals.append((tl*(1-x)+tr*x)*(1-y)+(bl*(1-x)+br*x)*y)
    u,v=vals
    i=u.astype('i');j=v.astype('i');a=(u-i)[:,:,None];b=(v-j)[:,:,None]
    return ((1-b)*((1-a)*img[j,i]+a*img[j,i+1])+b*((1-a)*img[j+1,i]+a*img[j+1,i+1])).astype('f')
def sat(s):return np.clip(s,0,1)
class Film:
    def __init__(self,plate,box,base):
        left,top,right,bottom=box
        self.Y,self.X=np.mgrid[top:bottom,left:right]
        self.r,self.g,self.b=plate[top:bottom,left:right].transpose(2,0,1)
        self.c=np.zeros((*self.r.shape,3),dtype='f')
        self.s=np.zeros_like(self.c)
        self.ink(self.X==self.X,*base)
    def box(self,left,top,right,bottom):
        return (self.Y>=top)&(self.Y<bottom)&(self.X>=left)&(self.X<right)
    def circle(self,x,y,r):
        return ((self.X-x)**2+(self.Y-y)**2<r*r)
    def ink(self,a,c,r,m):
        amt=sat(a).astype('f')[:,:,None]
        color=[int(c[i:i+2],16) for i in (0,2,4)]
        self.c+=(color-self.c)*amt
        self.s+=([255,round(r*255),round(m*255)]-self.s)*amt
    def finish(self,name,grain=0):
        if grain:
            rng=np.random.default_rng(123)
            self.c+=rng.standard_normal((*self.r.shape,1))*grain
        write(name,self.c)
        write(name+'-ORM',self.s)

def oled_inks():
    for l in [True,False]:
        side='L' if l else 'R'
        # Register the high-resolution print to the control centres of tu3.
        if l:
            uv=[(390,214),(354,248),(426,248),(390,282),(415,334),(455,441),(402,404),(334,325),(455,188)]
            ref=[(208,108),(132,173),(284,173),(209,238),(263,342),(353,550),(237,480),(86,324),(343,61)]
            dx,dy,x0=625,220,310
        else:
            uv=[(765,148),(785,299),(785,334),(765,355),(800,405),(744,440),(744,149),(867,357),(851,197)]
            ref=[(125,69),(164,345),(162,412),(121,451),(192,546),(74,616),(85,68),(332,449),(301,158)]
            dx,dy,x0=665,140,740
        fit=np.linalg.lstsq(np.c_[np.array(uv),np.ones(len(uv))],np.array(ref),rcond=None)[0]
        corners=np.array([[x0,6,1],[x0+150,6,1],[x0+150,463,1],[x0,463,1]])@fit/.68+[dx,dy]
        plate=read('print7' if l else 'print8')
        border=600
        src=rectify(np.pad(plate,((border,border),(0,0),(0,0)),mode='edge'),corners+[0,border],450,1371)
        f=Film(src,(0,0,450,1371),('eac987',.341,.36))
        f.X=f.X/3+x0;f.Y=f.Y/3+6
        if l:
            mask=f.box(330,163,457,446)&((f.Y<387)|(f.X>380)|f.circle(380,389,54))
            f.ink(mask*sat((f.g-f.r+35)/75)*sat((f.g-41)/33*sat((218-f.r)/40)),'327657',.51,.08)
        else:
            mask=f.box(743,116,871,446)&((f.Y<405)|(f.X<824)|f.circle(816,391,52))&~f.circle(810,248,37)&~f.circle(785,334,19)&~f.box(806,277,818,280)
            for x,y in [(774,121),(846,121),(810,155)]:
                mask &= ~f.circle(x,y,18)
            f.ink(mask*sat((63-f.r+f.b)/34)*sat((f.b-81)/53),'f4efea',.43,.037)
        f.finish('Joy '+side,5.16)
    back=read('tu4')
    for l in [True,False]:
        f=Film(back,(1033,91,1196,589) if l else (4,91,167,589),('eaeae8',.47,.04))
        mark=f.box(1098,451,1147,502) if l else f.box(53,452,101,503)
        text=f.box(1036,201,1092,552) if l else f.box(108,201,164,552)
        f.ink(mark*sat((f.r-f.b-5)/27),'c8a35a',.36,.41)
        f.ink(text*sat((230-f.g)/35),'b9b7b2',.43,.13)
        f.finish('Joy rear '+('L' if l else 'R'))
    f=Film(back,(167,91,1033,589),('383a3f',.47,.09))
    area=f.box(175,125,1025,554)&~f.box(577,523,624,556)
    f.ink(sat((48-f.g)/12)*area,'222329',.31,.19)
    f.ink(sat((f.g-71)/87)*f.box(531,356,672,504),'afb0b7',.4,.15)
    # Restore the unprinted strip around the hinge so the real gap gives the only shadow.
    f.ink(f.box(184,334,1016,347)|f.box(182,343,195,554)|f.box(1005,343,1018,554),'383a3f',.47,.09)
    f.finish('Ripple')
    plate=rectify(read('print10'),[(303,240),(1661,242),(1656,1030),(301,1028)],1358,790)
    f=Film(plate,(0,0,1358,790),('edece8',.46,.04))
    grad=252-17*f.Y/790-8*f.X/1358
    f.ink(sat((grad-f.g-2)/12)*f.circle(677,397,458),'d3d3d0',.28,.44)
    f.ink(sat((f.r-f.b-6)/59),'d4af66',.33,.44)
    f.finish('Dock face')
    back=read('ts2')
    f=Film(back,(249,206,775,440),('eaeae7',.47,.05))
    f.ink(sat((223-f.g)/36)*(f.box(459,270,565,311)|f.box(704,416,771,433)),'bbbcbf',.43,.17)
    f.ink(sat((f.r-f.b-6)/31)*(f.box(254,214,287,293)|f.box(731,214,769,294)),'cfac64',.35,.42)
    f.finish('Dock rear')

def blur(a):
    z=np.pad(a,1,mode='edge')
    return (a*4+(z[1:-1,:-2]+z[1:-1,2:]+z[2:,1:-1]+z[:-2,1:-1])*2+z[:-2,:-2]+z[2:,2:]+z[:-2,2:]+z[2:,:-2])/16
def lite_inks():
    if gold:
        # Fit the warm studio gradient only to the undecorated metal outside the crest.
        f=Film(read('hu1'),(3,83,1197,598),('e7c587',.368,.36))
        x=(f.X-600)/500;y=(f.Y-340)/200
        plain=f.box(127,138,1054,522)&~f.box(301,140,898,472)&~f.box(120,389,246,519)&~f.box(310,476,870,521)&~f.box(112,118,172,205)&~f.box(1008,129,1105,198)
        terms=[x*0+1,x,y,x*y,x*x,y*y,x**3,y*x*x,x*y*y]
        co=np.linalg.lstsq(np.array([t[plain] for t in terms]).T,f.g[plain],rcond=None)[0]
        gradient=sum(t*c for t,c in zip(terms,co))
        stamp=f.box(319,139,882,471)*sat((gradient-blur(f.g)-5.9)/35)
        f.ink(stamp,'b28f52',.35,.42)
        printarea=f.box(125,398,238,518)|f.box(331,474,865,520)
        f.ink(printarea*sat((62-(f.r-f.b))/50),'efede8',.45,.02)
        f.finish('Hylian crest',3.51)
        f=Film(read('hu2'),(3,83,1197,598),('e7c587',.368,.36))
        triangle=f.box(1067,454,1114,493)&(f.Y>=454+1.725*abs(f.X-1090.18))
        f.ink(triangle*sat((158-f.g)/30),'946d38',.37,.32)
        f.finish('Hyrule',4.29)
    else:
        f=Film(read('lu2'),(0,81,1200,600),('00b4b6',.46,.035))
        printarea=f.box(488,195,716,429)|f.box(329,471,867,521)
        f.ink(printarea*sat((f.r-5)/207),'d9eded',.4,.018)
        f.finish('Turquoise')
def second_inks():
    rear=read('su3')
    front=read('su2')
    for left in [True,False]:
        side='L' if left else 'R'
        f=Film(front,(4,86,158,593) if left else (1042,86,1196,593),('5a7e6d' if left else '77a88b',.39,.28))
        # Equilateral print edges are traced from su2. Retain the original distressed stamp below.
        X=f.X;Y=f.Y
        if left:
            dark=(Y<273+.557*(X-82)) | ((Y<273-.557*(X-82))) | ((Y>273+.557*abs(X-82))&(X>82)&(Y<365+.56*(X-82)))
            dark&=(Y<=410)
            f.ink(dark,'41584f',.44,.2)
            thin=(abs(X-82)<1.34)&(Y<272)
            for k,b in [(1,179),(-1,179),(1,89),(1,273),(-1,362)]:
                thin|=(abs(Y-b-.56*k*(X-82))<1.32)&(Y<b+50)&((X>82) if b==89 else True)
            f.ink(thin*dark,'658976',.37,.31)
            area=f.circle(91,509,42.7)|f.box(76,535,106,559)|((f.Y>=455+1.706*abs(X-91))&(f.Y<=511))
            f.ink(sat((99-blur(f.g))/31)*area,'343e39',.28,.34)
            f.ink(sat((f.r-f.b-3)/62)*area,'e3be70',.31,.48)
        else:
            X=1118-X
            dark=((Y>284-.553*abs(X))&(Y<366+.553*abs(X)))|((Y>366+.553*abs(X))&(Y<464-.553*abs(X))&(X>0))|((Y>464-.553*abs(X))&(Y<464+.553*abs(X))&(X<0))
            f.ink(dark,'4c745f',.41,.18)
            thin=(abs(X)<1.24)&(Y>284)&(Y<386)
            for k,b in [(1,284),(1,366),(-1,366)]:
                thin|=(abs(Y-b-.553*k*X)<1.38)&(Y>266)
            f.ink(thin*dark,'85ba9c',.37,.27)
        f.finish('Joy '+side,3.12)
        f=Film(rear,(1042,86,1196,593) if left else (4,86,158,593),('5c836e' if left else '77a389',.4,.28))
        if left:
            f.ink(sat((98-blur(f.g))/27)*f.box(1052,238,1082,321),'263d31',.35,.24)
            f.ink(.19*sat((95-blur(f.g))/24)*f.box(1055,323,1076,482),'334e41',.38,.26)
        else:
            f.ink(sat((143-blur(f.g))/40)*(f.box(115,238,143,507)|f.box(57,466,99,514)),'446351',.34,.32)
        f.finish('Joy rear '+side,2.72)
    f=Film(rear,(159,86,1041,593),('383a40',.45,.09))
    stamp=f.box(710,118,1030,566)
    f.ink(stamp*sat((47-f.g)/21)*(f.Y<477+1.732*(f.X-715)),'111115',.32,.24)
    f.ink(stamp*sat((f.r-f.b-3)/51),'ba934b',.38,.43)
    f.ink(f.box(500,249,698,431)*sat((f.g-68)/56),'8a8e93',.41,.2)
    f.finish('Anniversary')
    dock=read('su6')
    f=Film(dock,(110,114,1090,571),('36383c',.43,.14))
    gradient=87-(f.Y-114)*.119
    f.ink(sat((gradient-f.g-5)/24),'111214',.36,.21)
    f.ink(sat((f.r-f.b-5)/73),'d3af65',.32,.46)
    f.finish('Dock face')
    f=Film(dock,(110,571,1090,664),('65533d',.46,.25))
    f.ink(sat((65-f.g)/17)*(f.box(555,580,643,656)|f.box(126,601,169,635)),'382f26',.36,.27)
    f.finish('Dock band')
    f=Film(read('su7'),(108,114,1092,572),('323338',.45,.13))
    f.ink(sat((40-f.g)/20)*f.box(120,296,771,572),'101114',.3,.34)
    f.finish('Dock rear')
    f=Film(read('su8'),(742,113,1030,620),('766344',.44,.23))
    heart=f.box(783,363,988,420)
    # su8 casts a shadow on the first hearts. Align the adjacent repeat after
    # checking the complete count and pitch against the Japanese photo sz3.
    shade=f.g.copy()
    shade[:,41:67]=shade[:,67:93]
    pixel=f.box(838,448,931,526)
    f.ink(sat((62-shade)/19)*heart+sat((59-f.g)/24)*pixel,'3e3123',.41,.23)
    f.ink(sat((f.g-95)/65)*pixel,'dbcaa6',.39,.22)
    f.finish('Inside print')
    stamp=rectify(read('sz3'),[(180,296),(527,401),(527,532),(180,448)],499,163)
    f=Film(stamp,(0,0,499,163),('766344',.44,.23))
    ground=f.g
    for i in range(13):ground=blur(ground)
    f.ink(sat((ground-f.g-1.2)/7)*(~f.circle(22,128,19)),'483a2b',.42,.28)
    # Embed the stamp on the complete moulding instead of a separate label.
    wall=Film(np.zeros((734,1302,3),dtype='f'),(0,0,1302,734),('766344',.44,.23))
    wall.c[338:501,114:613]=f.c
    wall.s[338:501,114:613]=f.s
    wall.finish('Dock imprint')

def bake():
    art.mkdir(exist_ok=True,parents=True)
    # Fine-scale injection mould and elastomer relief. Pitches are visual approximations.
    height=np.random.default_rng(92).normal(0,1,(512,512)).astype('f')
    g=blur(height)*.64+height*.36
    du,dv=np.gradient(g)
    vec=np.stack((-dv,-du,np.ones_like(du)),axis=2)
    write('Microfinish',127.5+127.5*vec/np.linalg.norm(vec,axis=2)[:,:,None])
    if oled:
        write('Display',read('tu1')[127:553,220:980])
        oled_inks()
    elif sw2:
        write('Display',read('su2')[125:554,217:983])
        second_inks()
    else:
        write('Display',read('hu2' if gold else 'lu1')[147:534,255:945])
        lite_inks()
