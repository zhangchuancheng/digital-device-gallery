"""Registration for local positive silkscreen plates. Dimensions are islands in pixels."""
import bpy,sys,subprocess,json
import numpy as np
from pathlib import Path
from bake import *
from dataclasses import asdict

def vector(n,keys,W,H,stride):
    # Build the plate from the very same switch map as the mesh. The JS tool uses
    # original contours and needs neither an installed font nor a network request.
    rects=[]
    for k in keys:
        x,y=round((k.x-k.w/2)*stride),round((k.y-k.h/2)*stride)
        w=round((k.x+k.w/2)*stride)-x
        h=round((k.y+k.h/2)*stride)-y
        rects.append(dict(**asdict(k),rect=[x+9,y+9,w-18,h-18]))
    path=WORK/(f'press{n}.png' if len(keys)>1 else f'press{n}-long.png')
    data=dict(index=n,filename=str(path),width=W,height=H,caps=rects)
    subprocess.run(['node',str(Path(__file__).with_name('traces.cjs'))],input=json.dumps(data).encode('utf8'),check=True)
    return read_raster(path)[:,:,0].copy()

def read_raster(path):
    img=bpy.data.images.load(str(path))
    w,h=img.size
    raster=np.empty(w*h*4,'f')
    img.pixels.foreach_get(raster)
    bpy.data.images.remove(img)
    return raster.reshape(h,w,4)[::-1,:,:3]

def eva_cutouts(board,cap,k,ink,blur):
    # The special orange Escape and purple Del shown together only in the
    # oblique 'top' plate are retained. The retailer detail has different caps.
    label=k.label
    h,w=ink.shape
    y,x=np.mgrid[0:h,0:w].astype('f')
    if label=='Esc':
        # Take only the cold channel of the white mark, avoiding the warm return.
        px=cap[:,:,2]
        matte=normal((px-.395)*2.13)
        matte*=normal(np.minimum.reduce([x-13,y-14,w-26-x,h-17-y])/7)
        ink[:]=normal(matte*1.19-.08)
    if label=='Del':
        value=cap.mean(axis=2)
        mask=normal((blur(value,12)-value-.012)*12.9)
        margin=np.minimum.reduce([x-.153*w,y-.15*h,.858*w-x,.89*h-y])
        ink[:]=mask*normal(margin/4.)*normal((x-.221*w)/2.)*normal((.84*h-y)/3.)
    return ink

def wide_key(n,k,shade,path):
    # An independent plate preserves the thin characters on a 114 mm key
    # without quadrupling the memory cost of every other key on the board.
    from dataclasses import replace
    assert k.w==6.25
    stride=640
    W,H=round(k.w*stride),stride
    key=replace(k,x=k.w/2,y=.5)
    mask=vector(n,[key],W,H,stride)
    rgb,light,coverage=pigment(n,key,mask,shade)
    save(rgb,path/'LongKey.png',coverage)
    save(light,path/'LongKeyLight.png')
    return (9/W,9/H,1.-9/W,1.-9/H,shade)

def pigment(n,k,mask,col):
    # The top surface is sandblasted with an opaque white screen above it.
    # The wall colour is much denser. Neither baked illumination nor the stem
    # silhouette is taken from the photograph.
    flat={'45439f':'6369ad','ff8b17':'ec9a37','ed811d':'f69838','1ba25b':'62b481',
          '333137':'38383a','6359c8':'7774bf','3a3390':'514fa3'}
    rgb=hsv(flat.get(col,col) if n==3 else col)
    fg=hsv(('1b1838' if k.label=='Del' else 'bef3c9' if col=='333137' else 'fbfaf3') if n==3 else 'fdfdfc')
    y,x=np.mgrid[0:mask.shape[0],0:mask.shape[1]].astype('f')
    x=(x+.5-9)/(mask.shape[1]-18)
    y=(y+.5-9)/(mask.shape[0]-18)
    edge=np.minimum(np.minimum(x,1-x)*k.w,np.minimum(y,1-y)*k.h)
    penumbra=normal(edge*8+.14)
    shade=rgb*(.775+.215*penumbra[:,:,None])
    # A light veil of PC over the actual moving socket, with the flat print on top.
    # The edge rolls over into clear PC. Ink can never inherit this transparency.
    base=.628+.172*penumbra
    opacity=base+(1-base)*mask
    light=np.exp(-((y-.956)/.289)**2)*(.18+.82*np.cos((x-.5)*np.pi*k.w)**4)
    shine=(.14+.80*light)[:,:,None]*hsv('4ff57d' if col in ('1ba25b','333137','ed811d','ff8b17') else '6268dc')
    if n==3 and k.x<6.3 and col=='45439f':
        shine=(.064+.89*light)[:,:,None]*hsv('52e4ba')
    shine*=.69 if k.label=='Space' else .94
    return normal(shade+(fg-shade)*mask[:,:,None]),normal(shine*(1-mask[:,:,None])+.24*fg*mask[:,:,None]),normal(opacity)
