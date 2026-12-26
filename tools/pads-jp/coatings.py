"""Colour-managed registration of actual manufacturer plates. Artwork is separated
from product photography, then transferred to a measured curved 3D surface."""
from formwork import *
from coating import Film,blur,write,sat

def read(stem):
    img=bpy.data.images.load(str(next(refs.glob(stem+'.*'))))
    w,h=img.size
    arr=np.empty(h*w*4,dtype='f')
    img.pixels.foreach_get(arr)
    rgba=arr.reshape(h,w,4)[::-1]
    bpy.data.images.remove(img)
    return rgba[:,:,:3]*255
def tile(name,height):
    du,dv=np.gradient(height)
    vec=np.stack((-dv,du,np.ones_like(du)),axis=2)
    write(name,127.5+127.5*vec/np.linalg.norm(vec,axis=2)[:,:,None])
def sampleplate(plate,u,v,scale=1):
    # Bilinear transfer. Empty border uses edge colour to tolerate antialiasing.
    h,w=plate.shape[:2]
    x=np.clip(u,0,w-1.001);y=np.clip(v,0,h-1.001)
    i=x.astype('i');j=y.astype('i')
    a=(x-i)[:,:,None].astype('f');b=(y-j)[:,:,None].astype('f')
    return ((1-b)*((1-a)*plate[j,i]+a*plate[j,i+1])+b*((1-a)*plate[j+1,i]+a*plate[j+1,i+1])).astype('f')
def start(name,scale,cx,cy,base,w=1360,h=920):
    y,x=np.indices((h,w),dtype='f')
    x=(x/(w-1)-.5)*W;y=(.5-y/(h-1))*H
    if isinstance(scale,(int,float)):scale=(scale,scale)
    u=cx+x*scale[0];v=cy-y*scale[1]
    raster=sampleplate(read(name),u,v) if name else np.zeros((h,w,3),dtype='f')
    f=Film(raster,(0,0,w,h),base)
    f.X,f.Y=x,y
    f.u,f.v=u,v
    return f
def trim(f,points,xshift=0):
    ar=np.array(points)
    return np.abs(f.X)-np.interp(f.Y,ar[::-1,1],ar[::-1,0])+xshift
def finish(f,name,height=None,grain=0):
    if height is None:height=0.
    rear=name=='Back'
    v,u=f.Y,f.X
    tex=np.random.default_rng(13).normal(0,1,u.shape).astype('f')
    micro=tex*.53+blur(tex)*.47
    if rear and sony:
        # Back mould includes fine PlayStation shape relief. Tangent-space version;
        # pattern pitch is visual and not suitable as a manufacturing specification.
        x=np.abs((u*1.47%1)-.5);y=(v*1.47)%1-.5
        code=(np.floor(u*1.47)+np.floor(v*1.47)*3)%4
        icon=np.select([code==0,code==1,code==2],[np.abs(np.hypot(x,y)-.285),np.abs(np.maximum(x,np.abs(y))-.265),np.abs(x-abs(y))+np.maximum(0,x-.28)*1.6],default=np.abs(np.maximum(x*.866+y*.5,-y)-.164))
        field=sat((abs(u)-26)/17)
        height=height+field*sat((.124-icon)/.09)*.387
    tile(name+'-N',height+micro*(.22 if rear else .13)*(1.-(.798 if astro or edge else .28)*((abs(u)<32)&(v>16.45))))
    f.finish(name,grain)
def bake_ps():
    from sense import swatches,border
    body,inner,key,mark,grip,bumper=swatches()
    matte=body,.435,.04
    front=start('yo0' if sku.endswith('gold') else 'yb0' if yotei else None,7.345,985.3,553.4,matte)
    back=start('yo4' if sku.endswith('gold') else 'yb4' if yotei else None,7.36,985.3,553.4,matte)
    f=front
    x,y=f.X,f.Y
    edge_band=trim(f,sample(border,.33))
    touch=(abs(x)<np.clip(24.58+(y-16.99)*.27,24.6,31.4))&(y>17.26)
    yoke=sat(.5-6*edge_band)*(~touch)
    f.ink(yoke,inner,.445,.11)
    f.ink(sat((.195-abs(edge_band))/.115)*(~touch),'202024',.57,.06)
    height=-sat((.39-abs(edge_band))/.3)*.72
    height_back=0.
    if edge:
        f.ink(yoke,'08080b',.135,.13)
        scaled_shape=(abs(x)<np.clip(22.45+(y-17.58)*.294,22.75,30.47))&(y>19.67)&(y<49.61)
        f.ink(touch,'26262a',.326,.107)
        # Repeat the diamond-staggered PS symbols seen in the front plate ed0.
        row=np.round((y-20.5)/1.979)
        col=(x-1.20*(row%2))/2.408
        u=np.abs(col-np.round(col))*2.408;v=y-20.5-row*1.979
        code=(np.round(col)+np.floor(row/2)*3+row%2*2)%4
        pattern=np.select([code==0,code==1,code==2],[np.abs(np.hypot(u,v)-.387),np.abs(np.maximum(u,np.abs(v))-.357),np.abs(u-abs(v))+np.maximum(0,u-.366)*1.9],default=np.abs(np.maximum(u*.866+v*.5,-v)-.238))
        pattern=sat((.154-pattern)/.123)
        f.ink(pattern*scaled_shape,'090a0c',.105,.264)
        height+=pattern*scaled_shape*.173
        bdy=trim(back,sample([(0,23.79),(15.83,23.01),(26.46,22.15),(34,19.65),(40.15,14.7),(45.6,5.35),(51.69,-7.63),(59.34,-28.45),(63.21,-47.32),(63.89,-53.2)],.45))
        back.ink(sat(-bdy*3)*(y<23.8),'171820',.355,.16)
        back.ink(sat((1.31-abs(bdy))/.21)*(y<23.8),'0d0d10',.132,.26)
        f.ink((y<-12)*sat(edge_band*.04+1)*(edge_band<-.5),'15161c',.32,.11)
    elif chroma:
        pigments={'indigo':('4d37b9','4890e7','293891','6258d4'),'teal':('139996','7fd38b','137f78','00b7b5'),'pearl':('edeef8','fbeafa','d7e5eb','f6f4fc')}
        first,second,third,rim=pigments[sku.split('-')[-1]]
        top=(1-yoke)
        f.ink(top,first,.298,.47)
        f.ink(sat(1.23-(abs(x)/68)**1.43-abs(y-28)/61)*top,second,.284,.424)
        f.ink(sat((abs(x)-62)/18)*top,third,.274,.446)
        f.ink(sat((y-39)/12)*top,rim,.263,.43)
        back.ink(np.ones_like(x),third,.368,.39)
        back.ink(sat((y-4)/42)*sat((60-abs(x))/24),second,.324,.42)
        back.ink(sat((abs(x)-32)/32),first,.38,.42)
    elif astro:
        plate=start('ab5',4.454,590.42,392.11,matte)
        xcut=trim(f,sample([(70.86,31.84),(71.59,21.48),(70.61,13.16),(65.74,4.8),(61.1,-1.05),(59.1,-5.46),(58.16,-13.2),(58.36,-19.6),(61.72,-29.61),(66.82,-45.6),(69.18,-49.1),(75.3,-50.21)],.61))
        f.ink(sat((xcut+.034)*5.3)*sat((y+49.4)/1.61)*sat((31.51-y)/4.38),'073fbd',.186,.514)
        f.ink(sat((abs(x)-68.5)/11.31)*sat((xcut+.031)*5.3)*sat((y+49.4)/1.61)*sat((31.51-y)/4.38),'0045cd',.178,.51)
        # 2025 Joyful face only. Printed blue dots on the touch panel stay
        # visible as ink even with the electronic lights turned off.
        f.ink(touch,'161622',.199,.03)
        dots=(abs(x)<21.03)&(abs(y-36.18)<9.28)
        f.ink(sat((plate.b-plate.r-11)/53)*dots,'123386',.221,.082)
        f.ink(sat((plate.g-plate.r-22)/92)*dots,'18b1ee',.217,.097)
        # The stock 2024 controller has open eyes on the back. For the 2025
        # release the eyes in this emblem are two upward arcs (retail macro).
        g=back
        logo=sampleplate(read('ab4'),663+g.X*6.95,175.7-(g.Y-30.99)*6.73)
        g.ink(sat((147-logo[:,:,1])/49)*g.box(-7.77,23.08,7.35,39.43),'4f5e76',.476,.21)
        for pattern in [
                [(5.5,-7.56),(10.8,-7.56),(13.53,-4.2)],
                [(37.6,-3.82),(40.86,-6.37),(41.8,-5.31),(42.12,.41)],
                [(40.11,-15.52),(41.93,-13.65),(44.04,-13.58),(45.64,-9.2),(46.87,-9.2),(51.53,-18.82)],
                [(56.13,-28.6),(61.31,-44.46),(59.74,-46.31),(60.59,-49.01)],
                [(25.6,-11.74),(28.4,-11.53),(30.1,-11.15)],
                [(25.6,-13.34),(28.6,-13.05),(30.1,-12.67)]]:
            # Millimetre lines traced from the reference, baked as recessed grooves.
            ridge=np.ones_like(x)*1e3
            for (a,b),(u,v) in zip(pattern,pattern[1:]):
                t=sat(((abs(x)-a)*(u-a)+(y-b)*(v-b))/((u-a)**2+(v-b)**2))
                ridge=np.minimum(ridge,np.hypot(abs(x)-a-t*(u-a),y-b-t*(v-b)))
            height-=sat((.29-ridge)*6.3)*.96
            f.ink(sat((.153-ridge)*7.8),'a3a9b8',.533,.09)
    elif wilds:
        im=start('jp2',7.76,984.87,537.36,matte)
        keep=(((abs(x)>45.1)&(abs(x)<75.65)&(y<15.05)&(y>-45.66)&(edge_band>.415))|((x<-40.93)&(x>-68.06)&(y>22.11)&(y<45.76))|((abs(x)<28.09)&(y>19.08)&(y<46.68)&touch))
        keep&=~im.circle(49.68,10.62,6.07)&~im.circle(-49.68,34.2,5.72)&~im.circle(-61.4,22.42,6.48)
        f.ink((1-yoke),'aa0626',.302,.246)
        base=im.r
        for _ in range(17):base=blur(base)
        foliage=sat((abs(im.r-base)-3)/11.26)*keep
        f.ink(foliage*(im.r<base),'780621',.35,.27)
        f.ink(foliage*(im.r>=base),'cc2641',.343,.26)
        f.ink(sat((im.g-38)/96)*keep*sat((im.b-49)/66),'dde0e6',.299,.48)
        # Rear macro from a retail unit (mhx6). Match the USB and pinhole
        # baseline in mhx4, rectify the emblem tilt and discard all serial marks.
        rear_x,rear_y=back.X,back.Y
        tx=582.5+13.48*rear_x
        ty=348.1-13.68*(rear_y-28.85)-.0193*(tx-582.5)
        stamp=sampleplate(read('mhx6'),tx,ty)
        back.ink(np.ones_like(rear_x),'a60d25',.406,.104)
        back.ink(sat((stamp[:,:,1]-27.4)/124)*back.box(-24.1,21.49,24.25,36.33),'d3d3dc',.349,.39)
    elif yotei:
        gold=sku.endswith('gold')
        def foil(im):
            return sat((im.r-im.b-20)/53)*sat((im.g-im.b-13)/32) if gold else sat((173-im.g)/92)*sat((im.b-6)/12)
        touch=(abs(x)<31.95)&(y>16.4)
        dpad=(x<-36)&(np.abs(x+49.66)+abs(y-22.38)<17.94)
        keep=(y<46.8)|(abs(x)<32)
        for dx,dy in [(49.67,34.13),(49.67,10.6),(37.9,22.4),(61.38,22.4)]:keep&=~f.circle(dx,dy,5.56)
        keep&=~dpad
        keep&=~((abs(abs(x)-37.4)<2.06)&(abs(y-39.75)<3.88))
        weight=foil(f)*keep*np.maximum(sat(edge_band*10),touch)
        f.ink(weight,mark,.325 if gold else .49,.49 if gold else .05)
        front_shade=f.g*.83+f.b*.17
        def cuts(field,l):
            local=field.copy()
            for _ in range(11):local=blur(local)
            return sat((local-field-3)/26)*l
        cut=cuts(front_shade,(1-sat(weight*2.9))*keep*np.maximum(sat(edge_band*3),touch)*(front_shade>121))
        height+=-.95*cut
        f.ink(cut,'c1af9f',.47,.05)
        g=back
        x,y=g.X,g.Y
        frame=(abs(x)<23.6)&(y>24.8)&(y<40.2)
        tone=sat((g.r-g.b-15)/38)
        g.ink(sat((189-g.g)/(27 if gold else 113))*frame,'969897' if gold else '313230',.367,.28 if gold else .05)
        if gold:g.ink(tone*g.circle(0,34.1,3.3),mark,.31,.57)
        cut=cuts(g.g,((abs(x)<35)&(y<3)&(y>-14)&(abs(y)>.85)|(x>7)&(x<35)&(y>30)&(y<47)&~frame))
        g.ink(cut,'bbac9a',.5,.03)
        height_back=-1.1*cut
        seal=(((x+68.5)+(y+46.7)*.5)**2/8.32**2+(y+49.6)**2/8.74**2<1)|( ((x-68.5)-(y+46.7)*.5)**2/8.32**2+(y+49.6)**2/8.74**2<1)
        g.ink(seal,inner,.415,.16)
        g.ink(sat((g.r-g.g-9)/53)*seal*(x<0),'ad241c',.42,.17)
    if not (edge or yotei):
        bx,by=back.X,back.Y
        heel=(((abs(bx)-68.56)-(by+46.7)*.51)**2/8.42**2+(by+49.6)**2/8.78**2)
        back.ink(sat((1.004-heel)*14),inner,.414,.11)
    finish(f,'Face',height,.78 if yotei or chroma else 0.)
    finish(back,'Back',height_back,.47 if chroma else 0.)
def bake():
    art.mkdir(exist_ok=True,parents=True)
    h=np.random.default_rng(21).normal(0,1,(512,512)).astype('f')
    y,x=np.indices(h.shape,dtype='f')
    radial=np.hypot(y-256,x-256)/256
    distance=(np.abs((x*.09)%1-.5)+np.abs((y*.09)%1-.5))
    emboss=sat((.164-abs(distance-.54))/.122)*1.43*sat((radial-.54)*13)
    tile('Microfinish',h*.27+blur(h)*.58+emboss)
    if sony:bake_ps()
    else:
        from pro import bake_ns
        bake_ns()
