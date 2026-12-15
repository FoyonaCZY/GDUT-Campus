"""Shape regressions for the public, walkable campus and the native close-ups."""
import json
import math
from pathlib import Path
import sys
import unittest
import numpy as np
from test_structure import Geometry,crossings

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'source'))
sys.path.insert(0,str(ROOT/'tools'/'precinct'))


class Outdoor(unittest.TestCase):
    def test_path_edges_never_include_internal_triangles(self):
        from surface_runs import edges
        ring=np.array([[0.,0.,.124],[4.,0.,.124],[4.,3.,.124],[0.,3.,.124]])
        sides=edges(ring[[[0,1,3],[3,2,1]]])
        self.assertEqual(len(sides),4)
        self.assertAlmostEqual(sum(math.dist(a,b)for a,b in sides),14)
        for (x,y),(a,b) in sides:
            self.assertGreater((a-x)*(1.5-y)-(b-y)*(2-x),0.)

    @unittest.skipUnless((ROOT/'model/GDUT.glb').exists(),'Build common campus')
    def test_three_level_rests_between_four_actual_flights(self):
        from south_gate import LANDINGS,profile,TREAD,PAUSE,RISE
        model=Geometry('GDUT.glb')
        self.addCleanup(model.stream.close)
        parts=model.world('南门 · 共享平台与架空层')
        for x,w in LANDINGS:
            # Cut inside the lane, between the rail centre and the first inner rail.
            u=x+1.913
            lane=parts[(parts[:,:,0].min(1)<=u)&(parts[:,:,0].max(1)>=u)]
            for row,n,begin,end,h,level in profile():
                for i in range(n):
                    z=crossings(lane,2,u,begin-(i+.5)*TREAD)
                    self.assertTrue(np.any(np.abs(z-(h+(i+1)*RISE))<.002),(x,row,i))
                if row<3:
                    for offset in (.22,PAUSE*.5,PAUSE-.22):
                        self.assertTrue(any(abs(k-level)<.002 for k in crossings(lane,2,u,end-offset)))

    @unittest.skipUnless((ROOT/'Unreal/GDUTWalk/SourceArt/precinct.json').exists(),'Build Unreal assets')
    def test_installation_uses_the_measured_tree_positions(self):
        art=ROOT/'Unreal/GDUTWalk/SourceArt'
        source=json.loads((art/'placements.json').read_bytes())
        data=json.loads((art/'precinct.json').read_bytes())
        self.assertEqual(data['sha256'],source['sha256'])
        items={r['name']:r for r in data['objects']}
        retired=[source['meshes'][i]for i in data['hidden']]
        self.assertTrue(all(m['name'].startswith(('乔木原型','灌木原型'))for m in retired))
        old=sorted((x,y,z)for m in retired if m['name'].startswith('乔木原型')
                   for name,(x,z,y),_,_ in m['placements'])
        installed=[]
        for j in range(3):
            trunk=items['Trunk'+str(j)]
            crown=items['Crown'+str(j)]
            self.assertEqual(trunk['poses'],crown['poses'])
            self.assertTrue(trunk['collision'])
            self.assertFalse(crown['collision'])
            installed.extend(tuple(p[:3])for p in trunk['poses'])
        self.assertGreater(len(old),3000)
        self.assertEqual(sorted(installed),old)
        for k in ['WildEdge','SwardA','SwardB','Meadow','Tuft','RootBed','DryLeaves','Paving','CurbLane','CurbBlue']:
            self.assertFalse(items[k]['collision'])
            self.assertTrue(0<items[k]['range']<=85)
        self.assertEqual(len(items['StairLip']['poses']),136)
        self.assertEqual(len(items['GateTreeBase']['poses']),4)
        self.assertGreater(len(items['QuayBench']['poses']),10)
