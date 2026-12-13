"""Fail closed before publication when the web scene outgrows a budget."""
import hashlib
import json
from pathlib import Path
import struct

MIB=1024*1024

def require(ok,msg):
    if not ok:raise ValueError('Web budget: '+msg)

def evaluate(index,catalog,extra_bytes,limits,collision_bytes):
    manifest=index['manifest']
    caps=limits['build']
    required={'data','day','evening','walkdata'}
    require(set(manifest)==required|set(catalog['assets']),'untracked assets')
    require(catalog['sourceTriangles']==catalog['baseTriangles']+catalog['nearTriangles'],'incomplete partition')
    def transferred(name):return sum(part['len'] for part in manifest[name]['chunks'])
    core=transferred('data')+max(transferred('day'),transferred('evening'))+extra_bytes
    total=sum(transferred(k)for k in manifest)+extra_bytes
    cells=[r for r in manifest.values() if r.get('kind')=='detail']
    textures=[r for r in manifest.values() if r.get('kind')=='surface']
    ground=[r for r in manifest.values() if r.get('kind')=='ground']
    require(cells and textures and ground,'missing optional layers')
    shared=manifest['walkdata']['raw']
    require(sum(r['raw'] for r in ground)+shared==collision_bytes,'missing walk triangles')
    require(len(ground)==len({(r['x'],r['z']) for r in ground}),'duplicate walk cell')
    # At most four adjacent cells and the shared boundary tree.
    collision_peak=shared+sum(sorted([r['raw'] for r in ground],reverse=True)[:4])
    require(sum(r['triangles'] for r in cells)==catalog['nearTriangles'],'incomplete detail layer')
    require(len(cells)==len({(r['x'],r['z']) for r in cells}),'duplicate cells')
    for key,row in catalog['assets'].items():
        meta=manifest[key]
        require(row['bytes']==meta['size'] and all(meta.get(k)==v for k,v in row.items() if k!='bytes'),
                'manifest mismatch at '+key)
    for mode in ('desktop','eco'):
        s=limits[mode]
        require(all(r['size']<=s['detailMiB']*MIB and r['triangles']<=s['detailTriangles'] for r in cells),
                'a single cell cannot fit on '+mode)
    require(all(r['gpu']<=limits['desktop']['surfaceMiB']*MIB for r in textures),'oversized detail texture')
    require(limits['eco']['surfaceMiB']==0,'mobile auto-loading HD layers')
    values={'startupMiB':core/MIB,'baseTriangles':catalog['baseTriangles'],
            'buffersMiB':catalog['bufferBytes']/MIB,'texturesMiB':catalog['coreTextureBytes']/MIB,
            'maxCellMiB':max(r['size']for r in cells)/MIB,'collisionMiB':collision_peak/MIB,
            'totalMiB':total/MIB,'maxAssets':sum(len(r['chunks']) for r in manifest.values())+4}
    for key,value in values.items():require(value<=caps[key],f'{key} {value:.2f} > {caps[key]}')
    return {'actual':{k:round(v,3) for k,v in values.items()},'limits':limits,
            'nearCells':len(cells),'hdSurfaces':len(textures),'groundCells':len(ground),'fullCollisionMiB':round(collision_bytes/MIB,3),'totalTriangles':catalog['sourceTriangles']}

def run(root=Path('.')):
    work=root/'.work'
    catalog=json.loads((work/'browser/catalog.json').read_bytes())
    index=json.loads((work/'site-index.json').read_bytes())
    limits=json.loads((root/'source/web_limits.json').read_bytes())
    with (root/'model/GDUT.glb').open('rb') as f:
        require(hashlib.file_digest(f,'sha256').hexdigest()==catalog['source'],'stale source')
    with (root/'data/Walking.bin.gz').open('rb') as f:
        f.seek(-4,2)
        unpacked=struct.unpack('<I',f.read(4))[0]
    count=sum((root/'site'/f).stat().st_size for f in ['index.html','credits.txt',index['entry'],index['icon']])
    report=evaluate(index,catalog,count,limits,unpacked)
    (work/'web-budget.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print('Web budget',report['actual'])
    return report

if __name__=='__main__':run()
