"""Create a versioned Unreal source-art kit without putting binaries in Git.

Use a verified local build. Every file in the archive must belong to the
explicit list below. User recordings, private caches, engine assets and
generated template binaries never cross this boundary.
"""
from pathlib import Path
import argparse, hashlib, json, re, shutil, subprocess, zipfile
from verify_map import gltf, sha, require

ROOT=Path(__file__).resolve().parents[1]
ART='Unreal/GDUTWalk/SourceArt'
FIXED=[
    'Unreal/GDUTWalk/GDUTWalk.uproject','Unreal/OpenCampus.ps1','Unreal/PrepareWalking.ps1',
    'Unreal/BuildWalking.ps1','Unreal/VerifyWalking.ps1','source/west_street.json','source/campus.ico',
    'source/native_assets.json','data/NOTICE.md','data/pbr/sources.json','tools/windows.ps1',
    'tools/verify_map.py','tools/bench_walk.py','docs/developer-map.md','game/Plan.png','data/locations.json',
    'data/native-detail.json','data/source-verification.json',
]
FIXED+=['source/sections.py','source/bay_joinery.py','source/bay_rooms.py','source/native_bays.py','source/library_steps.py',
        'source/library_sections.py','source/library_entry.py','source/native_exchange.py','source/east_one_wing.py']
FIXED+=['Unreal/Closeup.ps1','Unreal/GDUTWalk/Tools/Closeup.py','Unreal/GDUTWalk/Tools/CollisionRuns.py','tools/closeup.mjs','tools/street_anchors.mjs',
        'tools/section_review.cjs','source/section_view.html','source/section_view.js',
        'tools/gallery.cjs','source/profile_codec.cjs','source/gallery_profiles.js','source/close_views.json','source/dining-atlas.jpg','source/window_depth.hlsl',
        'tools/dining_forms.mjs','tools/canteen_equipment.mjs','tools/serving_trays.mjs','tools/exterior.cjs','source/building_profiles.js','source/east_flight.json','tools/product_views.py',ART+'/dining-anchors.json',ART+'/Closeup.glb',ART+'/street-anchors.json']
FIXED+=['Unreal/GDUTWalk/Tools/Precinct.py',ART+'/Precinct.glb',ART+'/precinct.json']
FIXED+=['tools/precinct/'+name+'.mjs' for name in ('build','profiles','corner','restaurant','garden','trades',
        'forecourt','reading','rows','words','streets','planting','entrance_work','shores','south','research')]
FIXED+=['source/south_gate.py','tools/precinct/surface_runs.py']
FIXED+=['Unreal/CompileWalking.ps1','source/cycles.js','source/bike_shapes.js','source/meituan.js','source/precision.js','source/inscriptions.js','source/student.js','source/student_data.js','tools/fit_student.py','tools/bake_cycles.mjs','package.json','package-lock.json']
FIXED+=['Unreal/GDUTWalk/Source/'+f for f in ('GDUTWalk.Target.cs','GDUTWalkEditor.Target.cs',
    'GDUTWalk/GDUTWalk.Build.cs','GDUTWalk/GDUTWalk.cpp','GDUTWalk/CampusCycle.cpp','GDUTWalk/CampusCycle.h')]
FIXED+=['Unreal/GDUTWalk/Content/Cycles/'+n+'.bin' for n in ['walk']+list(map(str,range(12)))]
FIXED+=['Unreal/GDUTWalk/Config/'+name for name in ('DefaultEngine.ini.in','DefaultInput.ini','DefaultGame.ini')]
FIXED+=['Unreal/GDUTWalk/Tools/'+item for item in ('DisplayOptions.cs','WalkLauncher.cs','Pace.py',
 'NativeGeometry.py','FinishCampus.py','ImportCampus.py','RenderChecks.py','Surfaces.py',
 'VerifyCampus.py','World.py')]
FIXED+=[ART+'/'+name for name in ('Library.glb','lamps.json','limits.json','materials.json','placements.json',
                'starts.json','photo-cameras.txt','texture-files.json')]

def catalog():
    files=json.loads((ROOT/ART/'texture-files.json').read_bytes())
    require(len(files)==len(set(files)),'Duplicate UE textures')
    for name in files:
        require(re.fullmatch(r'(CampusTex_\d+\.(jpg|png)|Lake_Ripple_N\.png)',name),'Unlisted texture '+name)
    return FIXED+[ART+'/Textures/'+f for f in files]

def item(file):
    return dict(bytes=file.stat().st_size,sha256=sha(file))

def inspect(tag,revision):
    require(re.fullmatch(r'v[0-9]+\.[0-9]+\.[0-9]+(?:-[a-z0-9.]+)?',tag),'Use a version like v0.6.0')
    require(re.fullmatch('[a-f0-9]{40}',revision),'Expected a full Git commit')
    summary=json.loads((ROOT/'data/source-verification.json').read_bytes())
    detail=json.loads((ROOT/'data/native-detail.json').read_bytes())
    model=ROOT/'model/GDUT-UE.glb'
    require(summary['source_model']==model.name,'UE export is not the native detail tier')
    require(sha(model)==detail['nativeSHA256']==summary['input_sha256'],'Stale scene')
    require(sha(ROOT/'model/GDUT.glb')==detail['commonSHA256'],'Stale shared source')
    require(summary['unique_model_triangles']==detail['nativeTriangles'],'Stale face count')
    graph=gltf(model)
    require(len(graph['meshes'])==summary['meshes'],'Incomplete scene')
    expected={'sha256':summary['input_sha256'],'base':detail['commonSHA256'],
              'triangles':summary['unique_model_triangles'],'meshes':summary['meshes'],
              'placements':summary['placements'],'textures':summary['source_texture_files'],
              'starts':summary['start_count']}
    records={}
    for name in catalog():
        file=ROOT/name
        require(file.is_file() and not file.is_symlink() and file.resolve().is_relative_to(ROOT),name)
        records[name]=item(file)
    readme=(ROOT/'docs/developer-map.md').read_bytes().replace(b'../data/NOTICE.md',b'data/NOTICE.md')
    records['README.md']={'bytes':len(readme),'sha256':hashlib.sha256(readme).hexdigest()}
    return {'tag':tag,'revision':revision,'format':1,'map':expected,'files':records}

def pack(tag,revision,output):
    index=inspect(tag,revision)
    output.mkdir(exist_ok=True,parents=True)
    top='GDUT-Campus-UE5.9'
    name=output/(top+'.zip')
    scene=output/'GDUT-UE.glb'
    staged=ROOT/'model'/scene.name
    if scene.resolve()!=staged.resolve():shutil.copyfile(staged,scene)
    with zipfile.ZipFile(name,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        def add(rel,file=None,blob=None):
            info=zipfile.ZipInfo(top+'/'+rel,(2026,1,1,0,0,0))
            info.external_attr=0o100644<<16
            info.compress_type=zipfile.ZIP_STORED if rel.endswith(('.jpg','.png')) else zipfile.ZIP_DEFLATED
            with z.open(info,'w')as dst:
                if blob is not None:dst.write(blob)
                else:
                    with file.open('rb')as src:shutil.copyfileobj(src,dst,1024*1024)
        add('MAP.json',blob=(json.dumps(index,ensure_ascii=False,indent=1)+'\n').encode('utf8'))
        for path in sorted(index['files']):
            if path=='README.md':add(path,blob=(ROOT/'docs/developer-map.md').read_bytes().replace(b'../data/NOTICE.md',b'data/NOTICE.md'))
            else:add(path,file=ROOT/path)
    with zipfile.ZipFile(name) as z:
        require(z.testzip() is None,'ZIP CRC check failed')
        require(len(set(z.namelist()))==len(index['files'])+1,'Unexpected ZIP inventory')
    inventory=[scene,name]
    (output/'SHA256SUMS.txt').write_text(''.join(sha(file)+'  '+file.name+'\n'for file in inventory),encoding='ascii')
    print(json.dumps({'tag':tag,'revision':revision,'assets':{p.name:item(p)for p in inventory}},indent=2))

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--tag',required=True)
    a.add_argument('--directory',type=Path,default=ROOT/'.work'/'developer-kit')
    args=a.parse_args()
    rev=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    pack(args.tag,rev,args.directory)
