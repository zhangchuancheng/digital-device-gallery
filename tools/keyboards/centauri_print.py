"""CENTAURI print and light transfer. All islands share the physical keyboard
map, with separate positive ink and optical density. No display font is needed."""
from bake import *
import transfer,json,math
from dataclasses import replace

# Reflected crown, longer optical path in skirt, transmitted light, face density,
# IOR transmission factor, internal pitch. RGB data are unlit sRGB codes.
FINISH={
    0:{
        'mist': ('849aa9','c6e3f2','c8f2ff',.713,.789,'9db8c7'),
        'ice':  ('169abb','0bb7d8','61e8ff',.697,.733,'2a96ab'),
        'zero': ('117e9e','009ec7','4cdfff',.758,.69,'177f9c'),
        'bar':  ('798f9d','c7dde9','e2f6ff',.872,.775,'c3d8e2')
    },
    1:{
        'sakura': ('c991a2','f696b0','fff0f6',.653,.783,'d693a7'),
        'rose':   ('c7849a','f592aa','ffeeee',.658,.738,'d689a4'),
        'petal':  ('bc9eaa','edcfda','fff4fb',.72,.852,'d6aabc'),
        'navy':   ('403885','363180','d7d5ff',.761,.614,'393888'),
        'bar08':  ('be9da7','f4d5de','ffedf4',.841,.836,'dcadbe')
    },
    2:{
        'scarlet':('8d0610','a40003','ff3306',.784,.898,'69060a'),
        'carbon': ('353336','232025','fff8fa',.786,.879,'211e21'),
        'alarm':  ('d77138','db7833','ffdfac',.814,.868,'ae5110'),
        'plug':   ('006733','00bb29','73ffa6',.774,.883,'006633'),
        'bar02':  ('c56123','d0670b','ffca75',.823,.65,'813407')
    }
}

def field(n,k):
    l=k.label
    if n==0:
        # The four arrow keys and F9-F12 are water clear, the four blue
        # function caps are F5-F8. Esc, Enter and the N2 key have stronger dye.
        if l=='Space':return 'bar'
        if l in ('Esc','Enter','Backspace'):return 'zero'
        if l in ('~','Tab','Shift','Ctrl','Alt','Win','Fn','Caps','Backslash','Ins','Del','F5','F6','F7','F8'):
            return 'ice'
        return 'mist'
    if n==1:
        if l=='Space':return 'bar08'
        if l in ('Esc','Enter'):return 'navy'
        if l in ('F5','F6','F7','F8','Ins','Del','Left','Right','Down','Up'):return 'rose'
        if k.row in (0,5) or l in ('~','Tab','Caps','Shift','Backslash','Backspace'):return 'petal'
        return 'sakura'
    if n==2:
        if l=='Esc':return 'plug'
        if l=='Space':return 'bar02'
        if l in ('Enter','Home','Del'):return 'alarm'
        if k.row==5 or l in ('Tab','Caps','Shift','Backspace','Backslash','Up'):return 'carbon'
        return 'scarlet'
    raise ValueError(k)

def coating(n,k,mask):
    kind=field(n,k)
    top,side,lit,density,_,post=FINISH[n][kind]
    tone=hsv(top)
    paper=hsv('fffefb' if n==0 else 'fffafa')
    W,H=mask.shape[1],mask.shape[0]
    y,x=np.mgrid[0:H,0:W].astype('f')
    u=(x+.5-9)/(W-18)
    v=(y+.5-9)/(H-18)
    # The edge of the diffusion layer ends before the polished crown fillet.
    # Units below are key pitches, so long modifiers keep the same border.
    dx=np.minimum(u,1-u)*k.w-.069
    dy=np.minimum(v,1-v)*k.h-.069
    edge=np.minimum(np.maximum(-dx,-dy),0)+np.hypot(np.minimum(dx,0),np.minimum(dy,0))
    pen=normal((.061-edge)*13.6)
    r=normal(.79+.19*pen+.022*(1-(u-.5)**2*4))
    r-=.089*np.exp(-((edge-.047)/.017)**2)
    op=.671+(density-.671)*pen
    # Vary optical depth across the dished surface, especially near the lower
    # key wall and the white tubular insert. Wide keycaps only have one lens
    # over the actuator and two over the stabilisers.
    u0=(u-.5)*k.w
    edgefade=np.exp(-((edge+.003)/.04)**2)
    r+=.067*edgefade-.066*(u-.46)**2
    core=np.exp(-((u0/.264)**2+((v-.537)/.266)**2))
    if k.w>=2:
        arm=2.744 if k.w>5 else .733
        core+=np.exp(-(((abs(u0)-arm)/.298)**2+((v-.56)/.271)**2))
    op+=.05*core+.128*edgefade
    r+=.053*core-.082*np.exp(-((edge-.061)/.062)**2)
    # Stronger diffusion at the south edge and behind the stabiliser clips.
    op+=.071*np.exp(-((v-.891)/.125)**2)
    # Keep the fine white positive mask opaque and leave it unlit around the
    # contour. A short occlusion footprint suggests the physical UV print.
    shadow=normal(np.roll(mask,(3,2),(0,1))-.41*mask)*.413
    if n==1:
        # Higher transmission through the clear rose plate. The pink original
        # shows dark corner shoulders and a nearly white south light pocket.
        r-=.089*np.exp(-((edge-.041)/.021)**2)
        op=normal(op-.058*np.exp(-((edge+.003)/.079)**2))
    if n==2:
        # A clear top land and more diffuse center can both be seen on
        # the same cap. The black frame clips the reflection of the cross.
        lip=np.exp(-((edge-.028)/.027)**2)
        r=normal(r-(.121 if kind!='carbon' else .18)*lip-.046*core)
        op=normal(op-.095*lip+.032*edgefade)
        # Longer paths under the knob of the central collar and the two
        # returns, visible through the dark-red top even on the unlit photo.
        r=normal(r-.182*core-.092*np.exp(-((v-.86)/.12)**2))
        op=normal(op-.016*core+.046*pen)
        # Retain a translucent shoulder around the visible white cross and
        # a frosted band along the left-hand edge, per the matching close-ups.
        diffuse=np.exp(-((u*k.w-.079)/.087)**2-((v-.497)/.561)**4)
        # Match the unlit surface in day.webp and enter.webp. Shorter
        # than a full specular band, this soft contact shadow sits above
        # the four shoulders on the sleeve. The actual slider is below it.
        width=k.w*BOARDS[2].column-.87-(4.43 if k.label=='Space' else 5.318 if k.w<=1.25 else 5.79)
        depth=BOARDS[2].row-.75-(5.146 if k.label=='Space' else 4.702)
        px=np.abs((u-.5)*width)
        if k.w>=2:px=np.minimum(px,abs(px-(49.96 if k.w>5 else 11.91)))
        py=abs(v-.5)*depth
        def bore(length,half,rounding):
            dx=np.maximum(px,py)-length+rounding
            dy=np.minimum(px,py)-half+rounding
            dst=np.hypot(np.maximum(dx,0),np.maximum(dy,0))+np.minimum(np.maximum(dx,dy),0)
            return .5-.5*np.tanh((dst-rounding)/.351)
        sleeve=bore(2.961,1.394,.749)
        stem=bore(2.079,.667,.174)
        contact=sleeve-.734*stem
        frosted=normal((.046-edge)*18.7)
        r=normal(.475*r+.522+.028*core-.205*contact-.063*lip)
        # Veiling through frosted PC is strongest at oblique incidence near
        # the bevel, and weaker near the clear central post. Keep the
        # sharp edge of the plate from projecting through the top.
        diffuser=np.exp(-((v-.513)/.236)**4-(px/4.59)**4)
        op=normal(.991-.119*lip+.028*stem-.018*contact-.058*diffuser)
        if kind in ('plug','alarm'):op-=.011*diffuser
        shadow*=.637
    shade=tone*(r*(1-shadow))[:,:,None]
    if n==2:
        reenter=(diffuse*.122+.049*frosted)*(1-shadow)*(1-.52*contact)
        shade=normal(shade+reenter[:,:,None]*hsv('dfaeae' if kind=='scarlet' else 'dcd5d0'))
    if k.label=='Space':
        op=.922+.064*pen-.059*core
        if n==1:op=.838+.077*pen-.051*core
        if n==2:op=.971+.024*pen-.026*core
    fill=normal(shade+(paper-shade)*mask[:,:,None])
    coverage=normal(op+(1-op)*mask)
    hot=np.exp(-((v-.941)/.189)**2)*np.exp(-(((u-.5)*k.w)/.394)**4)
    if k.label=='Space':
        # The Rei close-up has two broad pools at 30 and 70 percent, and
        # one short southern light just below the switch, not a uniform glow.
        hot=np.exp(-((abs(u0)-1.246)/.477)**2-((v-.449)/.439)**2)
        hot+=.972*np.exp(-(u0/.39)**4-((v-.974)/.221)**2)
        if n==1:
            hot=.678*np.exp(-(u0/.405)**4-((v-.994)/.249)**2)
        hot*=1.-.36*normal(np.roll(mask,(1,2),(0,1))+.65*np.roll(mask,(-1,-2),(0,1)))
    emit=(.13+.815*hot+.216*np.exp(-((edge+.043)/.058)**2))[:,:,None]*hsv(lit)
    if n==1 and k.label!='Space':
        pool=np.exp(-((v-.988)/.215)**2-((u0/.385)**4))
        if k.row==1 and k.w==1:
            # Keep a soft exclusion zone behind each white secondary symbol.
            pool*=1.-.65*np.exp(-((u-.78)/.201)**2-((v-.782)/.226)**2)
        surround=.11+.176*np.exp(-((edge+.022)/.037)**2)
        emit=(surround+1.014*pool)[:,:,None]*hsv(lit)
        # The emitter is underneath the crown. Protect the contours of the
        # small white punctuation, especially on the lowest corner.
        lift=np.maximum.reduce([np.roll(mask,(a,b),(0,1)) for a,b in [(4,4),(0,3),(-4,-3),(4,-3),(-4,3),(0,-4)]])
        emit*=1.-.54*lift[:,:,None]
    if n==2:
        # White south-facing emitter viewed through the coloured PC light
        # pipe. Preserve the smaller, off-axis red returns visible in lit.jpg.
        pool=np.exp(-((v-.999)/.162)**2-(u0/.273)**4)
        strength={'scarlet':.921,'carbon':.882,'plug':1.03,'alarm':.775,'bar02':.931}[kind]
        if k.row==1 and k.w==1:
            pool*=1.-.68*np.exp(-((u-.78)/.221)**2-((v-.79)/.202)**2)
        edge_bounce=np.exp(-((edge+.012)/.037)**2)
        emit=(.043+strength*pool+.106*edge_bounce)[:,:,None]*hsv(lit)
        if kind=='scarlet':
            emit+=.318*np.exp(-((v-.987)/.106)**2-(u0/.206)**4)[:,:,None]*hsv('ff5d16')
        if kind=='bar02':
            hot=np.exp(-((abs(u0)-1.309)/.279)**2-((v-.552)/.342)**2)
            emit+=.673*hot[:,:,None]*hsv('ff1813')
        lift=np.maximum.reduce([np.roll(mask,(a,b),(0,1)) for a,b in [(4,3),(-4,3),(-4,-3),(4,-3)]])
        emit*=1.-.63*lift[:,:,None]
    light=normal(emit*(1-mask[:,:,None])+.24*paper*mask[:,:,None])
    return fill,coverage,light

def bake_board(n,debug):
    b=BOARDS[n];keys,width,depth=switches(b);path=b.path/'textures'
    # 7970 x 2898 at 462 px per pitch for a CENTAURI 80. LED sampling uses
    # half-resolution linear footprints because it only carries diffusion.
    step=462
    W=math.ceil(width*step/2)*2;H=math.ceil(depth*step/2)*2
    mask=transfer.vector(n,keys,W,H,step)
    color=np.empty((H,W,3),'f');color[:]=hsv(b.frame)
    alpha=np.ones((H,W),'f');lights=np.zeros((H//2,W//2,3),'f')
    plate={}
    for k in keys:
        sx=round((k.x-k.w/2)*step);sy=round((k.y-k.h/2)*step)
        ex=round((k.x+k.w/2)*step);ey=round((k.y+k.h/2)*step)
        name=field(n,k)
        ink=mask[sy:ey,sx:ex]
        assert np.max(ink)>.95 and .0007<float(np.mean(ink))<.36,(k,ink.mean())
        assert not np.any(ink[:8]) and not np.any(ink[-8:]),k
        assert not np.any(ink[:,:8]) and not np.any(ink[:,-8:]),k
        fill,cover,led=coating(n,k,ink)
        color[sy:ey,sx:ex]=fill
        alpha[sy:ey,sx:ex]=cover
        oy=sy%2;ox=sx%2
        endy=(ey-sy-oy)//2*2+oy;endx=(ex-sx-ox)//2*2+ox
        down=led[oy:endy,ox:endx].reshape((endy-oy)//2,2,(endx-ox)//2,2,3).mean(axis=(1,3))
        y,x=(sy+oy)//2,(sx+ox)//2
        lights[y:y+down.shape[0],x:x+down.shape[1]]=down
        plate[k.index]=((sx+9)/W,(sy+9)/H,(ex-9)/W,(ey-9)/H,name)
        if k.label=='Space':
            bar=replace(k,x=k.w/2,y=.5)
            w,h=4000,640
            stencil=transfer.vector(n,[bar],w,h,h)
            ink,cover,led=coating(n,k,stencil)
            save(ink,path/'LongKey.png',cover)
            save(led,path/'LongKeyLight.png')
            plate[k.index]=(9/w,9/h,1-9/w,1-9/h,name)
    if n==2:
        # Seamless frosted PC normal at 34 microns per texel. One grain
        # tile shared by the main print and the long orange bar. Retain a
        # separate ink image without full-atlas colour noise.
        seed=np.random.default_rng(20977)
        grain=seed.normal(0,1,(384,384)).astype('f')
        dx=.227*(np.roll(grain,1,1)-np.roll(grain,-1,1))
        dy=.242*(np.roll(grain,-1,0)-np.roll(grain,1,0))
        v=np.dstack([dx,dy,np.ones_like(dx)])
        save(.5+.5*v/np.linalg.norm(v,axis=2)[:,:,None],path/'Frost.png')
        # Static diffuse occlusion of the white FR4 between the skirts. No
        # characters or reflections baked into the stationary support.
        scale=172
        sy,sx=np.mgrid[0:int(scale*depth),0:int(scale*width)].astype('f')/scale
        ao=np.full(sx.shape,.048,'f')
        bleed=np.zeros((*sx.shape,3),'f')
        for k in keys:
            y0=max(0,int((k.y-.655)*scale));y1=int((k.y+.66)*scale)
            x0=max(0,int((k.x-k.w*.5-.136)*scale));x1=int((k.x+k.w*.5+.136)*scale)
            sub=np.s_[y0:y1,x0:x1]
            d=np.maximum(np.abs(sx[sub]-k.x)-k.w*.5,np.abs(sy[sub]-k.y)-.5)
            ao[sub]+=.254*normal((.353+d)/.402)**2.34
            bleed[sub]+=.127*hsv(FINISH[n][field(n,k)][1])*np.exp(-(d/.118)**2)[:,:,None]
        save(normal((.879-.873*normal(ao))[:,:,None]*hsv('f4ede7')+bleed),path/'FR4.png')
        # Separate cylindrical projection per skirt. First half is the face
        # furthest from the emitter, second half follows the south-side lens.
        yy,xx=np.mgrid[0:512,0:768].astype('f')
        xo=(xx/767-.5)*14.92
        z=1-((yy%256)+.5)/256
        front=(yy>=256).astype('f')
        field0=np.exp(-(xo/4.86)**4)
        y0=.329+.026*(xo/5.73)**2
        spill=np.exp(-((z-y0)/.152)**2)*field0
        focus=np.exp(-((z-y0-.027)/.062)**2)*np.exp(-(xo/3.49)**4)
        ribs=(.5+.5*np.cos(xo*15.25))*np.exp(-((z-.29)/.134)**2)*field0
        sidebounce=np.exp(-((abs(xo)-6.926)/.282)**2)*np.exp(-((z-.495)/.349)**2)
        topreturn=.147*np.exp(-((z-.836)/.15)**2)
        gain=normal(.019+topreturn+.15*sidebounce+front*(.546*spill+.377*focus+.092*ribs+.181*field0))
        for code,props in FINISH[2].items():
            glow=gain[:,:,None]*hsv(props[2])
            if code in ('scarlet','plug','alarm'):
                glow+=.22*(focus*front)[:,:,None]*hsv('ff820b' if code=='scarlet' else 'ffffeb')
            save(normal(glow),path/('Lens-'+code+'.png'))
    save(color,path/'Crown.png',alpha)
    save(lights,path/'Shine.png')
    (path/'uv.json').write_text(json.dumps(plate,indent=1))
    if debug:save(color[::4,::4],WORK/f'crown{n}.png')
    print('Registered',b.id,len(keys),'keycaps',W,H,'+ 4000 x 640',flush=True)
