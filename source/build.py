"""Run from project root to compile the editable scene and offline preview data."""
import sys,time
from layout import *
from landmarks import library,south
from academic import teaching,faculties,technology,residences,ancillary
from textures import generate
def build(draft=False):
    if not Path('data/textures/grass.jpg').exists():generate()
    sc=Scene()
    for task in [library,south,teaching,faculties,technology,residences,ancillary]:
        t=time.time()
        task(sc)
        print(task.__name__,round(time.time()-t,2),sc.ntri,flush=True)
    if draft:
        m=Mesh('00 地形','校园地块')
        m.prism(base-water,-3,3,'8fa15e',False)
        m.poly(base-water,0,'9db779','grass',31)
        m.poly(water,-.48,'408c8e','water',38)
        m.poly(union(plazas),.12,'c6c2b8','stone')
        m.poly(union([l.buffer(w/2)for _,w,l,_ in roads]),.07,'62686b','asphalt')
        sc.finish(m)
    else:
        from venues import sports,culture
        from landscape import ground
        from outdoors import populate
        from west_quarter import survey
        from shops import district
        import campus_gates,arrivals,promenades,dining_fronts
        for task in [sports,culture,district,campus_gates.create,arrivals.create,promenades.create,ground,survey,dining_fronts.create,populate]:
            t=time.time()
            task(sc)
            print(task.__name__,round(time.time()-t,2),sc.ntri,flush=True)
    if not draft:
        from parking_grade import seat_cycles
        seat_cycles(sc)
        import ground_light
        ground_light.make(sc)
    sc.save('model/GDUT.glb')
    Path("data/locations.json").write_text(json.dumps(sc.landmarks,ensure_ascii=False,indent=1),encoding='utf8')
if __name__=='__main__':build('--draft' in sys.argv)
