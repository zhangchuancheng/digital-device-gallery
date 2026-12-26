"""Read only. Run via Blender -b -t 3 --factory-startup -noaudio --disable-autoexec -P ..."""
import bpy,sys,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
ids=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
rows=[]
for item in sorted((root/'collections').glob('*/*/product.json')):
    folder=item.parent
    if ids and folder.name not in ids:continue
    source=folder/'source/master.blend'
    if not source.exists():
        rows.append({'id':folder.name,'error':'missing blend'})
        continue
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    objects=list(bpy.context.scene.objects)
    missing=[];unchecked=[]
    for im in bpy.data.images:
        if im.source!='FILE' or not im.users:continue
        if im.packed_file:continue
        if not Path(bpy.path.abspath(im.filepath)).is_file():missing.append(im.name)
        else:unchecked.append(im.name)
    meshes=[o for o in objects if o.type=='MESH']
    row=dict(id=folder.name,blender=bpy.app.version_string,mode=bpy.context.scene.unit_settings.system,
        objects=len(objects),meshes=len(meshes),vertices=sum(len(o.data.vertices) for o in meshes),
        materials=len(bpy.data.materials),images=sum(1 for i in bpy.data.images if i.packed_file),
        actions=sum(1 for o in objects if 'action' in o),missing=missing,external=unchecked)
    print('CHECK',row,flush=True)
    if not meshes or missing or not row['actions']:row['error']='check assets'
    rows.append(row)
out=root/'.checks/gallery'
out.mkdir(exist_ok=True,parents=True)
(out/'blender.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
assert rows and not any(r.get('error') for r in rows),[r['id'] for r in rows if r.get('error')]
