"""UE editor material construction for GDUT. All constant colours are linear.
Run inside the editor via ImportCampus; importing as a module has no side effects.
"""
import json
import re
from pathlib import Path

import unreal as u

A = u.EditorAssetLibrary
M = u.MaterialEditingLibrary
TOOLS = u.AssetToolsHelpers.get_asset_tools()
BASE = '/Game/GDUT/Surfaces'
TEX = BASE+'/Textures'
NAMES = {0:'Curtain',1:'Frame',3:'Guardrail',4:'LibraryScreen',5:'Glass',6:'Aluminium',
         7:'Granite',8:'Roof',11:'Pavers',12:'Classroom',14:'StoneColumn',15:'Hedge',
         16:'Canopy',17:'Boulder',29:'Dormitory',30:'Condenser',65:'Concrete',66:'Track',
         67:'Pitch',68:'Net',69:'Pool',71:'Asphalt',72:'RetainingWall',73:'Turf',
         74:'Lake',85:'Trunk',86:'Foliage',87:'Palm'}

# Material identifiers are semantic. New assets and signage can change glTF ordering.
KINDS={
  "玻璃幕墙": 0,
  "立面与构件": 1,
  "广场花岗岩": 2,
  "金属横栏": 3,
  "图书馆穿孔遮阳屏": 4,
  "幕墙玻璃": 5,
  "金属格栅": 6,
  "花岗岩铺地": 7,
  "屋面板": 8,
  "步道砖": 10,
  "混凝土人行砖": 11,
  "教室窗": 12,
  "浅石材挂板": 13,
  "柱廊饰面": 14,
  "灌木": 15,
  "张拉膜与旗帜": 16,
  "天然花岗石": 17,
  "宿舍窗及空调机": 29,
  "室外机百叶": 30,
  "混凝土": 65,
  "细粒沥青": 66,
  "草地": 67,
  "球场围网": 68,
  "泳池": 69,
  "校园沥青": 71,
  "清水混凝土": 72,
  "草坪与落叶": 73,
  "湖水": 74,
  "朴树树皮": 85,
  "小叶榕枝叶": 86,
  "树冠": 87,
  "大学城校区导览": 106
}

# Semantic overrides on the level, independent of glTF material ordering.
# Values are linear gains for day, dusk and night respectively.
GLOW={
    '图书馆穿孔遮阳屏':('LibraryScreen',0.,.133,.966),
    '图书馆内窗':('Stacks',0.,.19,1.021),
    '图书馆采光顶':('Laylight',2.18,1.29,.84),
    '馆内灯带':('HallLight',2.34,2.62,2.96),
    '门厅暖光':('Reception',2.34,2.69,3.20),
    '橱窗灯箱':('MenuBox',.03,.46,1.11),
    '展示柜玻璃':('DisplayRack',.021,.232,.563),
    '西区廊灯':('GalleryLight',.019,1.29,2.342),
    '西区暖光':('Amber',.014,1.42,2.53),
    '庭院灯罩':('Garden',.032,2.17,4.34),
    '西三落地窗':('Canteen',0.,.222,.339),
    '玻璃幕墙':('GlazedWall',0.,.237,.649),
    '教室窗':('Classroom',0.,.391,.913),
    '宿舍窗及空调机':('Dormitory',0.,.329,.812)
}
# Each ground shader keeps its own UV0 maps; the evening field is on UV1.
for i,title in enumerate(('混凝土人行砖','花岗岩铺地','草地','广场花岗岩','草坪与落叶','混凝土',
                          '细粒沥青','校园沥青','深灰步道砖','步道砖')):
    GLOW[title]=('PathBounce%02d'%i,0.,.152,.386)
street=json.loads((Path(__file__).resolve().parents[3]/'source'/'west_street.json').read_bytes())
for i,(title,(_,dusk,night)) in enumerate(street['shades'].items()):
    GLOW[title]=('FrontLit%d'%i,.041,dusk,night)
for i,title in enumerate(street['whiteSigns']+street['redSigns']):
    GLOW[title]=('ShopSign%d'%i,.04,.791,1.623 if title in street['whiteSigns'] else 1.21)

def get_or_create(name, typ, factory):
    path=BASE+'/'+name
    if A.does_asset_exist(path):
        return A.load_asset(path)
    obj=TOOLS.create_asset(name,BASE,typ,factory())
    if not obj:
        raise RuntimeError('Cannot create '+path)
    return obj

def texture_set(root, rows):
    # Try the glTF texture objects first. Interchange may derive different
    # names depending on its version. In that case use the exact image bytes
    # archived in SourceArt instead of substituting missing texture data.
    found={}
    for directory in ['/Game/GDUT/Library',TEX]:
        if not A.does_directory_exist(directory):continue
        for p in A.list_assets(directory,recursive=True,include_folder=False):
            place=re.search(r'CampusTex_(\d+)|Lake_Ripple_N',p)
            if not place:continue
            obj=A.load_asset(p)
            if isinstance(obj,u.Texture2D):
                found[int(place.group(1)) if place.group(1) else 'lake']=obj
    pending={}
    inventory=root/'texture-files.json'
    if inventory.is_file():
        files=[root/'Textures'/name for name in json.loads(inventory.read_bytes())]
    else:files=sorted((root/'Textures').iterdir())
    for file in files:
        m=re.match(r'CampusTex_(\d+)|Lake_Ripple_N',file.name)
        if not m:continue
        key=int(m.group(1)) if m.group(1) else 'lake'
        if key in found:continue
        task=u.AssetImportTask()
        task.set_editor_property('filename',str(file))
        task.set_editor_property('destination_path',TEX)
        task.set_editor_property('automated',True)
        task.set_editor_property('save',True)
        pending[key]=task
    if pending:
        TOOLS.import_asset_tasks(list(pending.values()))
        for key,task in pending.items():
            found[key]=next(t for t in task.get_objects() if isinstance(t,u.Texture2D))
    normals={r['normal'] for r in rows if r['normal'] is not None}|{'lake'}
    masks={r['orm'] for r in rows if r['orm'] is not None}
    masks.update(r['contact'] for r in rows if r.get('contact') is not None)
    for key,obj in found.items():
        kind=u.TextureCompressionSettings
        if key in normals or key in masks:
            obj.set_editor_property('compression_settings',kind.TC_NORMALMAP if key in normals else kind.TC_MASKS)
            obj.set_editor_property('srgb',False)
            if key in normals and key!='lake':
                # Input tangent normals use the glTF convention.
                obj.set_editor_property('flip_green_channel',True)
        else:
            obj.set_editor_property('srgb',True)
        A.save_loaded_asset(obj,True)
    return found

class Surface:
    def __init__(self, name, both=False, masked=False):
        self.m=get_or_create('M_'+name,u.Material,u.MaterialFactoryNew)
        M.delete_all_material_expressions(self.m)
        self.m.set_editor_property('two_sided',both)
        self.m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED if masked else u.BlendMode.BLEND_OPAQUE)
        if masked:self.m.set_editor_property('opacity_mask_clip_value',.31)
        self.m.set_editor_property('use_material_attributes',False)
        self.cursor=0

    def make(self,kind,**attrs):
        self.cursor+=1
        node=M.create_material_expression(self.m,getattr(u,'MaterialExpression'+kind),-900,220*self.cursor)
        if not node:raise RuntimeError('Unsupported expression '+kind)
        for k,v in attrs.items():node.set_editor_property(k,v)
        return node

    def scalar(self,key,v):
        return self.make('ScalarParameter',parameter_name=key,default_value=float(v))

    def sample(self,key,t,mode='COLOR'):
        sampler=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+mode)
        return self.make('TextureSampleParameter2D',texture=t,sampler_type=sampler,parameter_name=key)

    def pipe(self,src,dst,label,out=''):
        if not M.connect_material_expressions(src,out,dst,label):
            raise RuntimeError('Connection '+out+' -> '+label+' failed at '+self.m.get_name())

    def link(self,src,slot,out=''):
        if not M.connect_material_property(src,out,getattr(u.MaterialProperty,'MP_'+slot)):
            raise RuntimeError('Material property '+slot+' not connected on '+self.m.get_name())

    def op(self,kind,a,b):
        node=self.make(kind)
        self.pipe(a,node,'A')
        self.pipe(b,node,'B')
        return node

    def times(self,a,b):return self.op('Multiply',a,b)

    def flow(self,tex,scale,sx,sy):
        coords=self.make('TextureCoordinate',u_tiling=scale,v_tiling=scale)
        pan=self.make('Panner',speed_x=sx,speed_y=sy)
        self.pipe(coords,pan,'Coordinate')
        self.pipe(pan,tex,'UVs')
        return tex

    def save(self):
        M.layout_material_expressions(self.m)
        M.recompile_material(self.m)
        if not A.save_loaded_asset(self.m,False):
            raise RuntimeError('Save failed: '+self.m.get_name())
        return self.m

def inset(s,style,base):
    # A camera-dependent interior within the existing atlas masks. One
    # inexpensive analytic intersection per close glass pixel, no scene
    # capture, full-screen pass or additional texture residency.
    script=Path(__file__).resolve().parents[3]/'source'/'window_depth.hlsl'
    sources={'BayUV':s.make('TextureCoordinate'),
             'Viewer':s.make('CameraVectorWS'),'PaneNormal':s.make('PixelNormalWS'),
             'Tint':base,'Style':s.make('Constant',r=float(style)),
             'Metres':s.times(s.make('PixelDepth'),s.make('Constant',r=.01))}
    ports=[]
    for name in sources:
        port=u.CustomInput()
        port.set_editor_property('input_name',name)
        ports.append(port)
    node=s.make('Custom',code=script.read_text(encoding='utf8'),inputs=ports,
                output_type=u.CustomMaterialOutputType.CMOT_FLOAT4)
    for name,v in sources.items():s.pipe(v,node,name)
    diffuse=s.make('ComponentMask',r=True,g=True,b=True,a=False)
    transmission=s.make('ComponentMask',r=False,g=False,b=False,a=True)
    for ch in [diffuse,transmission]:s.pipe(node,ch,'')
    return diffuse,transmission

def build_master(row,textures,style,by_title,rooms=False):
    key=KINDS.get(row['title'],-1)
    surf=Surface(style,row['two_sided'],row['mask'])
    if row.get('opacity') is not None:
        surf.m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
        surf.m.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE)
        opacity=surf.scalar('GlazingOpacity',row['opacity'])
        if row['title']=='沿街清玻璃':
            edge=surf.make('Fresnel',exponent=3.4,base_reflect_fraction=.03)
            opacity=surf.op('Add',opacity,surf.times(edge,surf.scalar('EdgeReflection',.49)))
            surf.link(surf.scalar('GlassSpecular',.73),'SPECULAR')
        surf.link(opacity,'OPACITY')
    base=surf.make('VertexColor')
    sample=None
    if row['albedo'] is not None:
        sample=surf.sample('Albedo',textures[row['albedo']])
        base=surf.times(sample,base)
    # Compensate for the photographed albedos on facades in the shaded galleries.
    gain={7:1.84,11:1.48,14:1.9,17:1.17,67:.86,73:1.07,86:.83}.get(key,1.)
    rough={0:.22,4:.184,5:.15,12:.41,29:.58,74:.112,69:.18}.get(key,row['roughness'])
    metal={0:.28,4:.48,5:.39,6:.48,74:.105,69:.13}.get(key,row['metal'])
    if row['mask'] and sample is not None:
        surf.link(sample,'OPACITY_MASK','A')
    if row.get('contact') is not None:
        detail=surf.sample('GroundLight',textures[row['contact']],'MASKS')
        uv=surf.make('TextureCoordinate',coordinate_index=1)
        surf.pipe(uv,detail,'UVs')
        # The same occlusion field modulates daylight across client renderers.
        base=surf.times(base,surf.op('Add',surf.scalar('Bounce',.19),surf.times(detail,surf.scalar('Occlusion',.81))))
    if key in (1,7,11,13,14,71,73):
        # Slow changes of aggregate and weathering should not repeat with
        # every brick. Sample an independent scan at a much larger scale.
        detail=surf.sample('Weathering',textures[by_title['清水混凝土']['albedo']])
        coords=surf.make('TextureCoordinate')
        surf.pipe(surf.times(coords,surf.scalar('WeatheringScale',.273 if key==1 else .193)),detail,'UVs')
        lightness=surf.op('Add',surf.scalar('WeatheringFloor',.902 if key==1 else .858),
                          surf.times(detail,surf.scalar('WeatheringVariation',.766 if key==1 else .983)))
        base=surf.times(base,lightness)
    if key in (1,13,14):
        # Broad rain bands cut across the fine aggregate in the facade UVs.
        stains=surf.sample('Runoff',textures[by_title['清水混凝土']['albedo']])
        band=surf.make('TextureCoordinate',u_tiling=.714,v_tiling=.061)
        surf.pipe(band,stains,'UVs')
        base=surf.times(base,surf.op('Add',surf.scalar('RenderBase',.862),surf.times(stains,surf.scalar('RunoffGain',1.08))))
    if key==74:
        # Absorption is stronger in the green and blue channels of the imported
        # cyan albedo. Let Lumen and the sky determine the reflected hue.
        pigment=surf.make('Constant3Vector',constant=u.LinearColor(.55,.213,.158,1.))
        base=surf.times(base,pigment)
    if key in (69,74):
        n1=surf.flow(surf.sample('RipplesA',textures['lake'],'NORMAL'),1.03,.018,.009)
        n2=surf.flow(surf.sample('RipplesB',textures['lake'],'NORMAL'),1.86,-.008,.011)
        total=surf.make('Normalize')
        surf.pipe(surf.op('Add',n1,n2),total,'')
        surf.link(total,'NORMAL')
        surf.link(surf.scalar('Specular',.71),'SPECULAR')
    if row['normal'] is not None:
        normal=surf.sample('NormalMap',textures[row['normal']],'NORMAL')
        # Only the tangent-plane components need scaling.
        strength={0:.267,7:.56,11:.582,12:.444,14:.416,17:.86,29:.38,71:.651,73:.738,85:.864}.get(key,.491)
        if row['title'].startswith('实景木质_'):strength=.853
        scale=surf.make('Constant3Vector',constant=u.LinearColor(strength,strength,1.,1.))
        surf.link(surf.times(normal,scale),'NORMAL')
    if key==1:
        # Non-textured structural members have dedicated real-scale UVs.
        scan=surf.sample('ConcreteNormal',textures[by_title['柱廊饰面']['normal']],'NORMAL')
        soft=surf.make('Constant3Vector',constant=u.LinearColor(.323,.323,1.,1.))
        surf.link(surf.times(scan,soft),'NORMAL')
        plaster=surf.sample('FineAggregate',textures[by_title['柱廊饰面']['albedo']])
        weight=surf.make('Constant3Vector',constant=u.LinearColor(.70,.70,.70,1))
        variation=surf.times(plaster,surf.scalar('AggregateGain',1.267))
        base=surf.times(base,surf.op('Add',weight,variation))
    if row['title'].startswith('实景木质_'):gain=.947
    if row['title'].startswith('实景枝叶_'):gain=1.217
    if key==86 or row['title']=='紫风铃花序' or row['title'].startswith('实景枝叶_'):
        surveyed=row['title'].startswith('实景枝叶_')
        surf.m.set_editor_property('opacity_mask_clip_value',.378 if surveyed else .494)
        try:
            surf.m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
            surf.link(surf.times(base,surf.scalar('Translucency',.445 if surveyed else .318)),'SUBSURFACE_COLOR')
        except Exception:
            # The masked diffuse shader is usable on non-foliage shading paths.
            surf.m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_DEFAULT_LIT)
    if row['orm'] is not None:
        orm=surf.sample('ORM',textures[row['orm']],'MASKS')
        surf.link(orm,'AMBIENT_OCCLUSION','R')
        if key in (0,4,12,29):
            gloss=surf.make('Multiply')
            surf.pipe(orm,gloss,'A','G')
            surf.pipe(surf.scalar('PaneRoughness',.76 if key!=29 else .88),gloss,'B')
            surf.link(surf.op('Add',gloss,surf.scalar('ReflectionFloor',.041)),'ROUGHNESS')
            edge=surf.make('Fresnel',exponent=3.2,base_reflect_fraction=.03)
            sky=surf.make('Constant3Vector',constant=u.LinearColor(.052,.076,.098,1.))
            base=surf.op('Add',base,surf.times(sky,edge))
        elif key in (7,11,71):
            grain=surf.make('Multiply')
            surf.pipe(orm,grain,'A','G')
            surf.pipe(surf.scalar('FinishRoughness',.914 if key==71 else .819),grain,'B')
            surf.link(grain,'ROUGHNESS')
        else:surf.link(orm,'ROUGHNESS','G')
    else:surf.link(surf.scalar('Roughness',rough),'ROUGHNESS')
    transmission=None
    if rooms and key in (0,12,29):
        base,transmission=inset(surf,{0:0,12:1,29:2}[key],base)
    surf.link(surf.times(base,surf.scalar('AlbedoScale',gain)),'BASE_COLOR')
    if row['orm'] is not None and key in (0,4,12,29):
        surf.link(orm,'METALLIC','B')
    else:surf.link(surf.scalar('Metalness',metal),'METALLIC')
    if row['title'] in GLOW:
        source=surf.sample('NightMask',textures[row['light']]) if row.get('light') is not None else base
        if row.get('ground_radiance'):
            surf.pipe(surf.make('TextureCoordinate',coordinate_index=1),source,'UVs')
            source=surf.times(base,source)
        if transmission is not None:
            source=surf.times(source,transmission)
        power=surf.scalar('WindowGlow',GLOW[row['title']][1])
        surf.link(surf.times(source,power),'EMISSIVE_COLOR')
    return surf.save()

def create(root,logger):
    # Independent vertex material for moving parts. Alpha carries roughness.
    ride=Surface('Cycle',True)
    paint=ride.make('VertexColor')
    ride.link(paint,'BASE_COLOR')
    ride.link(paint,'ROUGHNESS','A')
    ride.link(ride.scalar('Metallic',.105),'METALLIC')
    ride.save()
    rows=json.loads((root/'materials.json').read_text(encoding='utf8'))
    textures=texture_set(root,rows)
    by_title={r['title']:r for r in rows}
    output={}
    masters={}
    failures=[]
    for rec in rows:
        k=rec['id']
        if rec['title'] in GLOW:style=GLOW[rec['title']][0]
        elif rec['mask'] and not rec['two_sided']:style='Lettering'
        else:style=NAMES.get(KINDS.get(rec['title'],-1),'Tile_%03d'%k)
        try:
            if style not in masters:masters[style]=build_master(rec,textures,style,by_title)
            if style=='Lettering':
                instance=get_or_create('MI_Label_%03d'%k,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew)
                M.set_material_instance_parent(instance,masters[style])
                if not M.set_material_instance_texture_parameter_value(instance,'Albedo',textures[rec['albedo']]):
                    raise RuntimeError('Lettering texture parameter could not be updated')
                M.update_material_instance(instance)
                A.save_loaded_asset(instance,False)
                output[k]=instance
            else:output[k]=masters[style]
        except Exception as ex:
            failures.append((style,k,str(ex)))
    if failures:
        logger('Retained Interchange materials on '+str(len(failures))+' slots: '+repr(failures[:6]))
    return output

def assign(mesh,record,surfaces):
    # Interchange can reorder slots. Prefer imported names to the source order.
    slots=mesh.get_editor_property('static_materials')
    count=0
    for i,slot in enumerate(slots):
        source=str(slot.get_editor_property('material_slot_name'))
        existing=slot.get_editor_property('material_interface')
        if existing:source+=' '+existing.get_name()
        match=re.search(r'CampusMat_(\d+)',source)
        k=int(match[1]) if match else record['slots'][i] if len(slots)==len(record['slots']) else None
        if k in surfaces:
            # Commit a single edit per mesh. Individual set_material calls
            # rebuild the mesh distance field once for every slot under DX12.
            slot.set_editor_property('material_interface',surfaces[k])
            slots[i]=slot
            count+=1
    if count:
        try:
            mesh.set_editor_property('static_materials',slots)
        except Exception:
            for i,slot in enumerate(slots):
                mesh.set_material(i,slot.get_editor_property('material_interface'))
    return count,len(slots)

def apply_period(actors,period):
    """Store per-level light overrides without mutating shared meshes."""
    if period==0:return 0
    names={'M_'+g[0]:g for g in GLOW.values()}
    active={}
    total=0
    for comp in (component for actor in actors for component in actor.get_components_by_class(u.StaticMeshComponent)):
        mesh=comp.get_editor_property('static_mesh')
        if not mesh or not mesh.get_name().startswith('CampusMesh_'):continue
        for i in range(comp.get_num_materials()):
            master=mesh.get_material(i)
            if not master:continue
            info=names.get(master.get_name())
            if info is None:continue
            key=info[0]
            if key not in active:
                mat=get_or_create('MI_'+('Dusk_' if period==1 else 'Night_')+key,
                                  u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew)
                M.set_material_instance_parent(mat,master)
                if not M.set_material_instance_scalar_parameter_value(mat,'WindowGlow',info[period+1]):
                    raise RuntimeError('Missing WindowGlow on '+key)
                M.update_material_instance(mat)
                if not A.save_loaded_asset(mat,False):raise RuntimeError('Cannot save '+key)
                active[key]=mat
            comp.set_material(i,active[key])
            total+=1
    if not {'LibraryScreen','Stacks','GalleryLight','DisplayRack','MenuBox','Canteen','Reception'}.issubset(active):
        raise RuntimeError('Missing lighting masters: '+str(sorted(active)))
    return total
