"""Check a distributed Unreal kit, optionally against its full native GLB.

Uses the Python standard library only. No asset downloads or modifications.
"""
import argparse
from pathlib import Path, PurePosixPath
import hashlib
import json
import struct

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def require(ok,message):
    if not ok:raise ValueError(message)

def gltf(file):
    with file.open('rb') as f:
        header=struct.unpack('<4sIII4s',f.read(20))
        require(header[:2]==(b'glTF',2) and header[4]==b'JSON' and
                header[2]==file.stat().st_size, 'Invalid GLB: '+file.name)
        scene=json.loads(f.read(header[3]))
        require(f.read(8)[4:]==b'BIN\0','Missing embedded mesh buffer')
    require(not any('uri' in o for key in ['images','buffers'] for o in scene.get(key,[])),
            'Resources outside GLB')
    return scene

def validate_openings(meshes,bays):
    """Match each pane, frame and shell, even if UE changed the mesh order."""
    base=None
    for layer in ('22 ','23 ','24 '):
        locations=set()
        for mesh in meshes:
            if not mesh['layer'].startswith(layer):continue
            for label,xyz,rotation,scale in mesh['placements']:
                key=(label.split('|',1)[0],tuple(xyz),tuple(rotation),tuple(scale))
                require(key not in locations,'Duplicate opening at '+label)
                locations.add(key)
        require(len(locations)==bays,'Incomplete opening layer '+layer)
        if base is None:base=locations
        else:require(locations==base,'Misaligned opening layer '+layer)


def validate(root,model=None):
    index=json.loads((root/'MAP.json').read_bytes())
    files=index['files']
    for name,item in files.items():
        rel=PurePosixPath(name)
        require(not rel.is_absolute() and '..' not in rel.parts and '\\' not in name and ':' not in name,'Invalid relative path')
        file=root/rel
        require(file.resolve().is_relative_to(root.resolve()) and not file.is_symlink(),'File points outside kit')
        require(file.is_file() and file.stat().st_size==item['bytes'] and sha(file)==item['sha256'],'Different file: '+name)
    art=root/'Unreal'/'GDUTWalk'/'SourceArt'
    art_index=json.loads((art/'placements.json').read_bytes())
    require(art_index['source_model']=='GDUT-UE.glb','Missing high detail model')
    expected=index['map']
    require(art_index['sha256']==expected['sha256'],'The scene and library are from different builds')
    require(art_index['common_sha256']==expected['base'],'Mismatched shared source')
    if 'Unreal/GDUTWalk/SourceArt/Closeup.glb' in files:
        extras=gltf(art/'Closeup.glb')['meshes']
        names={obj['name'] for obj in extras}
        require({'StreetCycle%02d'%i for i in range(12)}.issubset(names),'Missing close-up bicycle models')
        require({'StreetBench','StreetBins','StreetGrate','WestFourFit','StreetFlange','PathFlange'}.issubset(names),
                'Missing street details')
        if (art/'dining-anchors.json').is_file():
            dining=json.loads((art/'dining-anchors.json').read_bytes())
            require(set(dining)<=names and len(dining)==5,'Dining detail inventory mismatch')
        if 'source/east_flight.json' in files:
            import math
            step=json.loads((root/'source/east_flight.json').read_bytes())
            x,y=step['center']
            xy=[x+step['radius']*math.cos(step['footAngle']),y+step['radius']*math.sin(step['footAngle'])]
            require(math.dist(xy,dining['EastTwoFlight'][:2])<.001,'Stair trim and tread origin differ')
        anchors=json.loads((art/'street-anchors.json').read_bytes())
        require(anchors['sha256']==art_index['sha256'] and len(anchors['placements'])>100 and
                all(place[0] in names and len(place) in (5,7) for place in anchors['placements']), 'Mismatched street anchors')
        if 'source/gallery_profiles.js' in files:
            gallery={'DormRecess','DormLouvre','WashBasin','ClothesLine','HangingLinen',
                     'LabRecess','PleatedDrape','StudyCurtain','GalleryTray'}
            used={p[0] for p in anchors['placements']}
            if 'source/native_bays.py' in files:
                # Sealed wall cards and their surface appliqués are retired
                # together. Equipment follows the new openings one to one.
                equipment=gallery-{'DormRecess','LabRecess','PleatedDrape','StudyCurtain'}
                require(equipment<=names and equipment<=used,'Missing exterior equipment')
                stats=json.loads((root/'data/native-detail.json').read_bytes())['apertures']
                require(stats['bays']>30000 and stats['bays']==sum(stats['buildings'].values()),
                        'Incomplete building inventory')
                validate_openings(art_index['meshes'],stats['bays'])
                require({'图书馆 · 校史馆 · 外廊与楼梯','东一食堂 · 弧形南翼','东一食堂 · 弧形南翼 · 弧窗'}
                        <={m['name'] for m in art_index['meshes']},'Missing geometry at landmarks')
            else:require(gallery<=names and gallery<=used,'Missing gallery components')
            require('source/window_depth.hlsl' in files and 'tools/canteen_equipment.mjs' in files and
                    'tools/serving_trays.mjs' in files,
                    'Missing material or interior dependency')
            require(len(anchors['profileMeshes'])==len(set(anchors['profileMeshes'])),'Duplicated building id')
            require(all(i in range(len(art_index['meshes'])) for i in anchors['profileMeshes']),
                    'Unknown building used as anchor')
            required={'东二食堂','东二 · 玻璃门与弧廊','东区服务中心','东区商业中心 · 檐廊与店招'}
            require(required<={m['name'] for m in art_index['meshes']},'Missing public rooms')
    if 'Unreal/GDUTWalk/Tools/Precinct.py' in files:
        import math
        require('Unreal/GDUTWalk/Tools/CollisionRuns.py' in files,'Missing physics compiler')
        extra=gltf(art/'Precinct.glb')
        manifest=json.loads((art/'precinct.json').read_bytes())
        require(manifest['sha256']==art_index['sha256'],'Precinct placements are for another campus')
        require(not extra.get('images'),'Unexpected image in geometry pass')
        catalog={m['name']:m for m in manifest['objects']}
        require(len(catalog)==len(manifest['objects']),'Duplicate precinct key')
        geometry={m['name']:m for m in extra['meshes']}
        require(set(geometry)=={n for n,rec in catalog.items() if rec['finish'] not in ('Cycle','Source')},
                'Missing precinct mesh or placement')
        require({'Camellia','EastCurb','EastPaving','BookReturn','ReaderService','CorridorLight',
                 'LandingRack','DiningRoom','ReadingFloor'}<=set(geometry),'Incomplete street geometry')
        for name,piece in catalog.items():
            require(piece['poses'] and all(len(row) in (3,4,7) and all(math.isfinite(v) for v in row)
                   for row in piece['poses']),'Invalid local placement for '+name)
            if piece['finish']=='Source':
                require(0<=piece['source']<len(art_index['meshes']),'Missing landscape asset')
                continue
            if piece['finish']=='Cycle':
                require(name in names,'Missing local cycle mesh')
                continue
            triangles=sum(extra['accessors'][p['indices']]['count']//3 for p in geometry[name]['primitives'])
            require(triangles==piece['triangles'] and triangles>0,'Triangle count differs for '+name)
        require({k for k,piece in catalog.items() if piece['collision'] and piece['finish']!='Source'}
                =={'BookReturn','ReaderService','LandingRack','EastCurb'},'Unexpected blocking objects')
        if 'hidden' in manifest:
            retired=[art_index['meshes'][i] for i in manifest['hidden']]
            roots=[tuple(v[1])for a in retired if a['name'].startswith('乔木原型')for v in a['placements']]
            original=sorted((x,y,z)for x,z,y in roots)
            trunks=sorted(tuple(row[:3])for name,m in catalog.items()if name.startswith('Trunk')for row in m['poses'])
            require(original==trunks,'Tree roots changed during the canopy replacement')
            for i in range(3):
                require(catalog['Trunk'+str(i)]['poses']==catalog['Crown'+str(i)]['poses'],'Detached tree crown')
            require(len(catalog['StairLip']['poses'])==136 and len(catalog['GateTreeBase']['poses'])==4,
                    'Missing plaza hardware')
    library=gltf(art/'Library.glb')
    meshes=art_index['meshes']
    require(len(meshes)==expected['meshes']==len(library['meshes'])-1,'Inconsistent mesh count')
    require(library['meshes'][-1]['name']=='CampusAxisProbe','Missing coordinate probe')
    require(all(o['id']==i and o['placements'] and
                o['slots']==[p['material']for p in library['meshes'][i]['primitives']]
                for i,o in enumerate(meshes)),'Missing placement or material reference')
    require(sum(len(o['placements'])for o in meshes)==expected['placements'],'Mismatched instance count')
    require(sum(library['accessors'][p['indices']]['count']//3 for m in library['meshes'][:-1] for p in m['primitives'])
            ==expected['triangles'],'Mismatched geometry count')
    inventory=json.loads((art/'texture-files.json').read_bytes())
    require(len(inventory)==len(library['images'])+1==expected['textures'],'Incomplete material inventory')
    require(all('Unreal/GDUTWalk/SourceArt/Textures/'+p in files for p in inventory),'Missing textures')
    require(len(json.loads((art/'starts.json').read_bytes()))==expected['starts'],'Incomplete starting locations')
    require(len(json.loads((art/'materials.json').read_bytes()))==len(library['materials']),'Missing material definitions')
    if model is not None:
        require(sha(model)==expected['sha256'],'The downloaded native GLB is not the selected map')
        native=gltf(model)
        require(len(native['meshes'])==expected['meshes'],'Wrong mesh library')
        require(sum('mesh'in r for r in native['nodes'])==expected['placements'],'Wrong native placement count')
        for m,n in zip(native['meshes'],library['meshes']):
            require(len(m['primitives'])==len(n['primitives']),'Different primitive counts')
            for a,b in zip(m['primitives'],n['primitives']):
                require(native['accessors'][a['indices']]['count']==library['accessors'][b['indices']]['count'],
                        'Different triangle counts')
    return {'tag':index['tag'],'revision':index['revision'],'checked':len(files),**expected}

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument('--scene',type=Path,help='Optional separate GDUT-UE.glb from the same release')
    opts=parser.parse_args()
    print(json.dumps(validate(opts.root,opts.scene),indent=2))
