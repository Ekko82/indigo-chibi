"""Compile three poses of the same Blender scene to a compact offline WebGL mesh.
Layout: three packed xyz arrays, sRGB + sampler flag, UV, indexed triangles.
"""
from pathlib import Path
import bpy,sys,numpy as np
import gzip,json,struct
ROOT=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'Indigo.blend'),load_ui=False)
scene=bpy.context.scene
all_meshes=sorted((o for o in scene.objects if o.type=='MESH' and not o.hide_render),key=lambda o:o.name)
# All objects are attached to the same armature and material slots never change.
coords=[[],[],[]];attr=[];idx=[[],[]];offset=0
for k,frame in enumerate((1,2,3)):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    for o in all_meshes:
        ob=o.evaluated_get(deps);mesh=ob.data
        xyz=np.empty(len(mesh.vertices)*3,np.float32)
        mesh.vertices.foreach_get('co',xyz)
        transform=np.asarray(ob.matrix_world)
        xyz=xyz.reshape((-1,3))@transform[:3,:3].T+transform[:3,3]
        if k==0:
            uv=mesh.uv_layers.active
            cols=mesh.color_attributes.get('Paint')
            base={};inds=[];data=[]
            mesh.calc_loop_triangles()
            for tri in mesh.loop_triangles:
                m=mesh.materials[tri.material_index]
                cull=int(m.use_backface_culling)
                for li,vi in zip(tri.loops,tri.vertices):
                    st=uv.data[li].uv[:] if uv else (0.,0.)
                    key=(vi,tri.material_index,st)
                    out=base.get(key)
                    if out is None:
                        color=cols.data[vi].color[:] if cols else m.diffuse_color[:]
                        out=len(inds); base[key]=out
                        inds.append(vi);data.append((*color[:3],int(bool(uv)),st[0],1-st[1]))
                    idx[cull].append(out+offset)
            inds=np.array(inds,np.int32)
            data=np.array(data)
            srgb=np.where(data[:,:3]<.0031308,data[:,:3]*12.92,1.055*np.clip(data[:,:3],0,1)**(1/2.4)-.055)
            rgba=np.c_[np.rint(srgb*255),data[:,3]*255].astype('u1')
            tex=np.rint(data[:,4:]*65535).clip(0,65535).astype('<u2')
            attr.append((inds,rgba,tex))
            offset+=len(inds)
        else:
            inds=attr[len(coords[k])][0]
        coords[k].append(xyz[inds])
    print('POSE',frame,flush=True)
packed=[]
Q=13000
for v in coords:
    a=np.rint(np.concatenate(v)*Q)
    assert a.min()>-32768 and a.max()<32768
    packed.append(a.astype('<i2'))
base=packed[0]
payload=[struct.pack('<4I',len(base),len(idx[0]),len(idx[1]),Q),base.tobytes()]
for p in packed[1:]:
    delta=p.astype(np.int32)-base
    assert np.abs(delta).max()<32768
    payload.append(delta.astype('<i2').tobytes())
payload.append(np.concatenate([q[1] for q in attr]).tobytes())
payload.append(np.concatenate([q[2] for q in attr]).tobytes())
for group in idx:
    a=np.array(group,dtype='<u4')
    assert int(a.max())<len(base)
    payload.append(a.tobytes())
out=ROOT/'checks'/'viewer_mesh.gz'
out.parent.mkdir(parents=True,exist_ok=True)
out.write_bytes(gzip.compress(b''.join(payload),compresslevel=7,mtime=0))
print('DONE WEBGL',len(base),sum(map(len,idx))//3,out.stat().st_size,flush=True)
