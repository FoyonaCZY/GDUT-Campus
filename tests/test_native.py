"""Shared and UE-only source assurance. Runs without an engine installation."""
from pathlib import Path
import json,sys,unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'source'))
sys.path.insert(0,str(ROOT/'tools'))
from native_letters import contours
from native_foliage import clusters
from native_starts import starts
from web_pack import remap_textures
from verify_map import gltf, sha

class Detail(unittest.TestCase):
    def test_opening_pairing_catches_displaced_or_repeated_glazing(self):
        from verify_map import validate_openings
        def instance(x,accessory=''):
            return ['楼栋'+accessory,[x,2,3],[0,0,0,1],[1,1,1]]
        meshes=[{'layer':name+' test','placements':[instance(1),instance(2)]}for name in ['22','23','24']]
        meshes[1]['placements']=[instance(2,'|WashBasin'),instance(1)]
        validate_openings(meshes,2)
        for x in [1,2.001]:
            meshes[2]['placements']=[instance(1),instance(x)]
            with self.assertRaises(ValueError):validate_openings(meshes,2)
        with self.assertRaises(ValueError):validate_openings(meshes[:2],2)

    def test_metal_glyph_counters_and_islands(self):
        mask=np.zeros((82,82),dtype='u1')
        mask[3:-3,3:-3]=255
        mask[12:-12,12:-12]=0
        mask[24:-24,24:-24]=255
        result=contours(mask)
        self.assertEqual(len(result),2)
        self.assertEqual(sum(len(q.interiors) for q in result),1)
        self.assertAlmostEqual(sum(q.area for q in result),float((mask>0).sum()))

    def test_connected_leaves_stay_whole(self):
        ix=np.array([[2,1,0],[3,4,5],[7,0,6],[6,0,1]],'u4')
        labels,n=clusters(8,ix)
        self.assertEqual(n,2)
        self.assertTrue(all(len(set(q))==1 for q in labels[ix]))
        self.assertNotEqual(labels[3],labels[6])

    def test_sampler_and_channels_survive_image_sharing(self):
        m={'pbrMetallicRoughness':{'baseColorTexture':{'index':1},'metallicRoughnessTexture':{'index':2}},
           'normalTexture':{'index':2},'emissiveTexture':{'index':3,'texCoord':1}}
        g={'materials':[m],'textures':[{'source':i,'sampler':s}for i,s in [(0,0),(1,0),(2,0),(1,1)]]}
        remap_textures(g,[0,0,1])
        self.assertEqual(len(g['textures']),3)
        self.assertEqual(m['emissiveTexture'],{'index':2,'texCoord':1})
        self.assertEqual(m['normalTexture']['index'],1)
        self.assertEqual(m['pbrMetallicRoughness']['baseColorTexture']['index'],0)

    def test_native_assets_are_pinned_separately(self):
        index=json.loads((ROOT/'source/native_assets.json').read_bytes())
        self.assertTrue(any(src.endswith('.gltf')for src in index))
        self.assertTrue(any(src.endswith('_alpha.png')for src in index))
        for name,row in index.items():
            self.assertNotIn('..',name)
            self.assertTrue(row['url'].startswith('https://dl.polyhaven.org/file/ph-assets/Models/'))
            self.assertRegex(row['sha256'],r'^[a-f0-9]{64}$')

    @unittest.skipUnless((ROOT/'model/GDUT.glb').is_file(),'Build the common model first')
    def test_visual_only_detail_and_grade(self):
        g=gltf(ROOT/'model/GDUT.glb')
        groups={g['nodes'][k]['name']:g['nodes'][k]for k in g['scenes'][0]['nodes']}
        self.assertGreater(len(groups['15 近景配件']['children']),15000)
        self.assertNotIn('17 乔木干枝',groups)
        self.assertTrue(groups['16 玻璃隔断']['children'])
        materials={m['name']:m for m in g['materials']}
        for name in ('教室窗','宿舍窗及空调机','玻璃幕墙'):
            m=materials[name]
            self.assertIn('normalTexture',m)
            self.assertIn('metallicRoughnessTexture',m['pbrMetallicRoughness'])
            self.assertNotEqual(m['emissiveTexture']['index'],m['pbrMetallicRoughness']['baseColorTexture']['index'])
        for name in ('混凝土人行砖','校园沥青','草坪与落叶'):
            m=materials[name]
            self.assertEqual(m['emissiveTexture']['texCoord'],1)
            self.assertNotEqual(m['emissiveTexture']['index'],m['occlusionTexture']['index'])
        self.assertEqual(materials['沿街清玻璃']['alphaMode'],'BLEND')
        for name in ('西六浅灰大面砖','商街芝麻灰花岗岩'):
            mat=materials[name]
            self.assertIn('normalTexture',mat)
            self.assertIn('occlusionTexture',mat)
            self.assertIn('metallicRoughnessTexture',mat['pbrMetallicRoughness'])
        self.assertIn('饮品及冷柜包装',materials)
        self.assertIn('西三栋 · 天井双跑楼梯',{obj['name'] for obj in g['meshes']})
        cam=starts()
        self.assertEqual(len(cam),40)
        self.assertEqual(list(cam)[30:33],['东二外梯','东二②号门','西四店门'])
        self.assertEqual(list(cam)[33:36],['东区商业中心','东二餐厅','商业中心二楼'])
        self.assertEqual(list(cam)[36:],['图书馆侧梯','东一弧廊','教三走廊','东一栋外廊'])
        self.assertAlmostEqual(cam['商业中心二楼'][2],4.50)
        self.assertAlmostEqual(cam['东二餐厅'][2],.622)
        grade=json.loads((ROOT/'source/west_street.json').read_bytes())
        self.assertLess(grade['lower'],0.)
        self.assertLess(grade['cut'][1],cam['下沉商街'][1])
        self.assertGreater(cam['下沉商街'][2],grade['terrace'])
        self.assertLess(grade['printer'],grade['school'])
        self.assertGreater(cam['西四平台'][2],1.)
        self.assertTrue({'融合中心','COFFEE','廣工西四食堂'}<=materials.keys())
        self.assertGreater(grade['upperSign'],grade['printer'])

    @unittest.skipUnless((ROOT/'model/GDUT-UE.glb').is_file(),'Run the native build for the full audit')
    def test_exact_native_map(self):
        file=ROOT/'model/GDUT-UE.glb'
        d=json.loads((ROOT/'data/native-detail.json').read_bytes())
        graph=gltf(file)
        self.assertEqual(sha(file),d['nativeSHA256'])
        self.assertEqual(d['commonSHA256'],graph['asset']['extras']['commonSHA256'])
        self.assertEqual(d['nativePlacements'],sum('mesh' in r for r in graph['nodes']))
        self.assertGreater(d['raisedSigns'],60)
        copies=[node for node in graph['nodes'] if node['name']=='单车']
        self.assertEqual(d['bicycles'],len(copies))
        self.assertEqual(len({node['mesh'] for node in copies}),5)
        for idx in {node['mesh'] for node in copies}:
            tris=sum(graph['accessors'][r['indices']]['count']//3 for r in graph['meshes'][idx]['primitives'])
            self.assertGreater(tris,5000)
        self.assertGreater(sum(d['greenery'][k] for k in ['broad','oval','bank']),1200)
        self.assertGreater(d['rail']['modules'],10000)
        self.assertTrue(all(mesh['primitives'] for mesh in graph['meshes']))

if __name__=='__main__':unittest.main()
