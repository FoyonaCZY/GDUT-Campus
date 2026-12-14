"""Consistent campus starts plus additional survey stops in the UE launcher."""
from pathlib import Path
import json

STOPS=[
    ('西六茶饮','茶百道'),('下沉商街','西六下沉走道'),('西七沿街','西七图文与照相馆'),
    ('三饭绿棚','西三食堂东侧坡道'),('三饭转角','西三 · 麦当劳'),('西四平台','西四临街平台'),
    ('白棚连廊','白棚采光井'),('Aurora Coffee','Aurora Coffee'),('科技楼连桥','创新科技楼连桥'),
    ('西北门',None),
]

def starts():
    catalog={r['name']:r for r in json.loads(Path('data/locations.json').read_bytes())}
    origins=json.loads(Path('data/startpoints.json').read_bytes())
    for name,subject in STOPS:
        if name in origins:raise ValueError('Duplicate start '+name)
        origins[name]=catalog[subject]['arrival'] if subject else [-511.42,-214.23,.153,170.15,3.]
    # Append rather than renumber existing game URLs and launcher captures.
    from east_flight import start
    origins['东二外梯']=start()
    origins['东二②号门']=[-21.68,-345.54,.146,-90.,15.]
    origins['西四店门']=[-938.862,-397.64,1.239,180.,13.]
    return origins

if __name__=='__main__':
    entry=Path('Unreal/GDUTWalk/SourceArt/starts.json')
    entry.write_text(json.dumps(starts(),ensure_ascii=False,indent=1)+'\n',encoding='utf8')
    print('Prepared',len(starts()),'Unreal walking origins')
