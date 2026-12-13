"""Cut the actual strokes out of the existing local sign atlas. Native only.

Keep the original lettering colour/UV map as the face and place a solid,
edged return under it. Banners, posters and road instructions remain flat.
"""
from pathlib import Path
import io
import json
import numpy as np
from PIL import Image
import shapely
from geometry import Mesh,tint

EXTRA={'图书馆','广东工业大学','总服务台','文化活动中心','行政楼','理学馆','综合楼','结构实验楼',
       '生活西区','生活东区','西北门','东门','南门','西区北门','西区东门','东区西门','东区东门',
       '工大创谷','梦想','启航的地方','创新科技楼','A','座','西七分店','眼镜','飞达','西三食堂',
       '廣工西四食堂','广工东一(1)楼食堂','广东工业大学校园卡管理中心','DearMill','Bread',
       'COFFEE','融合中心','东二食堂','教务处','会议中心','体育馆','校医院','校园卡管理中心','物业服务中心'}

def transitions(mask):
    # Join horizontal runs first, so a long straight edge is one line.
    y,x=np.nonzero(np.diff(np.pad(mask.view('i1'),((0,0),(1,1))),axis=1))
    return np.column_stack([x,y]).reshape(-1,2,2)

def contours(alpha):
    """Vectorise alpha with parity at holes, including enclosed calligraphic counters."""
    mask=np.ascontiguousarray(alpha>=137)
    h,w=mask.shape
    v=transitions(np.diff(mask,axis=0,prepend=False,append=False))
    u=transitions(np.diff(mask.T,axis=0,prepend=False,append=False))[:,:,::-1]
    boundaries=shapely.linestrings(np.concatenate((u,v)))
    source=shapely.get_parts(shapely.polygonize(boundaries))
    centre=shapely.point_on_surface(source)
    inside=mask[shapely.get_y(centre).astype(int),shapely.get_x(centre).astype(int)]
    return [p for p in shapely.simplify(source[inside],.768,preserve_topology=True)
            if p.is_valid and p.area>5.]

def read_polygons(sc,mid):
    slot=sc.g['materials'][mid]['pbrMetallicRoughness']['baseColorTexture']
    tex=sc.g['textures'][slot['index']]
    image=sc.g['images'][tex['source']]
    row=sc.g['bufferViews'][image['bufferView']]
    start=row.get('byteOffset',0)
    with Image.open(io.BytesIO(sc.data[start:start+row['byteLength']])) as im:
        return im.width,im.height,contours(np.asarray(im.getchannel('A')))

def extrusion(mesh,shapes,origin,axis,depth,width,height,rgb):
    w,h,outlines=shapes
    local=Mesh('','')
    # Front and return are distinct metal finishes. A narrow second step
    # catches highlights at the edge of the stroke in raking light.
    rim=max(.0012,min(.0063,height*.005))
    for poly in outlines:
        form=shapely.affinity.affine_transform(poly,[width/w,0.,0.,height/h,0.,0.])
        local.prism(form,-.004,depth-rim+.004,tint(rgb,.571),roof=rgb,bottom=True)
        inset=form.buffer(-rim*.58,join_style=2)
        if not inset.is_empty:
            local.prism(inset,depth-rim,rim,tint(rgb,.814),roof=rgb)
    batch=local.batches['base']
    if not batch.tris:return
    dest=mesh.batches['extrusion']
    pos=np.frombuffer(batch.verts,dtype='f4').reshape(-1,3)
    world=pos@axis+origin
    ix=np.frombuffer(batch.tris,dtype='u4').reshape(-1,3)
    if np.linalg.det(axis)<0:ix=ix[:,::-1]
    base=len(dest.verts)//3
    dest.verts.frombytes(np.asarray(world,'f4').tobytes())
    dest.colors.extend(batch.colors)
    dest.tris.frombytes(np.asarray(ix+base,'u4').tobytes())

def make(sc,read):
    street=json.loads((Path(__file__).parent/'west_street.json').read_bytes())
    chosen=EXTRA|set(street['whiteSigns'])|set(street['redSigns'])
    shapes={};count=0
    by_mesh={row['mesh']:row for row in sc.g['nodes'] if 'mesh'in row and 'rotation'not in row}
    for k,mesh in enumerate(list(sc.g['meshes'])):
        if k not in by_mesh:continue
        offset=np.float64(by_mesh[k]['translation'])
        solid=Mesh('21 实体细部','金属立体字 · '+mesh['name'])
        for pg in mesh['primitives']:
            m=pg['material']
            mat=sc.g['materials'][m]
            if mat.get('alphaMode')!='MASK' or mat['doubleSided']:continue
            if mat['name'] not in chosen and not mat['name'].startswith(('教学','工学','实验','立德','求是')):continue
            attrib=pg['attributes']
            index=attrib['POSITION']
            vertices=read(sc,index)
            if len(vertices)%4 or 'TEXCOORD_0'not in attrib:continue
            quads=vertices.reshape(-1,4,3)
            uv=read(sc,attrib['TEXCOORD_0']).reshape(-1,4,2)
            colors=read(sc,attrib['COLOR_0']).reshape(-1,4,4)
            moved=False
            # Raised signs can have a second dark backing quad in the common
            # mesh. Select the outside face once, independent of colour.
            centres=np.mean(quads,axis=1)
            covered=set()
            for i,q in enumerate(quads):
                if i in covered:continue
                verts=np.float64(q)
                normal=np.cross(verts[2]-verts[0],verts[1]-verts[0])
                if np.linalg.norm(normal)<.02:continue
                normal/=np.linalg.norm(normal)
                copies=np.where(np.linalg.norm(centres-centres[i],axis=1)<.27)[0]
                face=copies[np.argmax(centres[copies]@normal)]
                pts=np.float64(quads[face])
                M=np.column_stack([uv[face],np.ones(4)])
                du,dv,base=np.linalg.lstsq(M,pts,rcond=None)[0]
                w=np.linalg.norm(du);h=np.linalg.norm(dv)
                if min(w,h)<.196 or max(w,h)>23:continue
                if np.abs(uv[face].min(0)).max()>.001 or np.abs(uv[face].max(0)-1.).max()>.001:continue
                if abs(du@dv)>.02*w*h:continue
                covered.update(copies.tolist())
                rgb=tuple(int(c) for c in 255.*np.power(colors[face,0,:3]/255.,1./2.2))
                axis=np.stack([du/w,normal,dv/h])
                depth=np.clip(min(w,h)*.095,.024,.168)
                if m not in shapes:shapes[m]=read_polygons(sc,m)
                extrusion(solid,shapes[m],base+offset,axis,depth,w,h,rgb)
                for j in copies:
                    quads[j]=pts+normal*((depth+.0019) if j==face else -.005)
                moved=True;count+=1
            if moved:
                row=sc.g['bufferViews'][sc.g['accessors'][index]['bufferView']]
                a=row['byteOffset'];raw=vertices.tobytes()
                if len(raw)!=row['byteLength']:raise ValueError('Unexpected sign strides')
                sc.data[a:a+len(raw)]=raw
                sc.g['accessors'][index].update(min=vertices.min(0).tolist(),max=vertices.max(0).tolist())
        sc.finish(solid)
    return count
