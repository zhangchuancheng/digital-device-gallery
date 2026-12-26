"""Blender-only material baking. References stay unmodified. Outputs are sampled in UV space."""
import bpy,sys
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from archive import *

def quad(x,y,r,b,s=1):
    return [(i*s,j*s) for i,j in ((x,y),(r,y),(r,b),(x,b))]

def normal(v):
    return np.maximum(0,np.minimum(1,v))

def hsv(hexcode):
    return np.array(tuple(bytes.fromhex(hexcode)),dtype='f')/255

def read(b,name):
    p=next((b.path/'references').glob(name+'.*'))
    image=bpy.data.images.load(str(p))
    w,h=image.size
    raw=np.empty(w*h*4,'f')
    image.pixels.foreach_get(raw)
    bpy.data.images.remove(image)
    linear=raw.reshape(h,w,4)[::-1,:,:3]
    return linear.copy()  # Blender Image.pixels uses the byte texture color space

def save(data,path,alpha=None):
    h,w=data.shape[:2]
    image=bpy.data.images.new(path.stem,width=w,height=h,alpha=alpha is not None,float_buffer=False)
    image.colorspace_settings.name='Non-Color'
    writes=np.ones((h,w,4),'f')
    writes[:,:,:3]=normal(data[::-1,:,:3])
    if alpha is not None:writes[:,:,3]=normal(alpha[::-1])
    image.pixels.foreach_set(writes.reshape(-1))
    image.filepath_raw=str(path)
    image.file_format='PNG'
    image.save()
    bpy.data.images.remove(image)
    
def projection(corners):
    a=[];b=[]
    for (u,v),(x,y) in zip(((0,0),(1,0),(1,1),(0,1)),corners):
        a.extend([[u,v,1,0,0,0,-u*x,-v*x],[0,0,0,u,v,1,-u*y,-v*y]])
        b.extend((x,y))
    return np.linalg.solve(a,b).astype('f')
def resample(photo,mat,u,v):
    d=1+u*mat[6]+v*mat[7]
    x=np.clip((u*mat[0]+v*mat[1]+mat[2])/d-.5,0,photo.shape[1]-1.1)
    y=np.clip((u*mat[3]+v*mat[4]+mat[5])/d-.5,0,photo.shape[0]-1.1)
    ix=x.astype('i');iy=y.astype('i')
    dx=(x-ix)[:,:,None].astype('f');dy=(y-iy)[:,:,None].astype('f')
    return (photo[iy,ix]*(1-dx)+photo[iy,ix+1]*dx)*(1-dy)+(photo[iy+1,ix]*(1-dx)+photo[iy+1,ix+1]*dx)*dy
def rectified(photo,corners,w,h):
    mat=projection(corners)
    target=np.empty((h,w,3),dtype='f')
    for i in range(0,h,100):
        y,x=np.mgrid[i:min(i+100,h),0:w].astype('f')
        target[i:i+100]=resample(photo,mat,(x+.5)/w,(y+.5)/h)
    return target

GRID={
    0:quad(289,622,1311,994),
    1:[(283,1137),(283,188),(569,91),(569,1080)],
    2:quad(343,255,1458,605,3180/1800),
    3:[(201,144),(1215,605),(1080,922),(47,474)],
    4:[(x*1080/646,y*1396/834) for x,y in [(554,239),(265,676),(45,619),(373,201)]],
    5:quad(146,986,2247,1645),
    6:quad(141,847,2259,1551.6),
    7:[(255,345),(1546,345),(1552,819),(250,819)],
    8:quad(284,916,2114,1626)
}
def solve(index):
    b=BOARDS[index]
    top=read(b,'angle' if index==4 else 'top')
    keys,w,h=switches(b)
    save(rectified(top,GRID[index],round(80*w),round(80*h)),WORK/f'grid{index}.png')
if __name__=='__main__':
    for s in sys.argv[sys.argv.index('--')+1:]:
        solve(int(s))
