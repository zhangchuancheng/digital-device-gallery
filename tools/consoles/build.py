"""Steam Blender background entry point. -- <product id> [--reuse] [--preview]."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from toolkit import *
import coating, handheld, dock, struct, mathutils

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
                v.region_3d.view_distance=.406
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
    assert all('bufferView' in i for i in doc['images'])
    extras=[v.get('extras',{}) for v in doc['nodes']]
    acts=[e['action'] for e in extras if 'action' in e]
    parts=[e['part'] for e in extras if 'part' in e]
    assert sorted(parts)==([] if lite else ['body','dock','left','right'])
    assert acts.count('screen')==1 and acts.count('stick')==2 and acts.count('press')>=19
    assert acts.count('stand')==int(not lite)
    report=dict(id=sku,objects=len(doc['nodes']),images=len(doc['images']),materials=len(doc['materials']),triangles=sum(doc['accessors'][p['indices']]['count']//3 for m in doc['meshes'] for p in m['primitives']),parts=parts,active={k:acts.count(k) for k in sorted(set(acts))},bytes=len(payload))
    (check/(sku+'.json')).write_text(json.dumps(report,indent=2))
    print(report)
def preview(scene):
    scene.render.resolution_x=1136
    scene.render.resolution_y=583
    scene.cycles.samples=4
    scene.render.film_transparent=False
    scene.render.image_settings.file_format='PNG'
    for x,y,z,w,power in [(-.18,-.31,.41,.37,3.25),(.19,.22,.33,.25,4.1),(.08,-.06,-.19,.21,.66)]:
        data=bpy.data.lights.new('Softbox','AREA');data.energy=power;data.size=w
        q=register(bpy.data.objects.new('Softbox',data),None,(0,0,0));q.location=Vector((x,y,z));q.rotation_euler=q.location.to_track_quat('Z','Y').to_euler()
    camera=bpy.data.cameras.new('Verification')
    camera.type='ORTHO';camera.clip_start=.001;camera.clip_end=3
    scene.camera=register(bpy.data.objects.new('Camera',camera),None,(0,0,0))
    poses={'front':(0,-1,.001),'rear':(.01,1,.03),'angle':(.42,-1,.45)}
    if not lite:poses.update({'dock':(.16,-1,.11),'cables':(.42,1,.25)})
    for name,vec in poses.items():
        use_dock=name in ['dock','cables']
        for q in bpy.data.collections:q.hide_render=(q.name=='Dock')!=use_dock
        camera.ortho_scale=(.247 if oled else .283) if use_dock else (.268 if oled else .302 if sw2 else .239)
        scene.camera.location=Vector(vec)+(Vector((0,.1,-.019)) if use_dock else Vector((0,0,0)))
        scene.camera.rotation_euler=Vector(vec).to_track_quat('Z','Y').to_euler()
        scene.render.filepath=str(check/(sku+'-'+name+'.png'))
        bpy.ops.render.render(write_still=True)
assert sku in ('switch-oled-totk','switch2-zelda40','lite-hyrule','lite-turquoise')
check.mkdir(exist_ok=True,parents=True)
scene=setup()
if '--reuse' not in sys.argv:coating.bake()
materials();handheld.build()
if not lite:dock.build_dock()
write_assets()
if '--preview' in sys.argv:preview(scene)
