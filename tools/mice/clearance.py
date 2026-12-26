"""Read-only clearance inspection of exterior parts. No source geometry is edited."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from math import pi
ROOT=Path(__file__).resolve().parents[2]
def vec(t):
    x,y,z=t
    return Vector((x,-z,y))
def audit(key):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'collections'/'mice'/key/'source'/'master.blend'),load_ui=False)
    bpy.context.view_layer.update()
    data=bpy.context.evaluated_depsgraph_get()
    parts=[o for o in bpy.context.scene.objects if o.type=='MESH']
    def tree(o,shift=None):
        e=o.evaluated_get(data)
        m=e.matrix_world if shift is None else shift @ e.matrix_world
        return BVHTree.FromPolygons([m@v.co for v in e.data.vertices],[p.vertices[:] for p in e.data.polygons])
    outside=('Monocoque','Chassis · bevel','Front bridge','Status window','USB-C ·','Scroll · inner','Thumb · shadow','Inset · inner')
    fixed={o.name:tree(o) for o in parts if o.name.startswith(outside)}
    moving=[o for o in parts if o.parent and o.parent.get('action') and o.name.startswith(('Thumb switch','Wheel ·','Moulded switch'))]
    rest={o.name:tree(o) for o in moving}
    info={}
    for o in moving:
        j=o.parent
        name=o.name
        observations={}
        for a in [0,.5,1.]:
            t=Matrix.Identity(4)
            if 'move' in j:t=Matrix.Translation(a*vec(map(float,j['move'].split(','))))
            if 'turn' in j or j['action']=='wheel':
                axis=[1.,0.,0.,2*pi/31] if j['action']=='wheel' else list(map(float,j['turn'].split(',')))
                around=Matrix.Translation(j.matrix_world.translation)
                t=around@Matrix.Rotation(a*axis[3],4,vec(axis[:3]))@around.inverted()
            trial=tree(o,t) if a else rest[name]
            hits={}
            for label,b in list(fixed.items())+[(p.name,rest[p.name]) for p in moving if p.parent!=j]:
                if len(pairs:=trial.overlap(b)):
                    hits[label]=len(pairs)
                    if name.startswith('Moulded switch'):
                        e=o.evaluated_get(data)
                        xyz=[]
                        for i0,_ in pairs:
                            v=t @ (e.matrix_world @ e.data.polygons[i0].center)
                            xyz.append((v.x*1000,v.y*-1000+64,v.z*1000+22))
                        print(name,label,a,[(round(min(k),3),round(max(k),3)) for k in zip(*xyz)],flush=True)
            if hits:observations[str(a)]=hits
        info[name]=observations
    out=ROOT/'.checks'/'mice'/key
    out.mkdir(parents=True,exist_ok=True)
    (out/'clearance.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),'utf8')
    if key=='deathadder4-eva01':
        packed=[im for im in bpy.data.images if im.packed_file]
        assert len(packed)==7 and len(info)==18 and len(fixed)==25,(len(packed),len(info),len(fixed))
        for im in packed:
            src=ROOT/'collections'/'mice'/key/'textures'/Path(im.filepath).name
            assert src.read_bytes()==bytes(im.packed_file.data),src
        assert not any(info.values()),info
        print("Embedded textures identical",len(packed))
    print('CLEARANCE',key,len(info),len(fixed),{k:a for k,a in info.items() if a},flush=True)
for key in sys.argv[sys.argv.index('--')+1:]:audit(key)
