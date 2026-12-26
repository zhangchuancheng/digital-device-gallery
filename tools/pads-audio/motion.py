import bpy,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from archive import BOARDS
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from itertools import combinations

def axis(values):
    return Vector((values[0],-values[2],values[1]))
def parse(o,key):return list(map(float,o[key].split(',')))
def check(n):
    f=BOARDS[n].path/'source'/'master.blend'
    bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False)
    scene=bpy.context.scene
    print('CHECK',BOARDS[n].id)
    sensors=[o for o in scene.objects if o.get('action')]
    rest={o:o.matrix_basis.copy() for o in sensors}
    def run(e,v,f):
        for o in sensors:
            strength={'extend':e,'swivel':v,'fold':f}.get(o['action'],0)
            if 'move' in o:o.matrix_basis=Matrix.Translation(axis(parse(o,'move'))*strength)@rest[o]
            if 'turn' in o:
                k=parse(o,'turn')
                o.matrix_basis=rest[o]@Matrix.Rotation(k[3]*strength,4,axis(k))
        bpy.context.view_layer.update()
        groups={}
        labels={}
        for o in scene.objects:
            if o.type!='MESH':continue
            tag=o
            while tag and tag.get('action')!='swivel':tag=tag.parent
            if tag:grp=tag['label']
            elif o.parent:continue
            else:grp='static'
            labels[o]=grp
            dg=bpy.context.evaluated_depsgraph_get()
            ev=o.evaluated_get(dg)
            mat=ev.matrix_world
            mesh=ev.data
            groups[o]=BVHTree.FromPolygons([mat@v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons])
        hits=[]
        for a,b in combinations(groups,2):
            if labels[a]==labels[b]:continue
            crosses=groups[a].overlap(groups[b])
            if crosses:hits.append((a.name,b.name,len(crosses)))
        print('POSE',e,v,f,hits)
    for i in range(9):run(0,i/8,0)
    for v in [0,1]:run(1,v,0)
    if n>=9:
        for i in range(1,17):run(0,1,i/16)
if __name__=='__main__':
    for k in sys.argv[sys.argv.index('--')+1:]:check(int(k))
