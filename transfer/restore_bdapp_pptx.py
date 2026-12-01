"""One-time transfer of the original PowerPoint package; no slide generation."""
from io import BytesIO
import base64
import hashlib
import json
import lzma
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from pptx import Presentation
from subprocess import check_output
import zlib

ROOT = Path(__file__).resolve().parents[1]
compressed = base64.b64decode((ROOT / 'transfer/bdapp-slide-xml.xz.b64').read_text(), validate=True)
assert hashlib.sha256(compressed).hexdigest() == 'cd105c2a5b02c9ab0407e86ecefa32f3af3f0c94268d5b3d7f0d08fc2a34266f'
patch = json.loads(lzma.decompress(compressed))
assert set(patch) == {f'ppt/slides/slide{i}.xml' for i in range(1, 11)}
template = Presentation()
template.slide_width = 12191695
template.slide_height = 6858000
for _ in range(10):
    template.slides.add_slide(template.slide_layouts[6])
blank = BytesIO()
template.save(blank)
blank.seek(0)
dest = ROOT / 'docs/HealthCar_BDAPP_RC1_Defense.pptx'
assert not dest.exists()
with ZipFile(blank) as base, ZipFile(dest, 'w', compression=ZIP_DEFLATED) as out:
    for item in base.infolist():
        item.date_time = (2026, 12, 1, 1, 45, 2)
        out.writestr(item, patch[item.filename].encode('utf-8') if item.filename in patch else base.read(item.filename))
raw = dest.read_bytes()
print('zlib', zlib.ZLIB_RUNTIME_VERSION, 'bytes', len(raw), 'SHA256', hashlib.sha256(raw).hexdigest())
assert len(raw) == 51698
assert hashlib.sha256(raw).hexdigest() == 'a9a5a86062c418605adc4c815fdb3057829e7bb568f75e4a674b46c21000cc8d'
assert check_output(['git', 'hash-object', str(dest)]).decode().strip() == '21aa0244731ff3fbe4242a7662174c55c0b2ff99'
with ZipFile(dest) as package:
    assert package.testzip() is None
assert len(Presentation(dest).slides) == 10
print('PASS: exact original PowerPoint bytes and ten slides')
