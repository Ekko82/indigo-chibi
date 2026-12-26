"""Build an optional, expression-free VRM 1.0 from the completed neutral scene.
The add-on is enabled only in the background Blender process.
"""
import bpy,sys,re,os,json,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def enable():
    import addon_utils
    tools=ROOT/'tools'
    if not (tools/'vrm_addon'/'__init__.py').is_file():
        raise RuntimeError('Extract the VRM add-on to tools/vrm_addon first. See README.md.')
    sys.path.insert(0,str(tools))
    if not addon_utils.check('vrm_addon')[1]:
        addon_utils.enable('vrm_addon',default_set=True)
    if not hasattr(bpy.types.Armature,'vrm_addon_extension'):raise RuntimeError('VRM add-on unavailable')
    if 'gltf' not in dir(bpy.ops.export_scene):addon_utils.enable('io_scene_gltf2',default_set=True)

def main():
    sys.path.insert(0,str(ROOT/'scripts'))
    from notices import NOTICE, URL, include_license
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'Indigo.blend'),load_ui=False)
    enable()
    scene=bpy.context.scene
    scene.frame_set(1)
    rig=next(ob for ob in scene.objects if ob.type=='ARMATURE')
    rig.animation_data_clear()
    # Pose corrections are Blender model-sheet tools. Keep the portable
    # avatar free of reference adjustments and facial controls.
    for ob in rig.children:
        if ob.type!='MESH':continue
        if ob.data.shape_keys:
            ob.data.shape_keys.animation_data_clear()
            ob.shape_key_clear()
        for attr in list(ob.keys()):
            if attr=='part':del ob[attr]
    bpy.context.view_layer.update()
    ex=rig.data.vrm_addon_extension
    ex.spec_version='1.0';vrm=ex.vrm1
    for b in rig.data.bones:
        if b.name=='root':continue
        field=re.sub('(?<!^)(?=[A-Z])','_',b.name).lower()
        getattr(vrm.humanoid.human_bones,field).node.bone_name=b.name
    vrm.humanoid.pose=vrm.humanoid.POSE_AUTO_POSE.identifier
    meta=vrm.meta;meta.vrm_name='Indigo';meta.version='1.0'
    meta.authors.clear()
    meta.authors.add().value='Ekko82'
    meta.copyright_information=NOTICE
    meta.other_license_url=URL
    meta.avatar_permission='everyone'
    meta.commercial_usage='corporation'
    meta.credit_notation='unnecessary'
    meta.allow_redistribution=True
    meta.modification='allowModificationRedistribution'
    meta.allow_excessively_violent_usage=True
    meta.allow_excessively_sexual_usage=True
    meta.allow_political_or_religious_usage=True
    meta.allow_antisocial_or_hate_usage=True
    bpy.ops.object.select_all(action='DESELECT')
    for o in [rig,*rig.children]:
        o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    dest=ROOT/'Indigo.vrm'
    result=bpy.ops.export_scene.vrm(filepath=str(dest),armature_object_name=rig.name,export_invisibles=False,
                                     export_only_selections=True,export_gltf_animations=False)
    if result!={'FINISHED'}:raise RuntimeError(str(result))
    include_license(dest)
    with dest.open('rb') as fin:
        magic,v,size,ln,t=struct.unpack('<4sIIII',fin.read(20))
        assert (magic,v,size)==(b'glTF',2,dest.stat().st_size)
        d=json.loads(fin.read(ln))
    vr=d['extensions']['VRMC_vrm'];bones=vr['humanoid']['humanBones']
    assert vr['specVersion']=='1.0'
    assert len(bones)==22
    assert vr['meta']['otherLicenseUrl']==URL and vr['meta']['allowRedistribution']
    assert not any(e.get('morphTargetBinds') for e in vr.get('expressions',{}).get('preset',{}).values())
    print('SAVED VRM',dest,len(bones),len(d['meshes']),d['extensionsUsed'],flush=True)
if __name__=='__main__':main()
