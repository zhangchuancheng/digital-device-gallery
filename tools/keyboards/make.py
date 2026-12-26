import bpy,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import mill,caps,chassis

def build(index):
    b=mill.init(index)
    p=mill.palette()
    caps.install(p);chassis.construct(p)
    for ob in bpy.context.scene.objects:
        if ob.parent is None:ob.location.z-=b.height*.0005
    bpy.context.view_layer.update()
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view=area.spaces.active
                view.clip_start=.0005
                view.clip_end=60
                view.region_3d.view_distance=b.width*.0012
                view.overlay.show_overlays=False
                view.shading.color_type='TEXTURE'
                view.shading.show_cavity=True
    for img in bpy.data.images:
        if img.source=='FILE' and img.users>0:
            data=Path(img.filepath).read_bytes()
            assert img.size[0] and img.size[1],img.filepath
            img.pack(data=data,data_len=len(data))
            img.filepath='//../textures/'+Path(img.filepath).name
            for packed in img.packed_files:
                packed.filepath=img.filepath
            assert img.packed_file
    bpy.ops.wm.save_as_mainfile(filepath=str(b.path/'source'/'master.blend'),compress=True,relative_remap=False)
    bpy.ops.export_scene.gltf(filepath=str(b.path/'model'/'display.glb'),export_format='GLB',export_extras=True,
        export_texcoords=True,export_normals=True,export_yup=True,export_lights=False,export_cameras=False,
        export_apply=True,export_image_format='AUTO')
if __name__=='__main__':
    for index in sys.argv[sys.argv.index('--')+1:]:
        build(int(index))
