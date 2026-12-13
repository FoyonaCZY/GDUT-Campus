"""One set of light centres for preview clients and the baked ground layer."""
import math

def centres(graph):
    from west_quarter import fixture_centres
    from junction import lights as junction_lights
    from library_hall import lighting as reading_lights
    out=[]
    for node in graph['nodes']:
        if node['name']=='路灯':
            x,h,y=node['translation']
            angle=-2.*math.atan2(node['rotation'][1],node['rotation'][3])
            out.append([round(x+1.52*math.cos(angle),2),round(h+7.27,2),round(y+1.52*math.sin(angle),2)])
        elif node['name']=='景观灯':
            x,h,y=node['translation'];out.append([round(x,2),round(h+4.771,2),round(y,2)])
    out.extend(list(v) for v in fixture_centres()+junction_lights()+reading_lights())
    for node in graph['nodes']:
        out.extend(node.get('extras',{}).get('soffit',[]))
    return out
