"""Check plate clearances through the press, including the internal switch carriers."""
from pathlib import Path
import sys,json,bpy
from mathutils import Vector,Matrix
from math import pi
from mathutils.bvhtree import BVHTree
from hashlib import sha256
sys.path.insert(0,str(Path(__file__).resolve().parent))
import mill,caps
from archive import BOARDS,WORK,switches
from audit import tree

def test(n,trial=False):
    b=BOARDS[n]
    output=WORK.parent/b.id
    output.mkdir(parents=True,exist_ok=True)
    f=b.path/'source/master.blend'
    if trial:
        mill.init(n)
        caps.install(mill.palette())
    else:bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False)
    bpy.context.view_layer.update()
    scene=bpy.context.scene
    objects=[o for o in scene.objects if o.type=='MESH']
    keys=sorted([o for o in objects if o.name[0]=='K' and o.name[1:4].isdigit()],key=lambda o:o.name)
    assert len(keys)==len(switches(b)[0])
    fixed=[o for o in objects if o not in keys]
    others=[(o.name,tree(o)) for o in fixed]
    states=[tree(o) for o in keys]
    collisions=[]
    for i,o in enumerate(keys):
        dx,dz,dy=map(float,o['move'].split(','))
        near=[(r.name,states[j]) for j,r in enumerate(keys) if j!=i and abs(o.location.y-r.location.y)<.026 and abs(o.location.x-r.location.x)<.103]
        for t in (0.,.25,.5,.75,1.):
            trialtree=tree(o,Vector((dx,-dy,dz))*t) if t else states[i]
            for label,bounds in others+near:
                hits=trialtree.overlap(bounds)
                if hits:
                    polys={o.data.materials[o.data.polygons[m].material_index].name for m,_ in hits}
                    collisions.append([o.name,t,label,len(hits),sorted(polys)])
    # Check action-button clearance and the complete rotary sweep against
    # the adjacent screen, bracket, mounting screws and keys in object space.
    control_states={}
    for control in fixed:
        kind=control.get('action')
        if kind not in ('press','dial'):continue
        moving=control.matrix_world.copy()
        samples=24 if kind=='dial' else 5
        for j in range(samples):
            if kind=='dial':
                local=Matrix.Rotation(j*2*pi/samples,4,'Z')
            else:
                dx,dz,dy=map(float,control['move'].split(','))
                local=Matrix.Translation(Vector((dx,-dy,dz))*j/(samples-1))
            m=moving@local
            sweep=BVHTree.FromPolygons([m@v.co for v in control.data.vertices],[f.vertices[:] for f in control.data.polygons])
            for label,bounds in others+[(o.name,states[i]) for i,o in enumerate(keys)]:
                if label==control.name:continue
                hits=sweep.overlap(bounds)
                if hits:collisions.append([control.name,j,label,len(hits)])
        control_states[kind]=samples
    points=[o.matrix_world@v.co*1000 for o in objects for v in o.data.vertices]
    size=[round(max(col)-min(col),4) for col in zip(*points)]
    images=[img for img in bpy.data.images if img.source=='FILE' and img.users>0 and img.name!='Render Result']
    if not trial:
        for img in images:
            assert img.packed_file and bytes(img.packed_file.data)==(b.path/'textures'/Path(img.filepath).name).read_bytes(),img.name
    log=dict(id=b.id,keys=len(keys),samples=5,controls=control_states,plateAndCase=len(fixed),dims=size,
        blend=None if trial else sha256(f.read_bytes()).hexdigest(),textures=len(images),overlap=collisions)
    (output/('mould.json' if trial else 'fit.json')).write_text(json.dumps(log,indent=2,ensure_ascii=False),encoding='utf8')
    print(b.id,'dims',size,'overlaps',len(collisions),'packed',len(images),flush=True)
    for item in collisions[:6]:print(item,flush=True)
    assert not collisions,'See the fit results for intersecting surfaces'
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    test(int(args[0]),'--cap-only' in args)
