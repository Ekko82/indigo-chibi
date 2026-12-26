"""Save a neutral, skinned GLB and a self-contained .blend with seven reference views."""
from pathlib import Path
from mathutils import Vector, Quaternion
import math, bpy, json, sys
from notices import LICENSE, include_license
ROOT=Path(__file__).resolve().parents[1]

def group_objects(A,rig,cam,scene):
    groups={}
    titles={'01':'01  Face','02':'02  Hair • crown','03':'03  Hair • fringe',
        '04':'04  Hair • nape','05':'05  Hair • curls','06':'06  Pencil strokes',
        '07':'07  Overcoat','08':'08  Shirt, waistcoat and tie','09':'09  Fastenings',
        '10':'10  Neck and hands','11':'11  Trousers and shoes','12':'12  Sleeves',
        '00':'00  Skeleton','13':'13  Studio'}
    for label,title in titles.items():
        collection=bpy.data.collections.new(title)
        scene.collection.children.link(collection)
        groups[label]=collection
    for ob in [*A.objects,rig,cam]:
        label='00' if ob==rig else '13' if ob==cam else ob.name[:2]
        if label not in groups: raise KeyError(ob.name)
        for col in list(ob.users_collection):col.objects.unlink(ob)
        groups[label].objects.link(ob)
    for label in ('02','03','04','05','07','08','11','12'):
        groups[label].color_tag='COLOR_05' if int(label)<=5 else 'COLOR_04'
    groups['00'].color_tag='COLOR_02'
    groups['13'].color_tag='COLOR_08'
    for mat in A.materials.values():
        mat.use_backface_culling_shadow=True
    bpy.context.view_layer.update()

def make_stills(A,rig,cam,scene,set_view):
    shots=[('front','01  正面'),('side','02  侧面 · 垂手'),('back','03  背面'),
           ('three_quarter','04  斜前'),('reverse','05  反向斜前'),
           ('still_side','06  原站姿 · 侧面'),('still_back','07  原站姿 · 背面')]
    scene.frame_start=1;scene.frame_end=len(shots);scene.render.fps=1
    cam.rotation_mode='XYZ'
    data=[]
    for i,(view,label) in enumerate(shots,1):
        scene.frame_set(i)
        set_view(view)
        scene.timeline_markers.new(label,frame=i)
        data.append((view,[(b.name,b.location.copy(),b.rotation_quaternion.copy()) for b in rig.pose.bones],
            [(k,k.value) for o in A.objects if o.data.shape_keys for k in o.data.shape_keys.key_blocks[1:]],
            cam.location.copy(),cam.rotation_euler.copy(),cam.data.ortho_scale))
    for i,(view,bones,keys,loc,rot,scale) in enumerate(data,1):
        for name,location,q in bones:
            b=rig.pose.bones[name]
            b.location=location;b.rotation_quaternion=q
            for field in ['location','rotation_quaternion']:
                b.keyframe_insert(field,frame=i,group=b.name)
        for key,value in keys:
            key.value=value;key.keyframe_insert('value',frame=i)
        cam.location=loc;cam.rotation_euler=rot;cam.data.ortho_scale=scale
        cam.keyframe_insert('location',frame=i);cam.keyframe_insert('rotation_euler',frame=i)
        cam.data.keyframe_insert('ortho_scale',frame=i)
    for action in bpy.data.actions:
        for fcurve in action.fcurves:
            for k in fcurve.keyframe_points:k.interpolation='CONSTANT'
    rig.animation_data.action.name='Indigo | Reference poses'
    rig['current_pose']='Use timeline markers • 1 to 7'
    scene.frame_set(1);bpy.context.view_layer.update()
    scene['view_guide']='1 Front / 2 Profile / 3 Rear / 4 & 5 Three-quarter / 6 & 7 Neutral, same pose as 1'
    notes=bpy.data.texts.new('先读我 • README')
    notes.write('靛蓝  /  三视图重建\n\n')
    notes.write('时间轴上的每一帧是一张静态设计对照。选择帧号，按 F12 渲染。\n')
    for i,(_,label) in enumerate(shots,1):notes.write('  '+label+'\n')
    notes.write('\n第 1、4、5、6、7 帧的姿势相同，只有相机角度不同。\n')
    notes.write('第 2、3 帧按原画调整了骨架、发丝、透视、袖口、衣摆或鞋裤轮廓。\n')
    notes.write('同一张静态脸部贴图已内嵌。无表情绑定。\n')
    notes.write('材质预览或渲染模式可以看到颜色和描边。编辑时可在视口右上角打开叠加显示，选中骨架后进入姿态模式。\n')
    notes.write('Indigo.glb 保存默认站姿。许可条款见 LICENSE 文本。\n')
    bpy.data.texts.new('LICENSE').write(LICENSE)
    return shots

def preview_workspace(scene,cam):
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            sp=area.spaces.active
            sp.clip_end=200
            sp.shading.type='MATERIAL'
            sp.shading.use_scene_lights=False
            sp.shading.use_scene_world=False
            sp.shading.studiolight_background_alpha=0
            sp.shading.background_type='WORLD'
            sp.shading.color_type='MATERIAL'
            sp.overlay.show_overlays=False
            sp.show_gizmo=False
            r=sp.region_3d
            if not r:continue
            r.view_distance=3.0
            r.view_location=(0,0,1.12)
            r.view_rotation=Quaternion((math.sqrt(.5),math.sqrt(.5),0,0))
            r.view_perspective='ORTHO'
    scene.world.color=(.83,.87,.93)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=None

def save(A,rig,cam,scene,set_view):
    set_view('front')
    group_objects(A,rig,cam,scene)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in [*A.objects,rig]:ob.select_set(True)
    bpy.context.view_layer.objects.active=rig
    params=dict(filepath=str(ROOT/'Indigo.glb'),export_format='GLB',use_selection=True,
           export_animations=False,export_cameras=False,export_lights=False,
           export_extras=False,export_apply=False,export_morph=True,export_morph_normal=False,
           export_skins=True,export_materials='EXPORT',export_normals=True,export_texcoords=True)
    if bpy.ops.export_scene.gltf(**params)!={'FINISHED'}:raise RuntimeError('GLB export failed')
    include_license(ROOT/'Indigo.glb')
    shots=make_stills(A,rig,cam,scene,set_view)
    preview_workspace(scene,cam)
    scene.render.filepath='//renders/view_'
    scene.render.resolution_x=980;scene.render.resolution_y=2044
    scene.eevee.taa_render_samples=32
    for i in bpy.data.images:
        if i.packed_file:
            i.filepath='//textures/'+i.name
            for packed in i.packed_files:
                packed.filepath=i.filepath
    path=ROOT/'Indigo.blend'
    if bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)!={'FINISHED'}:
        raise RuntimeError('Could not save Blender source')
    print('SAVED',path,flush=True)
