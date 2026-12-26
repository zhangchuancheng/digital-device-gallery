import bpy,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from archive import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import struct

def check(index):
    b=BOARDS[index]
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
    from collections import Counter
    labels=Counter(node['extras']['action'] for node in js)
    assert labels==Counter(o['action'] for o in objects if o.get('action'))
    if index<7:
        button={node['extras']['label'] for node in js}
        assert {'L','R','LB','RB','LT','RT','Xbox','A','B','X','Y','↑','↓','←','→'}.issubset(button)
        assert labels['stick']==2
    else:
        assert labels['swivel']==labels['extend']==2
        assert labels.get('fold',0)==int(index>=9)
    assert all(img.get('uri') is None for img in doc['images'])
    for img in images:
        name=Path(img.filepath).name
        assert (b.path/'textures'/name).read_bytes()==bytes(img.packed_file.data),name
    bounds=[o.matrix_world@v.co for o in objects if o.type=='MESH' for v in o.data.vertices]
    extents=[round(1000*(max(v[i] for v in bounds)-min(v[i] for v in bounds)),2) for i in [0,2,1]]
    bad=[o.name for o in objects if o.type=='MESH' and any(poly.area<1e-17 for poly in o.data.polygons)]
    info=dict(id=b.id,controls=dict(labels),objects=len(objects),materials=len(mats),images=len(images),triangles=tris,bytes=ln,bounds_mm=extents,degenerate=bad)
    print('RESULT',b.id,labels,extents,len(images),tris,bad)
    return info

if __name__=='__main__':
    records=[check(index) for index in range(len(BOARDS))]
    WORK.mkdir(exist_ok=True,parents=True)
    (WORK/'audit.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),'utf-8')
