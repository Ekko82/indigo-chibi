"""Reopen an exported file without referencing the construction functions."""
import sys,json,pathlib,math
import bpy
from mathutils import Vector
ROOT=pathlib.Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:]
ext=args[0]
folder=ROOT/'checks'/(args[1] if len(args)>1 else 'roundtrip')
folder.mkdir(parents=True,exist_ok=True)
src=ROOT/('Indigo.'+ext)
if ext=='blend':
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False)
    scene=bpy.context.scene
    scene.frame_set(1)
    assert all(im.packed_file for im in bpy.data.images if im.source=='FILE')
    print('TIMELINE',[(m.name,m.frame) for m in scene.timeline_markers])
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if ext=='glb':
        result=bpy.ops.import_scene.gltf(filepath=str(src),disable_bone_shape=True)
    else:
        sys.path.insert(0,str(ROOT/'scripts'))
        from export_avatar import enable
        enable()
        result=bpy.ops.import_scene.vrm(filepath=str(src))
    assert result=={'FINISHED'},result
    scene=bpy.context.scene
    scene.render.engine='BLENDER_EEVEE_NEXT'
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    scene.world=bpy.data.worlds.new('Test studio')
    scene.world.use_nodes=True
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(1,1,1,1)
    cd=bpy.data.cameras.new('Orthographic test')
    cam=bpy.data.objects.new('Camera',cd)
    scene.collection.objects.link(cam)
    scene.camera=cam;cd.type='ORTHO';cd.ortho_scale=2.92

scene.render.resolution_percentage=100
scene.render.resolution_x=560;scene.render.resolution_y=1168
scene.render.film_transparent=True
scene.render.image_settings.color_mode='RGBA';scene.render.image_settings.file_format='PNG'
scene.render.dither_intensity=0
scene.eevee.taa_render_samples=8
arms=[o for o in scene.objects if o.type=='ARMATURE']
assert len(arms)==1,len(arms)
rig=arms[0]
bones=set(rig.data.bones.keys())
helpers={b.custom_shape for b in rig.pose.bones if b.custom_shape}
meshes=[o for o in scene.objects if o.type=='MESH' and not o.hide_render and o not in helpers]
mats=[m for m in bpy.data.materials if m.users]
info={'file':src.name,'bytes':src.stat().st_size,'vertices':0,'triangles':0,'unweighted':0,'weight_errors':0,
      'rigged_meshes':0,'meshes':len(meshes),'bones':len(bones),'painted':0,'images':[],'materials':len(mats),'helpers':[ob.name for ob in helpers],
      'ink_materials_culled':sum(1 for m in mats if m.name.startswith('Ink ') and m.use_backface_culling)}
if ext=='vrm':
    vr=rig.data.vrm_addon_extension.vrm1
    info['humanoid']={name.value:hb.node.bone_name for name,hb in vr.humanoid.human_bones.human_bone_name_to_human_bone().items() if hb.node.bone_name}
    info['expressions']=[n for n,e in vr.expressions.all_name_to_expression_dict().items() if e.morph_target_binds]
for ob in meshes:
    mesh=ob.data
    info['vertices']+=len(mesh.vertices)
    info['triangles']+=sum(len(f.vertices)-2 for f in mesh.polygons)
    info['painted']+=int(len(mesh.color_attributes)>0)
    info['rigged_meshes']+=int(any(m.type=='ARMATURE' and m.object==rig for m in ob.modifiers))
    valid={g.index for g in ob.vertex_groups if g.name in bones}
    for v in mesh.vertices:
        s=sum(g.weight for g in v.groups if g.group in valid)
        info['unweighted']+=int(s==0)
        info['weight_errors']+=int(abs(s-1)>.0001)
for im in bpy.data.images:
    if im.source=='FILE' and im.users:info['images'].append([im.name,list(im.size),bool(im.packed_file)])
print('ROUNDTRIP',json.dumps(info),flush=True)
(folder/(ext+'.json')).write_text(json.dumps(info,indent=2,ensure_ascii=False),encoding='utf8')
views=[('front',0,1),('three_quarter',32,4),('still_side',90,6),('still_back',180,7)]
if ext=='vrm':
    cd.ortho_scale=2.92
    scene.render.resolution_x=960
    cam.location=(0,-10,1.14)
    cam.rotation_euler=(math.pi/2,0,0)
    scene.render.filepath=str(folder/'vrm_tpose.png')
    bpy.ops.render.render(write_still=True)
    scene.render.resolution_x=560
    # Replay rest arm transforms from the source in this freshly imported rig.
    # These are relative to parent bones, so the rig object need not use the
    # same world-space rotation as the original.
    source=ROOT/'Indigo.blend'
    with bpy.data.libraries.load(str(source),link=False) as (src,dst):
        dst.armatures=[src.armatures[0]]
    rest=dst.armatures[0]
    for suffix in ('Shoulder','UpperArm','LowerArm','Hand','UpperLeg','LowerLeg','Foot','Toes'):
        for s in ['left','right']:
            name=s+suffix
            b=rig.pose.bones[name]
            original=rest.bones[name]
            b.matrix=b.parent.matrix @ original.parent.matrix_local.inverted() @ original.matrix_local
            bpy.context.view_layer.update()
    assert len(info['humanoid'])==22 and not info['expressions']
assert info['weight_errors']==0 and info['rigged_meshes']==info['meshes']
if ext=='blend':views.extend([('side',90,2),('back',180,3),('reverse',-38,5)])
for view,angle,frame in views:
    if ext=='blend':
        scene.frame_set(frame)
    else:
        a=math.radians(angle)
        cam.location=(10*math.sin(a),-10*math.cos(a),1.14)
        cam.rotation_euler=(Vector((0,0,1.14))-cam.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.update()
    scene.render.filepath=str(folder/(ext+'_'+view+'_raw.png'))
    bpy.ops.render.render(write_still=True)
