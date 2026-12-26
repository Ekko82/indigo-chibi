"""Reconstructed neutral face artwork in the front reference's pixel coordinates.
No sampling of the source image or direction dependent texture. The drawing wraps
the continuous front and sides of the sculpt, with identical UVs at all poses.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import numpy as np
from scipy.interpolate import CubicSpline

ROOT=Path(__file__).resolve().parents[1]
K=32
X0,Y0=38,60
SIZE=(64*K,64*K)
canvas=Image.new('RGB',SIZE,'#ffeae5')
def coords(points):
    return [(round((x-X0)*K),round((y-Y0)*K)) for x,y in points]
def cubic(points,closed=False):
    p=np.asarray(points,float)
    if closed: p=np.vstack((p,p[0]))
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1)**.65)]
    c=CubicSpline(s,p,bc_type='periodic' if closed else 'natural')
    return c(np.linspace(0,s[-1],len(points)*12))
def color(c):
    return tuple(bytes.fromhex(c.lstrip('#')))
def paint(m,c,soft=0,alpha=1):
    if soft: m=m.filter(ImageFilter.GaussianBlur(soft*K))
    if alpha!=1: m=m.point(lambda i:i*alpha)
    if isinstance(c,str): fill=color(c)
    else:
        rows=np.array([(np.arange(SIZE[1])+.5)/K+Y0])
        y,colors=zip(*c)
        a=np.stack([np.interp(rows,y,b) for b in zip(*(color(a) for a in colors))],-1)
        fill=Image.fromarray(np.uint8(np.clip(a,0,255).transpose((1,0,2)))).resize(SIZE)
    canvas.paste(fill,(0,0,*SIZE),m)
def mask():
    return Image.new('L',SIZE)
def oval(cx,cy,rx,ry,c,soft=0,alpha=1):
    m=mask()
    ImageDraw.Draw(m).ellipse(coords([(cx-rx,cy-ry),(cx+rx,cy+ry)]),fill=255)
    paint(m,c,soft,alpha)
def shape(p,c,soft=0,alpha=1,smooth=True):
    m=mask()
    ImageDraw.Draw(m).polygon(coords(cubic(p,True) if smooth else p),fill=255)
    paint(m,c,soft,alpha)
def line(p,w,c,soft=0,alpha=1):
    m=mask();d=ImageDraw.Draw(m); path=coords(cubic(p));width=round(K*w)
    d.line(path,fill=255,width=width,joint='curve')
    for x,y in [path[0],path[-1]]:
        r=width*.5;d.ellipse((x-r,y-r,x+r,y+r),fill=255)
    paint(m,c,soft,alpha)

# Pale warmth and a small cel shadow tucked beneath the fringe.
for x in [51.75,86.73]:
    oval(x,108.32,5.9,4.68,'ffbcae',1.16,.31)
    oval(x,108.27,5.72,4.33,'ffdad0',.41,.95)
shape([(39,60),(101,60),(101,94),(93,94),(89,90),(85,85),(83,82),
       (83.6,86.6),(78.3,87.36),(76.8,98.3),(70,96.4),(67.7,97),
       (63,93),(59,87),(57.55,79),(54.4,85.6),(49,91),(44,94),(39,95)],
      [(74,'f1ada8'),(86,'ffbeb5'),(96,'ffcbc5')],.53,.42,False)
# The two nearly hidden eyebrows are only visible through the fringe openings.
line([(49,83),(52.8,81.6),(55.3,81.7),(57.67,82.06)],.59,'c68587',.15,.43)
line([(78.65,81.75),(81.4,81.28),(85.55,81.37),(87.78,81.85)],.69,'bb7376',.20,.62)

def eye(cx,right):
    s=1 if right else -1
    def mirror(p):
        # A softer inside end to each lash, ending before the parting.
        result=[]
        for u,y in p:
            if u<0 and y<94:
                u+=max(0,-u-3.0)*max(0,min(1.,(94-y)/1.25))*.212
            result.append((cx+s*u,y))
        return result
    def poly(p,*a,**kw):shape(mirror(p),*a,**kw)
    def pen(p,*a,**kw):line(mirror(p),*a,**kw)
    # The paper-white on the outside is very warm. Its inner edge nearly melts
    # into the face. A second rose arc sits above the upper lash.
    poly([(-7.35,93.1),(-3.45,90.6),(1,90.25),(6.8,91.35),(8.85,94.2),
          (8.75,100.6),(6,104.4),(.35,105.3),(-5.15,103.9),(-7.3,99.5)],
         [(90,'e9c2c0'),(94,'ffebe9'),(99,'ffe8e5'),(105,'ffe2de')],.21,.87)
    pen([(-7.36,90.74),(-4.7,88.36),(-.45,87.44),(3.58,88.64),(6.5,89.86)],
        .55,'d8837f',.27,.45)
    pen([(-6.8,91.7),(-3.3,90.2),(2.5,89.9),(7.15,91.95),(8.2,95.5)],
        3.3,'d29595',.59,.36)
    # Ink around the iris fades to dusty pink at the lower edge.
    contour=[(-5.9,96),(-5.0,92.7),(-2.7,90.85),(.45,90.7),(3.4,91.2),
             (5.58,93.48),(6.42,96.95),(6.16,100.3),(5.23,103.03),(3.15,104.41),
             (.32,104.85),(-2.83,104.68),(-5.01,103.13),(-6.01,100.1)]
    poly(contour,[(91,'432b3b'),(93,'352737'),(97,'4f444f'),(101,'725c6c'),(104.8,'b48f98')],.12)
    poly([(-5.05,96.2),(-4.4,93.6),(-2.4,91.87),(.45,91.42),(3.1,91.9),
          (4.76,93.87),(5.35,96.95),(5.08,100.6),(4.21,102.9),(.7,104.11),
          (-2.81,103.79),(-4.62,102.27),(-5.23,98.97)],
         [(91,'685566'),(93,'807686'),(96.3,'9394a5'),(99.2,'9fa0b1'),(103.7,'a8a9b9')],.16)
    # Quiet U pupil and small cool translucent center, not a black anime disk.
    poly([(-2.36,93.9),(-1.48,92.35),(.15,92.15),(1.82,92.92),(2.49,95.76),
          (2.11,97.76),(.96,99.62),(-.45,99.72),(-1.89,98.70)],
         [(92,'77576a'),(95,'757589'),(99.7,'6a6c80')],.22,.97)
    oval(cx+.08*s,96.31,1.54,2.03,[(93.2,'8e788b'),(96,'9b99a9'),(98.5,'898b9d')],.2,.92)
    pen([(-4.05,102.2),(-2.35,103.35),(.36,103.63),(3.2,103.18)],
        .65,'d0c0c7',.22,.47)
    # Outer corners are darker than the thin, inner, rose-colored lashes.
    poly([(-7.62,93.15),(-6.31,90.97),(-2.65,89.3),(1.9,88.96),(6.72,90.11),
          (8.69,91.94),(10.02,93.92),(10.08,96.03),(9.57,97.83),(8.94,96.87),
          (7.93,93.96),(6.24,92.12),(1.36,91.31),(-2.6,91.2),(-5.32,92.03)],
          [(89.1,'241b28'),(90.4,'2b2331'),(91.3,'392634'),(94.3,'402637'),(98.0,'502c38'),(100.8,'593343')],.158)
    poly([(-7.91,93.1),(-7.33,91.82),(-5.8,90.59),(-2.63,89.51),(-.3,89.9),
          (-1.6,91.27),(-4.85,92.08)],'894547',.23,.31)
    pen([(6.9,90.39),(8.71,91.86),(9.82,93.72)],.62,'422433',.2,.76)
    pen([(6.2,91.29),(8.32,92.98),(9.26,95.02),(9.54,97.79)],1.47,'a55457',.39,.62)
    pen([(6.51,90.57),(8.55,91.61),(9.67,93.86),(9.68,96.22)],1.04,'8c4c4e',.32,.22)
    # Single pale glint with muted raspberry halo and tiny break at the foot.
    gx=cx-.33*s
    oval(gx,92.78,2.23,1.46,'e9889c',.64,.65)
    oval(gx,92.59,.82,.68,'ffeded',.22,.96)
    oval(gx+.06,92.52,.48,.43,'fffdfa',.11)
    oval(cx-.78*s,104.48,.49,.98,'ffe9e3',.19,.95)
    oval(cx+3.97*s,102.14,.43,.33,'e4d0ce',.19,.47)
eye(55.43,False)
eye(83.26,True)
oval(69.70,111.41,1.63,.66,'efacaa',.36,.6)
line([(68.8,111.43),(69.72,111.34),(70.62,111.42)],.55,'be7479',.16,.94)
(ROOT/'textures').mkdir(exist_ok=True)
canvas.filter(ImageFilter.GaussianBlur(.083*K)).resize((1536,1536),Image.Resampling.LANCZOS).save(ROOT/'textures'/'neutral.png',compress_level=6)
