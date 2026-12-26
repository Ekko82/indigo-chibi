"""Package the editable model, portable formats and previews together."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
files = [
    'Indigo.blend', 'Indigo.glb', 'Indigo.vrm', 'Indigo-Standing.vrma',
    'Indigo.html', '使用说明.txt', 'LICENSE', 'textures/neutral.png',
    'previews/turnaround.png',
    'previews/fixed_angles.png', 'previews/Indigo-360.mp4',
]
views = ('front', 'side', 'back', 'three_quarter', 'near_side', 'reverse',
         'opposite', 'rear_angle', 'still_side', 'still_back', 'left_rear')
for view in views:
    filename = f'previews/{view}_raw.png'
    with Image.open(ROOT / filename) as im:
        assert im.size == (1120, 2336) and im.mode == 'RGBA', filename
        assert im.getchannel('A').getextrema() == (0, 255), filename
    files.append(filename)
archive = ROOT / 'Indigo.zip'
with ZipFile(archive, 'w', compression=ZIP_DEFLATED, compresslevel=6) as z:
    for name in files:
        z.write(ROOT / name, name)
with ZipFile(archive) as z:
    assert z.namelist() == files
    for name in files:
        assert z.read(name) == (ROOT / name).read_bytes(), name
print(f'{archive.name}: {len(files)} files verified, {len(views)} transparent renders, {archive.stat().st_size:,} bytes.')
