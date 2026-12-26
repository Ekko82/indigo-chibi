"""Lay out the three reference poses and the eight fixed-pose views."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
root=Path(__file__).resolve().parents[1]
out=root/'previews'
cam=['front','side','back']
collabels=['正面','侧面','背面']
(root/'checks').mkdir(exist_ok=True)
navy='#3c4968';ink='#323d58';muted='#717e98';silver='#c8cfde';paper='#fbfaf8'
@lru_cache(None)
def f(n,pt):
    return ImageFont.truetype('C:/Windows/Fonts/'+{'sans':'msyh.ttc','bold':'msyhbd.ttc','italic':'georgiai.ttf','num':'consola.ttf'}[n],pt)
def label(d,x,y,text,face='sans',pt=25,color=navy,align='lm'):
    d.text((x,y),text,font=f(face,pt),fill=color,anchor=align)
def marks(d,w,h,s=46):
    for x,y,dx,dy in [(s,s,1,1),(w-s,s,-1,1),(s,h-s,1,-1),(w-s,h-s,-1,-1)]:
        d.line([(x+dx*28,y),(x,y),(x,y+dy*28)],fill=silver,width=2)
def slab(name):
    return Image.open(out/(name+'_raw.png')).convert('RGBA')
def cell(canvas,name,x,foot,k,shadow=0,region=(10,23,130,270)):
    left,top,right,bottom=region
    ox=round(x+(left-70)*k);oy=round(foot+(top-260)*k)
    ww=round((right-left)*k);hh=round((bottom-top)*k)
    obj=slab(name)
    s=obj.width/140
    obj=obj.crop(tuple(round(v*s) for v in region)).resize((ww,hh),Image.Resampling.LANCZOS)
    if shadow:
        y=round(foot-(2 if name=='side' else 0)*k)
        mask=Image.new('L',(ww,round(18*k)))
        d=ImageDraw.Draw(mask)
        r=round(shadow*k)
        mid=mask.height//2
        d.ellipse((ww//2-r,mid-3*k,ww//2+r,mid+3*k),fill=35)
        mask=mask.filter(ImageFilter.GaussianBlur(2.6*k))
        canvas.paste('#525977',(ox,y-mid,ox+ww,y-mid+mask.height),mask)
    canvas.paste(obj,(ox,oy),obj)
def publish(page,slug,w):
    page.save(out/(slug+'.png'))
    sample=page.copy();sample.thumbnail((w,1500),Image.Resampling.LANCZOS)
    sample.save(root/'checks'/(slug+'_sample.png'))
def turnaround():
    w,h=1932,1424
    page=Image.new('RGB',(w,h),paper);d=ImageDraw.Draw(page)
    marks(d,w,h)
    label(d,85,78,'Indigo','italic',44)
    label(d,w-85,78,'角色三视图','sans',27,navy,'rm')
    for i,(n,x) in enumerate(zip(cam,[351,958,1573])):
        cell(page,n,x,1273,4.96,[25,17,25][i])
        label(d,x,1353,collabels[i],'sans',27,navy,'mm')
        for s in (-1,1):
            d.line([(x+66*s,1353),(x+114*s,1353)],fill=silver,width=2)
    publish(page,'turnaround',1080)
def rotation():
    views=['front','three_quarter','still_side','rear_angle','still_back','left_rear','opposite','reverse']
    angles=['000°','032°','090°','135°','180°','240°','270°','322°']
    w,h=2060,1976
    page=Image.new('RGB',(w,h),paper);d=ImageDraw.Draw(page);marks(d,w,h)
    label(d,86,80,'Indigo','italic',43)
    label(d,w-85,81,'固定站姿转面','sans',26,navy,'rm')
    for i,name in enumerate(views):
        x=300+485*(i%4);y=900+893*(i//4)
        cell(page,name,x,y,3.28,20)
        label(d,x,y+63,angles[i],'num',27,muted,'mm')
    publish(page,'fixed_angles',940)
if __name__=='__main__':
    turnaround();rotation()
