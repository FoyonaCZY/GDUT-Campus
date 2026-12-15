"""Geometry tests independent of any textures, material graphs or camera light."""
import json
from pathlib import Path
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]


class Geometry:
    def __init__(self,name):
        self.stream=(ROOT/'model'/name).open('rb')
        self.stream.seek(12)
        size=int.from_bytes(self.stream.read(4),'little')
        self.offset=28+size
        self.stream.seek(20)
        self.g=json.loads(self.stream.read(size))
        self.objects={v['name']:v for v in self.g['nodes'] if 'mesh'in v}
        self.layers={g['name'][:2]:[self.g['nodes'][j]for j in g['children']]
                     for g in self.g['nodes'] if 'children'in g}

    def data(self,key):
        a=self.g['accessors'][key]
        b=self.g['bufferViews'][a['bufferView']]
        self.stream.seek(self.offset+b.get('byteOffset',0)+a.get('byteOffset',0))
        dtype=np.dtype({5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        count=a['count']*(3 if a['type']=='VEC3' else 1)
        return np.frombuffer(self.stream.read(count*dtype.itemsize),dtype)

    def triangles(self,index,material=None):
        parts=[]
        for p in self.g['meshes'][index]['primitives']:
            if material and self.g['materials'][p['material']]['name']!=material:continue
            pts=self.data(p['attributes']['POSITION']).reshape(-1,3)
            parts.append(pts[self.data(p['indices']).reshape(-1,3)][:,:,[0,2,1]])
        return np.concatenate(parts)

    def world(self,name):
        o=self.objects[name]
        assert 'rotation' not in o
        return self.triangles(o['mesh'])+np.array(o['translation'])[[0,2,1]]


def crossings(tris,axis,a,b):
    """Intersect a line parallel to axis, using the other two coordinates."""
    u,v=[j for j in range(3)if j!=axis]
    mask=(tris[:,:,u].min(1)<=a)&(tris[:,:,u].max(1)>=a)&(tris[:,:,v].min(1)<=b)&(tris[:,:,v].max(1)>=b)
    p,q,r=tris[mask].astype(float).transpose(1,0,2)
    x,y=q-p,r-p
    det=x[:,u]*y[:,v]-x[:,v]*y[:,u]
    good=np.abs(det)>1.e-9;det[~good]=1.
    s=((a-p[:,u])*y[:,v]-(b-p[:,v])*y[:,u])/det
    t=((b-p[:,v])*x[:,u]-(a-p[:,u])*x[:,v])/det
    keep=good&(s>=-1e-6)&(t>=-1e-6)&(s+t<=1+1e-6)
    return np.sort((p[:,axis]+s*x[:,axis]+t*y[:,axis])[keep])


class Shared(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (ROOT/'model/GDUT.glb').exists():raise unittest.SkipTest('Build shared model first')
        cls.model=Geometry('GDUT.glb')
        cls.addClassCleanup(cls.model.stream.close)
        cls.lib=cls.model.world('图书馆 · 校史馆 · 外廊与楼梯')
        cls.east=cls.model.world('东一食堂 · 弧形南翼')

    def test_open_corner_and_two_returns(self):
        # Rays through both sides of a single two-height aperture. A wall
        # remains below it and a free pier continues up to the roof.
        for axis,other,x in [(0,179.156,260.14),(1,256.081,183.28)]:
            in_skin=lambda h: np.any(np.abs(crossings(self.lib,axis,other,h)-x)<.092)
            self.assertFalse(in_skin(26.048))
            self.assertTrue(in_skin(20.387))
        pier=crossings(self.lib,0,182.013,26.461)
        self.assertTrue(any((258.2<h<259.53) for h in pier))

    def test_three_library_stairs_are_supported_and_clear_below(self):
        # Sample between rails, rather than the centre rail of a side stair.
        for y in (124.204,142.395,163.117):
            hits=crossings(self.lib,2,268.,y)
            self.assertTrue(any(abs(h-2.865)<.012 for h in hits))
            self.assertTrue(any(abs(h-2.468)<.012 for h in hits))
            self.assertFalse(any(.25<h<2.3 for h in hits),hits)
        for y in (113.60,172.10):
            self.assertFalse(any(.18<h<5.8 for h in crossings(self.lib,2,268.,y)))
        self.assertFalse(any(133.2<y<152.51 for y in crossings(self.lib,1,263.03,1.73)))

    def test_dining_arc_is_in_the_primary_mesh(self):
        # Glazing must have two physically distinct radii and an intermediate
        # slab, including when the separate street-detail layer is absent.
        glass=self.model.world('东一食堂 · 弧形南翼 · 弧窗')
        r=np.hypot(glass[:,:,0]-232.38,glass[:,:,1]+529.92)
        for expected in (13.87,15.57):
            self.assertGreater(np.sum(np.all(np.abs(r-expected)<.002,axis=1)),136)
        for a in np.linspace(-.84,1.278,11):
            hs=crossings(self.east,2,232.38+16.053*np.cos(a),-529.92+16.053*np.sin(a))
            for z in [4.994,5.522,10.524,11.052]:
                self.assertTrue(any(abs(h-z)<.01 for h in hs),(a,z,hs))
        for x in [227.209,228.981,230.877]:
            self.assertFalse(any(-515.36<y<-508.6 for y in crossings(self.east,1,x,2.665)))
            self.assertTrue(any(abs(z-1.543)<.004 for z in crossings(self.east,2,x,-514.675)))
        old=self.model.world('东一食堂')
        for x in [227.209,228.981,230.877]:
            self.assertFalse(any(-515.36<y<-508.6 for y in crossings(old,1,x,2.665)))


class StructuralBays(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (ROOT/'model/GDUT-UE.glb').exists():raise unittest.SkipTest('Native export required')
        cls.model=Geometry('GDUT-UE.glb')
        cls.addClassCleanup(cls.model.stream.close)

    def test_equal_poses_at_all_three_layers(self):
        def key(o):return (o['translation'],o['rotation'],o['scale'])
        rows=self.model.layers
        self.assertGreater(len(rows['22']),30000)
        self.assertEqual(len(rows['22']),self.model.g['asset']['extras']['builtBays'])
        for other in ('23','24'):
            self.assertTrue(all(key(a)==key(b) for a,b in zip(rows['22'],rows[other],strict=True)))
        for o in rows['22']:
            self.assertEqual(o['scale'][2],1.)
        self.assertTrue(all(self.model.g['materials'][p['material']]['name']=='沿街清玻璃'
            for j in {r['mesh']for r in rows['24']} for p in self.model.g['meshes'][j]['primitives']))

    def test_rays_in_the_actual_wall_and_pane_meshes(self):
        seen=set()
        for shell,pane in zip(self.model.layers['22'],self.model.layers['24'],strict=True):
            key=shell['mesh'],pane['mesh']
            if key in seen:continue
            seen.add(key)
            tag=self.model.g['meshes'][key[0]]['name']
            x=.167 if '居住'in tag else .421
            wall=self.model.triangles(key[0])
            opening=crossings(wall,1,x,1.612)
            self.assertTrue(len(opening) and opening.min()>.459,(tag,opening))
            ap=crossings(self.model.triangles(key[1]),1,x,1.612)
            self.assertTrue(len(ap) and .096<ap.min()<.226,(tag,ap))
            skirt=crossings(wall,1,x,.639)
            self.assertTrue(len(skirt)>=2 and min(abs(skirt))<.002 and min(abs(skirt-.296))<.002)
            if '居住' in tag:
                self.assertTrue(min(crossings(wall,1,-.66,1.604))<.02)
        self.assertGreater(len(seen),12)

    def test_superseded_flat_strips_are_absent(self):
        for name in ['东区1栋','东区8栋','西区3栋','教学三号楼','教学五号楼','工学三号馆']:
            obj=self.model.objects[name]
            mesh=self.model.g['meshes'][obj['mesh']]
            mats={self.model.g['materials'][p['material']]['name'] for p in mesh['primitives']}
            self.assertFalse(mats&{'教室窗','宿舍窗及空调机'},(name,mats))
