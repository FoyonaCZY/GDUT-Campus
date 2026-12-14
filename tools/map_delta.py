"""Generate compact GLB updates by reusing byte-identical glTF buffer views."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import argparse,hashlib,json,struct,subprocess
from map_release import inspect,ROOT,sha
from restore_map import ROOT as TOP,SCENE,KIT,LIBRARY,check,HASH

def segments(blob):
    size=struct.unpack_from('<I',blob,12)[0]
    doc=json.loads(bytes(blob[20:20+size]))
    for v in doc['bufferViews']:
        start=28+size+v.get('byteOffset',0)
        yield start,v['byteLength']

def write_delta(dst,key,before,after):
    a=memoryview(before)
    b=memoryview(after)
    chunks={hashlib.sha256(a[i:i+n]).digest():i for i,n in segments(a)}
    recipe=[];pos=0
    with dst.open(key+'.dat','w') as diff:
        for i,n in sorted(segments(b)):
            if i<pos:continue
            offset=chunks.get(hashlib.sha256(b[i:i+n]).digest())
            if offset is None:continue
            if i>pos:
                recipe.append([-1,i-pos]);diff.write(b[pos:i])
            recipe.append([offset,n]);pos=i+n
        if pos<len(b):
            recipe.append([-1,len(b)-pos]);diff.write(b[pos:])
    dst.writestr(key+'.json',json.dumps(recipe))

def create(tag,base,directory):
    for name in HASH:check(base/name,HASH[name])
    version=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    index=inspect(tag,version)
    directory.mkdir(parents=True,exist_ok=True)
    update=directory/'update.zip'
    with ZipFile(base/KIT) as z, ZipFile(update,'w',compression=ZIP_DEFLATED,compresslevel=6) as dst:
        old=json.loads(z.read(TOP+'/MAP.json'))
        dst.writestr('MAP.json',json.dumps(index,ensure_ascii=False,indent=2))
        for name,info in index['files'].items():
            if name==LIBRARY:continue
            if old['files'].get(name)==info:continue
            data=((ROOT/'docs/developer-map.md').read_bytes().replace(b'../data/NOTICE.md',b'data/NOTICE.md')
                  if name=='README.md' else (ROOT/name).read_bytes())
            if hashlib.sha256(data).hexdigest()!=info['sha256']:raise ValueError(name)
            dst.writestr('update/'+name,data)
        write_delta(dst,'library',z.read(TOP+'/'+LIBRARY),(ROOT/LIBRARY).read_bytes())
        write_delta(dst,'scene',(base/SCENE).read_bytes(),(ROOT/'model'/SCENE).read_bytes())
    file=directory/f'GDUT-Campus-{tag}.zip'
    with ZipFile(file,'w') as z:
        z.write(update,'update.zip')
        z.write(ROOT/'tools/restore_map.py','restore_map.py')
        z.write(ROOT/'docs/developer-map.md','README.md')
    (directory/'SHA256SUMS.txt').write_text(sha(file)+'  '+file.name+'\n'+index['map']['sha256']+'  '+SCENE+'\n',encoding='ascii')
    print(tag,version,file.name,file.stat().st_size,len(index['files']))

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('tag')
    cli.add_argument('base',type=Path)
    cli.add_argument('directory',type=Path)
    opt=cli.parse_args()
    create(opt.tag,opt.base,opt.directory)
