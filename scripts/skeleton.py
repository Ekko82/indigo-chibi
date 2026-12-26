"""Real armature poses for the different arm poses in the turnaround drawing.

prepare(api) binds the existing solids. set_view(rig, name) chooses the neutral
A-pose or a relaxed arm pose; it never swaps or regenerates geometry.
"""
import math
import re
import bpy
from mathutils import Vector, Matrix, Quaternion


from atelier import step, pixel, world


def prepare(api):
    data = bpy.data.armatures.new('Character skeleton')
    rig = bpy.data.objects.new('Character rig', data)
    bpy.context.collection.objects.link(rig)
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')

    def bone(name, head, tail, parent=None):
        b = data.edit_bones.new(name)
        b.head, b.tail = head, tail
        if parent:
            b.parent = data.edit_bones[parent]
        return b

    bone('root', (0, 0, 0), (0, 0, .16))
    bone('hips', (0, 0, .66), (0, 0, .90), 'root')
    bone('spine', (0, 0, .90), (0, 0, 1.10), 'hips')
    bone('chest', (0, 0, 1.10), (0, 0, 1.23), 'spine')
    bone('upperChest', (0, 0, 1.23), (0, 0, 1.30), 'chest')
    bone('neck', (0, 0, 1.30), (0, 0, 1.47), 'upperChest')
    bone('head', (0, 0, 1.47), (0, 0, 2.10), 'neck')
    # L/R mesh labels are image sides; humanoid names are the avatar's sides.
    for short, side, sign in [('L', 'right', -1), ('R', 'left', 1)]:
        s = (sign*.14, .0, 1.30)
        e = (sign*.28, -.15, 1.08)
        w = (sign*.40, -.04, .92)
        bone(side+'Shoulder', (sign*.035, 0, 1.29), s, 'upperChest')
        bone(side+'UpperArm', s, e, side+'Shoulder')
        bone(side+'LowerArm', e, w, side+'UpperArm')
        bone(side+'Hand', w, (sign*.44, -.03, .87), side+'LowerArm')
        bone(side+'UpperLeg', (sign*.10, 0, .70), (sign*.11, -.01, .37), 'hips')
        bone(side+'LowerLeg', (sign*.11, -.01, .37), (sign*.11, -.02, .095), side+'UpperLeg')
        bone(side+'Foot', (sign*.11, -.02, .095), (sign*.11, -.11, .045), side+'LowerLeg')
        bone(side+'Toes', (sign*.11, -.11, .045), (sign*.11, -.145, .035), side+'Foot')

    bpy.ops.object.mode_set(mode='OBJECT')
    rig.show_in_front = False
    rig.data.display_type = 'STICK'

    # Skin is inferred from garment construction, never from visibility.
    def bind(ob):
        part=ob['part'];vgs={}
        def put(j,name,w):
            if w<=0:return
            if name not in vgs:vgs[name]=ob.vertex_groups.new(name=name)
            vgs[name].add([j],w,'REPLACE')
        if part.startswith('arm:'):
            limb=part.split(':')[1]
            for v in ob.data.vertices:
                x,y,t=pixel(v.co)
                # Blend along the bent sleeve, using transverse sections through
                # the elbow. Cuff seams and outline use the same section weights.
                along=(t-152.)*.765+(abs(x-69.58)-25.86)*.644
                f=step(-10.8,10.9,along)
                put(v.index,limb+'UpperArm',1-f)
                put(v.index,limb+'LowerArm',f)
        elif part.startswith('leg:'):
            leg=part.split(':')[1]
            for v in ob.data.vertices:
                t=260-100*v.co.z
                f=step(217,229,t)
                put(v.index,leg+'UpperLeg',1-f)
                put(v.index,leg+'LowerLeg',f)
        elif part=='spine':
            for v in ob.data.vertices:
                t=260-100*v.co.z
                a=step(131,146,t);b=step(149,167,t);c=step(172,192,t)
                put(v.index,'upperChest',1-a)
                put(v.index,'chest',a-b)
                put(v.index,'spine',b-c)
                put(v.index,'hips',c)
        else:
            if part not in data.bones:raise KeyError((ob.name,part))
            ob.vertex_groups.new(name=part).add(list(range(len(ob.data.vertices))),1.,'REPLACE')
    for ob in api.objects:
        if ob.type != 'MESH':
            continue
        bind(ob)
        modifier = ob.modifiers.new('Character skin', 'ARMATURE')
        modifier.object = rig
        modifier.use_deform_preserve_volume = False
        ob.parent = rig
    # Keep api.objects a mesh list: the build report sums mesh vertices.
    # The caller should additionally select api.rig when exporting a selection.
    api.rig = rig
    rig['neutral_pose'] = 'Traced front A-pose, bent through Y only'
    rig['side_pose'] = 'Relaxed real shoulder/upper-arm/lower-arm bones'
    rig['skeleton_bones'] = len(rig.data.bones)
    set_view(rig, 'front')
    return rig


def _set_direction(rig, name, new_head, new_direction, roll=0.):
    rest = rig.data.bones[name]
    rest_direction = rest.tail_local-rest.head_local
    q = rest_direction.rotation_difference(Vector(new_direction))
    if roll:
        q=Quaternion(Vector(new_direction).normalized(),roll) @ q
    rotation = q.to_matrix() @ rest.matrix_local.to_3x3()
    transform = rotation.to_4x4()
    transform.translation = Vector(new_head)
    rig.pose.bones[name].matrix = transform
    bpy.context.view_layer.update()


def _set_back_leg_stance(rig):
    # The rear drawing splays the knees while the small shoes stay planted.
    # Both leg segments retain their length; the hidden hip joint lowers by
    # about a quarter reference pixel to accommodate the bend.
    for side,sign in [('left',1),('right',-1)]:
        hip=rig.data.bones[side+'UpperLeg'].head_local.copy()
        ankle=rig.data.bones[side+'Foot'].head_local.copy()
        foot_matrix=rig.pose.bones[side+'Foot'].matrix.copy()
        upper=rig.data.bones[side+'UpperLeg'].length
        lower=rig.data.bones[side+'LowerLeg'].length
        knee=rig.data.bones[side+'LowerLeg'].head_local.copy()
        knee.x+=sign*.0146
        knee.z=ankle.z+math.sqrt(lower**2-(knee.x-ankle.x)**2-(knee.y-ankle.y)**2)
        hip.z=knee.z+math.sqrt(upper**2-(knee.x-hip.x)**2-(knee.y-hip.y)**2)
        _set_direction(rig,side+'UpperLeg',hip,knee-hip)
        _set_direction(rig,side+'LowerLeg',knee,ankle-knee)
        rig.pose.bones[side+'Foot'].matrix=foot_matrix
        bpy.context.view_layer.update()


def set_view(rig, name):
    for b in rig.pose.bones:
        b.rotation_mode = 'QUATERNION'
        b.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    for child in rig.children:
        if child.type!='MESH' or not child.data.shape_keys:continue
        for key in child.data.shape_keys.key_blocks[1:]:
            if key.name=='Relaxed hem':key.value=1. if name=='side' else 0.
            if key.name=='Stance':key.value=1. if name=='back' else 0.
    if name == 'back':
        rig.pose.bones['head'].location=Vector((-.0043,-.011,0.0))
        bpy.context.view_layer.update()
        for side,sign in [('left',1),('right',-1)]:
            s=rig.data.bones[side+'UpperArm'].head_local.copy()
            upper_length=rig.data.bones[side+'UpperArm'].length
            lower_length=rig.data.bones[side+'LowerArm'].length
            # Spend the neutral arm's depth bend on its longer drawn back
            # projection. Bone lengths stay fixed; cuff moves down/outward.
            if side=='left':
                # This drawn sleeve needs only about2px of lowering, while the
                # opposite cuff is visibly lower and has a longer projection.
                u=Vector((sign*.142,-.135,-math.sqrt(upper_length**2-.142**2-.135**2)))
                fore=Vector((sign*.121,.095,-math.sqrt(lower_length**2-.121**2-.095**2)))
                fore_roll=0.
                hand_z=-.040
            else:
                u=Vector((sign*.143,-.107,-math.sqrt(upper_length**2-.143**2-.107**2)))
                fore=Vector((sign*.121,.061,-math.sqrt(lower_length**2-.121**2-.061**2)))
                fore_roll=sign*math.radians(6.)
                hand_z=-.039
            _set_direction(rig,side+'UpperArm',s,u)
            _set_direction(rig,side+'LowerArm',s+u,fore,fore_roll)
            # The back view shows an almost edge-on palm below the shirt cuff.
            hand_length=rig.data.bones[side+'Hand'].length
            hand=Vector((sign*.047,math.sqrt(hand_length**2-.047**2-hand_z**2),hand_z))
            axis=hand.normalized()
            rest=rig.data.bones[side+'Hand']
            rotation=(rest.tail_local-rest.head_local).rotation_difference(hand)
            normal=rotation@Vector((0,1,0))
            flat=(Vector((0,0,1))-axis*axis.z).normalized()
            roll=math.atan2(axis.dot(normal.cross(flat)),normal.dot(flat))
            _set_direction(rig,side+'Hand',s+u+fore+Vector((sign*.004,-.004,-.006)),hand,roll*.66)
        _set_back_leg_stance(rig)
        rig['current_pose']='Back view: longer arms, low flat palms and splayed knees with planted shoes'
        return
    if name != 'side':
        rig['current_pose'] = 'neutral A-pose'
        return

    # A very small chin lift, like the drawn profile. The face, ears and
    # entire hairstyle rotate together on the same head joint.
    b=rig.pose.bones['head']
    rest=rig.data.bones['head']
    mat=Matrix.Rotation(math.radians(-1.65),4,'X')@rest.matrix_local
    mat.translation=rest.head_local+Vector((0,-.0123,-.0024))
    b.matrix=mat
    bpy.context.view_layer.update()
    for side, sign in [('left', 1), ('right', -1)]:
        shoulder = rig.data.bones[side+'Shoulder']
        origin = shoulder.head_local.copy()
        # Relax the clavicle as well as the elbow. The outward arm component
        # keeps the sleeve and palm outside the coat instead of inside it.
        shoulder_dir = Vector((sign*math.sqrt(shoulder.length**2-.015**2), 0, -.015))
        _set_direction(rig, side+'Shoulder', origin, shoulder_dir)
        s = origin+shoulder_dir
        upper_length = rig.data.bones[side+'UpperArm'].length
        lower_length = rig.data.bones[side+'LowerArm'].length
        u = Vector((sign*.172, -.067,
                    -math.sqrt(upper_length**2-.172**2-.067**2)))
        fore = Vector((sign*.054, -.009,
                       -math.sqrt(lower_length**2-.054**2-.009**2)))
        _set_direction(rig, side+'UpperArm', s, u,sign*math.radians(-32.))
        # Forearm pronation turns the diagonal rest cuff into the shallow
        # diagonal seen in profile, instead of presenting its circular mouth.
        _set_direction(rig, side+'LowerArm', s+u, fore,sign*math.radians(58.))
        # The drawing shows the fingertips turned toward the front rather
        # than hanging straight down with the forearm.
        _set_direction(rig, side+'Hand', s+u+fore+Vector((sign*.004,.024,-.012)), (sign*.019, -.047, -.037))
    rig['current_pose'] = 'relaxed side arms'
