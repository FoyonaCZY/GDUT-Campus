"""Build browser-specific scene layers without changing any native input.
The low layer is a valid, ordinary glTF. Every small structural triangle
moves to exactly one independently loadable cell. Both are in metres.
"""
import hashlib, io, json, struct
from collections import defaultdict
from pathlib import Path
import numpy as np
from PIL import Image

DEST=Path('.work/browser')
CELL=160
TYPE={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}
WIDTH={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
PBR={'lawn','walk','road','plaza','rock','stucco','wall','stem','brick'}

def require(value,msg):
    if not value:raise ValueError(msg)

def raster(data,limit,role):
    with Image.open(io.BytesIO(data)) as source:
        source.thumbnail((limit,limit),Image.Resampling.LANCZOS)
        if source.mode!='RGB':source=source.convert('RGB')
        dest=io.BytesIO()
        source.save(dest,'JPEG',quality={'normal':86,'arm':81,'color':86,'contact':90}[role],
                    optimize=True,subsampling=0 if role=='normal' else 2)
        return dest.getvalue(),source.width,source.height

def signage(data,name):
    # Edge-preserving resize. Keep the original alpha cutoff at full resolution.
    with Image.open(io.BytesIO(data)) as layer:
        long_side=1536 if name in ('sign_southwall','sign_entrepreneur_en') else 1040
        short_side=142 if name in ('sign_library','sign_gorge','sign_dream','sign_takeoff','sign_eastonefront') else 86
        layer.thumbnail((long_side,short_side) if layer.width>layer.height else (short_side,long_side),
                        Image.Resampling.LANCZOS)
        dest=io.BytesIO()
        layer.save(dest,'PNG',optimize=True)
        return dest.getvalue(),layer.width,layer.height

def remap_textures(gl, image_map):
    """Share exact copies without changing colour space, UV sets or sampler state."""
    unique={};indices=[];textures=[]
    for tex in gl['textures']:
        ref=dict(tex,source=image_map[tex['source']])
        key=json.dumps(ref,sort_keys=True)
        if key not in unique:
            unique[key]=len(textures)
            textures.append(ref)
        indices.append(unique[key])
    for material in gl['materials']:
        for props in (material,material.get('pbrMetallicRoughness',{})):
            for kind,slot in props.items():
                if kind.endswith('Texture') and 'index' in slot:
                    slot['index']=indices[slot['index']]
    gl['textures']=textures

def walk_cells(write):
    """Preserve all authored collision triangles at millimetre precision.

    Faces on an edge, within reach of a capsule, or touching multiple
    cells stay in one shared tree. No splitting or vertex welding is used.
    """
    import gzip
    data=gzip.decompress(Path('data/Walking.bin.gz').read_bytes())
    mm=np.frombuffer(data,dtype='<i4').reshape(3,-1,3)
    span=296
    def tile(axis,origin):
        p=mm[axis]-origin*1000
        low=(p.min(1)-1000)//(1000*span)
        high=(p.max(1)+1000)//(1000*span)
        return low,high
    x,X=tile(0,223)
    z,Z=tile(2,-56)
    shared=(x!=X)|(z!=Z)
    def publish(name,pick,**meta):
        block=mm[:,pick,:].tobytes(order='C')
        write(name,gzip.compress(block,compresslevel=4,mtime=0),dict(meta,raw=len(block)))
        return len(block)
    total=publish('walkdata',shared,kind='common')
    for code in sorted(set((x*100+z)[~shared].tolist())):
        # Indices can be negative on both axes.
        i=int(round(code/100))
        j=int(code-i*100)
        active=(x==i)&(z==j)&~shared
        total+=publish('walk_%d_%d'%(i,j),active,kind='ground',span=span,x=i*span+223,z=j*span-56)
    require(total==len(data),'collision partition lost triangles')

def build():
    DEST.mkdir(parents=True,exist_ok=True)
    raw=Path('model/GDUT.glb').read_bytes()
    n=struct.unpack_from('<I',raw,12)[0]
    gl=json.loads(raw[20:20+n])
    source=memoryview(raw)[28+n:]
    old_views=gl['bufferViews']
    old_acc=gl['accessors']
    blob=bytearray()
    gl['accessors']=[];gl['bufferViews']=[]
    stats={'source':hashlib.sha256(raw).hexdigest(),'baseTriangles':0,'nearTriangles':0,
           'sourceTriangles':0,'coreTextureBytes':0,'bufferBytes':0,'instances':0,'assets':{}}
    def old(idx):
        view=old_views[idx]
        off=view.get('byteOffset',0)
        return source[off:off+view['byteLength']]
    def read(idx):
        rec=old_acc[idx]
        return np.frombuffer(old(rec['bufferView']),TYPE[rec['componentType']],
                             offset=rec.get('byteOffset',0)).reshape(-1,WIDTH[rec['type']])
    def add(data,target=None):
        blob.extend(b'\0'*(-len(blob)%4))
        view=dict(buffer=0,byteOffset=len(blob),byteLength=len(data))
        if target:view['target']=target
        gl['bufferViews'].append(view)
        blob.extend(data)
        return len(gl['bufferViews'])-1
    def put(a,kind,position=False,index=False):
        a=np.ascontiguousarray(a)
        rec={'type':kind,'componentType':{'f':5126,'B':5121,'H':5123,'I':5125,'L':5125}[a.dtype.char],
             'count':len(a),'bufferView':add(a.tobytes(),34963 if index else 34962)}
        if position:rec.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        if a.dtype==np.uint8:rec['normalized']=True
        gl['accessors'].append(rec)
        stats['bufferBytes']+=a.nbytes
        return len(gl['accessors'])-1
    def write(name,bits,info):
        (DEST/(name+'.bin')).write_bytes(bits)
        stats['assets'][name]=dict(info,bytes=len(bits))
    # Preserve labels, edge alpha and authored details. Only the web base
    # version of PBR scans needs downsampling. Originals are used up close.
    upgrades=defaultdict(list);dims=defaultdict(list)
    # Identify the high-resolution surface by its original label, even if
    # two mobile previews have the same bytes after resampling.
    by_tex={gl['images'][gl['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['name']:m['name']
            for m in gl['materials'] if m.get('normalTexture')}
    images=[];image_map=[];seen={}
    for i,image in enumerate(gl['images']):
        key=image['name'];bits=old(image['bufferView'])
        small=bits
        if key in PBR or key.endswith(('_arm','_normal')):
            base=key.split('_')[0];role=key[len(base)+1:] or 'color'
            upgrades[base].append((role,bytes(bits)))
            with Image.open(io.BytesIO(bits)) as sourceimage:dims[base].append(sourceimage.size)
            small,w,h=raster(bits,768 if role=='color' else (256 if role=='arm' else 384),role)
        elif key=='display':
            # All nine menu crops share one atlas, including the ground floor.
            small,w,h=raster(bits,720,'color')
        elif key in ('arcade_panel','salt_granite','shelf_stock'):
            # Keep original close-range maps in the native asset library.
            side={'arcade_panel':512,'salt_granite':384,'shelf_stock':416}[key]
            small,w,h=raster(bits,side,'color')
        elif key.endswith(('_relief','_orm','_lamps')):
            role='normal' if key.endswith('_relief') else 'arm' if key.endswith('_orm') else 'color'
            wide=key.startswith(('glazing','dorm','office','screen'))
            side=(768 if role=='color' else 640) if wide else (384 if role=='normal' else 256)
            small,w,h=raster(bits,side,role)
        elif key in ('distant','pool','concrete','copper','roof','asphalt','hedge'):
            # Spare the lettering and alpha silhouettes. These low-frequency
            # tones are seen at distance or paired with geometric trim.
            small,w,h=raster(bits,640 if key in ('roof','hedge') else 512,'color')
        elif key.startswith('sign_'):
            small,w,h=signage(bits,key)
        elif key in ('reading','glazing','outerland','grass','west_brick','east_pier0','east_pier1'):
            small,w,h=raster(bits,768 if key!='outerland' else 896,'color')
        elif key=='Campus_Dusk':
            small,w,h=raster(bits,728,'contact')
        elif key=='Campus_Ambient':
            small,w,h=raster(bits,1664,'contact')
        else:
            with Image.open(io.BytesIO(bits)) as original:w,h=original.size
        # RGBA8 plus the mip chain, before any driver compression.
        usage='linear' if key.endswith(('_arm','_normal','_orm','_relief')) or key=='Campus_Ambient' else 'colour'
        signature=usage,image['mimeType'],hashlib.sha256(small).digest()
        if signature not in seen:
            stats['coreTextureBytes']+=int(w*h*4*4/3)
            seen[signature]=len(images)
            images.append(dict(image,bufferView=add(small)))
        image_map.append(seen[signature])
    stats['sharedImages']=len(gl['images'])-len(images)
    gl['images']=images
    remap_textures(gl,image_map)
    for key,images in upgrades.items():
        pack=dict(images)
        require(set(pack)=={'arm','normal','color'},key)
        header=struct.pack('<4sIII',b'HD01',*[len(pack[f])for f in ('color','normal','arm')])
        gpu=sum(int(w*h*4*4/3) for w,h in dims[key])
        write('hd_'+key,header+b''.join(pack[f] for f in ('color','normal','arm')),
              dict(kind='surface',material=by_tex[key],gpu=gpu))
    # Replace thousands of repeated glTF nodes by a compact table of
    # transforms per prototype. All copies share geometry and textures.
    orig=gl['nodes']
    nodes=[];parents=[];placements={}
    for pi in gl['scenes'][0]['nodes']:
        group=orig[pi];new=dict(group,children=[])
        parents.append(len(nodes));nodes.append(new)
        table=defaultdict(list)
        for idx in group['children']:
            row=orig[idx]
            table[row['mesh']].append(row)
        for k,rows in table.items():
            stats['instances']+=len(rows)
            if len(rows)>1:
                instances=[]
                for r in rows:
                    translation=r['translation'];rotation=r['rotation'];scale=r['scale']
                    require(rotation[0]==rotation[2]==0 and scale[0]==scale[2],r['name'])
                    instances.extend([*translation,rotation[1],rotation[3],scale[0],scale[1]])
                node=dict(name=rows[0]['name'],mesh=k,extras={'copies':instances})
            else:
                node=rows[0]
                if 'rotation' not in node and 'scale' not in node:
                    placements[k]=(group['name'][:2],node['translation'])
            new['children'].append(len(nodes));nodes.append(node)
    gl['scenes'][0]['nodes']=parents
    gl['nodes']=nodes
    chunks=defaultdict(list)
    for key,mesh in enumerate(gl['meshes']):
        layer,translation=placements.get(key,('',None))
        prims=[]
        for item in mesh['primitives']:
            attrs={tag:read(a) for tag,a in item['attributes'].items()}
            indices=read(item['indices']).reshape(-1,3)
            stats['sourceTriangles']+=len(indices)
            mat=gl['materials'][item['material']]['name']
            # Only solid-colour, small decorative elements can be deferred.
            # Roads, paths, water, signs and complete collision geometry stay separate.
            if layer in ('01','02','03','04','05','06','07','08','13','14') and mat=='立面与构件' and set(attrs)=={'POSITION','COLOR_0'}:
                pos=attrs['POSITION'];col=attrs['COLOR_0']
                a,b,c=pos[indices].transpose((1,0,2))
                area=.5*np.linalg.norm(np.cross(b-a,c-a),axis=1)
                mid=(a+b+c)/3+translation
                detail=(area<.75)&(mid[:,1]>.24)
                if layer=='14':
                    detail=(area<1.14)
                    if detail.all():detail[:12]=False
                if layer=='08':detail&=mid[:,1]>.9
                if layer=='07':detail&=mid[:,1]>1.6
                if detail.sum()>=30:
                    cells=np.floor(mid[:,[0,2]]/CELL).astype('i4')
                    for x,z in np.unique(cells[detail],axis=0):
                        mask=detail&(cells[:,0]==x)&(cells[:,1]==z)
                        ids,back=np.unique(indices[mask].reshape(-1),return_inverse=True)
                        absolute=pos[ids]+np.asarray(translation,dtype='f4')
                        chunks[int(x),int(z)].append((absolute,col[ids],back.astype('<u4')))
                    indices=indices[~detail]
                    if not len(indices):continue
                    ids,back=np.unique(indices.reshape(-1),return_inverse=True)
                    attrs={tag:a[ids] for tag,a in attrs.items()}
                    indices=back.reshape(-1,3)
            stats['baseTriangles']+=len(indices)
            dtype='<u2' if len(attrs['POSITION'])<=65535 else '<u4'
            idx=put(indices.ravel().astype(dtype),'SCALAR',index=True)
            attr={k:put(a,old_acc[item['attributes'][k]]['type'],position=k=='POSITION')for k,a in attrs.items()}
            prims.append(dict(item,indices=idx,attributes=attr))
        require(bool(prims),'empty coarse mesh '+mesh['name'])
        mesh['primitives']=prims
    for (x,z),rows in sorted(chunks.items()):
        positions=[];colors=[];indexes=[];count=0
        for vertices,col,index in rows:
            positions.append(vertices);colors.append(col);indexes.append(index+np.uint32(count))
            count+=len(vertices)
        pos=np.concatenate(positions).astype('<f4')
        rgb=np.concatenate(colors).astype('u1')
        ii=np.concatenate(indexes).astype('<u4')
        require(rgb.shape==(count,4),'vertex colour shape')
        require(ii.max()<count and len(ii)%3==0,'corrupt geometry')
        stats['nearTriangles']+=len(ii)//3
        buf=struct.pack('<4sIII',b'LOD1',count,len(ii),0)+pos.tobytes()+rgb.tobytes()+ii.tobytes()
        write('cell_%d_%d'%(x,z),buf,dict(kind='detail',x=x*CELL,z=z*CELL,span=CELL,triangles=len(ii)//3))
    require(stats['baseTriangles']+stats['nearTriangles']==stats['sourceTriangles'],'lost faces')
    blob.extend(b'\0'*(-len(blob)%4))
    gl['buffers']=[{'byteLength':len(blob)}]
    js=json.dumps(gl,ensure_ascii=False,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with (DEST/'base.glb').open('wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(blob),len(js),b'JSON'))
        f.write(js);f.write(struct.pack('<I4s',len(blob),b'BIN\0'));f.write(blob)
    walk_cells(write)
    import bay_web
    # The optional desktop bay geometry has no new textures. Charge its
    # decoded buffers and fixed instance pools to the shared geometry limit.
    stats['openingBytes']=bay_web.build()
    stats['bufferBytes']+=stats['openingBytes']*2+18*48*64
    (DEST/'catalog.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False),encoding='utf8')
    print('Web layers',len(chunks),'detail cells',len(upgrades),'HD packs',len(nodes),'nodes')
    print('Model triangles',stats['sourceTriangles'],'base',stats['baseTriangles'],'detail',stats['nearTriangles'])
    print('Raw web GLB',len(js)+len(blob)+28,'estimated RGBA mip bytes',stats['coreTextureBytes'])

if __name__=='__main__':build()
