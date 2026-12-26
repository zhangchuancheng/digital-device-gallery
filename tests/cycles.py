"""Source-only render for visual inspection. Never saves or exports the scene."""
from pathlib import Path
from mathutils import Vector
import bpy,sys

root=Path(__file__).resolve().parents[1]
out=root/'.checks/gallery'
keys=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['made68-eva01','deathadder4-eva01','switch-oled-totk']
def mounted(o):
    while o:
        if o.get('part')=='dock':return False
        o=o.parent
    return True
for key in keys:
    folder=next((root/'collections').glob('*/'+key))
    kind=folder.parent.name
    bpy.ops.wm.open_mainfile(filepath=str(folder/'source/master.blend'),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=8
    scene.cycles.max_bounces=4
    scene.cycles.transparent_max_bounces=24
    scene.cycles.use_denoising=True
    scene.render.resolution_x=940
    scene.render.resolution_y=580
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.film_transparent=True
    bpy.context.view_layer.update()
    coords=[]
    for o in list(scene.objects):
        if o.type in ('LIGHT','CAMERA') or not mounted(o):
            o.hide_render=True
            continue
        if not o.hide_render and o.type in ('MESH','FONT','CURVE','SURFACE'):
            coords.extend(o.matrix_world@Vector(c) for c in o.bound_box)
    low=Vector([min(v[k] for v in coords) for k in range(3)])
    high=Vector([max(v[k] for v in coords) for k in range(3)])
    center=(high+low)*.5
    size=(high-low).length
    v=Vector({'keyboards':(.32,-.625,1.22),'mice':(-.695,-.98,1.48),'headphones':(1,-1,.14)}.get(kind,(.26,-1,.15))).normalized()
    cam=bpy.data.objects.new('Inspection',bpy.data.cameras.new('Lens'))
    scene.collection.objects.link(cam)
    cam.data.type='PERSP'
    cam.data.lens=64
    cam.data.clip_start=size*.02
    cam.data.clip_end=size*10
    cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    cam.location=center+v*size*(2.02 if kind in ('keyboards','consoles') else 2.93)
    scene.camera=cam
    world=bpy.data.worlds.new('Inspection')
    scene.world=world
    world.use_nodes=True
    tree=world.node_tree
    tex=tree.nodes.new('ShaderNodeTexEnvironment')
    tex.image=bpy.data.images.load(str(root/'environments/studio_small_08.hdr'))
    bg=next(n for n in tree.nodes if n.type=='BACKGROUND')
    tree.links.new(tex.outputs[0],bg.inputs[0])
    bg.inputs[1].default_value=.77
    for direction,watts in [((-1,-1.3,1.4),37),((1.5,-.4,1),19),((1,1,.7),15)]:
        lamp=bpy.data.objects.new('Softbox',bpy.data.lights.new('Softbox','AREA'))
        scene.collection.objects.link(lamp)
        lamp.location=center+Vector(direction)*size
        lamp.rotation_euler=(center-lamp.location).to_track_quat('-Z','Y').to_euler()
        lamp.data.energy=watts*size**2
        lamp.data.size=size*1.3
    scene.render.filepath=str(out/key/'cycles.png')
    print('Source preview',key,low,high,flush=True)
    bpy.ops.render.render(write_still=True)
