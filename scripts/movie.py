"""Package a silent 1080-square model turn showing the unchanging front pose."""
import os,sys,subprocess,shutil
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter,ImageFont
ROOT=Path(__file__).resolve().parents[1]
ffmpeg=shutil.which('ffmpeg')
assert ffmpeg
folder=ROOT/'checks'/'orbit'
frames=sorted(folder.glob('*.png'))
assert len(frames)==192
w=h=1080
background=Image.new('RGB',(w,h),'#fbfaf8')
d=ImageDraw.Draw(background)
# Quiet contact and registration marks outside the character silhouette.
mask=Image.new('L',(w,h))
ImageDraw.Draw(mask).ellipse((428,982,652,1009),fill=39)
mask=mask.filter(ImageFilter.GaussianBlur(10))
background.paste('#4f5775',(0,0,w,h),mask)
for x,y,dx,dy in [(47,47,1,1),(1033,47,-1,1),(47,1033,1,-1),(1033,1033,-1,-1)]:
    d.line([(x+dx*25,y),(x,y),(x,y+dy*25)],fill='#c3c8d7',width=2)
font=ImageFont.truetype('C:/Windows/Fonts/georgiai.ttf',30)
mono=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',22)
d.text((81,80),'Indigo',font=font,fill='#455170',anchor='lm')
d.line([(85,997),(295,997)],fill='#d7dbe5',width=2)
d.text((999,997),'360°',font=mono,fill='#626f8f',anchor='rm')
output=ROOT/'previews'/'Indigo-360.mp4'
cmd=[ffmpeg,'-nostdin','-loglevel','error','-y','-f','rawvideo','-vcodec','rawvideo','-s','1080x1080',
    '-pixel_format','rgb24','-framerate','24','-i','-','-an','-vf','scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p',
    '-c:v','libx264','-preset','medium','-threads','6','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709',
    '-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(output)]
with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
    for i,f in enumerate(frames):
        assert int(f.stem)==i
        a=Image.open(f)
        assert a.size==(w,h) and a.mode=='RGBA'
        left,top,right,bottom=a.getchannel('A').getbbox()
        assert left>0 and right<w and top>0 and bottom<h
        x=background.copy()
        x.paste(a,(0,0),a)
        d=ImageDraw.Draw(x);t=i/len(frames)
        d.line([(85,997),(85+210*t,997)],fill='#536183',width=3)
        d.ellipse((81+210*t,993,89+210*t,1001),fill='#536183')
        d.text((999,82),str(round(t*360)).rjust(3,'0')+'°',font=mono,anchor='rm',fill='#6e7892')
        enc.stdin.write(x.tobytes())
    enc.stdin.close()
    if enc.wait()!=0:raise RuntimeError('Encoding failed')
subprocess.run([ffmpeg,'-nostdin','-v','error','-xerror','-i',str(output),'-f','null','-'],check=True)
print('Encoded and decoded',len(frames),'frames',output.stat().st_size,'bytes')
