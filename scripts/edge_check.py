from atelier import *
from mathutils.bvhtree import BVHTree
import json
def inspect(A,out):
    trees=[]
    for o in A.objects:
        if not o['part']=='head' or ' | Ink' in o.name:continue
        trees.append((o.name,BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices],
            [p.vertices[:] for p in o.data.polygons])))
    result={}
    for degrees in [120,-60,105]:
        a=degrees*pi/180
        toward=Vector((-sin(a),cos(a),0))
        side=Vector((cos(a),sin(a),0))
        data=[]
        for t in range(49,86):
            starts=[]
            for x in [i*.5 for i in range(-90,-37)]:
                xx=x if degrees>0 else -x
                p=side*xx*.01-toward*1.55+Vector((0,0,(260-t)*.01))
                for name,tree in trees:
                    loc,no,id,dist=tree.ray_cast(p,toward)
                    if loc is not None:starts.append((dist,name,tuple(round(f,1) for f in pixel(loc))))
                if starts:
                    d,name,pos=min(starts)
                    data.append((t,xx,name,pos))
                    break
        result[degrees]=data
    (out/'edge.json').write_text(json.dumps(result,ensure_ascii=False),encoding='utf8')
