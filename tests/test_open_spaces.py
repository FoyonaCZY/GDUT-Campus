"""Walk-space regression tests on the actual exported triangles.

The design drawing combines buildings, courtyards and some bridges into
one footprint. Sampling the exported roof elevations catches filled voids
even if the glTF and actor inventories are otherwise completely valid.
"""
import json
from pathlib import Path
import struct
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]

def structure():
    raw=(ROOT/'model/GDUT.glb').read_bytes()
    count=struct.unpack_from('<I',raw,12)[0]
    graph=json.loads(raw[20:20+count])
    def read(i):
        a=graph['accessors'][i]
        view=graph['bufferViews'][a['bufferView']]
        pos=28+count+view.get('byteOffset',0)+a.get('byteOffset',0)
        w=3 if a['type']=='VEC3' else 1
        dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
        return np.frombuffer(raw,dtype=dtype,count=w*a['count'],offset=pos).reshape(-1,3)
    mesh={}
    for group in graph['nodes']:
        if 'children' not in group or not group['name'].startswith(('01 ','02 ','03 ','04 ','05 ','06 ','07 ','08 ','13 ')):continue
        for i in group['children']:
            obj=graph['nodes'][i]
            if 'rotation' in obj:continue
            origin=np.float32(obj['translation'])
            triangles=[]
            for p in graph['meshes'][obj['mesh']]['primitives']:
                pos=read(p['attributes']['POSITION'])
                triangles.append(pos[read(p['indices'])]+origin)
            pts=np.concatenate(triangles)
            mesh[obj['name']]=(pts,pts.min(1),pts.max(1),pts.min((0,1)),pts.max((0,1)))
    return mesh

def intersections(mesh,x,z,select=None):
    hits=[]
    for name,(points,lo,hi,lower,upper) in mesh.items():
        if select and not select in name:continue
        if lower[0]>x or upper[0]<x or lower[2]>z or upper[2]<z:continue
        cells=points[(lo[:,0]<=x)&(hi[:,0]>=x)&(lo[:,2]<=z)&(hi[:,2]>=z)]
        if not len(cells):continue
        a,b,c=cells.astype(float).transpose(1,0,2)
        u=b-a;v=c-a
        det=u[:,0]*v[:,2]-u[:,2]*v[:,0]
        valid=np.abs(det)>1.e-7
        det[~valid]=1.
        f=((x-a[:,0])*v[:,2]-(z-a[:,2])*v[:,0])/det
        g=(u[:,0]*(z-a[:,2])-u[:,2]*(x-a[:,0]))/det
        within=(f>=-1.e-6)&(g>=-1.e-6)&(f+g<=1.000001)&valid
        values=a[:,1]+f*u[:,1]+g*v[:,1]
        hits.extend((round(float(h),3),name) for h in values[within])
    return sorted(hits)

class OpenSpaces(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (ROOT/'model/GDUT.glb').is_file():
            raise unittest.SkipTest('Build the model before checking sight lines')
        cls.mesh=structure()

    def heights(self,x,z,select=None):
        return [h for h,_ in intersections(self.mesh,x,z,select)]

    def test_teaching_spine_remains_open_to_the_sky(self):
        for x in (218.28,219.24,220.12):
            for z in (1.9,-12.58,-21.62,-31.43,-41.22,-51.28,-62.51,-88.11,-95.32,-103.91):
                with self.subTest(point=(x,z)):
                    hits=intersections(self.mesh,x,z)
                    self.assertTrue(hits)
                    self.assertLess(max(h for h,_ in hits),3.61,hits[-6:])

    def test_two_shelters_run_north_south(self):
        for x in (214.297,224.21):
            for z in (2.11,-16.27,-33.35,-49.68):
                heights=self.heights(x,z,'工大创谷')
                self.assertTrue(any(3.30<=h<3.38 for h in heights))
                self.assertTrue(any(6.40<h<7.40 for h in heights))
                self.assertFalse(any(3.48<h<5.55 for h in heights))

    def test_open_teaching_and_engineering_courtyards(self):
        # Ground colour and planting can vary. A storey-height classroom may not
        # replace a garden or the void between a pair of narrow bridges.
        for x,z in [(168.12,-1.92),(168.15,-96.76),(262.,-1.79),(304.5,-1.61),
                    (258.6,-96.91),(310.1,-96.91),(167.03,-45.41),(262.7,-48.55),
                    (467.21,-48.36),(544.28,-48.36),(492.29,-96.3),(484.16,-3.44),
                    (493.13,427.31),(550.12,346.76),(491.6,269.6),(675.16,105.23)]:
            with self.subTest(point=(x,z)):
                hits=intersections(self.mesh,x,z)
                self.assertTrue(all(h<2.2 for h,_ in hits),hits[-6:])
        for x,z in [(173.21,21.22),(167.08,-23.02),(166.441,-73.56),(167.215,-122.1),
                    (256.31,24.8),(260.23,-21.4),(308.04,-77.11),(310.73,-120.3)]:
            self.assertTrue(any(16.3<h<18.3 for h in self.heights(x,z)),(x,z))

    def test_west_gate_has_dining_on_the_left(self):
        starts=json.loads((ROOT/'data/startpoints.json').read_bytes())
        x,z,_,yaw,_=starts['生活西区']
        self.assertAlmostEqual(yaw,-90.)
        self.assertGreater(x,-490.)
        self.assertTrue(any(h>8. for h in self.heights(-539.4,z+32.,'西三食堂')))
        self.assertTrue(any(h>18. for h in self.heights(-531.4,z-16.,'西区1栋')))
        for a,b in ((-581.35,-430.71),(-568.54,-502.)):
            heights=self.heights(a,b)
            self.assertTrue(any(3.8<h<5.2 for h in heights))
            self.assertFalse(any(.51<h<3.37 for h in heights))
            self.assertTrue(max(heights)<9.4,heights)

    def test_library_has_a_lit_well_and_open_balconies(self):
        h=self.heights(219.21,142.112,'图书馆 · 校史馆')
        self.assertTrue(any(x>34. for x in h))
        self.assertFalse(any(1.02<x<34. for x in h))
        hits=self.heights(232.98,142.12,'图书馆 · 校史馆')
        for level in (5.55,11.85,16.65,21.45,26.25,31.05):
            self.assertTrue(any(abs(x-level)<.047 for x in hits),hits)

if __name__=='__main__':unittest.main()
