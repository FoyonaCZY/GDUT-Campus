"""Set both bicycle tire patches on the authored pavement, including raised bays."""
import math
import numpy as np
import shapely

def road_heights(sc,xy):
    # Query projected faces at the footprint, so a curb under just one
    # wheel can be detected before picking the final parking position.
    hits=np.full(len(xy),-100.,dtype='f4')
    tree=shapely.STRtree(shapely.points(xy))
    def read(i):
        a=sc.g['accessors'][i];v=sc.g['bufferViews'][a['bufferView']]
        dtype={5126:'f4',5123:'u2',5125:'u4'}[a['componentType']]
        return np.frombuffer(sc.data,dtype,offset=v['byteOffset'],count=a['count']*(1 if a['type']=='SCALAR' else 3))
    for row in sc.g['nodes']:
        if 'mesh' not in row or 'rotation' in row or row['translation'][1]>.96:continue
        for part in sc.g['meshes'][row['mesh']]['primitives']:
            v=read(part['attributes']['POSITION']).reshape(-1,3)
            if v[:,1].min()+row['translation'][1]>.96:continue
            face=v[read(part['indices']).reshape(-1,3)]+row['translation']
            h=face[:,:,1]
            near=(np.ptp(h,axis=1)<.004)&(h[:,0]>-.005)&(h[:,0]<.92)
            if not near.any():continue
            pts=face[near][:,:,[0,2]]
            a,b,c=pts.transpose(1,0,2)
            det=np.cross(b-a,c-a)
            ok=np.abs(det)>.067
            if not ok.any():continue
            tri=pts[ok];heights=h[near,0][ok]
            lo=tri.min(1);hi=tri.max(1)
            f,i=tree.query(shapely.box(lo[:,0],lo[:,1],hi[:,0],hi[:,1]))
            if not len(i):continue
            A,B,C=tri[f].transpose(1,0,2)
            p=xy[i]-A
            u=np.cross(p,C-A)/det[ok][f];t=np.cross(B-A,p)/det[ok][f]
            inside=(u>=-1.e-5)&(t>=-1.e-5)&(u+t<1.00001)
            np.maximum.at(hits,i[inside],heights[f[inside]])
    return hits

def seat_cycles(sc):
    bikes=[r for r in sc.g['nodes'] if r['name']=='单车' and 'rotation'in r]
    p=np.float64([b['translation']for b in bikes])
    angle=np.float64([-2*math.atan2(b['rotation'][1],b['rotation'][3])for b in bikes])
    direction=np.stack((np.cos(angle),np.sin(angle)),axis=1)
    offsets=np.float64([0.,.136,-.136,.287,-.287,.443,-.443,.612,-.612])
    spread=np.float64([b['scale'][0] for b in bikes])
    offsets2=offsets[None,:,None]+spread[:,None,None]*np.float64([-.555,.555])
    xy=p[:,None,None,[0,2]]+offsets2[:,:,:,None]*direction[:,None,None,:]
    heights=road_heights(sc,xy.reshape(-1,2)).reshape(len(bikes),len(offsets),2)
    grade=heights.mean(2)
    # Leave tall decks and exceptional parkings at their authored height.
    valid=(np.abs(heights-p[:,None,None,1])<.235).all(2)
    # Upper terraces are manually seated and deliberately have no candidates.
    diff=np.abs(heights[:,:,0]-heights[:,:,1])
    score=diff+np.abs(offsets)*.042+np.abs(grade-p[:,None,1])*.029
    best=np.argmin(np.where(valid,score,1000.),axis=1)
    fixed=0;moved=0
    for i,(b,k) in enumerate(zip(bikes,best)):
        if not valid[i,k]:continue
        if abs(grade[i,k]-p[i,1])>.032:fixed+=1
        if k:moved+=1
        x,z=p[i,[0,2]]+offsets[k]*direction[i]
        b['translation']=[round(x,3),round(float(grade[i,k])+.001,3),round(z,3)]
    print('Tire contact',len(bikes),'bikes',fixed,'grade corrections',moved,'curb corrections',flush=True)
