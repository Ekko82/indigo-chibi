"""Identify the actual surface visible at selected drawing locations."""
from atelier import *
def probe(A,out):
    from mathutils.bvhtree import BVHTree
    import json
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    info={}
    for side in ('side','front','back'):
        c='x' if side=='side' else 'y'
        direction=Vector((-1,0,0)) if c=='x' else Vector((0,-1 if side=='back' else 1,0))
        locs={};indexes=['white']
        for ob in A.objects:
            if ob.name.endswith(' | Ink') or ob.name.startswith('06 •'):continue
            oe=ob.evaluated_get(deps)
            verts=[oe.matrix_world@v.co for v in oe.data.vertices]
            tree=BVHTree.FromPolygons(verts,[p.vertices[:] for p in oe.data.polygons])
            pts=[pixel(v) for v in verts]
            if side=='side':pts=[(y,sv(t)) for x,y,t in pts]
            elif side=='back':pts=[(390.35-(x-70)*B,bv(t)) for x,y,t in pts]
            else:pts=[(x,t) for x,y,t in pts]
            xlim,ylim=zip(*pts)
            indexes.append(ob.name)
            for t in range(int(min(ylim)),int(max(ylim))+1):
                for x in range(int(min(xlim)),int(max(xlim))+1):
                    start=world((x+.5,100,t+.5)) if side=='front' else world((bx(x+.5),350,by(t+.5))) if side=='back' else world((175,x+.5,sy(t+.5)))
                    p,normal,index,dist=tree.ray_cast(start,direction)
                    if p is not None:locs.setdefault(str(t),{}).setdefault(str(x),[]).append((len(indexes)-1,round(100*dist,3)))
        for row in locs.values():
            for k,values in row.items():row[k]=sorted(values,key=lambda item:item[1])
        info[side]={'objects':indexes,'rows':locs}
    (out/'rays.json').write_text(json.dumps(info,ensure_ascii=False),encoding='utf8')
