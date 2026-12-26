"""Create a UV island per crown with clean pigments and a distinct LED map.
Local samples use the original legends. No fonts are substituted for logos or lettering.
"""
import bpy,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bake import *
import transfer
from math import sin,cos,pi
import json

def fit(k,n):
    # Centre of the visible upper keycap face, from measurements after perspective correction.
    x,y=k.x,k.y
    r=k.row; u=k.x/16
    a=k.w;d=k.h
    if n==3:
        x+=-.046+u*.179
        y+=[0,-.102,-.063,-.048,-.058,-.018][r]+u*.10
        a-=.402;d-=.326
        if r==4:y+=.01
        if k.label=='1':y+=.006
        if r==5:
            y=4.492+u*.058
            if k.label=='Space':x=6.972
        if k.label in ('Backspace','Enter'):x-=.07
        if r==4 and k.x<2:x+=.055;a+=.125
        if k.x<1:x+=.041
    elif n==1:
        x+=(-.009-.072*(y/6))*(1-u*.2)
        y=[.51,1.733,2.81,3.83,4.759,5.76][r]
        a-=.412;d-=.417
        if r==0: x-=.026
    elif n==0:
        y-=[.046,.061,.058,.068,.071,.07][r]
        a-=.412;d-=.432
    elif n==2:
        y-=.087
        a-=.422;d-=.406
    elif n==4:
        x+=([0,-.075,-.027,-.045,-.095,-.02][r]+u*.055)
        y=[0,.396,1.399,2.384,3.38,4.433][r]+.064*u
        a-=.432;d-=.391
        if r==5:
            y=4.47
            if k.label=='Space':x=6.92
        if k.label=='Backspace':x+=.147
        if k.x>15:x+=.159
        if k.label=='Enter':x+=.151
    elif n==7:
        y-=.087
        x+=-.04+u*.072
        a-=.386;d-=.316
    elif n in [5,6,8]:
        y-=.098 if n!=8 else .068
        x-= (.091-.166*x/(19.35 if n==6 else 16))
        a-=.364 if n!=8 else .38
        d-=.271 if n!=8 else .31
    return x,y,a,d

def palette(n,k):
    r=k.row; l=k.label
    if n==3:
        if r==1 and k.x<1:return 'ff8b17'
        if l=='Enter':return 'ed811d'
        if k.x<1.1 or l=='Backslash' or l=='Shift' or (r==5 and l not in ('Space','Left','Down','Right')):return '1ba25b'
        if k.x>15 or l in ('Left','Up','Down','Right'):
            return '333137' if r!=1 else '3a3390'
        return '6359c8' if l=='Space' else '45439f'
    if n==2:
        if l=='Esc':return '268f61'
        if l in ('Enter','Home','Del','Space'):return 'df6028'
        if k.x<1.2 or r==5 or l in ('Shift','Up','Backspace','Backslash'):return '211925'
        return 'b31122'
    if n in (1,0):
        is_blue=k.x<1.04 or l in ('Win','Enter','Ctrl','Alt','Fn','Shift','Backspace','Ins','Del','Backslash') or (r==0 and 6.25<=k.x<10.25)
        if n==1:
            if l in ('Esc','Enter'):return '4c3f86'
            return 'd585a4' if not is_blue else 'e8aec5'
        if l=='Space':return 'a5b8d4'
        return '558fc5' if is_blue else '9fb3c7'
    if n==4:
        if k.x>15 or l in ('Left','Up','Down','Right'):return '204683'
        if 1<r<5 and l not in ('Shift','Backslash','Enter','Caps','Tab'):return ['','','3d6083','284766','0f2c4f'][r]
        if l=='Space':return '658aaa'
        return '97bac9'
    if n==7:
        if l in ('Esc','Tab','Enter','Shift','Backspace','Space','Left','Up','Down','Right'):return '149f95'
        if l in ('Ctrl','Alt','Caps','Fn'):return 'b7bab4'
        return '0e3032' if r>2 else '496567' if r==2 else '9eadae'
    return {5:'2c2a31',6:'efeeee',8:'db121d'}[n]

def blur(a,radius):
    if radius<=0:return a
    for ax in (0,1):
        p=[(0,0)]*len(a.shape);p[ax]=(radius+1,radius)
        b=np.pad(a,p,'edge').cumsum(axis=ax,dtype='f')
        left=[slice(None)]*len(a.shape)
        right=left.copy()
        left[ax]=slice(None,-2*radius-1);right[ax]=slice(2*radius+1,None)
        a=(b[tuple(right)]-b[tuple(left)])/(2*radius+1)
    return a

def inks(n,k,c):
    # Estimate a local paper/clear coat for each pigment. Separate sRGB printed
    # features from broad colored reflections and from the underlying switch.
    shade=hsv(palette(n,k))
    light=c.min(axis=2)
    patch=c.mean(axis=2)
    alpha=np.zeros_like(light)
    if n in (0,1,2,3,4):
        diffuse=blur(light,17)
        hi=light-diffuse
        if n==3:
            ink=normal((light-.415)*2.56)
            if k.label=='Space':
                ink=normal((hi+.012)*5.1)
            elif k.x<1.8 or k.label in ('Enter','Backslash','Shift'):
                ink=normal((light-.414)*2.33)*.68+normal((hi-.04)*3.2)*.32
            if k.x>15 and k.row==1:
                ink=normal((patch-blur(patch,8))*(-6.2))
        if n==2:
            ink=normal((light-.211)*2.21)*.65+normal((hi-.023)*3.67)*.35
            if k.label=='Space':ink=normal((light-.355)*2.05)
        if n==0:
            ink=normal((light-.69)*4.4)*.4+normal((hi-.024)*7.73)*.6
            if shade[0]<.5:ink=normal((light-.58)*3.5)*.6+normal((hi-.034)*5.6)*.4
        if n==1:
            ink=normal((light-.803)*6.47)*.34+normal((hi-.016)*12.53)*.66
            if k.label=='Enter' or k.label=='Esc':
                ink=normal((light-.557)*3.05)
        if n==4:
            if shade[0]<.5:ink=normal((light-.43)*2.4)+normal((hi-.032)*4.76)*.4
            else:ink=normal((hi-.021)*6.79)*.44+normal((light-.67)*4.28)*.69
        ink=normal(ink+.56*(ink-blur(ink,3)))
        ink=normal(ink*1.16-.037)
        if n in (0,1,2,4):
            yy,xx=np.mgrid[0:ink.shape[0],0:ink.shape[1]]
            edge=np.minimum(np.minimum(yy,ink.shape[0]-1-yy),np.minimum(xx,ink.shape[1]-1-xx))
            ink*=normal((edge-(10 if n==4 else 16))/9.)
            if n in (0,1,2):
                if k.label not in ('Esc','Space','Backspace','Enter','Shift','Tab','Caps') and k.row not in (0,1):
                    ink*=normal((.59-yy/225)*25)
                if n==0: ink=normal((ink-.14)*1.36)
                if n==1:
                    if k.row==0 or (k.row==1 and k.label not in ('Backspace',)):
                        ink*=normal((xx-32)/14)
                    if k.label not in ('Esc','Enter','Space') and (k.x<1.18 or k.row==0 or k.row==5):
                        ink=np.maximum(ink,normal((hi-.012)*16)*normal((edge-22)/9))
                    ink=normal((ink-.042)*1.44)
                    if k.row not in (1,) and k.label!='Space':ink*=normal((.629-yy/225)*22)
                if n==2:
                    ink=normal((ink-.267)*1.51)
                    if k.row==3 and k.label==';':ink=normal((hi-.04)*5.5)*normal((edge-16)/9)
                    if k.row==4 and k.label in ('/','.',','):ink=normal((hi-.04)*5.5)*normal((edge-16)/9)
                    if k.label in ('Shift','Caps','Tab','Enter','Space','Esc','Backspace','Home','Del'):ink*=normal((.75-yy/225)*14)
            else:
                if k.row!=5 and k.label not in ('Shift','Enter','Backspace','Esc') and k.x<15:ink*=normal((.645-yy/225)*23)
                if k.row in (2,3,4) and 2<=k.x<12.2:ink=normal((ink-.23)*1.5)*normal((xx-31)/12)
                if k.row==5 and k.x<4 or k.label in ('Shift','Ctrl','Esc','Caps','Tab'):
                    ink=normal(ink*1.59)
        if n==3:
            yy,xx=np.mgrid[0:ink.shape[0],0:ink.shape[1]]
            edge=np.minimum(np.minimum(yy,ink.shape[0]-1-yy),np.minimum(xx,ink.shape[1]-1-xx))
            ink*=normal((edge-17)/11.)
            if k.label!='Space':
                ink=normal(ink*1.53-.47)
                if k.row in (2,3,4) and k.x<12.6 and k.x>1.91:ink=normal(ink*1.49-.369)
            else:ink=normal(ink*1.43-.26)
        tone=shade+(.05*(patch-blur(patch,29))[:,:,None])
        if n==3 and k.x>15 and k.row==1: fg=hsv('17172c')
        else:fg=hsv('fbfbfe')
        out=tone*(1-ink[:,:,None])+fg*ink[:,:,None]
    elif n in (5,6,8):
        # ROG uses shine-through legends. Keep the dye and LED masks separate.
        spread=c.max(axis=2)-c.min(axis=2)
        if n==6:
            ink=normal((.831-light)*1.58)
            alpha=normal(spread*1.38)
        elif n==8:
            ink=normal((c[:,:,1]-.22)*1.81)+normal((.678-c[:,:,0])*2.5)
            ink=normal(ink-.17)*.9+.52*normal((patch-blur(patch,9)-.011)*8.0)
            alpha=normal((c[:,:,1:].max(axis=2)-.235)*1.7)
        else:
            ink=normal((c.max(axis=2)-.285)*1.8)
            alpha=normal(spread*1.51)
        ink=normal(ink*1.09+.53*(ink-blur(ink,3)))
        fg=hsv('848889' if n==6 else 'b9b6bf')
        if n==8:
            alpha=normal((c[:,:,1:].max(axis=2)-.128)*2.42)
            ink=normal(ink*1.53-.15)
        if n==5 and k.label=='Esc':fg=normal(c*1.18);ink=normal((c.max(axis=2)-.13)*3.9)
        out=shade*(1-ink[:,:,None])+fg*ink[:,:,None]
    else:
        # Ghost in the Shell has fine illustrated legends in several colors.
        # Local contrast survives, broad sources are flattened and highlights
        # on the transparent lower edges roll off toward the cap pigment.
        rgb=blur(c,24)
        cap=c*.56+shade*.44
        out=cap+.46*(c-rgb)
        if k.label in ('Left','Up','Down','Right','Backspace','Esc','Shift','Space','Tab','Enter'):
            out=c+.33*(c-rgb)
            bright=normal((out.min(axis=2)-.61)*2.93)
            out=out*(1-.65*bright[:,:,None])+.65*bright[:,:,None]*shade
    return normal(out),normal(c*alpha[:,:,None])
    
def bake(index,debug=True):
    if index in (0,1,2):
        from centauri_print import bake_board
        return bake_board(index,debug)
    board=BOARDS[index]
    keys,width,depth=switches(board)
    src=read(board,'angle' if index==4 else 'top')
    matrix=projection(GRID[index])
    if index==8:lava_off=read(board,'lit')
    stride=205 if index==6 else 254 if index==3 else 226
    W=round(width*stride);H=round(depth*stride)
    dest=np.empty((H,W,3),'f');dest[:]=hsv(board.frame)
    leds=np.zeros_like(dest)
    texcoords={}
    alpha=np.ones((H,W),'f')
    plate=transfer.vector(index,keys,W,H,stride) if index==3 else None
    for k in keys:
        x,y,a,b=fit(k,index)
        # Extend 8px beyond the UV island to avoid exposing other keys on lower mips.
        u=int(round((k.x-k.w/2)*stride));v=int(round((k.y-k.h/2)*stride))
        ex=int(round((k.x+k.w/2)*stride));ey=int(round((k.y+k.h/2)*stride))
        U=u+9;V=v+9;E=ex-9;F=ey-9
        yy,xx=np.mgrid[v:ey,u:ex].astype('f')
        s=(xx+.5-U)/(E-U)-.5
        t=(yy+.5-V)/(F-V)-.5
        cap=resample(src,matrix,(x+s*a)/width,(y+t*b)/depth)
        if index==3:
            mask=transfer.eva_cutouts(board,cap,k,plate[v:ey,u:ex],blur)
            pigment=palette(index,k)
            rgb,light,coverage=transfer.pigment(index,k,mask,pigment)
            dest[v:ey,u:ex]=rgb
            leds[v:ey,u:ex]=light
            alpha[v:ey,u:ex]=coverage
            texcoords[k.index]=transfer.wide_key(index,k,pigment,board.path/'textures') if k.label=='Space' else (U/W,V/H,E/W,F/H,pigment)
            continue
        out,emi=inks(index,k,cap)
        if index==8:
            # The leftmost red-on-red legends disappear into the lit shot. The
            # complementary factory zero-LED image provides the actual pigment.
            px=240.22+119.93*k.x
            py=879.63+120.14*k.y
            raw=resample(lava_off,np.array([1,0,0,0,1,0,0,0]),px+119.93*s*a,py+120.14*t*b)
            red=blur(raw[:,:,0],1)
            field=blur(red,9)
            dark=normal((field-red-.034)*5.16)
            dark=normal(dark+.59*(dark-blur(dark,3)))
            dark*=normal((.48-np.maximum(np.abs(s),np.abs(t)))*28)
            dark=normal((dark-.13)*1.64)
            dark=np.maximum.reduce([dark,np.roll(dark,1,0),np.roll(dark,-1,0),np.roll(dark,1,1),np.roll(dark,-1,1)])
            fill=hsv('c10b15')
            out=fill+(hsv('38282c')-fill)*dark[:,:,None]
            # Lit and unlit originals have different magnifications. Use the emitted
            # hue, never the raw white reflection, as a uniform LED behind each mask.
            col=np.max(cap[:,:,1:],axis=2)
            hue=np.mean(cap[col>=np.quantile(col,.973)],axis=0)
            hue[0]*=.47
            if k.x<1:hue=hsv('ff9586')
            hue=normal(hue/(max(hue)+.001))
            hue=normal(hue+.137)
            dark=normal(blur(dark,1)*1.21)
            dark=np.maximum.reduce([np.roll(dark,i,j) for i in (-2,0,2) for j in (0,1)])
            out=fill+(hsv('332126')-fill)*dark[:,:,None]
            emi=hue*dark[:,:,None]
        if index==6:
            out=normal(out-(.928-out)*.91)
            emi*=.683
            active=normal(emi.max(axis=2)*3.24)
            out*=1.-.366*active[:,:,None]
        if index==5:
            out=out*np.array([.9,.937,.824],dtype='f')+hsv('050506')
        dest[v:ey,u:ex]=out
        leds[v:ey,u:ex]=emi
        if index<5:
            # Reserve a clear perimeter for the moulded rim. Insets scale with width,
            # including the nonstandard multi-unit modifiers and space bars.
            pen=hsv(palette(index,k))
            strip=(.077/k.w,.062/k.h)
            ix,iy=[round(val*t) for val,t in zip(strip,[ex-u,ey-v])]
            pp=rectified(out,quad(0,0,ex-u,ey-v),ex-u-ix*2,ey-v-iy*2)
            dest[v:ey,u:ex]=pen
            dest[v+iy:ey-iy,u+ix:ex-ix]=pp
            delta=normal((dest[v:ey,u:ex].min(axis=2)-pen.min())/(.96-pen.min()))
            base=[.694,.736,.702,.708,.73][index]
            alpha[v:ey,u:ex]=base+(1.-base)*normal(delta*1.44)
        texcoords[k.index]=(U/W,V/H,E/W,F/H,palette(index,k))
    path=board.path/'textures'
    if index==3:
        save(dest,path/'Crown.png',alpha)
    elif index>=5:save(dest,path/'Crown.png')
    else:
        # The clear crown spreads light, the brightest strip is the south-facing LED.
        y,x=np.mgrid[0:H,0:W].astype('f')
        diffusion=(.174 if index in (0,1) else .226)+.133*np.sin(np.pi*(x/stride%1))**2+.112*np.sin(np.pi*(y/stride%1-.18))**2
        leds=dest*diffusion[:,:,None]
        dest*=.977
        save(dest,path/'Crown.png',alpha)
    if index!=7:save(leds,path/'Shine.png')
    if debug:
        save(dest[::3,::3],WORK/f'crown{index}.png')
    (path/'uv.json').write_text(json.dumps(texcoords,indent=1))
if __name__=='__main__':
    for s in sys.argv[sys.argv.index('--')+1:]:
        bake(int(s))
