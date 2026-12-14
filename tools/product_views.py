"""Offline macro inspection of the same meshes imported by the game."""
import os,sys,json,math,struct
import numpy as np
from pathlib import Path
import bpy
from mathutils import Vector
dest=Path('.work/product')
dest.mkdir(exist_ok=True)
src=Path('Unreal/GDUTWalk/SourceArt/Closeup.glb').read_bytes()
n=struct.unpack_from('<I',src,12)[0]
gl=json.loads(src[20:20+n])
data=memoryview(src)[28+n:]
def array(i):
    a=gl['accessors'][i];v=gl['bufferViews'][a['bufferView']]
    dim={'VEC3':3,'VEC4':4,'SCALAR':1,'VEC2':2}[a['type']]
    ar=np.frombuffer(data,dtype={5126:'<f4',5125:'<u4',5121:'u1'}[a['componentType']],offset=v['byteOffset'],count=dim*a['count'])
    return ar.reshape(-1,dim)
def world(ar):return ar[:,[0,2,1]]*[1,-1,1]
def asset(name):
    p=next(s for s in gl['meshes'] if s['name']==name)['primitives'][0]
    a=p['attributes']
    mesh=bpy.data.meshes.new('Bike')
    mesh.from_pydata(world(array(a['POSITION'])).tolist(),[],array(p['indices']).reshape(-1,3).tolist())
    mesh.update()
    mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=np.bool_))
    mesh.normals_split_custom_set_from_vertices(world(array(a['NORMAL'])).tolist())
    rgba=array(a['COLOR_0']).astype('f')/255
    uv=array(a['TEXCOORD_0'])
    paint=mesh.color_attributes.new(name='paint',type='FLOAT_COLOR',domain='POINT')
    paint.data.foreach_set('color',rgba.ravel())
    for i,label in enumerate(['rough','metal']):
        layer=mesh.attributes.new(label,'FLOAT','POINT')
        layer.data.foreach_set('value',np.ascontiguousarray(uv[:,i]))
    ob=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(ob)
    mat=bpy.data.materials.new('Finish');mat.use_nodes=True
    nodes=mat.node_tree.nodes
    bs=nodes.get('Principled BSDF')
    for label,sock in [('paint','Base Color'),('metal','Metallic'),('rough','Roughness')]:
        a=nodes.new('ShaderNodeAttribute');a.attribute_name=label
        mat.node_tree.links.new(a.outputs['Color' if label=='paint' else 'Fac'],bs.inputs[sock])
    ob.data.materials.append(mat)
    return ob
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
bike=asset('StreetCycle07')
s.render.engine='CYCLES'
s.cycles.samples=int(os.getenv('GDUT_SAMPLES','8'))
s.cycles.max_bounces=5
s.cycles.use_denoising=True
s.render.threads_mode='FIXED';s.render.threads=8
s.render.resolution_x=int(os.getenv('GDUT_MACRO','900'));s.render.resolution_y=int(s.render.resolution_x*.73)
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.world=bpy.data.worlds.new('Studio')
s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.56,.59,.62,1)
s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.47
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-.54
bpy.ops.mesh.primitive_plane_add(size=300,location=(0,0,-.002))
mat=bpy.data.materials.new('Floor');mat.diffuse_color=(.37,.389,.41,1)
bpy.context.object.data.materials.append(mat)
def look(ob,point):
    ob.rotation_euler=(Vector(point)-ob.location).to_track_quat('-Z','Y').to_euler()
def light(loc,energy,w,h,color):
    bpy.ops.object.light_add(type='AREA',location=loc)
    ob=bpy.context.object;ob.data.energy=energy;ob.data.shape='RECTANGLE'
    ob.data.size=w;ob.data.size_y=h;ob.data.color=color
    look(ob,(0,0,.56))
light((.6,-1.5,2.45),115,1.7,1.3,(1,.97,.93))
light((-1.6,1.03,1.65),125,.56,1.59,(.86,.93,1))
light((2,1.8,1.3),84,.48,2.1,(1,.96,.86))
bpy.ops.object.camera_add()
s.camera=bpy.context.object
frames=[
 ('fork',(.474,0,.551),(1.39,-.81,.654),69),
 ('seat',(-.222,0,.83),(-.715,-.536,1.255),78),
 ('grip',(.305,-.244,1.054),(.016,-.493,1.38),67),
 ('whole',(.0,0,.531),(1.4,-3.5,1.566),64)]
for name,target,pos,lens in frames:
    if name not in os.environ.get('VIEWS','fork seat grip whole'):continue
    s.camera.location=pos;s.camera.data.lens=lens;look(s.camera,target)
    s.render.filepath=str((dest/(name+'.png')).resolve())
    bpy.ops.render.render(write_still=True)
