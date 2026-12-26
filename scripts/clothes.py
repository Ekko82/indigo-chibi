"""Pattern-cut clothes in reference space. All the seam lines are mesh piping
on the garment; no body textures are projected from the watermarked artwork.
"""
import math
from atelier import *
from mathutils.geometry import tessellate_polygon
from functools import lru_cache
INK='22252d'
LINE='282a33'
SOFT='343940'
COAT='464b55'
RED='b97573'

class Tailor:
    def __init__(self,A):
        self.A=A
        self.dark=A.mat('07 | Ink black',INK)
        self.line=A.mat('07 | Blue black',LINE)
        self.soft=A.mat('07 | Fold shade',SOFT)
        self.wool=A.mat('07 | Evening wool',COAT)
        self.edge=A.mat('07 | Light facing','575d69')
        self.collar=A.mat('07 | Graphite lapels','454a55')
        self.trim=A.mat('07 | Lapel piping','242631')
        self.lining=A.mat('07 | Overcoat lining','343943')
        self.vest=A.mat('08 | Slate waistcoat','787b83')
        self.shadow=A.mat('08 | Waistcoat overlap','595f69')
        self.shirt=A.mat('08 | Warm cotton','ebebeb')
        self.shade=A.mat('08 | Cotton fold','b0b2b8')
        self.stitch=A.mat('08 | Collar stitch','696b72')
        self.silk=A.mat('08 | Periwinkle silk','8d9abd')
        self.silkshade=A.mat('08 | Creased silk','687696')
        self.iris=A.mat('08 | Silk knot','86899e')
        self.button=A.mat('09 | Aged silver','b1a197')
        self.glint=A.mat('09 | Button light','c7b8aa')
        self.warm=A.mat('10 | Blush hands','ffe7df')
        self.skin=A.mat('10 | Skin crease','d48f88')
        self.neck=A.mat('10 | Neck in shadow','ffccc1')
        self.shoe=A.mat('11 | Graphite boots','494c53')
        self.heel=A.mat('11 | Softened heel','3d434b')
        self.sole=A.mat('11 | Sole','343942')
    def pipe(self,name,pts,r=.49,m=None,sub=4,closed=False,soft=.54):
        return self.A.tube(name,pts,r,m or self.line,sub=sub,closed=closed,n=7,roundness=soft)
    def line2(self,name,ps,fn,r=.49,m=None,extra=.12,sub=5,blend=.32,closed=False):
        rr=[r]*len(ps) if isinstance(r,(int,float)) else r
        p=path([(*q,w) for q,w in zip(ps,rr)],sub,closed=closed,roundness=blend)
        return self.pipe(name,[(x,fn(x,t)-extra,t) for x,t,w in p],[w for x,t,w in p],m,sub=1,closed=closed)
    def cloth(self,name,ps,mat,f,pad=.75,line=.49,ink=None,sub=2,blend=.085):
        """Give a cut polygon thickness and interpolate each face on the curve.
        Subdivided boundary edges are shared with the thin rim."""
        p=path(ps,2,True,blend) if blend else ps
        pp=[Vector((x,t,0)) for x,t in p]
        tris=tessellate_polygon([pp])
        triangles=[[p[i] if isinstance(i,int) else tuple(i.xy) for i in tri] for tri in tris]
        for i in range(sub):
            result=[]
            for a,b,c in triangles:
                ab=mix(a,b,.5);bc=mix(b,c,.5);ca=mix(c,a,.5)
                result.extend([(a,ab,ca),(ab,b,bc),(bc,c,ca),(ab,bc,ca)])
            triangles=result
        vs=[];lookup={};fs=[]
        def vertex(p,back=0):
            key=(round(p[0],5),round(p[1],5),back)
            if key not in lookup:
                x,t=p;lookup[key]=len(vs);vs.append((x,f(x,t)+pad*back,t))
            return lookup[key]
        for tri in triangles:
            fs.append(tuple(vertex(p) for p in tri))
            fs.append(tuple(vertex(q,1) for q in reversed(tri)))
        edge=[]
        for a,b in zip(p,p[1:]+p[:1]):
            n=2**sub
            for i in range(n):
                aa=mix(a,b,i/n);bb=mix(a,b,(i+1)/n)
                fs.append((vertex(aa),vertex(bb),vertex(bb,1),vertex(aa,1)))
                edge.append((aa[0],f(*aa)-.095,aa[1]))
        ob=self.A.mesh(name,vs,fs,mat)
        if line:self.pipe(name+' | seam',edge,line,ink,sub=1,closed=True)
        return ob
    def loft(self,name,secs,mat,n=24,sub=3,outline=(INK,.75),roundness=.7):
        ps=[]
        for t,x,rx,y,ry in path(secs,sub,roundness=roundness):
            for j in range(n):
                a=tau*j/n;ps.append((x+sin(a)*rx,y-cos(a)*ry,t))
        return self.A.mesh(name,ps,grid(len(ps)//n,n),mat,outline=outline)
    def stud(self,name,x,t,fn,r=1.05,rim=.41):
        # A shallow bevel on the dark backing ring and a domed warm center.
        vs=[];n=14
        for s,dep in [(1,-.14),(1,.17),(.88,.49),(1-rim/r,.52),(.44,.7),(.09,.78)]:
            for j in range(n):
                a=j*tau/n;u=x+r*s*cos(a);v=t+r*s*sin(a)
                vs.append((u,fn(u,v)-dep,v))
        obj=self.A.mesh(name,vs,grid(6,n),self.dark)
        obj.data.materials.append(self.button);obj.data.materials.append(self.glint)
        for p in obj.data.polygons:
            if 3*n<=p.index<5*n:p.material_index=1
            if 4*n<=p.index<5*n and p.center.z>(260-t)*.01:p.material_index=2
            if p.index==5*n+1:p.material_index=1
        return obj

# row, half width, front openings, depth of edge, widest point, back
COAT_TAB=[
    (118.4,10.43,63.2,75.9,229.77,232.15,236.8),
    (120.6,13.92,57.96,81.16,228.8,231.97,237.33),
    (123.6,15.77,57.22,81.78,224.96,231.43,238.08),
    (128,18.23,58.13,80.89,220.58,230.47,239.3),
    (133,20.08,58.42,80.4,217.19,228.9,239.86),
    (139,21.26,58.66,80.33,215.28,227.91,240.3),
    (148,22.17,58.8,80.37,213.73,227.77,240.42),
    (155,22.94,58.84,80.37,213.18,227.83,240.06),
    (164,24.05,58.86,80.63,212.82,227.94,241.53),
    (172,25.36,58.72,80.83,213.09,228.23,242.92),
    (180,27.23,58.22,81.25,212.98,228.87,244.55),
    (191,29.32,57.53,81.84,212.94,229.57,245.83),
    (200,30.52,57.24,82.4,213.28,229.98,246.51),
    (206,31.15,56.91,82.82,213.69,230.11,246.31),
    (210.3,31.48,56.79,83,213.87,230.21,245.87),
    (216.1,31.69,56.6,83.12,214,230.25,244.3)]
CENTER=69.72
@lru_cache(None)
def cloth_section(t):return sample(COAT_TAB,t)
def outer_y(x,t):
    w,l,r,y,m,b=cloth_section(t)
    u=abs(x-CENTER)/w;u0=abs((r if x>CENTER else l)-CENTER)/w
    d=sqrt(max(0,1-u*u));d0=sqrt(max(.001,1-u0*u0))
    return m-(m-y)*(d/d0)**.89
def inner_y(x,t):
    # The cotton and vest turn in toward the shoulder as the neck rises.
    y=val([(115,229.63),(118,228.05),(122,225.04),(126,220.96),
           (129,219.94),(133,218.23),(140,215.42),(147,214.43),(156,214.06),
           (166,213.95),(176,214.08),(186,214.47),(195,215.12)],t)
    return y+.013*(x-69.5)**2-.42*step(138,149,t)*step(177,164,t)

def wardrobe(A):
    T=Tailor(A)
    A.part='neck'
    T.loft('10 • Neck',[(109,69.6,4.61,230,5.5),(114,69.6,6.13,230.4,6.03),
             (119,69.6,6.17,230.6,5.9),(125,69.6,4.81,230.8,5.13),
             (132,69.6,5.15,231.12,5.21)],T.neck,outline=(RED,.43))
    A.part='spine'
    # A single uninterrupted back curving around to the two free fronts.
    nv=54;vs=[];side=[];fs=[]
    row_nums=[118.4,119.1,120,120.6,121.9,123.6,125.5,128,130,133,136,139,143,148,
              151,155,159,164,168,172,176,180,185,191,196,200,202,204,206,208,210.3,213,216.1]
    def row_pt(t,i):
        w,l,r,y,m,b=cloth_section(t)
        # Separate quadrants give both the seam and widest row exact vertices.
        edge=r-CENTER if i<=nv//2 else CENTER-l
        start=math.asin(clamp(edge/w))
        v=min(i,nv-1-i)/((nv-1)/2)
        a=start+(pi-start)*v;sn=sin(a);cs=cos(a)
        x=CENTER+w*sn*(1 if i<=nv//2 else -1)
        if cs>0:d=outer_y(x,t)
        else:d=m-(b-m)*cs
        # The folded tails are lowest by the button stand; the back is longer.
        f=step(189,216.1,t)
        hem=210.84+5.22*((cs/cos(start))**1.32) if cs>0 else 210.84+7.53*(-cs)**1.47
        if cs>0:hem+=.26*step(.52,1.,cs)
        tt=t+f*(hem-216.1)
        # Sleeves lowered, fabric pulled slightly forward. The hem rises
        # towards the back in the artist's profile drawing.
        lifted=sy(215.02-.058*(d-213.68)-.00653*(d-213.68)**2)
        delta=step(174.,216.1,t)*(lifted-hem)
        return (x,d,tt),(x,d,tt+delta)
    for t in row_nums:
        for i in range(nv):
            p,q=row_pt(t,i);vs.append(p);side.append(q)
    count=len(vs)
    for v in (vs,side):
        v.extend([(CENTER+(x-CENTER)*.974,229.7+(y-229.7)*.958,t-.12) for x,y,t in v])
    for j in range(len(row_nums)-1):
        for i in range(nv-1):
            a=j*nv+i;b=a+1;c=b+nv;d=a+nv
            fs.extend([(a,b,c,d),(a+count,d+count,c+count,b+count)])
        for i in (0,nv-1):
            a=j*nv+i;fs.append((a,a+nv,a+nv+count,a+count))
    for row in (0,len(row_nums)-1):
        for i in range(nv-1):
            a=row*nv+i;fs.append((a,a+1,a+1+count,a+count))
    coat=A.mesh('07 • Double-breasted coat',vs,fs,T.wool,outline=('202129',.79))
    coat.data.materials.append(T.lining)
    for p in coat.data.polygons:
        if all(i>=count for i in p.vertices):p.material_index=1
    sculpt(coat,'Relaxed hem',side)
    # Binding follows the same sewn hem including its relaxed shape.
    def drape_pipe(name,points,relaxed,r):
        oo=T.pipe(name,points,r,T.dark,sub=1)
        p=[]
        for a,b in zip(points,relaxed):
            for j in range(7):
                x,y,z=pixel(oo.data.vertices[len(p)].co)
                p.append((x+b[0]-a[0],y+b[1]-a[1],z+b[2]-a[2]))
        sculpt(oo,'Relaxed hem',p)
    for i,label in [(0,'L'),(nv-1,'R')]:
        path0=[j*nv+i for j in range(len(row_nums))]
        drape_pipe('07 • Facing edge.'+label,
             [(vs[q][0],vs[q][1]-.18,vs[q][2]) for q in path0],
             [(side[q][0],side[q][1]-.18,side[q][2]) for q in path0],.66)
    drape_pipe('07 • Rounded hem',vs[count-nv:count],side[count-nv:count],.62)

    # A short rear collar covers the head joint and joins the lapels.
    def stand(name,sections,mat,rim):
        n=28;points=[];fs=[]
        for r,t,front,rear,d in sections:
            for i in range(n):
                a=pi*(i/(n-1)-.5)
                points.append((69.69+r*sin(a),front+(rear-front)*cos(a),t+d*(1-cos(a))))
        rows=len(sections)
        for i in range(rows):
            a=i*n;b=((i+1)%rows)*n
            for j in range(n-1):fs.append((a+j,b+j,b+j+1,a+j+1))
        for j in (0,n-1):fs.append(tuple(i*n+j for i in range(rows)))
        A.mesh(name,points,fs,mat,outline=(rim,.42))
    # The cotton yoke continues underneath the folded collar. The solid
    # lip covers the join to the shoulder in either three-quarter view.
    stand('08 • Inner collar',[(8.17,114.65,229.61,236.2,.96),
           (8.66,117.61,229.35,236.63,1.62),(9.70,119.69,228.15,236.85,1.61),
           (7.48,119.56,228.09,234.82,1.57),(7.32,114.82,229.75,234.81,1.23)],T.shirt,'575c69')
    stand('07 • Raised collar',[(9.07,119.05,228.05,237.78,2.57),
          (11.16,120.3,227.97,238.23,3.13),(13.16,124.04,225.28,238.32,3.65),
          (12.47,124.12,225.48,237.4,3.59),(8.34,119.12,228.42,236.96,2.6)],T.wool,INK)
    stand('08 • Collar stand',[(7.53,115.82,228.78,236.91,1.22),
          (9.54,118.76,227.56,237.29,2.74),(11,121.17,225.14,237.32,3.4),
          (10.35,121.29,225.37,236.52,3.54),(6.98,115.91,228.83,236.24,1.23)],T.shirt,'696b72')
    # The shoulder seam turns from the nape to the outside of each sleeve.
    for s,lab in [(-1,'R'),(1,'L')]:
        course=[];rs=[]
        for t,y,w in path([(122.01,235.34,.12),(123.99,232,.44),(127.84,227.42,.49),
                      (132.4,223.23,.49),(133.6,219,.46),(134.1,217.07,.03)],5):
            u=cloth_section(t)[0]
            lo=0.;hi=u
            if y>cloth_section(t)[4]:
                m,b=cloth_section(t)[-2:]
                hi=u*sqrt(max(.001,1-((y-m)/(b-m))**2))
            else:
                for i in range(10):
                    x=(lo+hi)*.5
                    if outer_y(CENTER+s*x,t)<y:lo=x
                    else:hi=x
            course.append((CENTER+s*(hi+.1),y,t));rs.append(w)
        T.pipe('07 • Shoulder seam.'+lab,course,rs,T.dark,sub=1)
    T.loft('08 • Shirt underneath',[(125,69.5,10.81,228.31,6.13),(132,69.5,14.5,226.51,7.7),
          (146,69.5,15.33,225.6,10.23),(158,69.5,15.6,225.6,10.62),
          (175,69.5,14.9,225.55,10.29),(186.65,69.5,14.43,225.2,9.12)],T.shirt,outline=None)
    T.cloth('08 • Shirt tails',[(58.62,129.46),(69,128.1),(80.6,129.46),(82.58,188.84),(78.39,194.18),
               (69.33,187.06),(60.6,194.14),(56.45,190.47)],T.shirt,inner_y,pad=1.14,
               line=.48,ink=T.stitch,sub=3,blend=0)
    T.line2('08 • Shirt placket',[(69.36,171),(69.43,180),(69.48,187)],inner_y,.52,T.shade)
    vest=lambda x,t:inner_y(x,t)-1.08+.44*(1-step(131,141,t))
    # The waistcoat is crossed. The V of the white shirt is framed by satin
    # piping; the two lower tips stop above the inverted V of the cotton.
    T.cloth('08 • Wrap waistcoat',[(58.38,133.14),(69.6,141.46),(80.72,133.14),(82.21,180.99),
         (69.48,172.35),(57.14,181.33)],T.vest,vest,pad=.97,line=.57,ink=T.shadow,sub=3,blend=0)
    T.line2('08 • Waistcoat bevel',[(58.52,133.95),(69.76,142.89),(80.24,134.04)],vest,.76,T.shadow,blend=.05)
    T.line2('08 • Top diagonal stitch',[(69.5,142.37),(74.21,146.78),(78.04,150.1)],vest,
            [.59,.84,.69],T.shadow,sub=5,blend=.08)
    T.line2('08 • Bottom diagonal stitch',[(58.,178.87),(69.36,170.83),(76.21,165.06)],vest,
            [.57,.73,.16],T.shadow,sub=7,blend=.08)
    T.line2('08 • Waistcoat overlap',[(69.36,170.83),(73.1,172.65),(80.96,178.59)],vest,
            [.53,.87,.42],T.shadow)
    # A solid V-shaped skin inset tucks under the collar leaves.
    skin=lambda x,t:inner_y(x,t)-.55+.34*step(126,116.1,t)
    T.cloth('10 • Throat',[(63.45,113.21),(75.72,113.21),(73.31,121.29),(69.7,125.46),(66.07,121.02)],
          T.neck,skin,pad=4.26,line=0,ink=T.skin,sub=2,blend=.22)
    collar_y=lambda x,t:inner_y(x,t)-2.56+.010*(x-69.54)**2+1.95*step(130,117.8,t)
    for lab,pts in [('R',[(56.91,122.48),(63.26,118.18),(69.6,125.22),(62.88,132.61)]),
                    ('L',[(69.63,125.28),(75.69,118.28),(82.74,122.95),(77.22,132.58)])]:
        T.cloth('08 • Folded collar.'+lab,pts,T.shirt,collar_y,pad=1.49,line=.49,ink=T.stitch,sub=2,blend=.08)
    knot_y=lambda x,t:inner_y(x,t)-2.59+.027*(x-69.72)**2
    T.cloth('08 • Diamond tie knot',[(69.75,125.3),(73.21,129.22),(71.51,131.68),
           (69.72,133.28),(66.27,129.29)],T.iris,knot_y,pad=.92,line=.46,ink=T.trim,sub=2,blend=.04)
    T.cloth('08 • Knot sheen',[(68.13,127.42),(69.55,126.32),(70.93,128.5),(70.15,129.63)],
           T.shade,lambda x,t:knot_y(x,t)-.19,pad=.32,line=0,sub=1,blend=.1)
    tie=lambda x,t:inner_y(x,t)-2.76-.81*step(144,159,t)+.024*(x-69.86)**2
    T.cloth('08 • Tie',[(68.57,132.29),(70.86,132.28),(73.44,158.75),(69.96,164.32),(66.03,158.75)],
            T.silk,tie,pad=1.83,line=.57,ink=T.line,sub=2,blend=.07)
    T.cloth('08 • Tie edge',[(70.46,132.67),(70.73,133.3),(73.14,158.14),(69.97,163.66),(72.28,157.57)],
                T.silkshade,lambda x,t:tie(x,t)-.18,pad=.22,line=0,sub=2,blend=0)
    # Two sharply folded revers on each side of the long outer coat.
    def lapel(x,t):
        y=outer_y(x,t)
        return min(y,inner_y(x,t)-.12)-.98 + 2.32*step(133,122,t)
    for sign,lab in [(-1,'R'),(1,'L')]:
        mir=lambda ps:[(x if sign==-1 else 139.25-x,t) for x,t in ps]
        T.cloth('07 • Upper lapel.'+lab,mir([(56.72,123.23),(58.07,126.9),(58.82,146.06),
                (50.16,133.31),(51.18,130.23)]),T.collar,lapel,pad=1.44,line=.57,ink=T.dark,sub=2,blend=.14)
        T.line2('07 • Upper inset.'+lab,mir([(57.74,126.62),(52.27,132.21),(58.46,143.14)]),lapel,
                [.38,.53,.31],T.trim,blend=.045)
        low=lambda x,t:lapel(x,t)-.4
        T.cloth('07 • Lower lapel.'+lab,mir([(54.77,142.61),(58.73,146.86),(58.83,172.37),
               (53.63,157.98),(48.65,149.54),(48.62,148.04)]),T.collar,low,
                pad=1.15,line=.55,ink=T.dark,sub=2,blend=.085)
        T.line2('07 • Lower inset.'+lab,mir([(55.79,144.15),(50.61,149.0),(55.18,157.31),(58.59,167.53)]),
                 low,[.46,.53,.49,.28],T.trim,sub=6,blend=.1)
    for lab,poly,line in [
        ('R',[(46.6,177.98),(50.24,178.52),(48.04,200.42),(44.71,200.02)],[(47.3,179.26),(45.39,198.94)]),
        ('L',[(87.46,178.58),(90.85,177.97),(92.94,199.95),(89.32,200.38)],[(89.95,178.95),(91.96,198.73)])]:
        pocket=lambda x,t:outer_y(x,t)-.47
        T.cloth('07 • Vertical welt.'+lab,poly,T.wool,pocket,pad=.67,line=.54,ink=T.dark,sub=2,blend=.045)
        T.line2('07 • Welt edge.'+lab,line,pocket,.23,T.edge,sub=14)
    for i,(x,t) in enumerate([(54.67,174.64),(54.61,183.45),(54.35,192.67)]):
        T.stud('09 • Button '+str(i+1),x,t,outer_y,1.49,.66)

    make_legs(T)
    make_arms(T)

def make_legs(T):
    A=T.A
    for sign,limb,letter in [(-1,'right','R'),(1,'left','L')]:
        A.part='leg:'+limb
        cx=58.72 if sign<0 else 80.12
        n=28
        # Row, outer x displacement, inside displacement, forward depth,
        # rear depth, inclination of the trouser turn-up at the heel.
        sec=[(183,9.57,10.12,217.82,239.81,0),(190,10.14,10.75,216.39,240.27,0),
             (203,10.24,10.52,216.81,240.05,0),(212,10.09,10,217.14,240.01,0),
             (219,9.99,9.93,218.16,239.74,0),(226,9.99,9.91,219.31,239.39,0),
             (232.93,10.05,9.96,219.85,239.34,0),(238.12,10.03,10.,219.37,239.61,0),
             (241.91,10.91,10.16,218.03,239.64,.23),(244.23,11.41,10.38,217.98,239.34,.65),
             (246.16,9.72,10.53,218.87,238.91,1.22),(248.38,9.63,10.51,218.94,239.26,1.91),
             (249.57,9.25,10.41,218.58,239.61,2.21),(251.17,8.71,9.43,219.47,239.08,1.72)]
        ps=[];alt=[];ww=[]
        for t,out,med,fr,bk,slope in path(sec,sub=2,roundness=.49):
            for j in range(n):
                a=tau*j/n;sn=sin(a);cs=cos(a)
                recess=.326*step(200,218,t)*(1-step(232,244,t))
                x=cx+sign*sn*(out if sn>=0 else med-recess)
                y=(fr+bk)*.5-(bk-fr)*.5*cs
                z=t+slope*(1-cs)*(.87+.25*cs)+.55*step(243,250,t)*(1-sn*sn)*(.22+cs*.78)
                # Gather the ankle while keeping the trouser fly concealed.
                z-=.74*step(242,249,t)*step(.63,.89,abs(sn))
                ps.append((x,y,z))
                ww.append(.59+.13*step(242,248,t))
                size=step(229,245,t)*step(255,250,t)
                alt.append((x+sign*size*(.42+.75*max(0,-sn)**2),y,z+1.21*size))
        obj=A.mesh('11 • Trousers.'+letter,ps,grid(len(ps)//n,n),T.wool,outline=('20242b',ww))
        sculpt(obj,'Stance',alt)
        def stitch(name,p,r,m,view='front',smooth=.34):
            ob=press(A,obj,'11 • '+name+'.'+letter,p,r,m,view,sub=5,offset=.127,roundness=smooth)
            if not ob:return
            alt=[]
            for v in ob.data.vertices:
                x,y,z=pixel(v.co);sn=sign*(x-cx)/10.4
                size=step(229,245,z)*step(255,250,z)
                alt.append((x+sign*size*(.42+.75*max(0,-sn)**2),y,z+1.21*size))
            sculpt(ob,'Stance',alt)
        a=60.63 if sign<0 else 78.52
        stitch('Front pressed seam',[(a,191.5),(a,205),(a+.12,217),(a+.14,221.75)],
               [.42,.43,.38,.08],T.soft)
        stitch('Knee fold',[(a,222.77),(a-sign*.21,231.27),(a-sign*.94,240.47)],
               [.11,.43,.25],T.soft)
        stitch('Fold at foot',[(a-sign*.63,241.52),(a-sign*.48,245.45),(a-sign*.21,250.11)],
               [.04,.56,.27],T.soft)
        if sign<0:
            tuck=[(52.3,244.63),(57.34,245.11),(55.31,246.98),(52.11,246.51),(52.3,244.63)]
            hem=[(50.29,249.61),(54.66,250.5),(61.56,250.87),(67.74,250.33)]
        else:
            tuck=[(81.12,245),(86.5,244.41),(86.49,246.84),(82.06,246.95),(81.12,245)]
            hem=[(70.92,249.83),(76.1,250.52),(83.54,250.76),(88.3,249.54)]
        stitch('Small tuck',tuck,.48,T.line)
        stitch('Turn up',hem,[.2,.63,.63,.22],T.dark)
        stitch('Band',[(cx-8.24,246.42),(cx-2.43,246.66),(cx+3.95,246.55),(cx+8.23,246.22)],
               [.12,.47,.37,.06],T.soft)
        if sign==1:
            stitch('Back diagonal',[(373.16,235.4),(374.21,238.1),(376.65,240.37)],
                   [.16,.62,.29],T.line,'back')
            stitch('Back pressed seam',[(379.5,221.41),(380.28,237.3),(381.5,252.23)],
                   [.26,.55,.58],T.line,'back')
            stitch('Back cuff',[(373.18,250.93),(379.81,252.19),(386.78,251.74)],
                   [.44,.6,.47],T.dark,'back')
            stitch('Profile tuck',[(221.47,242.26),(224.75,242.86),(226.31,244.56),
                    (221.71,245.72),(221.47,242.26)],.29,T.line,'side')
        else:
            stitch('Back pressed seam',[(400.33,218.21),(400.74,232.8),(401.29,252.75)],
                   [.34,.5,.58],T.line,'back')
            stitch('Back tuck',[(395.65,248.83),(401.76,248.69),(401.68,250.51),(396.14,250.35),(395.65,248.83)],
                   .45,T.line,'back')
            stitch('Back cuff',[(394.66,251.86),(400.51,252.02),(407.08,251.86),(409.25,250.39)],
                   [.49,.54,.57,.22],T.dark,'back')

        A.part=limb+'Foot'
        # The small shoe curves in towards the other toe in front view; the
        # squared heel and black outsole can be read from the other two views.
        sc=60.15 if sign<0 else 78.64
        sections=[(247.1,sc,5.28,220.59,234.71),(250.12,sc,6.16,220.33,234.81),
             (253.88,sc,5.82,220.36,234.4),(255.4,sc-sign*.29,5.61,220.59,234.17),
             (256.95,sc-sign*1.30,4.69,220.84,233.83),(258.19,sc-sign*2.38,3.44,221.02,233.14),
             (259.03,sc-sign*2.94,2.50,221.21,232.17),(259.41,sc-sign*3.02,1.62,221.3,231.91),
             (259.62,sc-sign*3.07,.71,221.37,231.63)]
        pts=[];stand=[];n=22
        for t,x,w,fr,bk in path(sections,sub=3,roundness=.59):
            for j in range(n):
                a=tau*j/n;sn=sin(a);cs=cos(a)
                u=step(.17,-.54,cs)*.115
                x1=x+(sc-x)*u+sign*u*.21
                w1=w+(6.09-.28*step(258,259.5,t)-w)*u
                pts.append((x1+w1*sn,(bk+fr)*.5-(bk-fr)*.5*cs,t-.56*u*step(255,259.5,t)))
                shift=step(249,254,t)
                x2=mix((pts[-1][0],),(sc+sign*.38+sn*(6.01-step(256.18,259.4,t)*.59-step(258.82,259.62,t)*.56),),shift)[0]
                stand.append((x2,pts[-1][1],t-.17*shift+.11*step(257,259.69,t)))
        foot=A.mesh('11 • Low shoe.'+letter,pts,grid(len(pts)//n,n),T.shoe,outline=('23242b',.69))
        sculpt(foot,'Stance',stand)
        foot.data.materials.append(T.heel);foot.data.materials.append(T.sole)
        for p in foot.data.polygons:
            x,y,t=pixel(p.center)
            if y>227.6:p.material_index=1
            if t>258.31:p.material_index=2

def make_arms(T):
    A=T.A
    for sign,side,lab in [(-1,'right','R'),(1,'left','L')]:
        A.part='arm:'+side
        def xx(x):return x if sign<0 else 139.16-x
        def mirror(ps):return [(xx(x),t) for x,t in ps]
        # Sleeve rings start on the shoulder cap, swell very slightly above
        # the elbow and finish with a pressed cuff. The centerline flexes in Y.
        axis=[(55.39,132.83,3.37,229.98,4.84,.42),
              (55.97,134.22,5.48,228.29,7.44,.44),
              (53.95,137.82,6.31,226.71,8.07,.55),
              (50.91,142.87,6.17,224.18,8.71,.63),
              (47.29,147.57,7.27,222.02,9.21,.72),
              (45.39,150.15,7.33,221.04,9.43,.76),
              (43.72,152.27,7.46,220.72,9.52,.73),
              (39.27,157.52,7.85,223.01,9.06,.68),
              (36.72,160.38,8.74,224.57,8.58,.61),
              (35.42,161.75,8.45,225.34,8.27,.58),
              (32.43,166.27,8.89,227.57,8.03,.57),
              (31.37,167.82,9.05,228.42,8.14,.56),
              (30.48,170.62,9.19,229.17,8.16,.536)]
        def ring(pt,n=24):
            x,t,w,y,dep,c=pt
            out=[]
            for j in range(n):
                a=tau*j/n
                u=w*sin(a)
                out.append((xx(x+u*cos(c)),y-dep*cos(a)-.5*step(141,154,t)+.42*step(153,168,t),
                            t+u*sin(c)+(.24 if sign>0 else 0)))
            return out
        ax=path(axis,sub=2,roundness=.64)
        ps=[q for p in ax for q in ring(p)]
        sleeve=A.mesh('12 • Sleeve.'+lab,ps,grid(len(ax),24),T.wool,outline=('21242b',.77))
        sleeve.data.materials.append(T.lining);sleeve.data.polygons[-1].material_index=1
        def sewn(label,points,r=.43,m=None,view='front',amount=.14,blend=.31):
            if view in ['front','rear']:points=mirror(points)
            return press(A,sleeve,'12 • '+label+'.'+lab,points,r,m or T.dark,view,sub=5,
                         offset=amount,roundness=blend)
        sewn('Small shoulder tuck',[(41.13,148.74),(41.62,147.65),(43.17,147.87),(45.12,149.33),
                                  (42.33,149.19),(41.13,148.74)],.47,T.line)
        sewn('Band at elbow',[(33.93,153.95),(39.73,157.3),(38.02,159.65),(32.22,156.14),(33.93,153.95)],
             .55,T.dark)
        sewn('Sleeve fold',[(35.16,154.48),(39.37,154.42),(42.88,154.86)],[.37,.28,.03],T.soft)
        sewn('Arm seam',[(51.57,140.04),(51.1,146.27),(48.07,156.51),(43.71,162.59)],
             [.17,.36,.48,.29],T.line)
        sewn('Cuff strap',[(27.95,160.32),(30.79,161.46),(35.12,164.81),(35.65,167.3),
                            (37.22,166.76),(40.38,168.7)],.64,T.dark,blend=.18)
        sewn('Cuff glint',[(28.97,160.92),(31.56,162.64),(34.09,164.81)],[.08,.19,.05],T.edge)
        sewn('Rear cuff strap',[(28.04,159.98),(34.57,163.22),(35.31,165.95),
                            (37.23,165.78),(40.13,168.34)],.56,T.dark,'rear',blend=.13)
        sewn('Rear shoulder tuck',[(40.69,148.98),(43,147.62),(45.13,148.93),(43.53,150.04),
             (40.69,148.98)],.46,T.line,'rear')
        sewn('Rear sleeve fold',[(35.74,154.77),(39.73,154.26),(43.15,154.94)],[.32,.32,.03],T.soft,'rear')
        # The narrow band wraps past the outward side of the sleeve. Continue
        # the rear piping round the turn to meet the front edge of the fabric.
        def stitch(name,keys,widths):
            points=[]
            for i,j in keys:
                jj=j%24
                a=int(i);b=int(jj)
                def along(k):
                    return mix(ps[k*24+b],ps[k*24+(b+1)%24],jj-b)
                pt=mix(along(a),along(a+1),i-a)
                points.append((pt[0]+sign*.11,pt[1],pt[2]))
            T.pipe('12 • '+name+'.'+lab,points,widths,T.dark,sub=3,soft=.37)
        stitch('Band join',[(18.96,20.31),(19.05,19.79),(19.47,18.56),(19.21,17.38),
                (18.89,16.23),(18.83,15.55)],[.64,.59,.55,.52,.54,.55])
        stitch('Outside fold',[(7.8,21.02),(9.7,20.52),(11.6,20.52),
                (13.0,20.4),(14.88,19.78),(16.55,19.73),(18.98,20.32)],
                [.02,.17,.34,.35,.38,.39,.35])
        stitch('Elbow fold return',[(14.38,19.86),(14.36,18.77),(14.26,17.91),
                (14.87,17.74),(15.69,17.55),(15.75,18.82),(15.79,19.71)],
                [.41,.43,.47,.48,.43,.43,.39])
        # Actual metal stud seats on the cloth. Intersect along the front
        # normal, leaving the cuff cleaner than a floating diamond.
        from mathutils.bvhtree import BVHTree
        tree=BVHTree.FromPolygons([v.co for v in sleeve.data.vertices],
                                  [p.vertices[:] for p in sleeve.data.polygons])
        def surface(x,t):
            hit=tree.ray_cast(world((x,112,t)),Vector((0,1,0)))[0]
            if hit is None:raise ValueError(('stud',x,t))
            return pixel(hit)[1]-.14
        T.stud('09 • Cuff tack.'+lab,xx(27.98),164.69 if sign<0 else 165.01,surface,1.59,.59)
        T.pipe('12 • Cuff edge.'+lab,ps[-24:],.48,T.dark,sub=1,closed=True)
        # The white shirt peeks out from the dark end of the sleeve.
        x,t,w,y,dep,c=axis[-1]
        band=[]
        for v in [-.72,.22,2.01,2.61]:
            band+=ring((x-v*sin(c),t+v*cos(c),w*.792,y+v*.2,dep*.846,c))
        A.mesh('12 • Shirt cuff.'+lab,band,grid(4,24),T.shirt,outline=('665c61',.35))
        # A tiny hand composed of a rounded palm and short overlapping thumb.
        A.part=side+'Hand'
        palm=mirror([(25.6,169.31),(31.72,173.52),(30.55,175.99),(28.63,176.92),
               (26.66,176.11),(24.54,176.1),(21.57,175.96),(20.62,175.17),(22.06,173.25),
               (23.81,171.91)])
        palm=path(palm,3,True,.85)
        hv=[]
        for factor,dy in [(.2,-2.32),(.7,-1.96),(.941,-1.04),(1.,0),(.96,1.29),(.64,2.04),(.24,2.35)]:
            for x,t in palm:
                xx1=xx(26.46)+(x-xx(26.46))*factor
                tt=173.81+(t-173.81)*factor
                hv.append((xx1,229.7+dy+(tt-173.81)*.34,tt))
        hand=A.mesh('10 • Palm.'+lab,hv,grid(7,len(palm)),T.warm,outline=('c5847e',.42))
        press(A,hand,'10 • Finger fold.'+lab,mirror([(23.97,175.92),(25.22,175.45),(26.71,175.23),
              (27.69,175.75)]),[.06,.21,.28,.13],T.skin,'front')
        T.loft('10 • Thumb.'+lab,[(172.68,xx(29.07),.86,228.2,.53),
              (174.29,xx(29.61),1.56,228.31,1.06),(175.65,xx(29.58),1.32,228.65,.81),
              (176.43,xx(29.48),.66,228.95,.51)],T.warm,n=12,sub=2,outline=('ca8780',.29))
