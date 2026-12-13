"""Material bindings and surface frames for CC0 scans. Units are metres per tile."""
import numpy as np
from pathlib import Path
from textures import materials

# Surface names, map stem, repeat distance, normal strength, albedo tints.
sets={
 'rock':('天然花岗石','rock',3.5,.49,'fff4db'),
 'road':('校园沥青','road',3.0,.55,'fbfcff'),
 'walk':('混凝土人行砖','walk',2.38,.59,'eef6ff'),
 'plaza':('花岗岩铺地','plaza',4.05,.5,'f9fcff'),
 'lawn':('草坪与落叶','lawn',4.35,.56,'9df6b0'),
 'brick':('深灰步道砖','brick',3.1,.67,'f2fbff'),
 'stucco':('柱廊饰面','stucco',3.52,.27,'ffffff'),
 'wall':('清水混凝土','wall',3.98,.49,'ffffff'),
 'stem':('朴树树皮','stem',1.54,.78,'ffffff')
}
for key,(label,stem,s,strength,tint) in sets.items():
    materials[key]=dict(name=label,tex='../pbr/'+stem+'_albedo.jpg',pbr=stem,normal=strength,rough=.97)
def _unit(v,default):
    norm=np.linalg.norm(v,axis=-1)
    v[norm<1e-12]=default
    return (v/np.linalg.norm(v,axis=-1,keepdims=True)).astype('f4')
def basis(pos,uv,idx):
    """All PBR polygons have split UV seams; preserve hard edges at each seam."""
    a,b,c=idx.T
    x=pos[b].astype(float)-pos[a];y=pos[c].astype(float)-pos[a]
    u=uv[b].astype(float)-uv[a];v=uv[c].astype(float)-uv[a]
    n=np.cross(x,y)
    s=u[:,0]*v[:,1]-u[:,1]*v[:,0]
    d=np.where(s<0,-1.,1.)[:,None]
    t=(x*v[:,1:]-y*u[:,1:])*d
    nn=np.zeros_like(pos,dtype=float);tt=nn.copy()
    sg=np.ones((len(pos),1),dtype='f4')
    for vertex in (a,b,c):
        nn[vertex]=n;tt[vertex]=t;sg[vertex]=d
    nn=_unit(nn,(0,1,0))
    tt=tt-nn*(nn*tt).sum(1,keepdims=True)
    bad=(tt**2).sum(1)<1e-12
    tt[bad]=np.cross(nn[bad],(0,0,1))
    return nn,_unit4(tt,sg)
def _unit4(tt,sg):
    return np.hstack((_unit(tt,(1,0,0)),sg)).astype('f4')
