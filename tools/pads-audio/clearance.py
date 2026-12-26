"""Blender headless audit of internal assembly against the exterior of the PC faceplate."""
from pathlib import Path
from mathutils.bvhtree import BVHTree
from collections import Counter
import sys,bpy,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from archive import BOARDS,WORK

for key in sys.argv[sys.argv.index('--')+1:]:
    b=BOARDS[int(key)]
    bpy.ops.wm.open_mainfile(filepath=str(b.path/'source/master.blend'),load_ui=False,use_scripts=False)
    objects=bpy.context.scene.objects
    def tree(o,mask):
        return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
            [p.vertices[:] for p in o.data.polygons if mask is None or o.data.materials[p.material_index].name.endswith(mask)])
    report={}
    for group,where in [('Front lens','moulded PC'),('Translucent lower flange','clear flange')]:
        for f in [o for o in objects if o.name.startswith(group)]:
            lens=tree(f,where); records={}
            for piece in bpy.data.collections['03 • Internal assembly'].objects:
                hits=lens.overlap(tree(piece,None))
                if not hits:continue
                pts=[piece.matrix_world@piece.data.polygons[j].center for _,j in hits]
                cells=Counter((round(c.x*200)*5,round(c.z*200)*5,-round(c.y*200)*5) for c in pts)
                records[piece.name]=dict(count=len(hits),near=cells.most_common(15))
                print(f.name,piece.name,len(hits),cells.most_common(4))
            report[f.name]=records
    assert len(report)==4
    out=WORK/(b.id+'-clearance.json')
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
