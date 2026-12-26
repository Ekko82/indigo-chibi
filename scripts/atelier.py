"""Mesh primitives in drawing coordinates. Points are (front x, side x, front row).
All art is actual geometry or a fixed texture on the face. One front pixel=.01 m.
"""
from math import sin,cos,pi,tau,sqrt,exp,atan2
from mathutils import Vector
import bpy,bmesh
from pathlib import Path
from functools import lru_cache

ROOT=Path(__file__).resolve().parents[1]
S=.972
B=.980
def sv(v):return 258+(v-260)*S
def sy(v):return (v-258)/S+260
def bv(v):return 260+(v-260)*B
def by(v):return (v-260)/B+260
def bx(x):return 70-(x-390.35)/B
def world(p):return Vector(((p[0]-70)*.01,(p[1]-232)*.01/S,(260-p[2])*.01))
def pixel(p):return (70+p[0]*100,232+p[1]*100*S,260-p[2]*100)
def clamp(t,a=0.,b=1.):return min(b,max(a,t))
def step(a,b,t):
    v=clamp((t-a)/(b-a));return v*v*(3-2*v)
def mix(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def cat(a,b,c,d,t):
    s=t*t; r=s*t
    return tuple(v+.5*((w-u)*t+(2*u-5*v+4*w-x)*s+(-u+3*v-3*w+x)*r) for u,v,w,x in zip(a,b,c,d))
def path(ps,sub=5,closed=False,roundness=1):
    if sub<=1:return list(ps)
    n=len(ps);out=[]
    for i in range(n if closed else n-1):
        a=ps[(i-1)%n] if closed or i>0 else ps[0]
        b=ps[i];c=ps[(i+1)%n];d=ps[(i+2)%n] if closed or i+2<n else ps[-1]
        for j in range(sub):
            t=j/sub
            out.append(mix(mix(b,c,t),cat(a,b,c,d,t),roundness))
    if not closed:out.append(tuple(ps[-1]))
    return out
def sample(tab,x,smooth=True):
    if x<=tab[0][0]:return tab[0][1:]
    if x>=tab[-1][0]:return tab[-1][1:]
    for i in range(len(tab)-1):
        if tab[i][0]<=x<=tab[i+1][0]:
            a,b,c,d=tab[max(0,i-1)],tab[i],tab[i+1],tab[min(len(tab)-1,i+2)]
            h=c[0]-b[0];t=(x-b[0])/h
            if not smooth:return mix(b[1:],c[1:],t)
            return tuple((1-t)**2*((1+2*t)*v+t*(w-u)*h/(c[0]-a[0]))+
                      t*t*((3-2*t)*w+(t-1)*(z-v)*h/(d[0]-b[0]))
                      for u,v,w,z in zip(a[1:],b[1:],c[1:],d[1:]))
def val(tab,x,smooth=True):return sample(tab,x,smooth)[0]
@lru_cache(None)
def rgb(code):
    if code[0]=='#':code=code[1:]
    return tuple(bytes.fromhex(code))
def tone(stops,t):
    if t<=stops[0][0]:return rgb(stops[0][1])
    for (x,a),(y,b) in zip(stops,stops[1:]):
        if t<y:return mix(rgb(a),rgb(b),(t-x)/(y-x))
    return rgb(stops[-1][1])
def linear(col):
    if isinstance(col,str):col=rgb(col)
    v=(clamp(a/255) for a in col)
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)+(1.,)
class Atelier:
    def __init__(self):
        self.objects=[];self.materials={};self.outlines=[];self.part='head'
    def mat(self,name,c='ffffff',mode='solid',cull=False):
        if name in self.materials:return self.materials[name]
        m=bpy.data.materials.new(name);m.diffuse_color=linear(c)
        m.use_nodes=True;m.use_backface_culling=cull
        nodes=m.node_tree.nodes;nodes.clear()
        out=nodes.new('ShaderNodeOutputMaterial');out.location=(200,50)
        if mode=='color':
            n=nodes.new('ShaderNodeVertexColor');n.layer_name='Paint'
        elif mode=='image':
            n=nodes.new('ShaderNodeTexImage')
            img=bpy.data.images.load(str(ROOT/'textures'/'neutral.png'),check_existing=True)
            img.pack();n.image=img;n.extension='EXTEND'
        else:
            n=nodes.new('ShaderNodeRGB');n.outputs[0].default_value=linear(c)
        n.location=(-200,50)
        m.node_tree.links.new(n.outputs[0],out.inputs[0])
        self.materials[name]=m
        return m
    def mesh(self,name,points,faces,mat,bone=None,colors=None,uv=None,outline=None,smooth=True,coords='px',recalc=True):
        ps=[world(p) for p in points] if coords=='px' else points
        me=bpy.data.meshes.new(name);me.from_pydata(ps,[],faces);me.update()
        if isinstance(mat,str):mat=self.mat(mat,mat)
        me.materials.append(mat)
        if recalc:
            bm=bmesh.new();bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            bm.to_mesh(me);bm.free();me.update()
        if colors is not None:
            c=me.color_attributes.new(name='Paint',type='FLOAT_COLOR',domain='POINT')
            for a,col in zip(c.data,colors):a.color=linear(col)
        if uv is not None:
            layer=me.uv_layers.new(name='Face UV')
            for l in me.loops:layer.data[l.index].uv=uv[l.vertex_index]
        for p in me.polygons:p.use_smooth=smooth
        ob=bpy.data.objects.new(name,me)
        bpy.context.collection.objects.link(ob)
        ob['part']=bone or self.part;self.objects.append(ob)
        if outline:self.outlines.append((ob,*outline))
        return ob
    def tube(self,name,points,r,mat,bone=None,sub=4,closed=False,n=8,roundness=1,colors=None):
        rs=[r]*len(points) if isinstance(r,(int,float)) else r
        p=path([tuple(q)+(a,) for q,a in zip(points,rs)],sub,closed,roundness)
        vs=[];fs=[];axis=None;cols=[]
        for i,q in enumerate(p):
            center=world(q)
            v1=world(p[i-1] if i or closed else q)
            v2=world(p[(i+1)%len(p)] if closed or i+1<len(p) else q)
            t=(v2-v1).normalized()
            if axis is None:
                axis=t.cross(Vector((0,1,0)))
                if axis.length<.01:axis=t.cross(Vector((1,0,0)))
            axis=(axis-axis.dot(t)*t).normalized()
            if axis.length<.1:axis=t.orthogonal().normalized()
            a2=t.cross(axis).normalized()
            for j in range(n):
                a=tau*j/n
                vs.append(center+max(q[3],.018)*.01*(axis*cos(a)+a2*sin(a)))
                if colors is not None:cols.append(colors(i/(len(p)-1)))
        fs=grid(len(p),n,closed)
        return self.mesh(name,vs,fs,mat,bone,coords='world',colors=cols if colors is not None else None,recalc=False)
    def hulls(self):
        """Inverted backfaces, including the same sculpt and skin weights as the surface."""
        for o,c,width in self.outlines:
            mat=self.mat('Ink '+c,c,cull=True)
            me=o.data
            me.update()
            h=o.copy();h.data=me.copy();h.name=o.name+' | Ink'
            bpy.context.collection.objects.link(h)
            if h.data.shape_keys:
                layers=[k.data for k in h.data.shape_keys.key_blocks]
            else:layers=[h.data.vertices]
            normals=[v.normal.copy() for v in me.vertices]
            for k,layer in enumerate(layers):
                if k and not o.name.startswith('01 • Porcelain face'):
                    # The offset normal is local to each sculpt, including
                    # the foreshortened tips and the shortened coat.
                    tmp=bpy.data.meshes.new('Outline surface')
                    tmp.from_pydata([v.co[:] for v in layer],[],[p.vertices[:] for p in me.polygons])
                    tmp.update()
                    normals=[v.normal.copy() for v in tmp.vertices]
                    bpy.data.meshes.remove(tmp)
                for i,(v,no) in enumerate(zip(layer,normals)):
                    w=width[i] if isinstance(width,list) else width
                    if o.name=='01 • Porcelain face':
                        x,y,t=pixel(v.co)
                        # Analytic offsets keep the stroke continuous under
                        # the chin, even where the close rows change curvature.
                        axis=Vector(((x-70)/27,(y-227)/31,(92-t)/23))
                        v.co+=.0067*axis.normalized()
                    else:v.co+=.01*w*no
            if h.data.shape_keys:
                for v,b in zip(h.data.vertices,layers[0]):v.co=b.co
            h.data.flip_normals()
            for cattr in list(h.data.color_attributes):h.data.color_attributes.remove(cattr)
            for uv in list(h.data.uv_layers):h.data.uv_layers.remove(uv)
            h.data.materials.clear();h.data.materials.append(mat)
            for poly in h.data.polygons:poly.material_index=0
            h.data.update();self.objects.append(h)
def grid(rows,n,close=False,caps=True):
    fs=[(i*n+j,i*n+(j+1)%n,((i+1)%rows)*n+(j+1)%n,((i+1)%rows)*n+j)
        for i in range(rows if close else rows-1) for j in range(n)]
    if caps and not close:fs+=[tuple(reversed(range(n))),tuple((rows-1)*n+j for j in range(n))]
    return fs
def sculpt(ob,name,points):
    if not ob.data.shape_keys:ob.shape_key_add(name='Basis')
    key=ob.shape_key_add(name=name,from_mix=False)
    for v,q in zip(key.data,points):v.co=world(q)
    return key

def press(A,obs,name,points,r,mat,view='front',sub=8,offset=.13,roundness=1,bone=None):
    """Fit tapered ink strokes to the actual 3D surface, including oblique views."""
    from mathutils.bvhtree import BVHTree
    if not isinstance(obs,(list,tuple)):obs=[obs]
    trees=[BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices],
                                 [p.vertices[:] for p in o.data.polygons]) for o in obs]
    rs=[r]*len(points) if isinstance(r,(int,float)) else r
    ps=[];rr=[];miss=0
    for i,(u,v,w) in enumerate(path([(*p,r0) for p,r0 in zip(points,rs)],sub,roundness=roundness)):
        if view=='front':origin=world((u,113,v));direction=Vector((0,1,0))
        elif view=='back':origin=world((bx(u),350,by(v)));direction=Vector((0,-1,0))
        elif view=='side':origin=world((155,u,sy(v)));direction=Vector((-1,0,0))
        elif view=='rear':origin=world((u,350,v));direction=Vector((0,-1,0))
        else:raise ValueError(view)
        hits=[tree.ray_cast(origin,direction) for tree in trees]
        hits=[h for h in hits if h[0] is not None]
        if not hits:
            miss+=1
            continue
        pt,no,idx,dist=min(hits,key=lambda h:h[3])
        ps.append(pixel(pt-direction*offset*.01));rr.append(max(.018,w))
    if miss:print('Ink clipped to surface:',name,miss,'samples')
    if len(ps)>=2:return A.tube(name,ps,rr,mat,bone=bone,sub=1,n=7)
