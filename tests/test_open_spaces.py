"""Walk-space regression tests on the actual exported triangles.

The design drawing combines buildings, courtyards and some bridges into
one footprint. Sampling the exported roof elevations catches filled voids
even if the glTF and actor inventories are otherwise completely valid.
"""
import json
from pathlib import Path
import struct
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]

def structure():
    raw=(ROOT/'model/GDUT.glb').read_bytes()
    count=struct.unpack_from('<I',raw,12)[0]
    graph=json.loads(raw[20:20+count])
    def read(i):
        a=graph['accessors'][i]
        view=graph['bufferViews'][a['bufferView']]
        pos=28+count+view.get('byteOffset',0)+a.get('byteOffset',0)
        w=3 if a['type']=='VEC3' else 1
        dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
        return np.frombuffer(raw,dtype=dtype,count=w*a['count'],offset=pos).reshape(-1,3)
    mesh={}
    for group in graph['nodes']:
        if 'children' not in group or not group['name'].startswith(('01 ','02 ','03 ','04 ','05 ','06 ','07 ','08 ','13 ')):continue
        for i in group['children']:
            obj=graph['nodes'][i]
            if 'rotation' in obj:continue
            origin=np.float32(obj['translation'])
            triangles=[]
            for p in graph['meshes'][obj['mesh']]['primitives']:
                pos=read(p['attributes']['POSITION'])
                triangles.append(pos[read(p['indices'])]+origin)
            pts=np.concatenate(triangles)
            mesh[obj['name']]=(pts,pts.min(1),pts.max(1),pts.min((0,1)),pts.max((0,1)))
    return mesh

def intersections(mesh,x,z,select=None):
    hits=[]
    for name,(points,lo,hi,lower,upper) in mesh.items():
        if select and not select in name:continue
        if lower[0]>x or upper[0]<x or lower[2]>z or upper[2]<z:continue
        cells=points[(lo[:,0]<=x)&(hi[:,0]>=x)&(lo[:,2]<=z)&(hi[:,2]>=z)]
        if not len(cells):continue
        a,b,c=cells.astype(float).transpose(1,0,2)
        u=b-a;v=c-a
        det=u[:,0]*v[:,2]-u[:,2]*v[:,0]
        valid=np.abs(det)>1.e-7
        det[~valid]=1.
        f=((x-a[:,0])*v[:,2]-(z-a[:,2])*v[:,0])/det
        g=(u[:,0]*(z-a[:,2])-u[:,2]*(x-a[:,0]))/det
        within=(f>=-1.e-6)&(g>=-1.e-6)&(f+g<=1.000001)&valid
        values=a[:,1]+f*u[:,1]+g*v[:,1]
        hits.extend((round(float(h),3),name) for h in values[within])
    return sorted(hits)

class OpenSpaces(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (ROOT/'model/GDUT.glb').is_file():
            raise unittest.SkipTest('Build the model before checking sight lines')
        cls.mesh=structure()

    def heights(self,x,z,select=None):
        return [h for h,_ in intersections(self.mesh,x,z,select)]

    def test_teaching_spine_remains_open_to_the_sky(self):
        for x in (218.28,219.24,220.12):
            for z in (1.9,-12.58,-21.62,-31.43,-41.22,-51.28,-62.51,-88.11,-95.32,-103.91):
                with self.subTest(point=(x,z)):
                    hits=intersections(self.mesh,x,z)
                    self.assertTrue(hits)
                    self.assertLess(max(h for h,_ in hits),3.61,hits[-6:])

    def test_lightwell_is_open_at_the_platform_and_railed(self):
        for x in (216.42,219.29,222.29):
            for z in (-8.,-4.76,1.11,3.61):
                hs=self.heights(x,z)
                self.assertTrue(any(-.04<h<.35 for h in hs))
                self.assertFalse(any(2.89<h<3.51 for h in hs),(x,z,hs))
        self.assertTrue(any(4.38<h<4.69 for h in self.heights(219.25,5.02)))

    def test_two_shelters_run_north_south(self):
        for x in (214.297,224.21):
            for z in (2.11,-16.27,-33.35,-49.68):
                heights=self.heights(x,z,'工大创谷')
                self.assertTrue(any(3.30<=h<3.38 for h in heights))
                self.assertTrue(any(6.40<h<7.40 for h in heights))
                self.assertFalse(any(3.48<h<5.55 for h in heights))

    def test_open_teaching_and_engineering_courtyards(self):
        # Ground colour and planting can vary. A storey-height classroom may not
        # replace a garden or the void between a pair of narrow bridges.
        for x,z in [(168.12,-1.92),(168.15,-96.76),(262.,-1.79),(304.5,-1.61),
                    (258.6,-96.91),(310.1,-96.91),(167.03,-45.41),(262.7,-48.55),
                    (467.21,-48.36),(544.28,-48.36),(492.29,-96.3),(484.16,-3.44),
                    (493.13,427.31),(550.12,346.76),(491.6,269.6),(675.16,105.23)]:
            with self.subTest(point=(x,z)):
                hits=intersections(self.mesh,x,z)
                self.assertTrue(all(h<2.2 for h,_ in hits),hits[-6:])
        for x,z in [(173.21,21.22),(167.08,-23.02),(166.441,-73.56),(167.215,-122.1),
                    (256.31,24.8),(260.23,-21.4),(308.04,-77.11),(310.73,-120.3)]:
            self.assertTrue(any(16.3<h<18.3 for h in self.heights(x,z)),(x,z))

    def test_residence_gates_face_the_actual_approaches(self):
        places=json.loads((ROOT/'data/locations.json').read_bytes())
        by_name={v['name']:v for v in places}
        # Two entrances face east. Only one of them turns diagonally towards
        # Guang Gong No. 1 Road, beside East 8 and the dining hall.
        for label,x,z in [('生活西区西门',-1022.64,-406.5),('生活西区北门',-581.39,-596.65),
                          ('生活西区东门',-487.8,-406.5),('生活东区西门',-171.16,-406.5),
                          ('生活东区东门',281.02,-517.64)]:
            with self.subTest(gate=label):
                gate=by_name[label]
                self.assertLess(np.hypot(gate['x']-x,gate['y']-z),.62)
                u,v,h,yaw,_=gate['arrival']
                self.assertTrue(10.<np.hypot(u-x,v-z)<24.)
                angle=np.radians(yaw)
                self.assertLess(abs((x-u)*np.cos(angle)+(z-v)*np.sin(angle)),.16)
                self.assertGreater((x-u)*np.sin(angle)-(z-v)*np.cos(angle),10.)
                self.assertTrue(any(abs(a-.061)<.01 for a in self.heights(x,z,'校园道路与人行道')))
                self.assertTrue(label+' · 入口' in self.mesh)
        self.assertIn('生活东区东北门',by_name['生活东区东门']['alias'].split())
        self.assertTrue(any(a>2.9 for a in self.heights(286.975,-510.032,'生活东区东门 · 入口')))
        self.assertTrue(any(.02<a<.11 for a in self.heights(-1010,-406.5,'环教路与湖畔步桥')))
        self.assertFalse(any(a>1.3 for a in self.heights(386.6,-406.5,'生活东区东门')))

    def test_west_east_gate_sill_roof_and_pedestrian_openings(self):
        gate='生活西区东门 · 入口'
        sill=self.heights(-487.8,-411.56,gate)
        self.assertTrue(any(1.08<h<1.13 for h in sill))
        self.assertFalse(any(1.14<h<2.21 for h in sill))
        self.assertTrue(any(3.39<h<3.5 for h in sill))
        for y in (-408.22,-405.3):
            for x in np.linspace(-494.5,-481.5,30):
                self.assertFalse(any(.24<h<1.88 for h in self.heights(x,y,gate)))
        self.assertTrue(any(1.08<h<1.14 for h in self.heights(-488.,-407.14,gate)))

    def test_northwest_entrance_is_not_a_link_to_west_residences(self):
        # Probe the actual triangles in the removed diagonal and the old
        # straight extension, including sidewalks and cycle ribbons.
        street='校园道路与人行道'
        for x,z in [(-581.4,-277.),(-581.4,-265.),(-578.2,-263.9),(-573.,-258.),
                    (-566.,-249.),(-563.7,-246.1),(-561.2,-242.83),(-597.9,-252.1),(-677.,-231.21)]:
            self.assertEqual(self.heights(x,z,street),[],(x,z))
        for x,z in [(-508.79,-200.02),(-508.5,-158.23),(-515.8,-229.52),
                    (-482.77,-252.1),(-477.94,-331.),(-466.,-406.5),
                    (-488.3,-406.5),(-581.35,-316.1)]:
            self.assertTrue(any(abs(h-.061)<.015 for h in self.heights(x,z,street)),(x,z))
        # There is an internal return path on the south side of the canteen.
        self.assertTrue(any(abs(h-.088)<.01 for h in self.heights(-548.,-286.98,street)))

    def test_fusion_and_coffee_face_each_other_across_the_shared_walk(self):
        places={p['name']:p for p in json.loads((ROOT/'data/locations.json').read_bytes())}
        east=places['融合中心']['arrival']
        west=places['Aurora Coffee']['arrival']
        north=places['创谷北入口']['arrival']
        glass=places['教六玻璃栏杆']['arrival']
        self.assertGreater(east[0]-west[0],25.)
        self.assertTrue(0<east[3]<90 and -120<west[3]<-60)
        self.assertTrue(east[1]>west[1]>glass[1]>north[1])
        for point in [east,west,north,glass]:
            self.assertAlmostEqual(point[2],3.32)
        # Look north from the shop. The lower garden is on the left,
        # the lawn among the blue columns is on the right at walking level.
        for x,z in ((236.41,-73.),(207.19,-77.16),(201.91,-96.02),(214.6,-134.4)):
            floor=self.heights(x,z)
            self.assertTrue(any(abs(h-3.32)<.012 for h in floor),(x,z,floor))
            self.assertFalse(any(3.68<h<5.05 for h in floor),(x,z,floor))
        self.assertLess(max(self.heights(190.16,-94.76)),.42)
        self.assertTrue(any(3.34<h<3.45 for h in self.heights(211.253,-101.24)))

    def test_residence_three_landings_and_upper_walk(self):
        # Sample both real treads and the return path. Check the top landing
        # against the browser collision export, whose usual ceiling is 18.8 m.
        import gzip
        for k in range(6):
            z0=.192 if k==0 else k*3.26+.069
            z1=(k+1)*3.26+.069
            mid=(z0+z1)*.5
            for x,y,h in [(-564.92,-526.686,z0),(-560.41,-528.,mid),
                          (-564.92,-529.296,z1),(-528.84,-524.47,z1)]:
                hs=self.heights(x,y)
                self.assertTrue(any(abs(v-h)<.004 for v in hs),(k,x,y,h,hs))
                self.assertFalse(any(h+.31<v<h+1.84 for v in hs),(k,x,y,h,hs))
            for i in range(10):
                for x,y,start in [(-564.204+(i+.5)*.303,-526.686,z0),
                                  (-561.174-(i+.5)*.303,-529.296,mid)]:
                    h=start+(i+1)*(z1-z0)/20
                    self.assertTrue(any(abs(v-h)<.003 for v in self.heights(x,y)),(k,i,h))
        path=ROOT/'data/Walking.bin.gz'
        mm=np.frombuffer(gzip.decompress(path.read_bytes()),'<i4').reshape(3,-1)
        x,h,y=mm
        top=(h==19629)&(x>=-565590)&(x<=-564140)&(y>-531000)&(y<-525000)
        self.assertGreaterEqual(np.count_nonzero(top),6)

    def test_east_two_radial_stair_and_open_undercroft(self):
        # Independent checks on the exported triangles. Both edges of
        # each fan tread must be at the same level on the wall's radius.
        def point(s,offset):
            angle=-.077-s/39.2
            return (-66.775+(39.2+offset)*np.cos(angle),-349.337+(39.2+offset)*np.sin(angle))
        step=0
        s=0.
        for count in [11,0,10,0,11]:
            for i in range(count or 1):
                length=.31 if count else 1.55
                if count:step+=1
                top=.156+step*(5.29-.156)/32
                for side in [-1.93,1.93]:
                    for f in [.22,.78]:
                        hs=self.heights(*point(s+f*length,side),'东二食堂')
                        self.assertTrue(any(abs(h-top)<.002 for h in hs),(step,f,side,hs))
                        if not count:self.assertTrue(any(abs(h-(top-.265))<.002 for h in hs),hs)
                s+=length
        self.assertAlmostEqual(s,13.02)
        for d in (-1.2,1.2,-3.5,-6.):
            hs=self.heights(*point(14.58,d),'东二食堂')
            self.assertTrue(any(abs(h-5.29)<.002 for h in hs),hs)
            self.assertFalse(any(5.31<h<7.22 for h in hs),hs)
        self.assertFalse(any(.5<h<5 for h in self.heights(-25.19,-356.30,'东二食堂')))
        self.assertFalse(self.heights(-95.,-363.,'东二食堂'))

    def test_dining_room_and_market_landing(self):
        for x in np.linspace(-31.81,-50.02,21):
            for y in (-346.26,-345.54,-344.82):
                hs=self.heights(x,y,'东二')
                self.assertIn(.622,hs)
                self.assertFalse(any(.668<h<2.55 for h in hs),hs)
        self.assertIn(1.527,self.heights(-50.89,-345.54,'东二'))
        for x in (122.16,124.59):
            hs=self.heights(x,-520.06,'东区服务中心')
            self.assertTrue(any(abs(q-2.33)<.003 for q in hs),hs)
            self.assertFalse(any(3.96<h<4.7 for h in hs),hs)
        self.assertIn(4.5,self.heights(123.36,-514.554,'东区服务中心'))

    def test_gallery_undersides_below_each_deck(self):
        for name,x,y in [('东区1栋',324.84,-344.57),('西区5栋',-648.7,-343.91)]:
            hs=self.heights(x,y,name)
            for j in range(1,7):
                self.assertTrue(any(abs(h-(j*3.26-.32))<.003 for h in hs),(name,j,hs))
                self.assertTrue(any(abs(h-(j*3.26+.069))<.003 for h in hs),(name,j,hs))

    def test_west_four_corner_recess_and_courtyard(self):
        # The upper cafe and its adjoining balcony share one datum. On
        # the other side of the return there is only the high roof.
        for x,y in [(-943.,-395.66),(-940.,-394.58),(-936.3,-394.37)]:
            hs=self.heights(x,y,'西四食堂')
            self.assertTrue(any(abs(k-5.25)<.002 for k in hs),hs)
        for x,y in [(-936.2,-395.44),(-938.9,-395.53),(-935.1,-394.845)]:
            hs=self.heights(x,y,'西四食堂')
            self.assertTrue(any(abs(k-10.55)<.002 for k in hs),hs)
            self.assertFalse(any(2.4<k<10 for k in hs),hs)
        self.assertFalse(self.heights(-942.,-359.,'西四食堂'))

    def test_dining_four_approach_rise(self):
        steps=[]
        for x in np.linspace(-924.18,-935.77,20):
            hs=self.heights(x,-397.641,'西四 · 临街平台与台阶')
            self.assertTrue(hs,x)
            steps.append(max(h for h in hs if h<1.4))
        self.assertLess(steps[0],.18)
        self.assertGreater(steps[-1],1.22)
        self.assertTrue(all(.047<b-a<.069 for a,b in zip(steps,steps[1:])),steps)

    def test_east_library_openings(self):
        # Recesses are stacked at staggered levels, not evenly spaced.
        edge=self.heights(257.63,142.31,'图书馆 · 校史馆')
        for h in (14.24,18.79,23.71):
            self.assertTrue(any(abs(h-t)<.012 for t in edge),(h,edge))

    def test_both_west_six_levels_have_floors_and_no_false_lid(self):
        for x in (-629.49,-624.77,-618.231,-615.1,-612.24):
            hs=[h for h in self.heights(x,-394.524) if h<1.37]
            self.assertAlmostEqual(max(hs),-.774,places=3,msg=(x,hs))
            outer=self.heights(x,-398.19)
            self.assertTrue(any(abs(h-.648)<.005 for h in outer),(x,outer))
        for x in (-608.01,-637.192):
            self.assertIn(.648,self.heights(x,-394.524))

    def test_west_six_has_lights_inside_and_outside_the_shopline(self):
        lamps=json.loads((ROOT/'data/lamps.json').read_bytes())
        for a,b in [(-656.,-641.),(-624.33,-608.82)]:
            row=[p[2] for p in lamps if len(p)==4 and a<p[0]<b and -398.<p[2]<-389.]
            self.assertGreaterEqual(sum(z<-393.4 for z in row),2)
            self.assertGreaterEqual(sum(z>-393. for z in row),2)

    def test_west_gate_has_dining_on_the_left(self):
        starts=json.loads((ROOT/'data/startpoints.json').read_bytes())
        x,z,_,yaw,_=starts['生活西区']
        self.assertAlmostEqual(yaw,-90.)
        self.assertGreater(x,-490.)
        self.assertTrue(any(h>8. for h in self.heights(-539.4,z+32.,'西三食堂')))
        self.assertTrue(any(h>18. for h in self.heights(-531.4,z-16.,'西区1栋')))
        for a,b in ((-581.35,-430.71),(-568.54,-502.)):
            heights=self.heights(a,b)
            self.assertTrue(any(3.8<h<5.2 for h in heights))
            self.assertFalse(any(.51<h<3.37 for h in heights))
            self.assertTrue(max(heights)<9.4,heights)

    def test_canteen_neighbours_have_closing_walls_not_pilotis(self):
        # Horizontal ray at eye height through the exported triangle soup.
        # Probe both the shop backs and the return walls, not a single pier.
        for index,side,minimum,maximum,lo,hi in [
            (1,'x',-424.91,-417.,-569.,-495.),(1,'z',-496.,-490.,-440.,-421.),
            (5,'z',-594.,-588.,-343.,-323.),(6,'z',-595.,-588.,-391.,-371.),
            (6,'x',-396.,-388.,-700.,-594.),(7,'x',-424.,-415.,-700.,-599.),
            (13,'x',-427.,-413.,-976.,-895.)]:
            points=self.mesh['西区'+str(index)+'栋'][0]
            axis=0 if side=='x' else 2
            along=2-axis
            cut=points[(points[:,:,1].min(1)<1.51)&(points[:,:,1].max(1)>1.51)]
            crossings=[]
            for j in range(3):
                a=cut[:,j];b=cut[:,(j+1)%3]
                mask=(a[:,1]<1.51)!=(b[:,1]<1.51)
                t=np.full(len(a),np.nan)
                t[mask]=(1.51-a[mask,1])/(b[mask,1]-a[mask,1])
                crossings.append(a+t[:,None]*(b-a))
            ends=np.stack(crossings,axis=1)
            left,right=np.nanmin(ends,axis=1),np.nanmax(ends,axis=1)
            hit=(left[:,along]<maximum)&(right[:,along]>minimum)
            samples=np.linspace(lo,hi,72)
            covered=[np.any(hit&(left[:,axis]<=q)&(right[:,axis]>=q)) for q in samples]
            self.assertGreater(np.mean(covered),.94,(index,side,samples[np.logical_not(covered)]))

    def test_volleyball_grid_and_tree_bed(self):
        self.assertNotIn('太极广场',self.mesh)
        name='排球场与北侧林荫道'
        pts=self.mesh[name][0]
        nets=pts[(np.ptp(pts[:,:,2],axis=1)<.01)&(np.ptp(pts[:,:,0],axis=1)>9.)&
                 (np.ptp(pts[:,:,1],axis=1)>.89)&(np.abs(pts[:,:,1].max(1)-2.62)<.01)]
        self.assertEqual(len(nets),12)  # two triangles per net
        self.assertTrue(any(.1<h<.17 for h in self.heights(-456.41,2.63,name)))
        self.assertLess(max(self.heights(-443.,-4.,name)),.09)

        # A divider across the centre of the block leaves two aisles open.
        self.assertTrue(any(h>3. for h in self.heights(-432.79,63.51,name)))
        for x in (-443.535,-423.56):
            self.assertLess(max(self.heights(x,63.51,name)),.25)

    def test_basketball_runoff_and_backboards(self):
        court='室外球场'
        for x,z in [(-221.5,87.6),(-334.5,52.05),(-24.87,178.4)]:
            with self.subTest(aisle=(x,z)):
                self.assertAlmostEqual(max(self.heights(x,z,court)),.161,places=3)
        # The painted decks are continuous, with two supports per court.
        for xs,ys in [((-271.,-252.,-233.,-210.,-191.,-172.,-153.),(46.,78.,110.)),
                      ((-372.,-347.,-322.,-297.),(25.,57.,89.)),
                      ((-52.32,-34.01,-15.58),(132.81,164.63,196.44))]:
            for x in xs:
                for z in ys:
                    self.assertIn(.179,self.heights(x+.25,z+.726,court))
                    for step in (-14.82,14.82):
                        self.assertTrue(any(h>2.97 for h in self.heights(x,z+step,court)),(x,z,step))

    def test_library_has_a_lit_well_and_open_balconies(self):
        h=self.heights(219.21,142.112,'图书馆 · 校史馆')
        self.assertTrue(any(x>34. for x in h))
        self.assertFalse(any(1.02<x<34. for x in h))
        hits=self.heights(232.98,142.12,'图书馆 · 校史馆')
        for level in (5.55,11.85,16.65,21.45,26.25,31.05):
            self.assertTrue(any(abs(x-level)<.047 for x in hits),hits)

if __name__=='__main__':unittest.main()
