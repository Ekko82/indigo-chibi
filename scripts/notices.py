"""Keep the license with a standalone .glb, .vrm or .vrma file."""
from pathlib import Path
import json
import struct

ROOT = Path(__file__).resolve().parents[1]
LICENSE = (ROOT / 'LICENSE').read_text(encoding='utf-8')
URL = 'https://github.com/Ekko82/indigo-chibi/blob/v1.0.0/LICENSE'
NOTICE = 'Copyright (c) 2026 Ekko82. MITNC-1.0 (MIT + NO CLAUDE). See ' + URL


def include_license(path):
    data = path.read_bytes()
    magic, version, size, length, chunk = struct.unpack_from('<4sIII4s', data)
    if (magic, version, size, chunk) != (b'glTF', 2, len(data), b'JSON'):
        raise ValueError(f'Unexpected glTF header in {path.name}')
    doc = json.loads(data[20:20 + length])
    asset = doc['asset']
    asset['copyright'] = NOTICE
    asset.setdefault('extras', {})['licenseText'] = LICENSE
    body = json.dumps(doc, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    body += b' ' * (-len(body) % 4)
    tail = data[20 + length:]
    header = struct.pack('<4sIII4s', magic, version, 20 + len(body) + len(tail),
                         len(body), chunk)
    path.write_bytes(header + body + tail)
