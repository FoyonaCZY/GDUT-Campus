"""Derive outdoor placements directly from the exported campus, in metres.

Use the final CAD-aligned geometry as the surface authority. The integer grid
is a conservative placement mask only. Curbs and drains are fitted to source
triangle boundaries, never traced back from an overhead image.
"""
from collections import defaultdict
import json
import math
from pathlib import Path
import random
import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import shapely as sh

ART=Path('Unreal/GDUTWalk/SourceArt')
OUT=Path('.work/outdoor.json')
SCALE=4
W,H=9216,6656
SHIFT=(W//2,H//2)
LAWN,SOIL,PATH,ROAD,FOOT,BIKE,SEALED,PLAZA=range(1,9)

class Ground:
    def __init__(self):
        meta=json.loads((ART/'placements.json').read_bytes())
        self.catalog=meta['meshes']
        self.sha=meta['sha256']
        self.materials=[m['title']for m in json.loads((ART/'materials.json').read_bytes())]
        self.stream=(ART/'Library.glb').open('rb')
        self.stream.seek(12)
        n=struct.unpack('<I',self.stream.read(4))[0]
        self.stream.seek(20)
        self.doc=json.loads(self.stream.read(n))
        self.start=28+n
        self.image=Image.new('L',(W,H),0)
        self.draw=ImageDraw.Draw(self.image)
        self.by_name={r['name']:r for r in self.catalog}
        self.poses=defaultdict(list)
        self.native={}
        self.hidden=[]
        self.stats={}
        self.rand=random.Random(603891)
        self.curb_edges=[]

    def attr(self,k):
        a=self.doc['accessors'][k]
        v=self.doc['bufferViews'][a['bufferView']]
        assert not v.get('byteStride')
        self.stream.seek(self.start+a.get('byteOffset',0)+v.get('byteOffset',0))
        size={'VEC3':3,'SCALAR':1}[a['type']]
        dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        return np.fromfile(self.stream,dtype=dtype,count=a['count']*size).reshape(-1,size)

    def parts(self,r):
        for p in self.doc['meshes'][r['id']]['primitives']:
            v=self.attr(p['attributes']['POSITION'])+np.array(r['placements'][0][1])
            ix=self.attr(p['indices']).reshape(-1,3)
            yield self.materials[p['material']],v[ix][:,:,[0,2,1]]

    def mark(self,tri,val,lower=.005):
        if not len(tri):return
        xy=tri[:,:,:2]
        d=xy[:,1:,:]-xy[:,0:1,:]
        mask=np.abs(d[:,0,0]*d[:,1,1]-d[:,0,1]*d[:,1,0])>lower
        p=np.rint(xy[mask]*SCALE+SHIFT).astype('i4').reshape(-1,6)
        for coords in p.tolist():self.draw.polygon(coords,fill=val)

    def surface(self,x,y):
        i,j=round(x*SCALE)+SHIFT[0],round(y*SCALE)+SHIFT[1]
        return self.field[j,i] if 0<=i<W and 0<=j<H else 0

    def paint(self):
        # Natural surfaces, cut roads and compound exclusions in order.
        for name in ('校区地块','湖西与公园缓坡'):
            for mat,p in self.parts(self.by_name[name]):
                if mat!='草坪与落叶':continue
                h=p[:,:,2]
                self.mark(p[np.abs(h).max(1)<.001],SOIL)
                self.mark(p[np.abs(h-.021).max(1)<.004],LAWN)
                self.mark(p[h.max(1)>.026],SEALED)
        for mat,p in self.parts(self.by_name['校园道路与人行道']):
            if mat=='校园沥青':self.mark(p,ROAD)
            if mat=='混凝土人行砖':
                deck=p[np.abs(p[:,:,2]-.124).max(1)<.001]
                self.mark(deck,FOOT)
                self.mark(p[np.abs(p[:,:,2]-.088).max(1)<.001],PATH)
                self.curb_edges=edges(deck)
            if mat=='细粒沥青':self.blue=p
        self.mark(self.blue,BIKE)
        src=self.by_name['校园道路与人行道']
        for prim in self.doc['meshes'][src['id']]['primitives']:
            if self.materials[prim['material']]!='立面与构件':continue
            xyz=self.attr(prim['attributes']['POSITION'])+src['placements'][0][1]
            grooves=xyz[np.abs(xyz[:,1]-.116)<.00012]
            if len(grooves)%16:raise ValueError('Unexpected inspection cover layout')
            for group in grooves.reshape(-1,16,3):
                if np.ptp(group[:,0])>.345 or np.ptp(group[:,2])>.303:continue
                x,_,y=group.mean(0)
                self.add('Manhole',x,y,.088,math.sin(x*y)*2.414)
        # Never install shrubs under a court, inside a building, on an
        # elevated slab, on a bike rack or across a sheltered walk.
        for r in self.catalog:
            layer=r['layer'][:2]
            if r['name'] in ('校园道路与人行道','校区地块','湖西与公园缓坡'):continue
            if layer not in ('00','01','02','03','04','05','06','07','08','13','14','16','21'):continue
            if len(r['placements'])!=1:continue
            for mat,p in self.parts(r):
                h=p[:,:,2]
                q=p[(h.min(1)<3.28)&(h.max(1)>-.94)]
                self.mark(q,PLAZA if mat in ('花岗岩铺地','混凝土人行砖','西苑红砖','深灰步道砖') else SEALED,.014)
        for item in json.loads(Path('data/areas.json').read_bytes())['buildings']:
            geo=sh.geometry.shape(item['geometry'])
            for part in sh.get_parts(geo):
                if part.geom_type=='Polygon':
                    q=np.rint(np.asarray(part.exterior.coords)*SCALE+SHIFT).astype('i4')
                    self.draw.polygon(q.ravel().tolist(),fill=SEALED)
        # Water and grass-only sports enclosures have no kerbs through them.
        for r in self.catalog:
            if not r['layer'].startswith('07 '):continue
            for _,p in self.parts(r):self.mark(p[p[:,:,2].max(1)<1.7],SEALED)
        self.field=np.asarray(self.image)
        self.stats['valid_ground_m2']=int(((self.field==LAWN)|(self.field==SOIL)).sum()/SCALE**2)
        self.stats['walk_boundary_edges']=len(self.curb_edges)

    def add(self,label,x,y,h,angle=0,s=1,w=None,v=None):
        pose=[round(float(x),4),round(float(y),4),round(float(h),4),round(math.degrees(angle),4)]
        if w is not None or v is not None or s!=1:
            pose.extend(round(float(n),5)for n in (s,w if w is not None else s,v if v is not None else s))
        self.poses[label].append(pose)

    def replace_trees(self):
        rnd=self.rand
        for i,name in enumerate(('大冠乔木','小叶乔木','斜干乔木')):
            for kind,part in [('Trunk','干枝'),('Crown','树冠')]:
                self.native[kind+str(i)]=self.by_name[name+' · '+part]['id']
        self.native.update(Meadow=self.by_name['草坪 · 混生叶丛']['id'],
                          Tuft=self.by_name['路边 · 低灌木']['id'],
                          GreenA=self.by_name['绿篱 · 0']['id'],GreenB=self.by_name['绿篱 · 2']['id'])
        trunks=[]
        for r in self.catalog:
            m=r['name']
            if not (m.startswith('乔木原型') or m.endswith(' · 干枝') or m.startswith('棕榈原型')):continue
            swap=m.startswith('乔木原型') and int(m[4:])<8
            if swap:self.hidden.append(r['id'])
            for label,(x,h,y),q,(s,z,_) in r['placements']:
                theta=-2*math.atan2(q[1],q[3])
                if swap:
                    assert label=='常绿乔木'
                    urban=self.surface(x,y)in (FOOT,PLAZA,PATH,ROAD,BIKE)
                    species=rnd.choices([0,1,2],[49,44,7] if urban else [31,44,25])[0]
                    sx=s*[1.03,1.23,1.34][species]*rnd.uniform(.9,1.085)
                    sy=sx*rnd.uniform(.857,1.128)
                    sz=z*[.931,1.068,1.366][species]*rnd.uniform(.897,1.093)
                    for key in ('Trunk','Crown'):self.add(key+str(species),x,y,h,theta,sx,sy,sz)
                trunks.append((x,y,h,theta,s))
        self.stats['substituted_trees']=sum(len(self.poses['Trunk'+str(i)])for i in range(3))
        self.tree_pits(trunks)

    def tree_pits(self,trees):
        rnd=self.rand
        for x,y,z,a,s in trees:
            if z<-.02 or z>.25 or s<.39 or special(x,y):continue
            if not (-1025<x<863 and -657<y<674):continue
            g=self.surface(x,y)
            R=min(1.04,max(.713,s*.92))
            samples=[self.surface(x+R*math.cos(i*.524),y+R*math.sin(i*.524)) for i in range(12)]
            if g in (PATH,FOOT,PLAZA) and samples.count(g)>=11:
                h={PATH:.088,FOOT:.124,PLAZA:z}[g]
                if g==PLAZA and (x<259 or x>353 or y<102 or y>183):continue
                if g==PLAZA:h=.18
                self.add('TreeGrill',x,y,h+.002,a,R,R,1.)
            elif g in (LAWN,SOIL) and all(v in (LAWN,SOIL)for v in samples):
                h=.021 if g==LAWN else 0.
                if rnd.random()<.624:
                    self.add('RootBed',x,y,h, a,R,R,1.)
                if s<.875 and rnd.random()<.23:
                    wide=1.53
                    if all(self.surface(x+wide*math.cos(i*1.047),y+wide*math.sin(i*1.047)) in (LAWN,SOIL) for i in range(6)):
                        self.add('TreeSupport',x,y,h,a,s*1.15,s*1.15,.82+.254*s)

    def borders(self):
        rnd=self.rand
        road={ROAD,BIKE}
        for a,b in self.curb_edges:
            x,y=a;dx=b[0]-x;dy=b[1]-y
            dist=math.hypot(dx,dy)
            if dist<.282:continue
            dx/=dist;dy/=dist
            angle=math.atan2(dy,dx)
            def point(t,u):return x+dx*t+dy*u,y+dy*t-dx*u
            # A tesselated street corner uses the CAD tangents. Drop any
            # span that would cross a lane, driveway, plaza or approach.
            n=max(1,round(dist/3.912))
            step=dist/n
            for j in range(n):
                x1,y1=point((j+.5)*step,0.)
                if special(x1,y1):continue
                points=[(j+t)*step for t in (.18,.5,.82)]
                sides=[self.surface(*point(t,-.365))for t in points]
                fronts=[self.surface(*point(t,.384))for t in points]
                if sides.count(FOOT)<2:continue
                paved=all(v in road for v in fronts)
                lawn=all(v in (LAWN,SOIL)for v in fronts)
                if not (paved or lawn):continue
                if paved:
                    typ='CurbBlue' if BIKE in fronts else 'CurbLane'
                    self.add(typ,x1,y1,.124,angle,step,1,1)
                    if step>2.9 and rnd.random()<.119 and BIKE not in fronts:
                        self.add('Intake',*point((j+.55)*step,.224),.066,angle)
                    if step>2.71 and rnd.random()<.125:
                        self.add('DryLeaves',*point((j+.325)*step,.128),.083 if BIKE in fronts else .066,angle)
                else:
                    self.add('CurbGarden',x1,y1,.124,angle,step,1,1)
                    if step>=2.71:
                        self.add('WildEdge',*point((j+.5)*step,.173),.022 if LAWN in fronts else .001,angle,step,1,rnd.uniform(.72,1.4))
                if step>3.17 and self.surface(*point((j+.5)*step,-1.18))==FOOT:
                    self.add('Paving',*point((j+.5)*step,-.677),.125,angle,step,1,1)

    def gardens(self):
        rnd=self.rand
        # Test the lawn under each patch with a margin for its largest leaf.
        raw=(self.field==SOIL)|(self.field==LAWN)
        field=Image.fromarray(raw.astype('uint8'))
        narrow=np.asarray(field.filter(ImageFilter.MinFilter(5)))>0
        broad=np.asarray(field.filter(ImageFilter.MinFilter(11)))>0
        eligible=narrow&~np.asarray(field.filter(ImageFilter.MinFilter(17))).astype(bool)
        def locate(j,i):
            return (i-SHIFT[0])/SCALE,(j-SHIFT[1])/SCALE
        # Spatial stratification avoids both bare streets and overdraw.
        for mask,grid,typ in [(eligible,11,0),(broad,20,1)]:
            rr,cc=np.nonzero(mask[::3,::3])
            pts=np.arange(len(rr))
            np.random.default_rng(4578+typ).shuffle(pts)
            used=set()
            for key in pts:
                i,j=int(cc[key])*3,int(rr[key])*3
                cell=(i//grid,j//grid)
                if cell in used:continue
                used.add(cell)
                x,y=locate(j,i)
                if special(x,y):continue
                h=.021 if self.field[j,i]==LAWN else 0.
                angle=rnd.random()*math.tau
                size=rnd.uniform(.624,1.083)
                if not typ:
                    self.add('Meadow',x,y,h,angle,size,size,size*rnd.uniform(.412,.762))
                    if rnd.random()<.32:
                        self.add('Tuft',x+.168*math.cos(angle),y+.168*math.sin(angle),h,angle+.673,size*1.21)
                    if broad[j,i] and rnd.random()<.184:
                        self.add('GreenB' if rnd.random()<.57 else 'GreenA',x,y,h-.012,angle,size*.72)
                else:
                    if rnd.random()<.122:
                        self.add('GreenB',x+.355,y,h-.007,angle,rnd.uniform(.53,1.28))
        # Four metre turf cells. Every pixel including the half-metre
        # exclusion margin has to be clear of streets, water and buildings.
        # Use a single even grid with no unintentional rows of weeds.
        safe=narrow.reshape(H//16,16,W//16,16).all((1,3))
        for j,i in zip(*np.nonzero(safe)):
            u,v=int(i*16+8),int(j*16+8)
            x,y=locate(v,u)
            if special(x,y):continue
            h=.019 if self.field[v,u]==LAWN else .001
            self.add('SwardA' if rnd.random()<.517 else 'SwardB',x,y,h,
                     rnd.randrange(4)*math.pi/2,1.,1.,rnd.uniform(.64,1.17))
        self.stats['curb_m']=round(sum(r[4] for k,v in self.poses.items()if k.startswith('Curb')for r in v),2)

    def faculty(self):
        # These extents and platform levels match academic.faculties.
        # Keep the cast outer frames out of the recessed window openings.
        data=json.loads(Path('data/areas.json').read_bytes())['buildings']
        for bid,n in [(28,7),(31,7),(37,7),(46,7),(32,6),(42,6),(43,7),(44,7),(29,7)]:
            g=sh.geometry.shape(data[bid]['geometry'])
            if bid in [29,32]:g=g.intersection(sh.box(610,408 if bid==29 else 328,774,470))
            x,y,X,Y=g.bounds;h=n*4.12
            for u,direction in [(x-1,math.pi),(X+1,0.)]:
                for v in np.linspace(Y-37,Y-2.6,5):
                    self.add('LabFoot',u,v,.108,direction)
                    for level in range(1,n+1):self.add('LabKnuckle',u,v,level*4.12,direction)
                for level in range(1,n):
                    for v in (Y-34,Y-6.1):
                        self.add('CeramicReveal',u,v,level*4.12+.1,direction)
            for sy,theta in [(Y-40,-math.pi/2),(Y+.6,math.pi/2)]:
                for cx in np.linspace(x+12,X-12,5):
                    for k in range(1,n):self.add('SunTrace',cx,sy,4.12*k,theta)
            for cx in (x+19,(x+X)*.5,X-18):
                self.add('PlantHouse',cx,Y-27,h+2.55)
                for j in range(4):self.add('FanOutlet',cx-4.5+j*3,Y-7.5,h+2.55)
        for y in [96,189,225,340]:self.add('SpeedTable',359.6,y,.061)

    def lake(self):
        # Reuse the same shoreline and breaks at the bridge decks as the
        # primary model. Face local +Y away from the water where possible.
        import sys
        sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'source'))
        from waterfront import lake,lakewalk_mask,footbridges,path,union,waterside,offset,perp,Point
        shore=lake.exterior
        near=waterside()[0]
        cross=union([path([a,b],5.35)for a,b in footbridges])
        rnd=self.rand
        for j in range(math.ceil(shore.length/2.01)):
            d=2.01*j
            s=shore.interpolate(d)
            if not lakewalk_mask.contains(s) or cross.distance(s)<2.23:continue
            a=s.coords[0];b=shore.interpolate(d+.56).coords[0]
            n=perp(a,b)
            if lake.contains(Point(offset(a,n,.24))):n=(-n[0],-n[1])
            theta=math.atan2(n[0],-n[1])
            c=offset(a,n,.216)
            # Position individual curb blocks on the coping; skip sharp turns.
            h=shore.interpolate(max(0,d-1))
            e=shore.interpolate(min(shore.length,d+1))
            if near.covers(Point(c)) and h.distance(e)>1.987:
                self.add('QuayStone',*c,.221,theta)
            loc=offset(a,n,3.60)
            if j%11==6 and j%9!=4 and 168<loc[1]<372 and not 285<loc[1]<299 and near.covers(Point(loc)) and cross.distance(Point(loc))>2.82:
                self.add('QuayBench',*loc,.189,theta)
            water=offset(a,n,-.672)
            if lake.covers(Point(water)) and .22+.25*math.sin(j*.17)>rnd.random():
                self.add('Reed',*water,-.756,theta+math.pi*rnd.random(),rnd.uniform(.716,1.214))
            if j%9==4 and near.contains(Point(offset(a,n,3.76))) and abs(a[0]-265)>5:
                if cross.distance(s)<4.5:continue
                self.add('PoolBloom',*offset(a,n,3.76),.198,theta,1.,1.,.844+rnd.random()*.218)
        self.stats['quay_stones']=len(self.poses['QuayStone'])

    def report(self):
        self.stats['counts']={k:len(v)for k,v in self.poses.items()}
        return dict(sha256=self.sha,hidden=self.hidden,native=self.native,poses=self.poses,stats=self.stats)


def special(x,y):
    # The sunken street, restaurant terrace and sculpted east entrance
    # have their own surveyed levels, garden walls and circulation.
    return ((-683<x<-478 and -418<y<-388) or (169<x<264 and -532<y<-505)
            or (x<-918 and -412<y<-365) or (68<x<124 and -241<y<-188))


def edges(faces):
    grid={}
    for tri in np.round(faces[:,:,:2],4).tolist():
        for j in range(3):
            a,b,c=[tuple(tri[(i+j)%3])for i in range(3)]
            if (b[0]-a[0])*(c[1]-a[1])<(b[1]-a[1])*(c[0]-a[0]):a,b=b,a
            key=tuple(sorted([a,b]))
            grid[key]=None if key in grid else (a,b)
    return [q for q in grid.values()if q]


def main():
    ground=Ground()
    ground.paint()
    ground.replace_trees()
    ground.borders()
    ground.gardens()
    ground.lake()
    ground.faculty()
    result=ground.report()
    ground.stream.close()
    OUT.parent.mkdir(exist_ok=True,parents=True)
    OUT.write_text(json.dumps(result,separators=(',',':')),encoding='utf8')
    print(result['stats'])

if __name__=='__main__':main()
