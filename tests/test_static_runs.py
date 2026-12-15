"""Geometry-only tests. No game process, editor or source photographs required."""
import json
import math
from pathlib import Path
import struct
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
ART=ROOT/'Unreal/GDUTWalk/SourceArt'
sys.path.insert(0,str(ART.parent/'Tools'))
import CollisionRuns as runs


class StaticRuns(unittest.TestCase):
    @staticmethod
    def cell(t,angle=.61,height=2.8,kind='教学三号楼',scale=1.,bias=0.):
        return [kind,[26+t*math.cos(angle)*scale+bias,height,44+t*math.sin(angle)*scale],
                [0,-math.sin(angle/2),0,math.cos(angle/2)],[scale,1.1,1.]]

    def groups(self,places):
        return list(runs.layout([dict(id=0,layer='22 实体窗墙',placements=places)],{0:(0,3.55)}))

    def test_do_not_bridge_open_space_or_change_floor(self):
        q=self.cell
        rows=[q(i*3.55)for i in [0,1,2,4,5,7]]
        rows.extend([q(6*3.55,height=6.95),q(8*3.55,kind='图书馆'),q(7*3.55,scale=1.03)])
        seen=self.groups(rows)
        self.assertCountEqual([len(group[-1]) for group in seen],[3,2,1,1,1,1])
        self.assertEqual(sorted(row for g in seen for _,row in g[-1]),list(range(len(rows))))

    def test_projected_roundoff_is_bounded(self):
        poses=[self.cell(i*3.55,angle=-2.15,bias=1.e-6*(i%4),scale=.947) for i in range(51)]
        blocks=self.groups(poses)
        self.assertEqual([len(m[-1])for m in blocks],[16,16,16,3])
        for (_,ids),(_,pos,quat,sc),error,records in blocks:
            self.assertLess(error,.000005)
            c,s=runs.direction(quat)
            for j,(_,idx) in enumerate(records):
                delta=(j-(len(ids)-1)*.5)*3.55*sc[0]
                self.assertLess(math.dist([pos[0]+c*delta,pos[1],pos[2]+s*delta],poses[idx][1]),.000005)

    def test_rotation_or_spacing_change_breaks_run(self):
        self.assertEqual(len(self.groups([self.cell(0),self.cell(3.56)])),2)
        self.assertEqual(len(self.groups([self.cell(0),self.cell(3.55,angle=.63)])),2)
        with self.assertRaises(ValueError):runs.direction((.006,0,0,1))

    def test_exact_triangle_coverage_without_join_faces(self):
        src={0:(0,4.,[(0,0,0),(.5,0,0),(.51,.61,.63)],[0,1,2])}
        v,ix=runs.geometry(src,[0,0])
        self.assertEqual(ix,[0,1,2,3,4,5])
        self.assertEqual(v[0],(-2.,0,0));self.assertEqual(v[3],(2.,0,0))

    @unittest.skipUnless((ART/'Precinct.glb').is_file(),'Full native source required')
    def test_all_original_cells_are_kept(self):
        rows=json.loads((ART/'placements.json').read_bytes())['meshes']
        models=runs.read_shapes(ART/'Library.glb',rows)
        original={(r['id'],i)for r in rows if r['id']in models for i in range(len(r['placements']))}
        packed=set()
        count=0
        for (layer,ids),pose,error,indices in runs.layout(rows,models):
            self.assertLess(error,.0008 if layer=='20'else .00001)
            self.assertLessEqual(len(ids),runs.MAX_RUN)
            for a,item in zip(ids,indices,strict=True):
                self.assertEqual(a,models[item[0]][0])
                self.assertNotIn(item,packed)
                packed.add(item)
            count+=1
        self.assertEqual(original,packed)
        self.assertLess(count,.25*len(original))

    @unittest.skipUnless((ART/'Precinct.glb').is_file(),'Full native source required')
    def test_no_material_photo_or_unbounded_geometry(self):
        with (ART/'Precinct.glb').open('rb') as src:
            src.seek(12)
            n,=struct.unpack('<I',src.read(4))
            src.seek(20)
            g=json.loads(src.read(n))
        self.assertNotIn('images',g)
        records=json.loads((ART/'precinct.json').read_bytes())['objects']
        keys={r['name'] for r in records}
        self.assertEqual(len(keys),len(records))
        self.assertEqual({m['name']for m in g['meshes']},{r['name']for r in records if r['finish'] not in ('Cycle','Source')})
        self.assertLess(sum(r.get('triangles',0)for r in records),1200000)
        for r in records:
            self.assertTrue(0<=r['range']<200 and (r['range'] or r['name'].startswith(('Trunk','Crown'))))
            self.assertTrue(r['poses'])
            self.assertTrue(all(len(p) in (3,4,7)and all(math.isfinite(v)for v in p)for p in r['poses']))
        self.assertEqual({r['name']for r in records if r['collision'] and r['finish']!='Source'},{'EastCurb','BookReturn','LandingRack','ReaderService'})
        self.assertEqual(sum(len(r['poses'])for r in records if r['finish']=='Cycle'),7)
