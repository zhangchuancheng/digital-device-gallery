"""Steam Blender studio | -- ID [--reuse]."""
from pathlib import Path
import sys,struct
sys.path.insert(0,str(Path(__file__).parent))
sys.path.insert(1,str(Path(__file__).parent.parent/'consoles'))
import toolkit as tk
tk.directory=tk.root/'collections'/'controllers'/tk.sku
tk.art=tk.directory/'textures'
tk.refs=tk.directory/'references'
tk.check=tk.root/'.checks'/'pads-jp'
from toolkit import *
from formwork import *
import coatings

def write_assets():
    source=directory/'source'/'master.blend'
    glb=directory/'model'/'display.glb'
    for file in [source,glb]:file.parent.mkdir(parents=True,exist_ok=True)
    for image in list(bpy.data.images):
        if image.source=='FILE' and image.filepath:
            image.pack()
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active
                v.clip_start=.0001;v.clip_end=10.0
                v.region_3d.view_rotation=Vector((.27,-1,.33)).to_track_quat('Z','Y')
                v.region_3d.view_distance=.257
                v.overlay.show_overlays=False
                v.shading.color_type='TEXTURE';v.shading.type='MATERIAL'
    bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True,relative_remap=True)
    # Retain live typography in the master. Triangulate curves only for the web.
    for o in list(bpy.data.objects):
        if o.type=='FONT':
            mesh=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            q=register(bpy.data.objects.new('Lettering',mesh),o.parent,(0,0,0))
            q.matrix_local=o.matrix_local.copy()
            bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',export_apply=True,export_yup=True,export_normals=True,export_texcoords=True,export_extras=True,export_cameras=False,export_lights=False,export_materials='EXPORT',export_image_format='AUTO')
    payload=glb.read_bytes()
    doc=json.loads(payload[20:20+struct.unpack_from('<I',payload,12)[0]])
    if chroma:
        # The metallic coat is view dependent in both Blender and glTF. The
        # exporter currently retains clearcoat but may omit thin-film nodes.
        key='KHR_materials_iridescence'
        table={'pearl':(.162,430),'indigo':(.325,325),'teal':(.372,379)}
        amount,thick=table[sku.split('-')[-1]]
        if key not in doc.setdefault('extensionsUsed',[]):doc['extensionsUsed'].append(key)
        for mat in doc['materials']:
            if mat['name'] in ('Back','Face'):
                mat.setdefault('extensions',{})[key]={'iridescenceFactor':amount,'iridescenceIor':1.38,'iridescenceThicknessMinimum':thick-60,'iridescenceThicknessMaximum':thick}
        binary=payload[20+struct.unpack_from('<I',payload,12)[0]:]
        body=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode('utf8')
        body+=b' '*((-len(body))%4)
        payload=struct.pack('<4sIII4s',b'glTF',2,20+len(body)+len(binary),len(body),b'JSON')+body+binary
        glb.write_bytes(payload)
    assert all('bufferView' in i for i in doc['images'])
    extras=[v.get('extras',{}) for v in doc['nodes']]
    acts=[e['action'] for e in extras if 'action' in e]
    parts=[e['part'] for e in extras if 'part' in e]
    assert not parts and acts.count("stick")==2 and acts.count("press")>=16 and acts.count("rgb")>=1,acts
    report=dict(id=sku,objects=len(doc['nodes']),images=len(doc['images']),materials=len(doc['materials']),triangles=sum(doc['accessors'][p['indices']]['count']//3 for m in doc['meshes'] for p in m['primitives']),parts=parts,active={k:acts.count(k) for k in sorted(set(acts))},bytes=len(payload))
    (check/(sku+'.json')).write_text(json.dumps(report,indent=2))
    print(report)

check.mkdir(exist_ok=True,parents=True)
assert (refs/'sources.json').exists()
scene=setup()
if '--reuse' not in sys.argv:coatings.bake()
materials()
surface_materials()
if sony:
    import sense
    sense.build()
    # Physical depth from the optical axis. Keep rigid pivots at unit scale.
    depth=66.0/61.893
    for obj in bpy.context.scene.objects:
        obj.location.y*=depth
        if obj.type=='MESH':obj.data.transform(Matrix.Diagonal((1.,depth,1.,1.)))
    bpy.context.view_layer.update()
else:
    import pro
    pro.build()
write_assets()
