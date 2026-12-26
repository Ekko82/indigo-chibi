"""Render a full turn of the neutral mesh without changing geometry or pose."""
from pathlib import Path
from math import pi,sin,cos,radians
from mathutils import Vector
import sys,bpy
ROOT=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
count=int(args[0]) if args else 180
size=int(args[1]) if len(args)>1 else 1080
out=ROOT/'checks'/('orbit' if count>36 else 'orbit_proof')
out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'Indigo.blend'),load_ui=False)
scene=bpy.context.scene
scene.frame_set(1)
cam=scene.camera
cam.animation_data_clear();cam.data.animation_data_clear()
scene.render.resolution_percentage=100
scene.render.resolution_x=size
scene.render.resolution_y=size
scene.render.dither_intensity=0
scene.eevee.taa_render_samples=16 if count>36 else 8
scene.render.film_transparent=True
scene.render.image_settings.compression=17
cam.data.ortho_scale=2.63
z=1.117
for i in range(count):
    a=2*pi*i/count
    cam.location=(10*sin(a),-10*cos(a),z)
    cam.rotation_euler=(Vector((0,0,z))-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(out/('%04d.png'%i))
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
print('DONE Orbit',count,size,flush=True)
