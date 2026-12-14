"""Byte-exact regeneration from changed glTF headers and relocated mesh data."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import hashlib
import io
import json
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
from map_delta import write_delta
from restore_map import rebuild


def model(*chunks):
    views=[]
    binary=bytearray()
    for part in chunks:
        binary.extend(b'\0'*(-len(binary)%4))
        views.append({'buffer':0,'byteOffset':len(binary),'byteLength':len(part)})
        binary.extend(part)
    doc=json.dumps({'asset':{'version':'2.0'},'buffers':[{'byteLength':len(binary)}],
                    'bufferViews':views}).encode()
    doc+=b' '*(-len(doc)%4)
    binary.extend(b'\0'*(-len(binary)%4))
    return (struct.pack('<4sIII4s',b'glTF',2,28+len(doc)+len(binary),len(doc),b'JSON')
            +doc+struct.pack('<I4s',len(binary),b'BIN\0')+binary)


class GeometryUpdates(unittest.TestCase):
    def test_different_offsets_repeated_views_and_alignment(self):
        original=model(b'building',b'wall',b'rail')
        changed=model(b'new',b'rail',b'building',b'building',b'x')
        with TemporaryDirectory() as folder:
            out=Path(folder)/'out.glb'
            with ZipFile(Path(folder)/'data.zip','w') as z:
                write_delta(z,'model',original,changed)
            with ZipFile(Path(folder)/'data.zip') as z:
                self.assertNotIn(b'building',z.read('model.dat'))
                rebuild(io.BytesIO(original),z,out,'model',hashlib.sha256(changed).hexdigest())
                self.assertEqual(out.read_bytes(),changed)
                with self.assertRaises(ValueError):
                    rebuild(io.BytesIO(original[:-8]),z,Path(folder)/'bad.glb','model',hashlib.sha256(changed).hexdigest())
