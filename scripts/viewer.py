"""Embed the evaluated scene, neutral texture, license and fallback stills in a local viewer."""
from pathlib import Path
from base64 import b64encode
from io import BytesIO
from PIL import Image
import subprocess,shutil,html
root=Path(__file__).resolve().parents[1]
tpl=(root/'scripts/viewer.html').read_text('utf-8')
if shutil.which('node'):
    subprocess.run(['node','--check'], input=tpl.split('<script>',1)[1].split('</script>')[0].encode('utf8'),check=True)
tpl=tpl.replace('%%LICENSE%%',html.escape((root/'LICENSE').read_text('utf8')))
assets={'FACE':(root/'textures/neutral.png').read_bytes(),
        'MESH':(root/'checks/viewer_mesh.gz').read_bytes()}
for key,name in [('FRONT','front'),('SIDE','side'),('BACK','back'),('Q','three_quarter'),('FREESIDE','still_side'),('FREEBACK','still_back')]:
    data=BytesIO()
    with Image.open(root/'previews'/(name+'_raw.png')) as a:
        a.resize((560,1168),Image.Resampling.LANCZOS).save(data,'WEBP',quality=94,method=5)
    assets[key]=data.getvalue()
for k,v in assets.items():
    tag='%%'+k+'%%'
    assert tpl.count(tag)==1
    tpl=tpl.replace(tag,b64encode(v).decode('ascii'))
assert '%%' not in tpl
out=root/'Indigo.html'
out.write_bytes(tpl.encode('utf-8'))
print('Packed',out.name,out.stat().st_size,'bytes')
