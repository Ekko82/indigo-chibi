"""Build Indigo from the model scripts. See README.md for the export options."""
import sys, os, math, argparse, json, time
from pathlib import Path
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from atelier import *
parser=argparse.ArgumentParser()
parser.add_argument('--only',choices=['head','body'])
parser.add_argument('--draft',action='store_true')
parser.add_argument('--scale',type=int)
parser.add_argument('--views',default='front,side,back,three_quarter,near_side,reverse')
parser.add_argument('--export',action='store_true')
parser.add_argument('--out',default='')
parser.add_argument('--plain',action='store_true')
parser.add_argument('--probe',action='store_true')
parser.add_argument('--edge',action='store_true')
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
OUT=ROOT/(args.out or (('checks/'+args.only) if args.only else 'previews'))
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene;scene.name='Indigo | 设计对照'
A=Atelier()
if args.only!='body':
    import portrait
    portrait.portrait(A)
if args.only!='head':
    import clothes
    clothes.wardrobe(A)
if not args.plain:A.hulls()
rig=None
if args.only!='head':
    import skeleton
    rig=skeleton.prepare(A)
print('SCULPT',len(A.objects),sum(len(ob.data.vertices) for ob in A.objects),flush=True)
scene.render.engine='BLENDER_EEVEE_NEXT'
scene.eevee.taa_render_samples=8 if args.draft else 32
scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
scene.view_settings.exposure=0;scene.view_settings.gamma=1
scene.world=bpy.data.worlds.new('Porcelain');scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(1,1,1,1)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=1
scene.render.film_transparent=True;scene.render.use_freestyle=False
scene.render.use_stamp_filename=False
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
scene.render.resolution_percentage=100
scale=args.scale or (4 if args.draft else 6)
scene.render.resolution_x=140*scale;scene.render.resolution_y=292*scale
scene.render.dither_intensity=0.
cd=bpy.data.cameras.new('Orthographic turnaround')
cam=bpy.data.objects.new('Camera | studio',cd);bpy.context.collection.objects.link(cam)
scene.camera=cam;cd.type='ORTHO'
angles={'front':0,'side':90,'back':180,'three_quarter':32,'near_side':62,'reverse':-38,'opposite':-90,'rear_angle':135,'still_side':90,'still_back':180,'still_3q':45,'left_rear':-120,'turn120':120,'turn300':-60,'turn105':105,'turn285':-75}
def set_pose(name):
    if rig:skeleton.set_view(rig,name)
    for ob in A.objects:
        if ob.data.shape_keys:
            for key in ob.data.shape_keys.key_blocks[1:]:
                if key.name in ('Breeze','Illustration perspective'):key.value=1 if name=='side' else 0
def set_camera(angle,fac=1.,floor=260):
    r=math.radians(angle);cd.ortho_scale=2.92/fac
    z=(floor-146)*cd.ortho_scale/292
    cam.location=(10*sin(r),-10*cos(r),z)
    cam.rotation_euler=(Vector((0,0,z))-cam.location).to_track_quat('-Z','Y').to_euler()
def set_view(name):
    set_pose(name)
    fac,floor=(S,258) if name=='side' else (B,260) if name=='back' else (1.,260)
    set_camera(angles[name],fac,floor)
    bpy.context.view_layer.update()
set_view('front')
if args.edge:
    import edge_check
    edge_check.inspect(A,OUT)
if args.probe:
    import rays
    rays.probe(A,OUT)
for view in args.views.split(','):
    if not view:continue
    set_view(view)
    scene.render.filepath=str(OUT/(view+'_raw.png'))
    bpy.ops.render.render(write_still=True)
set_view('front')
if args.export:
    assert args.only is None
    import deliver
    deliver.save(A,rig,cam,scene,set_view)
print('FINISHED',OUT,flush=True)
