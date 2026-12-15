"""Entry points for reproducible campus builds. Run from the checkout root."""
import argparse
import os
import shutil
from pathlib import Path
import subprocess
import sys

BASE=Path(__file__).resolve().parents[1]
def run(*args):
    print('+',*args,flush=True)
    opts={}
    if os.name=='nt' and '--script' in args:
        info=subprocess.STARTUPINFO()
        info.dwFlags|=subprocess.STARTF_USESHOWWINDOW
        info.wShowWindow=subprocess.SW_HIDE
        opts['startupinfo']=info
    subprocess.run(list(map(str,args)),check=True,cwd=BASE,**opts)
def py(script,*args):run(sys.executable,BASE/'source'/(script+'.py'),*args)
def main(target):
    os.chdir(BASE)
    os.environ.update(PYTHON=sys.executable,PYTHONUTF8='1',PYTHONHASHSEED='0',OPENBLAS_NUM_THREADS='1')
    for p in ['data/textures','model','.work','output/playwright','Unreal/GDUTWalk/SourceArt']:
        Path(p).mkdir(parents=True,exist_ok=True)
    py('materials',*(['--full'] if target=='game' else []))
    py('textures')
    py('build')
    if target!='blender':
        run('node','source/validate.cjs')
        py('walk_collision')
        py('floorplan')
    if target=='web':
        run('node','source/site.cjs')
        py('public_archive')
    elif target=='blender':py('blender')
    elif target=='game':
        engine=os.environ.get('GODOT_BIN') or shutil.which('godot4') or shutil.which('godot')
        if not engine:raise RuntimeError('Set GODOT_BIN to the Godot 4.7 executable')
        # Bake with the real rendering driver, enabling the GPU light/texture pass.
        options=('--path','game','--audio-driver','Dummy','--windowed','--resolution','640x360')
        if os.name=='nt':options+=('--position','-3000,100')
        for script in ['sky','bake']:
            run(engine,*options,'--script','res://tools/'+script+'.gd')
        run(engine,'--headless','--path','game','--quit-after','360','--','verify')
    elif target=='unreal':
        run('node','tools/bake_cycles.mjs')
        py('native_scene')
        run('node','--max-old-space-size=5072','source/validate.cjs','--native')
        py('unreal_data','--native')
        py('ue_collision')
        art=Path('Unreal/GDUTWalk/SourceArt')
        shutil.copyfile('data/lamps.json',art/'lamps.json')
        py('native_starts')
        py('check_source')
        run('node','tools/closeup.mjs')
        run('node','tools/street_anchors.mjs')
        run(sys.executable,'tools/precinct/surface_runs.py')
        run('node','tools/precinct/build.mjs')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('target',nargs='?',default='web',choices=('web','model','game','unreal','blender'))
    main(parser.parse_args().target)
