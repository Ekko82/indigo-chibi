"""Continuous cheeks and a sculpted fringe, crown, and nape.

The face has one UV island across nose, eyes and cheeks. Every hair form
is a solid loft, with curved cross-sections, tapered ends, ink and vertex paint.
"""
from atelier import *

INK='23253d'; EDGE='302e44'; SKIN='ffebe5'; FLESH='b57577'
CROWN=[(38,'565f82'),(46,'525d80'),(53,'4e597d'),(64,'4a5578'),(79,'4b5578'),(91,'525c7d'),(106,'606989'),(119,'69718e')]
FRINGE=[(48,'505b7f'),(59,'4b567a'),(70,'4b5578'),(78,'4f597c'),(83,'5e6784'),(90,'7b7e98'),(96.8,'918ba1'),(99,'918ba1')]
FRAME=[(48,'505b7f'),(60,'4c5679'),(75,'4b5579'),(83,'535e7e'),(91,'646985'),(103,'777990'),(111,'70758c'),(120,'5a637f')]
PALETTE=[(40,'525c80'),(68,'515c7e'),(83,'525d7f'),(106,'596381'),(117,'68708b')]

def portrait(A):
    A.part='head'
    face=A.mat('01 | Peaches and cream • neutral','ffe9e5',mode='image')
    col=A.mat('02 | Watercolour',mode='color')
    ink=A.mat('03 | Midnight pencil',INK)
    # Row, horizontal radius, center of forehead/cheek in profile, outer temple,
    # depth at the centre of each pupil, back of head, left-right offset.
    cheeks=[(58,3.0,217,224,219,235,0),(61,15,209,225,216,240,0),
            (66,22.8,205.3,228,214.7,245,0),(73,27.3,202.7,232,217.55,244,0),
            (80,29.6,202.1,232.55,217.6,243,0),(83,30.0,201.9,232.6,216.5,242.7,0),
            (86,30.45,201.7,232.6,214.92,242,0),(89,30.55,201.58,232.61,213.39,241.5,0),(91,30.6,201.55,232.6,213.35,241,0),
            (94,30.65,200.6,232.9,213.35,240.7,0),(97.4,30.6,196.52,233,213.35,240.2,0),
            (100,30.45,196.65,233,213.35,240,0),(103,30,197.8,232.95,213.35,239.4,0),
            (105.8,28.26,199.25,232.9,213.47,239,0),(108.6,25.4,201.2,232.4,214.09,237.8,.16),
            (110.1,23.48,202.35,229.46,214.42,237.5,.33),(111.65,21.57,204.32,228.07,214.63,237,.5),
            (112.83,18.8,206.15,226.92,214.95,236.5,.91),(113.85,16.2,208.45,225.82,215.81,235,1.56),
            (114.85,12.4,211.18,224.56,217.8,233.7,1.86),(115.55,8.7,213.25,223.7,219.3,232.8,1.6),
            (116.08,5.41,216.7,222.65,220.3,230,1.15),(116.27,3.35,219,222.4,221.3,227.1,1.25),
            (116.4,1.3,221.3,222.5,222,225.3,.75)]
    # Sample along an oval whose eye region is slightly flattened. A gradual
    # angular blend leaves room for both the temple and the pointed sideburns.
    def cheek_y(x,t):
        w,fr,lat,mid,bk,off=sample(cheeks,t)
        d=abs(x-69.55-off)
        a=clamp(d/w)
        q=clamp(d/30.5)
        oval=1-sqrt(max(0,1-a*a))
        brow=val([(0,0),(.16,.117),(.32,.36),(.46,.554),(.67,.792),
                  (.805,.862),(.935,.912),(1,1)],a)
        # Keep the sideward slope nearly constant beneath the iris, with
        # smooth falloff into round cheeks all the way under the chin.
        nose=198.41+.65*(fr-198)
        eye=val([(0,nose),(.105,nose+1.64),(.25,203.92+.06*(fr-198)),
                 (.35,205.78),(.46,207.55),(.56,209.19),(.633,210.35),
                 (.685,211.52),(.711,214.15),(.739,221.87),(.776,227.52),
                 (.828,229.15),(.893,230.63),(.96,231.75),(1,lat)],a)
        brow_y=fr+(lat-fr)*brow
        y=mix((brow_y,),(eye,),step(78,88,t))[0]
        y+=step(63,76,t)*step(88.5,82,t)*step(.07,.53,a)*step(.89,.58,a)*4.4
        oval_y=fr+(lat-fr)*(.76*oval+.24*a*a)
        y+=(oval_y-y)*(1-step(61,69,t))
        return y
    n=104;ps=[];uv=[];widths=[]
    rows=[58+2.5*i for i in range(8)]+[78+1.25*i for i in range(20)]+[103+13.4*(1-(1-i/19)**1.45) for i in range(20)]
    # Below the eyes interpolate *nested* rounded sections. A boundary that
    # recedes at every angle avoids the folded-up chin caused by independently
    # tapering the horizontal radius, nose and ear depth.
    for t in rows:
        w,fr,lat,mid,bk,off=sample(cheeks,t)
        for j in range(n):
            a=tau*j/n;sn=sin(a);cs=cos(a)
            x=69.55+off+w*sn
            if cs>=-1e-6:
                if t<=103:
                    y=cheek_y(x,t)
                else:
                    wi,fi,li,*_=sample(cheeks,103)
                    r0=(cheek_y(69.55+wi*sn,103)-fi)/(li-fi)
                    weight=step(103,116.8,t)
                    proportion=r0+(1-cs-r0)*weight*.31
                    y=fr+(lat-fr)*proportion
                adjusted=t
            else:
                y=lat-(bk-lat)*cs
                adjusted=t
            ps.append((x,y,adjusted))
            if cs>=-1.e-6:
                tx=clamp(x,38.1,101.9)
                uv.append(((tx-38)/64,1-(t-60)/64))
            else:uv.append((.995 if sn>=0 else .005,1-(t-60)/64))
            widths.append(.56)
    ob=A.mesh('01 • Porcelain face',ps,grid(len(rows),n),face,uv=uv,outline=(FLESH,widths))
    # A perspective correction for the deliberately compressed profile on the
    # turnaround. Both eyes keep their drawing, UVs and neutral expression.
    # Only the cheek depth and eye line differ in this pose.
    side=[]
    for i,(x,y,t) in enumerate(ps):
        w,fr,lat,mid,bk,off=sample(cheeks,t)
        a=abs(x-69.55-off)/w
        if cos(tau*i/n)>-1e-5:
            # A smooth fan of isoparametric strips keeps the painted eyelid
            # convex in the compressed profile, all the way out to the temple.
            d=abs(x-69.55-off)
            ridge=val([(62,204.61),(77,202.42),(85,202.15),(90,201.71),
                    (91.75,201.33),(93,200.87),(94,200.31),(95.6,199.76),
                    (97,198.27),(98.2,197.17),(99.7,196.98),(102.1,197.14),
                    (104.1,197.78),(106.4,198.82),(108.15,199.62),(110.4,201.69),
                    (113.4,205.53),(116.4,213.42)],sv(t)-val([(75,5.8),(89,5.1),(98,3.82),(105,2.72),(114,.86)],t))
            q=step(82.4,89,t)*step(95.3,90,t)
            span=val([(0,ridge),(1.83,ridge+(205.31-ridge)*.49),
                     (3.69,205.18+.235*(ridge-201)),(5.5,206.44+.077*(ridge-201)),
                     (7.3,210.46-2.02*q),(9.12,211.47-1.29*q),(10.87,212.38-.47*q),
                     (12.55,213.41-.21*q),(14.22,214.67-.18*q),(15.81,215.38),
                     (17.41,215.68),(18.87,216.03),(20.25,216.96),(21.62,218.81),
                     (22.88,220.39),(24.04,221.60),(25.18,222.64),(26.18,227.18),
                     (27.3,229.4),(29.22,231.06),(30.5,lat)],d)
            tt=sv(t)-val([(53,3.9),(80,5.7),(89,5.03),(94,4.53),(104.5,2.95),
                       (109,1.86),(113.2,.96),(116.4,.33)],t)
            tt+=step(80.25,89.35,t)*step(100,92.4,t)*val([(0,-.2),(4,-1.78),(5.5,-2.94),
                (7.3,-3.29),(9.12,-2.0),(10.87,-1.22),(12.55,-.89),(14.22,-.82),
                (15.81,-.76),(17.41,-.86),(18.87,-.97),(20.25,-1.15),(21.62,-.93),
                (22.88,-.46),(24.04,-.23),(25.18,-.13),(27.22,0)],d)
            tt-=step(91.5,98,t)*step(103.49,99,t)*step(19.4,23,d)*step(26.75,24.35,d)*1.64
            tt-=step(94,99,t)*step(110,104,t)*step(23,18,d)*.35
            # The head joint lifts by 1.65 degrees in this pose.
            theta=-1.65*pi/180
            depth=(span-232)/S+1.23
            height=(258-tt)/S-146.76
            yy=232+S*(depth*cos(theta)+height*sin(theta))
            zz=113+depth*sin(theta)-height*cos(theta)
            f=step(64,77,t)*step(.934,.821,a)
            y+=(yy-y)*f*step(115.3,106,t)
            y+=step(97,104,t)*step(21,12,d)*step(6,10,d)*step(109,105,t)*.41
            y-=step(106,113,t)*step(117.4,114.42,t)*step(.75,.34,a)*1.71
            t+=(zz-t)*f*step(116.4,111.8,t)
        side.append((x,y,t))
    sculpt(ob,'Illustration perspective',side)
    # Keep the back unpainted. Separate loop UVs avoid an accidental horizontal
    # copy of the eyes where the parametrization closes behind the ears.
    for poly in ob.data.polygons:
        if poly.index>=n*(len(rows)-1) or (poly.index%n in range(n//4,3*n//4)):
            for li in poly.loop_indices:ob.data.uv_layers[0].data[li].uv=(.02,.05)
    # Cuddle-sized outer ears, with painted internal crescents on the curved skin.
    for s,L in [(-1,'R'),(1,'L')]:
        vs=[];colors=[];n=22
        ps_ear=[(91.7,32.5,.22,235.2,.44),(93.1,32.65,2.3,235.84,3.85),
                (95.2,33.15,3.42,236.1,5.23),(97.7,33.2,3.66,236.2,5.36),
                (100.6,32.85,3.75,235.28,4.94),(103.4,32.0,3.69,234.13,4.25),
                (105.8,30.5,3.,233.12,3.35),(107.1,29.7,1.89,232.7,1.87),
                (108.0,29.4,.2,232.3,.5)]
        for row,dist,rx,cy,ry in path(ps_ear,3):
            for j in range(n):
                a=tau*j/n
                x=69.43+s*(dist+rx*sin(a));y=cy-ry*cos(a)
                vs.append((x-s*.82,y+1.34*(1-step(230.,241.,y))+.54,row-1.94))
                shade=exp(-((row-97.2)/4.9)**2)*(.23+.7*max(0,cos(a))+.22*max(0,sin(a)))
                inner=exp(-((row-98.7)/3.42)**2)*exp(-((y-235.33)/2.22)**2)
                colors.append(mix(mix(rgb('ffebe6'),rgb('ffc9bc'),shade),rgb('efaea6'),.76*inner))
        A.mesh('01 • Ear.'+L,vs,grid(len(vs)//n,n),col,colors=colors,outline=('814d56',.57))

    # Cross-section of the main crown from top to nape. Outside arcs are
    # determined independently in x and y, with a small offset part at the root.
    globe=[(39.38,.18,229.4,229.86,72),(39.8,4.1,225.1,234.65,72.4),
           (40.65,8.2,221,239.15,72.4),(42.8,16.05,214.55,244.3,69.75),
           (45.7,22.85,209.15,249,69.32),(49.4,27.55,204.4,254.81,69.3),
           (53.7,31.7,199.32,258.77,69.25),(59.9,35.9,194.98,262.86,69.44),
           (65.5,38.33,192.96,266.45,69.57),(70.5,39.87,193.46,267.58,69.85),
           (76.5,41.37,193.2,269.58,69.96),(82,41.85,193.7,269.98,69.91),
           (88.5,41.96,194.65,269.6,69.96),(93.5,40.81,195.1,268.38,70),
           (97.7,39.4,197.74,266.83,70),(101.6,37.35,202.2,264.54,70.04),
           (105.7,34.56,209,260.7,70.23),(109.35,30.36,215,255.24,70.52),
           (112.5,25.61,218,249.64,70.22),(115,20.08,220,248.3,70.15),
           (116.75,13.9,230,245.23,70.26),(117.36,9.48,234,242,70.17)]
    def circ(a,t,ins=0):
        w,front,rear,center=sample(globe,t)
        v=cos(a);u=sin(a)
        fullness=step(48,67,t)*step(108,100,t)*(.52+.26*step(91,98,t))
        x=center+(w-ins+fullness)*u
        y=(front+rear)*.5-((rear-front)*.5-ins)*v
        # Move the cut-out over the ear back to define a small, clear bowl.
        y+=step(87,103,t)*step(1.28,1.85,abs(a))*(1-step(2.21,2.62,abs(a)))*1.2
        # The cowlick's root gives the crown its off-centre dimple.
        t+=1.46*exp(-((x-61.8)/4.54)**2)*exp(-((t-41.3)/5.19)**2)
        # Roll the lip into the bangs where the crown meets the temples.
        r=step(54.5,rim(a)-.29,t)*step(.16,.38,abs(a))*step(1.22,.64,abs(a))
        y+=r*5.78
        x-=u*r*1.36
        return x,y,t+ins*.14
    def crown(a,t):
        c=tone(CROWN,t)
        lateral=clamp((abs(a)-.72)/.87)
        return mix(c,tone(PALETTE,t),lateral*(1-step(1.72,2.6,abs(a)))*.95)
    def rim(a):
        return val([(0,68.04),(.19,66.29),(.38,65.31),(.58,64.9),(.72,65.14),(.904,66.01),(1.09,67.79),(1.28,73.07),
                     (1.457,80.34),(1.627,84.3),(1.745,87.76),(1.81,91.47),(1.875,95.15),
                     (2,104),(2.215,111.24),(2.49,114.72),(2.79,115.91),(pi,116.18)],abs(a))
    ps=[];cs=[];ww=[];n=104;nr=30
    for inner in [False,True]:
        for k in range(nr):
            f=k/(nr-1);v=(1-cos(f*pi/2))
            for j in range(n):
                a=tau*j/n-pi;t=39.38+(rim(a)-39.38)*v
                ins=(.016+2.97*step(39.4,52,t)) if inner else 0.
                x,y,z=circ(a,t,ins)
                if abs(a)>1.75:
                    z+=.51*step(2.15,2.5,abs(a))*step(109,116,t)*(1-step(2.52,2.85,abs(a)))
                    y+=step(1.93,2.29,abs(a))*step(99,110,t)*step(2.77,2.4,abs(a))*1.88
                    z+=step(1.89,2.43,abs(a))*step(96,115,t)*(.28+1.46*step(3.06,2.53,abs(a)))
                ps.append((x,y,z+(.69*(1-step(40,49,t)) if inner else 0)))
                cs.append(crown(a,t) if not inner else tone(CROWN,t))
                ww.append((.82-.81*step(.82,.97,f)*(1-step(1.3,1.85,abs(a)))) if not inner else .022)
    count=nr*n;fs=grid(nr,n,caps=False)
    fs+= [tuple(count+i for i in reversed(q)) for q in fs]
    for i in (0,(nr-1)*n):
        for j in range(n):
            a=i+j;b=i+(j+1)%n;fs.append((a,b,b+count,a+count))
    fs+=[tuple(range(n)),tuple(range(count,count+n))]
    # Two unconnected lids at the apex; the closed bowl has only one rim.
    fs=fs[:2*(nr-1)*n]+fs[2*(nr-1)*n+n:]
    A.mesh('02 • Crown',ps,fs,col,colors=cs,outline=(INK,ww))

    # Curved flattened tresses. An interval of each row sweeps in both front
    # and profile; a lenticular thickness makes this a lock, not a ruled card.
    def panel(name,sections,palette=FRAME,blade=.58,inkcol=INK,sub=3,flat=.88,weight=None):
        n=20;pts=[];colors=[];ws=[];alt=[]
        for row,x1,y1,x2,y2,r,bow in path(sections,sub):
            dx=x2-x1;dy=y2-y1;ll=max(.0001,sqrt(dx*dx+dy*dy))
            for j in range(n):
                a=j*tau/n;u=.5-.5*cos(a);q=sin(a)
                d=bow*4*u*(1-u)+r*(1 if q>=0 else -1)*abs(q)**flat
                x=x1+u*dx+dy/ll*d;y=y1+u*dy-dx/ll*d
                # An open temple wedge from the cap to the cheek. Place each
                # lock behind the line in profile; preserve its frontal arc.
                if name in ('03 • Temple part.L','03 • Long cheek frame.L','03 • Temple wing.L'):
                    limit=val([(62,201.1),(65,204.72),(68,211.18),(71,213.57),(74,216.52),
                               (77,219.5),(80,222.54),(83,225.42),(90,226.3),(97,226.71),
                               (104,226.81),(111,226.22),(117,224.47),(120,224.10)],row)
                    if row>62:
                        y=limit+(max(.0,y-limit)*.97 if y>=limit else (y-limit)*.132)
                if name=='03 • Long cheek frame.L':
                    # A single solid with paired front / side contours.
                    lo,hi=sample([(61,206.52,215.83),(68,212.48,220.33),(75,215.82,226.53),
                                  (81,218.6,230.83),(86,217.81,233.41),(92,216.48,235.1),
                                  (97,216.19,235.43),(103,216.47,233.81),(108,217.48,231.8),
                                  (113,219.82,229.94),(117,220.45,226.11),(119.26,220.7,221.02)],row)
                    u0=step(60,72,row)
                    x+=u0*(step(83,93,row)*step(113,104,row)*(-.51+.38*u))
                    y+=(lo+(hi-lo)*u-.51*d-y)*u0
                    lo,hi=sample([(60,206.65,214.04),(67,210.84,220.88),(72,215.21,225.22),
                                   (77,221.02,229.27),(82,225.85,233.14),(86,225.85,235.89),
                                   (92,225.75,236.89),(98,225.87,235.88),(104,225.85,235.17),
                                   (109,225.84,233.04),(114,225.24,230.49),(117,224.85,227.79),
                                   (119.26,224.36,224.55)],row)
                    yy=y+(lo+(hi-lo)*u-.41*d-y)*u0
                    yy-=step(77,89,row)*step(116,105,row)*(1-u)*.8
                    zz=row+step(99,119.26,row)*3.48-step(62,74,row)*step(85,74,row)*1.16
                    alt.append((x,yy,zz))
                if name=='03 • Sweep.R':
                    y-=step(53,62,row)*step(76,66,row)*step(0,.36,u)*step(1.,.62,u)*3.36
                    x+=step(80,94,row)*step(116,100,row)*u**2*.28
                    y-=step(83,93,row)*step(117,102,row)*u**1.4*2.71
                if name.startswith('03 • Temple wing'):
                    y+=step(83,89,row)*(1-step(98,101,row))*5.12
                    x+=(-1 if name.endswith('L') else 1)*step(85,91,row)*step(101,96,row)*.91
                if name.startswith('04 • Nape bowl'):
                    y+=step(80,90,row)*(1-step(95.5,103.42,row))*1.96
                if name=='03 • Temple part.L':
                    v0=val([(54,204.52),(60,206.96),(65,209.89),(68,211.71),(71,213.52),(75,216.53),(79,220.2),(83,224.42),(87.5,227.94),(92,233.68)],row)
                    v1=val([(54,209.8),(65,219.26),(75,227.51),(82,231.21),(88,233.92),(92,234.02)],row)
                    alt.append((x,v0+(v1-v0)*u-.27*d,row-step(62,69,row)*step(87,76,row)*1.35))
                    x-=step(65,73,row)*step(88,82.8,row)*(1-u)*.54
                    y-=step(65,77,row)*step(91.07,86.03,row)*step(.79,.04,u)*7.18
                    y-=step(51,60,row)*step(76,64,row)*(1.78+1.05*(1-u))
                    y+=step(51,57,row)*step(64,59,row)*2.16
                    y-=step(57,67,row)*step(73,68,row)*3.06
                    # The right temple must clear the rise of the eyebrow at 86.
                    y0=val([(69,198.27),(73,199.35),(77,201.86),(80,203.60),(83,205.25),
                            (85,206.51),(88,207.89),(91.85,212.5)],row)
                    y+=(y0+(226.4-y0)*u-d*.94-y)*step(67.5,78,row)*step(.93,.18,u)
                    y+=step(63,77,row)*step(83.8,76,row)*step(.70,.0,u)*1.04
                if name=='03 • Parting prong':
                    # Tuck the shorter spike smoothly behind the central lock.
                    tx,ty=sample([(64,70.99,202.58),(69,70.53,202.83),(74,69.26,202.79),
                                  (78,69.07,202.81),(82,69.21,202.96),(85,69.48,203.22),
                                  (88.4,69.86,203.53)],row)
                    alt.append((tx+(u-.5)*dx*.77,ty-d*.76,row-5.11*step(64,88,row)))
                    y-=step(72,82,row)*step(90,88,row)*1.75
                    y+=(1-step(72,81,row))*step(62,67,row)*1.77
                if name=='03 • Sweep.R' and row>80:
                    y-=min(1.65,step(80,86,row)*1.65)*(1-u)
                if name=='03 • Central fringe':
                    y-=step(72,80,row)*step(96,88,row)*step(66,76,x)*2.49
                    y-=step(84,90,row)*step(97,94.4,row)*step(207,201,y)*1.25
                    if row>89: y-=step(89,93,row)*(1-step(93.6,96.6,row))*1.73*step(74.9,70.5,x)
                    y-=step(85,96,row)*step(66,75,x)*4.63
                if name.startswith('04 • Nape bowl'):
                    x=69.88+(x-69.5)*(1-.025*step(102,110,row))
                    y-=step(105,113,row)*.29
                z=row
                if name=='03 • Central fringe':
                    x+=step(90,94,row)*step(77,73,x)*step(67,70,x)*.62
                    z-=step(91,94,row)*step(97.2,94.6,row)*step(74.4,69,x)*.6
                if name=='03 • Central fringe':
                    # The second view foreshortens the broad lock into a
                    # drooping leaf. Its two ridges taper to a single tip.
                    yy0,yy1,zz=sample([(50,208.2,214.8,50),(56,202.31,210.5,56),
                         (62,196,208.48,62),(66,193.22,210.84,65.21),
                         (70,192.91,210.86,67.26),(75.3,193.15,209.97,72.73),
                         (79.8,193.08,209.35,77.13),(83.22,192.85,209.26,80.74),
                         (86.6,194.5,208.54,83.84),(90.1,197.22,207.92,87.36),
                         (92.4,199.16,207.36,89.56),(94.1,201.03,207.04,91.62),
                         (95.8,203.19,206.84,93.34),(97.17,206.48,206.71,94.26)],row)
                    yy=yy0+(yy1-yy0)*u-.42*r*q
                    # The tip clears the cheek in profile along the horizontal axis.
                    xx=x+step(77.2,94,row)*step(209,202,yy)*5.79+step(66,78,row)*step(97.16,93,row)*step(203,207,yy)*5.16
                    alt.append((xx,yy,zz))
                    # Smooth side silhouette in neutral without changing the
                    # double-pointed crest in front view.
                    front,back=sample([(59,197.61,200.16),(64,194.72,201.03),(70,193.58,203.26),
                              (76,193.18,204.35),(80,193.89,204.32),(83.22,194.67,203.22),
                              (86.6,195.38,201.35),(90.1,195.94,200.92),(92.4,196.36,200.63),
                              (94.1,196.53,200.18),(95.8,196.45,199.81),(97.17,197.78,198.07)],row)
                    # A smoothly tapered depth profile keeps its edge from
                    # curling toward the viewer when seen from behind.
                    y+=step(56,72,row)*(front+(back-front)*u-.52*d-y)
                    y-=step(91.4,95.8,row)*step(97.35,95.8,row)*step(74.3,70.,x)*.42
                pts.append((x,y,z))
                c=tone(palette,row)
                if weight:c=weight(row,x,y,c)
                c=tuple(v+(.9*q if row>81 else 0.) for v in c)
                if name=='03 • Sweep.R':
                    # Indigo occlusion reflected on the inside lip of the fringe.
                    center=val([(86,50.14),(89,47.99),(92,44.89),(94,44.41),
                                (96,44.87),(99,45.47),(101,45.65),(104,46.11)],row)
                    reach=val([(85,.4),(88,1.65),(92,1.96),(94,2.15),(97,1.93),(101,1.3),(105,.61)],row)
                    shade=step(center-reach*.73-.42,center-reach*.61+.33,x)*step(85.8,91,row)*step(102.1,97,row)*step(.61,.97,u)*step(-.38,.41,q)
                    c=mix(c,rgb('211a25'),shade*.90)
                if name=='03 • Long cheek frame.L':
                    center=val([(84,91.46),(89,92.39),(94,92.83),(99,92.77),(105,91.82)],row)
                    shade=step(center+1.94,center+.26,x)*step(83,89.3,row)*step(104,97,row)*step(.41,.05,u)*step(-.6,.61,q)
                    c=mix(c,rgb('241e2d'),shade*.80)
                colors.append(c)
                thick=val(blade,row) if isinstance(blade,list) else blade
                if name=='03 • Long cheek frame.L':
                    thick*=.43+.57*abs(cos(a))**.6
                if name=='03 • Central fringe':
                    thick*=.77+.23*abs(cos(a))**.6
                    thick+=step(91.5,94.4,row)*step(97.3,95.4,row)*.23
                ws.append(thick)
        ob=A.mesh(name,pts,grid(len(pts)//n,n),col,colors=colors,outline=(inkcol,ws))
        if alt:sculpt(ob,'Illustration perspective',alt)
        return ob
    # Frontal left sweep and point at the cheek. Its mate faces the other way.
    panel('03 • Sweep.R',[
        (54,49,211,61,204,1.4,.55),(60,43.5,211,60.1,199.4,1.8,1.2),
        (65,39.5,214.4,59.68,198.56,1.68,1.6),(70,36.65,217.32,59.2,197.6,2.2,1.84),
        (75.3,36.44,222.22,57.65,196.6,2.24,2.2),(80.2,36.75,225.8,55.55,197.2,2.18,2.14),
        (84.6,37.63,228.7,53.08,198.4,2.1,1.22),(88.55,37.6,231.86,49.28,201.9,1.9,1.26),
        (91.87,37.88,232.35,44.76,208.67,1.89,1.43),(94.82,38.32,233.15,44.01,217.67,1.67,1.0),
        (99,38.64,233.32,45.25,218.82,1.48,.8),(103.8,39.78,233,46.39,218.83,1.69,.7),
        (108.5,41.2,231.7,47.63,218.49,1.15,.55),(113.9,44.8,228.7,49.27,217.72,1.05,.2),
        (116.6,47.65,223.4,50.26,217.5,.7,.09),(118.5,50.79,217.9,50.94,217.39,.07,.0)
        ],FRAME,[(52,.035),(70,.3),(81,.63),(92,.75),(114,.69),(119,.26)])
    panel('03 • Long cheek frame.L',[
        (54,81.6,202.8,86.9,209.5,2,.43),(60,83.1,204.7,93.7,211.37,2.1,1.48),
        (64,87.3,208.7,97.1,217.63,2.05,1.63),(70,88.73,210,101.73,221,2,1.1),
        (75,90.14,214.33,103.79,226.3,1.9,1.22),(80,91.38,218.29,103.43,230.32,1.8,1.09),
        (85,92.16,222.67,101.7,233.63,1.93,1.64),(90,93.07,223.95,100.96,235.67,2,1.56),
        (96.7,93.41,224.08,100.49,235.31,1.87,1.33),(102.25,92.93,223.16,99.45,234.55,1.8,1.0),
        (108.22,91.48,223.03,97.73,232.86,1.44,.85),(113.4,90.35,223.51,94.88,229.98,.92,.58),
        (116.95,89.26,224.60,91.82,227.78,.6,.25),(119.26,88.36,224.04,88.61,224.32,.075,0.)
        ],FRAME,[(50,.015),(66,.025),(72,.18),(84,.61),(97,.69),(112,.53),(119.5,.31)])
    # A sweeping central triangular lock with a little cut-in and its slim
    # right prong, each buried under the crown above the visible parting.
    panel('03 • Central fringe',[
        (50.,62,209,76,207,1,.9),(56,60.5,203.15,77.7,202.07,2.13,1.76),
        (62,59.3,199.55,80.66,200.6,2.14,2.5),(66,57.86,196.71,81.92,203.53,2.11,1.63),
        (70,57.61,195.28,81.95,206.6,1.97,1.21),(75.3,57.89,194.45,81.73,207.25,1.84,1.41),
        (79.8,58.66,195.17,78.46,206.79,1.99,1.98),(83.22,59.55,196.46,75.9,206.99,1.96,2.85),
        (86.6,60.61,199,75.61,204.94,1.97,3.49),(90.1,62.16,200.04,75.53,205.14,1.42,3.12),
        (92.4,64.16,200.63,75.52,205.06,1.14,2.2),(94.1,66.34,199.15,75.52,204.39,.95,.49),
        (95.8,69.85,200.61,75.55,204.5,.67,.26),(97.17,75.39,204.47,75.64,204.61,.095,0)
        ],FRINGE,[(50,.02),(62,.05),(71,.34),(77,.65),(87,.64),(93,.75),(97,.34)])
    panel('03 • Parting prong',[
        (64,73.6,201,78.6,204,1.8,.14),(69,74.4,200.5,81.01,208.3,2.6,1),
        (74.2,74.11,202.52,81.2,208.53,2.32,.92),(78.32,74.43,203.05,82.06,207.82,1.98,.87),
        (82.4,75.34,203.82,82.13,207.26,2.,.7),(85.4,79.66,204.66,82.64,206.72,1.34,.41),
        (88.4,82.98,205.88,83.13,206.14,.085,.04)
        ],[(60,'4c5679'),(79,'4d5779'),(89,'626a87')],[(60,.015),(76,.26),(83,.57),(88.4,.37)])
    panel('03 • Temple part.L',[
        (54,77,207,85,209.4,1.5,.3),(59,77.9,205.4,88.6,208.8,1.9,.44),
        (64,76.73,203.4,95.4,213.16,2.47,1.97),(68.1,78.15,205.15,98.82,218,2.17,2.18),
        (73.82,82.63,207.5,102.28,225.73,2.6,1.82),(78.96,84.77,210.82,102.8,228.86,2.62,1.64),
        (83.22,86.77,213.02,101.91,232.65,2.56,1.46),(87.6,89.66,218.64,99.31,233.45,1.98,.98),
        (91.19,93.16,224.27,94.21,226.64,.25,.25)],
        [(50,'505b7d'),(65,'4b5678'),(80,'4d5779'),(92,'525c7e')],[(52,.02),(72,.04),(78,.39),(86,.58),(92,.22)])
    # Deep scallops surrounding the ears leave only a fine pink crescent.
    for s,lab in [(-1,'R'),(1,'L')]:
        def sym(secs):
            return [(t,69.52+s*a,b,69.52+s*c,d,r,k*s) for t,a,b,c,d,r,k in secs]
        # One uninterrupted outer arc runs from above the ear, around the
        # concha, down to the lower nape. A second small lock fills the brow.
        panel('03 • Temple wing.'+lab,sym([
           (59,26.6,215.5,32.9,222.1,1.8,.55),(66,29.5,213.3,36.77,227.3,2.35,1.91),
           (72,30.67,214.93,39.08,230.29,2.18,1.62),(78,32.2,219.58,40.14,231.07,2.16,1.64),
           (83,32.1,223.27,39.98,232.3,2.12,1.45),(86,30.27,224.11,40.14,234,1.21,1.22),
           (88,30.4,225.14,39.39,235.03,1.12,.98),(90,31.91,226.45,38.57,235.34,.92,.67),
           (92.1,34.51,229.64,36.13,234.12,.58,.25),(93.6,35.55,234.1,35.92,234.38,.06,.02)
           ]),PALETTE,[(52,.015),(73,.02),(83,.07),(90,.12),(95,.04)])
        panel('04 • Nape bowl.'+lab,sym([
           (73,27,237,37.56,240.3,2.44,1.4),(82,29.6,229.7,40.31,236.35,2.32,1.31),
           (86,29.87,228.41,40.41,236.04,2.11,1.14),(89.4,30.55,230.54,39.65,236.88,2.05,1.07),
           (92.5,34.67,236.25,39.21,239.88,2.05,1.37),(95.59,36,239.78,38.06,242.64,1.55,.66),
           (98.61,35.79,239.85,37.29,243.7,1.52,.61),(100.71,33.97,238.84,36.69,244.22,1.62,.72),
           (103.32,29.53,236.91,35.14,245.61,2.37,.93),(106.62,26.51,235.69,32.94,247.11,2.78,1.36),
           (110.9,21.71,235.78,28.34,247.3,2.42,1.08),(114.79,19.8,235.69,22.4,244.13,1.72,.54),
           (116.16,19.3,236.21,19.77,240.07,.42,.22)
           ]),PALETTE,[(73,.012),(84,.03),(90,.41),(94,.87),(103,.91),(110,.61),(116.7,.23)])
    # Soft interior at the part. The overlapping tresses leave a sliver of
    # background at a 75-degree angle if the scalp stops above the hairline.
    core=[];shades=[];ns=32
    for t,cx,rx,cy,ry in [(57,69.74,6,207.71,1.33),(62,69.38,11.82,202.02,4.65),
              (66,69.54,14.78,201.87,5.68),(69,69.19,13.17,201.07,5.41),
              (72,68.21,12.77,201.36,5.38),(74.7,68.6,9.34,201.16,4.28),
              (77.4,68.79,5.61,201.55,2.63),(79,68.89,3.59,201.54,1.67)]:
        for j in range(ns):
            a=tau*j/ns
            core.append((cx+rx*sin(a),cy-ry*cos(a),t))
            shades.append(tone(FRINGE,t))
    A.mesh('03 • Hairline',core,grid(len(core)//ns,ns),col,colors=shades)
    # Round the join where the fringe meets the temple, with one smooth
    # limit shared by the two solids. It is tangent to the crown at row 56.
    for ob in A.objects:
        if ob.name not in ('02 • Crown','03 • Temple part.L','03 • Long cheek frame.L',
                            '03 • Temple wing.L','03 • Central fringe'): continue
        key=ob.data.shape_keys.key_blocks[0] if ob.data.shape_keys else None
        for v in ob.data.vertices:
            x,y,t=pixel(v.co)
            if x<69 or t<49 or t>81 or y>229:continue
            along=.50*(x-70)-.866025*(y-232)/S
            bound=val([(49,27.71),(54,33.24),(56,34.52),(59,35.26),
                       (62,35.48),(66,35.17),(70,34.09),(74,33.01),(78,32.18),(81,32.04)],t)
            influence=step(49,56,t)*step(80,73,t)*step(6.9,1.65,bound-along)
            gain=val([(50,0),(55,.15),(59,.9),(61,1.28),(62.5,.81),
                      (65,.32),(68,.64),(70.5,1.57),(73,1.17),(77,0)],t)
            delta=(min(0,bound-along)+min(max(0,bound-along),gain))*influence
            yy=y-delta*S/.866025
            if ob.name=='02 • Crown':
                yy+=step(53,62,t)*step(74,65,t)*step(204,195,y)*1.28
            elif ob.name=='03 • Central fringe':
                yy-=step(63,68,t)*step(77,70,t)*step(197,192,y)*1.05
            if key:key.data[v.index].co=world((x,yy,t))
            v.co=world((x,yy,t))
        ob.data.update()
    return add_finishing_locks(A,col,ink,circ,crown)

def add_finishing_locks(A,col,ink,circ,crown):
    find=lambda label:next(o for o in A.objects if o.name==label)
    main=find('02 • Crown')
    def stroke(obs,label,p,r,view='front',material=None,offset=.15,sub=6,roundness=.83):
        return press(A,obs,'06 • '+label,p,r,material or ink,view,sub,offset,roundness)
    # Tapered locks with cross-sections perpendicular to a fixed drawing axis.
    def lock(name,sections,ref='front',pal=CROWN,width=.56,sub=4,edge=INK,key=None):
        n=12
        def loft(secs):
            pts=[];cs=[];ws=[];p=path(secs,sub)
            for i,q in enumerate(p):
                center=world(q)
                line=(world(p[min(i+1,len(p)-1)])-world(p[max(0,i-1)])).normalized()
                v=Vector((0,1,0)) if ref=='front' else Vector((1,0,0))
                N=line.cross(v).normalized()
                if N.length<.1:N=line.orthogonal().normalized()
                V=N.cross(line).normalized()
                for j in range(n):
                    a=tau*j/n
                    pp=pixel(center+N*max(.03,q[3])*.01*cos(a)+V*max(.03,q[4])*.01*sin(a))
                    pts.append(pp);cs.append(tone(pal,pp[2]))
                    w=width*(.25+.75*step(.01,.66,min(q[3],q[4])))
                    if 'High fringe curl' in name:cs[-1]=tone(FRINGE,pp[2])
                    if 'Parting tip' in name:w*=.024+.976*step(.42,.87,i/(len(p)-1))
                    if 'swallowtail' in name:
                        w*=abs(cos(a))**3*step(.55,.88,i/(len(p)-1))*step(.95,.78,i/(len(p)-1))*.54
                        cs[-1]=mix(cs[-1],tone(PALETTE,pp[2]),abs(sin(a)))
                    if 'Curl.' in name or 'Wind wisp' in name:w*=.045+.955*step(.45,.76,i/(len(p)-1))
                    if 'Back flick' in name:w=0.
                    ws.append(w)
            return pts,cs,ws
        pts,cs,ws=loft(sections)
        ob=A.mesh(name,pts,grid(len(pts)//n,n),col,colors=cs,outline=(edge,ws))
        if key:sculpt(ob,'Breeze',loft(key)[0])
        return ob
    lock('05 • Crest',[
       (63.4,218.7,45.68,1.64,1.3),(59.72,216.86,42.32,1.36,1.5),
       (55.38,215.24,40.07,1.53,1.28),(50.86,215.1,39.93,1.44,1.26),
       (45.74,216.98,40.74,1.02,.98),(39.8,221.8,42.78,.025,.04)
       ],'front',CROWN,.62,key=[
       (63.8,218.7,48,1.3,1.2),(60.46,216.86,44.4,1.4,1.45),
       (57.25,214.79,40.27,1.61,1.74),(54.52,215.33,36.22,1.25,1.4),
       (51.57,217.06,32.91,.84,.95),(48.53,221.89,29.89,.04,.04)])
    lock('05 • Left swallowtail',[
       (42.2,227,58.1,2.1,4.18),(37.35,226.34,61.55,2.45,3.68),
       (31.53,226.61,64.9,2.61,2.84),(26.28,226.88,67.92,1.97,1.81),
       (23.42,227.99,68.49,1.22,1.18),(21.07,229.42,67.65,.035,.04)
       ],width=.63)
    lock('05 • Right swallowtail',[
       (97,228.87,56.36,2.1,1.86),(103.04,230.33,63.31,2.14,1.74),
       (108.63,232.18,69.35,2.10,1.79),(113.32,232.36,73.92,1.44,1.37),
       (119.35,233.09,76.4,.025,.04)],width=.62)
    lock('05 • Back flick',[
       (65.82,243,54,2.4,2.67),(64.95,251.46,53.65,1.85,2.48),
       (64.61,259.07,54.72,1.41,1.78),(64.52,266.29,54.55,.91,1.13),
       (64.42,271.61,53.19,.03,.03)
       ],'side',CROWN,.51)
    # Tip visible below the left side of the ear and two small nape tufts.
    lock('04 • Wind wisp.R',[
       (48.5,244.4,101.2,2.3,2.7),(45.1,246.7,105.68,2.54,2.48),
       (42.34,245.35,110.23,2.05,1.59),(39.33,246.53,112.79,1.88,1.29),
       (35.9,247.34,113.56,.86,.69),(33.37,247.09,113.08,.03,.04)],'front',CROWN,.5)
    lock('04 • Curl.R',[
       (47.9,240.45,104.2,3.58,2.1),(48.53,244.88,111.37,2.64,2.19),
       (49.61,245.66,115.39,2.07,2.15),(50.31,241.43,119.21,.075,.073)],'front',CROWN,.52)
    lock('04 • Curl.L',[
       (90.32,245.11,101.3,3.12,2.85),(91.5,255.19,107.5,2.76,2.27),
       (91.47,258.53,111.31,2.41,1.82),(90.45,258.82,115.68,1.16,.92),
       (89.34,259.86,118.45,.042,.046)],'front',CROWN,.53)
    # An extra slender tip behind the main bang, visible from the side.
    lock('03 • High fringe curl',[
       (63.54,208.49,56.8,1.89,2.46),(62.48,195.45,64.95,1.82,2.05),
       (63.74,193.26,71.24,1.65,2.04),(61.02,190.25,76.34,1.55,1.4),
       (59.48,188.26,84.08,.035,.044)],'side',CROWN,.005)
    lock('03 • Parting tip',[
       (62.12,198.07,86.5,1.31,1.17),(62.96,196.94,90.06,1.3,1.04),
       (64.08,196.45,92.65,1.01,.99),(65.45,196.43,95.78,.022,.052)],'front',FRINGE,.66)
    fringe=[find('03 • Central fringe'),find('03 • Sweep.R'),find('03 • High fringe curl'),main]
    pencils=A.mat('Soft indigo pencil','2c324e')
    stroke(fringe,'Fringe division',[(62.55,56.68),(60.55,59.05),(59.06,62.75),(58.57,66.35),
                (58.56,67.99)],[.035,.31,.49,.45,.09],material=pencils)
    stroke([find('03 • Sweep.R'),find('03 • Temple wing.R'),main],
            'Temple.R',[(37.98,69),(37.23,73.27),(37.05,81.38),(36.59,87.67),(35.44,94.47)],
            [.02,.31,.42,.49,.10],material=pencils)
    strands=find('03 • Long cheek frame.L')
    # Piping anchored to the same edges of the lock in both positions.
    for j0,name,p in [(0,'Temple.L',[(69,.02),(76,.43),(88,.51),(94,.53),(104,.19)]),
                      (5,'Edge at ear',[(86,.01),(91,.41),(96,.39),(103,.03)])]:
        rings=[i*20+j0 for i in range(len(strands.data.vertices)//20)
               if p[0][0]<=pixel(strands.data.vertices[i*20+j0].co)[2]<=p[-1][0]]
        pts=[pixel(strands.data.vertices[i].co) for i in rings]
        line=A.tube('06 • '+name,pts,[val(p,q[2]) for q in pts],pencils,sub=1,n=7)
        key=strands.data.shape_keys.key_blocks[1]
        sculpt(line,'Illustration perspective',[pixel(v.co+key.data[rings[i//7]].co-strands.data.vertices[rings[i//7]].co)
                   for i,v in enumerate(line.data.vertices)])
    # A short divider follows the pointed fringe instead of bridging gaps.
    prong=find('03 • Parting prong')
    rings=[i*20+9 for i in range(6,len(prong.data.vertices)//20)]
    pts=[pixel(prong.data.vertices[i].co) for i in rings]
    p=A.tube('06 • Part',pts,[val([(72,.035),(77,.35),(84,.43),(89,.21)],q[2]) for q in pts],
             pencils,sub=1,n=7)
    key=prong.data.shape_keys.key_blocks[1]
    sculpt(p,'Illustration perspective',[pixel(v.co+key.data[rings[i//7]].co-prong.data.vertices[rings[i//7]].co)
           for i,v in enumerate(p.data.vertices)])
    stroke(main,'Back split',[(420.77,81.25),(420.1,85.25),(418.07,90.99),(414.74,94.24),
                (420.61,93.48),(423.15,92.73),(422.58,94.32),(425.04,93.5),(427.21,92.83)],
            [.035,.38,.57,.58,.42,.49,.45,.37,.04],'back',pencils,roundness=.28)
    stroke(main,'Crest split',[(395.83,48.4),(392.32,51.24),(391.17,53.67),(394.5,51.93),
                (397.15,50.19)],[.02,.38,.47,.44,.01],'back',pencils,roundness=.39)
    stroke([main,find('04 • Nape bowl.L')],'Behind ear',[(249.28,104.94),(247.37,109.56),
            (244.06,114.58),(248.49,108.95)],[.03,.34,.51,.022],'side',pencils)
    # The tied lock splits into a short second point and one sweeping long tip.
    plume=[(116.4,60.32,240.97,1.5,1.32),(119,60.18,241.31,1.90,1.49),(123,59.54,242.65,3.12,2.15),
            (129,59.16,244.69,3.77,2.18),(135,58.17,246.29,3.52,2.03),
            (140,57.02,247.86,2.58,1.63),(144,54.62,249.55,1.64,1.18),
            (146.6,51.71,252.57,.12,.16)]
    def leaf(name,secs,shade,rad=.56):
        n=16;points=[];cs=[]
        for t,x,y,u,v in path(secs,3):
            for j in range(n):
                a=tau*j/n
                points.append((x+.88*u*cos(a)+v*sin(a), y-.77*u*cos(a)+v*sin(a)+step(115,122,t)*step(149,143,t)*2.26,t))
                cs.append(mix(rgb(shade),rgb('84899f'),clamp(.05+.41*sin(a)-.26*cos(a))*step(116,133,t)))
        return A.mesh(name,points,grid(len(points)//n,n),col,colors=cs,outline=('24273a',rad))
    root=leaf('04 • Ribbon tie',[(114.1,59.84,238.99,1.78,1.2),(117.4,60.08,241.31,1.98,1.61),(119.64,59.89,241.96,2.07,1.63)],'9ca5ae',.38)
    tip=leaf('04 • Ponytail | under',[(120,59.55,241.34,1.77,1.32),(128,58.54,243.1,3.12,1.73),
       (136,57.55,245.7,3.21,1.57),(142,57.92,247.38,2.32,1.06),
       (145.3,58.82,246.89,1.26,.79),(148.73,60.12,245.21,.08,.12)],'535f80')
    leaf1=leaf('04 • Ponytail | over',plume,'505d7f')
    stroke([leaf1,tip],'Ponytail edge',[(398.58,127.8),(398.15,132.13),(399.24,137.81),(402.48,142.86),
                    (404.61,145.7),(406.19,146.8)],[.018,.32,.52,.57,.36,.01],'back',A.mat('Periwinkle rim','999eb3'))
    for ob in A.objects:
        name=ob.name
        if not name.startswith(('03 •','06 •')):continue
        if 'swallowtail' in name or 'Ponytail' in name or ob.data.shape_keys:continue
        pts=[];moved=False
        for v in ob.data.vertices:
            x,y,z=pixel(v.co)
            if y<237:
                lift=step(60,73,z)*step(91.4,75,z)*step(193,206,y)*step(229,217,y)*3.14
                lift+=step(73,95.46,z)*step(206.3,196.9,y)*5.74
                if name=='03 • High fringe curl':
                    lift-=step(71,83,z)*4.42
                if name=='03 • Parting tip':
                    lift*=1.17
                    y-=step(80,94,z)*.12
                    lift-=step(88,96,z)*.73
                y+=step(200,206,y)*step(214,209,y)*step(71,92,z)*1.21
                y+=step(213,221,y)*step(232.75,226.2,y)*step(85,111,z)*.65
                z-=lift
                moved|=abs(lift)>.001
            if name=='03 • Sweep.R':
                y+=step(85,96,z)*step(118,105,z)*step(232,213,y)*2.83
                y+=step(104,121,z)*(217.61-y)
                z+=step(106,119,z)*4.41
            pts.append((x,y,z))
        if moved:sculpt(ob,'Illustration perspective',pts)
