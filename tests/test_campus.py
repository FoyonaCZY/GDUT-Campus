"""Checks for visible errors that can pass a glTF schema check."""
import json
from pathlib import Path
import struct
import sys
import unittest

from PIL import Image
import numpy as np
from shapely.geometry import LineString,Point

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'source'))
from layout import base,footbridges,water
from waterfront import waterside


class Campus(unittest.TestCase):
    def test_lake_walk_is_dry_and_reaches_both_bridges(self):
        promenade=waterside()[0]
        self.assertLess(promenade.intersection(water).area,.6)
        for a,b in footbridges[:2]:
            line=LineString([a,b])
            self.assertGreater(line.intersection(water).length,18.)
            self.assertLess(line.intersection(water).length,29.)
            self.assertGreater(min(water.distance(Point(p)) for p in (a,b)),2.)
            self.assertGreater(line.intersection(promenade).length,3.)
        for a,b in footbridges:
            self.assertTrue(base.contains(LineString([a,b])))

    def test_independent_context_layer(self):
        data=json.loads((ROOT/'data/surroundings.json').read_bytes())
        self.assertEqual('ODbL-1.0',data['license'])
        self.assertGreater(len(data['buildings']),1700)
        self.assertTrue(data['roads'] and data['water'])
        self.assertIn('OpenStreetMap',(ROOT/'data/NOTICE.md').read_text(encoding='utf8'))
        for height,points in data['buildings']:
            self.assertGreaterEqual(len(points),3)
            self.assertLessEqual(height,120)

    def test_lake_start_reaches_east_promenade(self):
        path=ROOT/'data/startpoints.json'
        if not path.is_file():self.skipTest('Run the web build for the integration check')
        loc=json.loads(path.read_bytes())
        x,y=loc['团结湖'][:2]
        self.assertTrue(waterside()[0].buffer(-.35).contains(Point(x,y)))
        self.assertGreater(Point(x,y).distance(water),1.)

    def test_lod_foliage_does_not_turn_into_squares(self):
        src=ROOT/'data/textures/banyan_v2.png'
        if not src.is_file():self.skipTest('Run the web build for the integration check')
        with Image.open(src) as leaf:
            alpha=leaf.getchannel('A')
            for size in (32,128,512):
                density=np.mean(np.asarray(alpha.resize((size,size)))>=125)
                self.assertGreater(density,.24)
                self.assertLess(density,.55)

    def test_attributes_of_the_built_scene(self):
        model=ROOT/'model/GDUT.glb'
        if not model.exists():self.skipTest('Run the web build for the integration check')
        with model.open('rb') as f:
            size=struct.unpack('<5I',f.read(20))[3]
            g=json.loads(f.read(size))
        groups={g['nodes'][i]['name']:g['nodes'][i]['children'] for i in g['scenes'][0]['nodes']}
        self.assertGreater(len(groups['12 校外远景']),10)
        self.assertGreater(len(groups['09 乔木']),4000)
        contacts=set()
        leaves=0
        for mesh in g['meshes']:
            for p in mesh['primitives']:
                m=g['materials'][p['material']]
                if m.get('occlusionTexture',{}).get('texCoord')==1:
                    self.assertIn('TEXCOORD_1',p['attributes'])
                    contacts.add(m['name'])
                if m['name']=='小叶榕枝叶':
                    self.assertIn('NORMAL',p['attributes'])
                    self.assertEqual(m['alphaMode'],'MASK')
                    leaves+=1
        self.assertTrue({'花岗岩铺地','草坪与落叶','校园沥青'}<=contacts)
        self.assertGreaterEqual(leaves,12)


if __name__=='__main__':unittest.main()
