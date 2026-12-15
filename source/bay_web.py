"""Small binary geometry library shared by the two desktop WebGL builds.

No baked views. Reuse the same solids as the Unreal exporter, with millimetre
coordinates and a limited number of variations. Glass stays in its own draw.
"""
from pathlib import Path
import struct,zlib
import numpy as np
from geometry import Mesh
from bay_joinery import core,windows
from bay_rooms import curtain,private_room,classroom

OUT=Path('.work/browser/openings.bin')


def pack_mesh(m):
    # Share normals between no faces: web's existing flat-shaded structural
    # material gets its face normal from the triangle, as with streamed cells.
    vertices=[];triangles=[];size=0
    for b in m.batches.values():
        if not b.tris:continue
        v=np.frombuffer(b.verts,dtype='f4').reshape(-1,3)
        colours=np.frombuffer(b.colors,dtype='u1').reshape(-1,4)
        ix=np.frombuffer(b.tris,dtype='u4').reshape(-1,3)[:,::-1]
        coords=np.rint(v*1000.)
        assert np.abs(coords).max()<32767
        vertices.append(np.column_stack((coords,colours[:,:3])).astype('<i2'))
        triangles.append(ix+np.uint32(size))
        size+=len(v)
    vertices=np.concatenate(vertices)
    tri=np.concatenate(triangles)
    vertices,remap=np.unique(vertices,axis=0,return_inverse=True)
    tri=remap.ravel()[tri].astype('<u2')
    assert len(vertices)<65535
    a,b,c=vertices[tri,:3].astype('f4').transpose(1,0,2)
    tri=tri[np.any(np.cross(b-a,c-a)!=0,axis=1)]
    return (struct.pack('<II',len(vertices),tri.size)
            +vertices[:,:3].astype('<i2').tobytes()+vertices[:,3:].astype('u1').tobytes()
            +tri.tobytes())


def build():
    blob=bytearray(b'BAY1')
    for kind,c in (('res','e6e1d3'),('study','e1ddcd'),('lab','d6d3cd')):
        for v,corner in [(0,True),(1,False),(3,False)]:
            body=Mesh('22','shell')
            panes=Mesh('24','glass')
            core(body,kind,c,corner)
            windows(body,panes,kind,v)
            curtain(body,kind,v,corner)
            if not corner:
                if kind=='res':private_room(body,v)
                else:classroom(body,v,kind=='lab')
            blob.extend(pack_mesh(body))
            blob.extend(pack_mesh(panes))
    OUT.parent.mkdir(exist_ok=True,parents=True)
    OUT.write_bytes(zlib.compress(blob,9))
    print('Opening geometry',len(blob),'bytes, packed',OUT.stat().st_size)
    return len(blob)

if __name__=='__main__':build()
