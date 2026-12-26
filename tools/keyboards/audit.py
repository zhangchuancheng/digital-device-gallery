import bpy,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from archive import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import struct

def tree(obj,offset=Vector((0,0,0))):
    mat=obj.matrix_world
    return BVHTree.FromPolygons([mat@v.co+offset for v in obj.data.vertices],[f.vertices[:] for f in obj.data.polygons])

def check(index):
    b=BOARDS[index];keys,U,V=switches(b)
    bpy.ops.wm.open_mainfile(filepath=str(b.path/'source'/'master.blend'),load_ui=False)
    bpy.context.view_layer.update()
    objects=list(bpy.context.scene.objects)
    mats=list(bpy.data.materials)
    images=[img for img in bpy.data.images if img.source=='FILE' and img.users>0 and img.name!='Render Result']
    assert all(img.packed_file and img.size[0] and img.has_data for img in images),str([(img.name,bool(img.packed_file),img.has_data) for img in images])
    glb=(b.path/'model'/'display.glb').read_bytes()
    magic,version,ln,jl,kind=struct.unpack('<4sIII4s',glb[:20])
    assert (magic,version,ln,kind)==(b'glTF',2,len(glb),b'JSON')
    doc=json.loads(glb[20:20+jl])
    assert all(img.get('bufferView') is not None for img in doc['images'])
    assert all('uri' not in buff for buff in doc['buffers'])
    assert len(doc['images'])==len(images),(len(images),len(doc['images']))
    js=[node for node in doc['nodes'] if node.get('extras',{}).get('action')]
    tris=sum(doc['accessors'][prim['indices']]['count']//3 for m in doc['meshes'] for prim in m['primitives'])
    cap=[o for o in objects if o.name[0]=='K' and o.name[1:4].isdigit()]
    cap.sort(key=lambda o:o.name)
    assert len(cap)==len(keys)
    assert all(o.get('action')=='press' and o.get('label')==k.label for o,k in zip(cap,keys))
    # All moving crowns versus the same neighbour at rest. The centre socket
    # slides around the switch and is intentionally omitted from shell tests.
    other=[o for o in objects if o not in cap and o.type=='MESH' and not any(c.name.startswith('01') for c in o.users_collection)]
    static={o.name:tree(o) for o in other}
    neighbors=[tree(o) for o in cap]
    collisions=[];flat=[]
    for i,o in enumerate(cap):
        dx,dz,dy=map(float,o['move'].split(','))
        for pos,t in [('rest',neighbors[i]),('down',tree(o,Vector((dx,-dy,dz))))]:
            for j,obj in enumerate(cap):
                if i==j:continue
                if abs(o.location.x-obj.location.x)>.094 or abs(o.location.y-obj.location.y)>.024:continue
                if t.overlap(neighbors[j]):collisions.append((o.name,obj.name,pos))
            for name,body in static.items():
                if t.overlap(body):collisions.append((o.name,name,pos))
    for o in objects:
        if o.type=='MESH' and any(poly.area<1e-17 for poly in o.data.polygons):flat.append(o.name)
    info=dict(id=b.id,keys=len(keys),moves=len(js),objects=len(objects),materials=len(mats),images=len(images),triangles=tris,bytes=ln,collisions=collisions,degenerate=flat)
    print(b.id,info['keys'],len(collisions),str(collisions[:5]),'flat',len(flat))
    return info

if __name__=='__main__':
    path=WORK.parent/'audit.json'
    records={r['id']:r for r in json.loads(path.read_text(encoding='utf-8'))} if path.exists() else {}
    fresh=[check(int(n)) for n in sys.argv[sys.argv.index('--')+1:]]
    records.update({r['id']:r for r in fresh})
    path.write_text(json.dumps([records[b.id] for b in BOARDS if b.id in records],ensure_ascii=False,indent=2),'utf-8')
    assert all(not (r['collisions'] or r['degenerate']) for r in fresh), 'Check cap interference'
