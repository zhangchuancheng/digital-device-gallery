"""Open the packed master and probe seams at representative poses, in mm."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from toolkit import *
from mathutils.bvhtree import BVHTree
from collections import Counter
bpy.ops.wm.open_mainfile(filepath=str(directory/'source'/'master.blend'))
bpy.context.view_layer.update()
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE' and i.filepath)
parts={o['part']:o for o in bpy.data.objects if 'part' in o}
stand=next((o for o in bpy.data.objects if o.get('action')=='stand'),None)
def tables(objs):
    acc=[]
    graph=bpy.context.evaluated_depsgraph_get()
    for obj in objs:
        if obj.type not in ['MESH','FONT']:continue
        o=obj.evaluated_get(graph)
        data=o.to_mesh()
        verts=[(o.matrix_world@pt.co)*1000 for pt in data.vertices]
        coords=list(zip(*verts))
        box=([min(z) for z in coords],[max(z) for z in coords])
        acc.append((o.name.split('.')[0],box,BVHTree.FromPolygons(verts,[list(f.vertices) for f in data.polygons])))
        o.to_mesh_clear()
    return acc
def bounds(boxes):
    low=[min(b[0][i] for _,b,_ in boxes) for i in range(3)]
    high=[max(b[1][i] for _,b,_ in boxes) for i in range(3)]
    return [round(high[i]-low[i],3) for i in (0,2,1)]
def collisions(name,x,y):
    counter=Counter()
    for a,b1,t1 in x:
        for b,b2,t2 in y:
            if any(b1[0][i]>b2[1][i] or b2[0][i]>b1[1][i] for i in range(3)):continue
            if t1.overlap(t2):counter[a+' / '+b]+=1
    report[name]=dict(counter)
report={'sku':sku}
if not lite:
    def group(name):return list(parts[name].children_recursive)
    root=parts['body']
    fixed=[o for o in group('body') if o not in stand.children_recursive]
    body=tables(fixed)
    moves=tables(stand.children_recursive)
    both=tables(group('left')+group('right'))
    report['dimensions']=bounds(body+moves+both)
    report['dock']=bounds(tables(group('dock')))
    lid=next(o for o in group('dock') if o.get('cover'))
    cabinet=tables([o for o in group('dock') if o not in lid.children_recursive])
    for gap in [0,4,18,28]:
        lid.location.y=.001*gap
        bpy.context.view_layer.update()
        collisions('cover at '+str(gap),tables(lid.children_recursive),cabinet)
    lid.location.y=0
    bpy.context.view_layer.update()
    collisions('mounted',body+moves,both)
    parts['dock'].location+=xyz((0,0,100))
    bpy.context.view_layer.update()
    frame=tables(group('dock'))
    collisions('docked',frame,body+moves+both)
    for dx in [12,44,70]:
        parts['dock'].location.z=(float(parts['dock'].location.z) if dx==12 else y0)
        y0=parts['dock'].location.z
        parts['dock'].location.z-=.001*dx
        bpy.context.view_layer.update()
        collisions('dock at '+str(dx),tables(group('dock')),body+moves+both)
    for i in [0,.15,.55,.99]:
        stand.rotation_euler.x=float(stand['turn'].split(',')[-1])*i
        bpy.context.view_layer.update()
        collisions('stand at '+str(i),tables(stand.children_recursive),body+both)
    for t in ([.8,2.31,4.2] if sw2 else [1.5,8,23,46,68,88]):
        for name,sign in [('left',-1),('right',1)]:
            part=parts[name]
            part.location.x=(sign*(118.44+t))*.001 if sw2 else part.location.x
            if oled:part.location.z=(t-.47)*.001
        bpy.context.view_layer.update()
        collisions('slide at '+str(t),body+moves,tables(group('left')+group('right')))
else:report['dimensions']=bounds(tables(bpy.data.objects))
print(json.dumps(report,indent=2))
(check/(sku+'-fit.json')).write_text(json.dumps(report,indent=2))
