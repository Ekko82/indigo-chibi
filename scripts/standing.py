"""Extract a held copy of the existing front stance for VRM 1.0 viewers."""
from pathlib import Path
import bpy,sys,struct,json,math
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from export_avatar import enable
bpy.ops.wm.read_factory_settings(use_empty=True)
enable()
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
scene=bpy.context.scene
scene.frame_start=1;scene.frame_end=25;scene.render.fps=24
assert bpy.ops.import_scene.vrm(filepath=str(ROOT/'Indigo.vrm'))=={'FINISHED'}
rig=next(o for o in scene.objects if o.type=='ARMATURE')
bpy.context.view_layer.objects.active=rig
rig.select_set(True)
p=ROOT/'Indigo-Standing.vrma'
if 'export' in args:
    with bpy.data.libraries.load(str(ROOT/'Indigo.blend'),link=False) as (src,dst):
        dst.armatures=[src.armatures[0]]
    original=dst.armatures[0]
    rig.animation_data_clear()
    for bone in rig.pose.bones:
        bone.rotation_mode='QUATERNION'
    for suffix in ('Shoulder','UpperArm','LowerArm','Hand','UpperLeg','LowerLeg','Foot','Toes'):
        for direction in ('left','right'):
            name=direction+suffix
            target=rig.pose.bones[name]
            ref=original.bones[name]
            target.matrix=target.parent.matrix @ ref.parent.matrix_local.inverted() @ ref.matrix_local
            bpy.context.view_layer.update()
    for frame in (1,25):
        for bone in rig.pose.bones:
            bone.keyframe_insert('rotation_quaternion',frame=frame,group=bone.name)
            if bone.name=='hips':bone.keyframe_insert('location',frame=frame,group=bone.name)
    rig.animation_data.action.name='Standing'
    scene.frame_set(1)
    assert bpy.ops.export_scene.vrma(filepath=str(p),armature_object_name=rig.name)=={'FINISHED'}
    from notices import include_license
    include_license(p)
    with p.open('rb') as r:
        head=struct.unpack('<4sIIII',r.read(20))
        g=json.loads(r.read(head[3]))
        length,code=struct.unpack('<II',r.read(8))
        data=r.read(length)
    ex=g['extensions']['VRMC_vrm_animation']
    assert not ex.get('expressions') or not any(ex['expressions'].values())
    assert len(ex['humanoid']['humanBones'])==22
    anim=g['animations'][0]
    for item in anim['channels']:
        track=anim['samplers'][item['sampler']]
        ac=g['accessors'][track['output']];bv=g['bufferViews'][ac['bufferView']]
        off=bv.get('byteOffset',0)+ac.get('byteOffset',0)
        n={'VEC3':3,'VEC4':4}[ac['type']]
        fmt='<'+str(n)+'f'
        ref=struct.unpack_from(fmt,data,off)
        delta=max(abs(x-y) for i in range(ac['count']) for x,y in zip(ref,struct.unpack_from(fmt,data,off+n*4*i)))
        assert delta<.00001,(item,delta)
    print('DONE',p.name,'static pose',len(anim['channels']),'channels',p.stat().st_size,flush=True)
else:
    (ROOT/'checks/roundtrip').mkdir(parents=True,exist_ok=True)
    assert bpy.ops.import_scene.vrma(filepath=str(p),armature_object_name=rig.name)=={'FINISHED'}
    act=rig.animation_data.action
    scene.frame_set(12);bpy.context.view_layer.update()
    print('POSE IMPORT',act.frame_range[:],len(act.fcurves),flush=True)
    scene.render.engine='BLENDER_EEVEE_NEXT'
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
    scene.world=bpy.data.worlds.new('Test studio');scene.world.use_nodes=True
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(1,1,1,1)
    cd=bpy.data.cameras.new('Ortho');cd.type='ORTHO';cd.ortho_scale=2.92
    cam=bpy.data.objects.new('Study',cd);scene.collection.objects.link(cam);scene.camera=cam
    scene.render.resolution_percentage=100;scene.render.resolution_x=560;scene.render.resolution_y=1168
    scene.render.film_transparent=True;scene.render.dither_intensity=0
    scene.render.image_settings.color_mode='RGBA';scene.render.image_settings.file_format='PNG'
    scene.eevee.taa_render_samples=8
    for name,d in [('front',0),('three_quarter',32),('still_side',90),('still_back',180)]:
        angle=math.radians(d);cam.location=(10*math.sin(angle),-10*math.cos(angle),1.14)
        cam.rotation_euler=(Vector((0,0,1.14))-cam.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(ROOT/'checks/roundtrip'/('standing_'+name+'_raw.png'))
        bpy.context.view_layer.update()
        bpy.ops.render.render(write_still=True)
    print('DONE pose readback')
