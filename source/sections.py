"""Section tooling for solid architectural parts, in metres.

Along a façade, X is the edge direction in the plan, Y goes into the
building and Z goes up. Positive area in the XZ plane faces the street.
All reveals, ends and soffits are made explicit before glTF export.
"""
import math
from math import cos, sin, pi
import mapbox_earcut as ear
import numpy as np
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient


def profile(cx,cz,w,h,r=0,n=4):
    """Counter-clockwise rounded opening. Each quarter has equal topology."""
    r=min(r,w*.499,h*.499)
    if not r:
        return [(cx+s*w*.5,cz+t*h*.5) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
    out=[]
    for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        a,b=cx+sx*(.5*w-r),cz+sy*(.5*h-r)
        for i in range(n+1):
            t=(j+i/n)*pi*.5
            out.append((a+r*cos(t),b+r*sin(t)))
    return out


def face_with_holes(m,outer,holes,depth,colour,mat='base',reverse=False,mapper=None):
    """Triangulate only the net wall area, without hidden cover planes."""
    poly=orient(Polygon(outer,holes),1)
    if not poly.is_valid or poly.area<.00001:raise ValueError('Invalid section '+str(poly.bounds))
    rings=[np.asarray(r.coords[:-1]) for r in (poly.exterior,*poly.interiors)]
    coords=np.concatenate(rings)
    ids=ear.triangulate_float64(coords,np.cumsum([len(r)for r in rings],dtype='u4'))
    if reverse:ids=ids[::-1]
    v=[(x,depth,z)for x,z in coords]
    if mapper:v=[mapper(*p) for p in v]
    m.batches[mat].add(v,ids,colour,None)
    return poly.area


def band(m,a,b,c,mat='base',reverse=False,closed=True):
    """Bridge two corresponding contours. The first ring runs around the rim."""
    if len(a)!=len(b):raise ValueError('Mismatched contour')
    for i in range(0 if closed else 1,len(a)):
        p=[a[i-1],b[i-1],b[i],a[i]]
        m.face(p[::-1] if reverse else p,c,mat)


def frame(m,x,z,w,h,path,mat='extrusion',mapper=None,corner=0,n=3):
    """Sweep a rebated die round mitres. A point gives inset, depth, finish.

    The section goes from outside/front round the inner rebate then to the
    back. The last segment closes the rear. Rays can pass through the centre.
    """
    def ring(p):
        i,y=p[:2]
        r=profile(x,z,w-i*2,h-i*2,max(.001,corner-i)if corner else 0,n)
        return [mapper(u,y,v)if mapper else (u,y,v) for u,v in r]
    prev=ring(path[0])
    for j in range(len(path)):
        nxt=ring(path[(j+1)%len(path)])
        band(m,prev,nxt,path[j][2],mat,reverse=True)
        prev=nxt


def sweep(m,points,vector,col,mat='base',caps=True):
    """Linear sweep of a planar profile, including recessed or concave lips."""
    a=np.array(points,dtype=float)
    b=a+np.array(vector)
    n=np.sum(np.cross(a-a[0],np.roll(a,-1,axis=0)-a[0]),axis=0)
    if n@vector<0:a=a[::-1];b=b[::-1];n=-n
    band(m,a,b,col,mat,reverse=True)
    if not caps:return
    axis=int(np.argmax(abs(n)))
    xy=np.ascontiguousarray(a[:,[(axis+1)%3,(axis+2)%3]])
    ids=ear.triangulate_float64(xy,np.asarray([len(a)],'u4'))
    if n[axis]<0:ids=ids[::-1]
    m.batches[mat].add(a,ids[::-1],col,None)
    m.batches[mat].add(b,ids,col,None)


def panel(m,centre,w,h,depth,r,bevel,c,mat='base',mapper=None,n=4):
    """Solid sheet with radiused corners, rolled edges and finished ends."""
    x,y,z=centre
    bevel=min(bevel,depth*.46,r*.85)
    pars=[(0,0),(bevel*.293,bevel*.707),(bevel,bevel),
          (depth-bevel,bevel),(depth-.293*bevel,.707*bevel),(depth,0)]
    if not bevel:pars=[(0,0),(depth,0)]
    for j,(d,dr) in enumerate(pars):
        b=bevel-dr
        outer=profile(x,z,w-2*b,h-2*b,r-b,n)
        offset=y-depth/2+d
        if j==0 or j==len(pars)-1:face_with_holes(m,outer,[],offset,c,mat,j!=0,mapper)
        ring=[mapper(a,offset,b)if mapper else (a,offset,b)for a,b in outer]
        if j:band(m,previous,ring,c,mat)
        previous=ring


def tube(m,points,r,c,mat='extrusion',n=10,cap=True):
    """Sweep a continuous tube with parallel-transported sections."""
    a=np.asarray(points,dtype=float)
    t=np.diff(a,axis=0)
    if np.min(np.linalg.norm(t,axis=1))<1.e-6:raise ValueError('Repeated tube station')
    t/=np.linalg.norm(t,axis=1)[:,None]
    dirs=np.vstack((t[0],t[1:]+t[:-1],t[-1]))
    dirs/=np.linalg.norm(dirs,axis=1)[:,None]
    v=np.eye(3)[np.argmin(abs(dirs[0]))]
    radii=[r]*len(a) if np.isscalar(r) else r
    if len(radii)!=len(a):raise ValueError('Radius count')
    pts=[];faces=[]
    for j,(p,u,rad) in enumerate(zip(a,dirs,radii)):
        v=v-u*(u@v)
        v/=np.linalg.norm(v)
        w=np.cross(u,v)
        for k in range(n):
            ang=k*2*pi/n
            pts.append(p+rad*(v*cos(ang)+w*sin(ang)))
            if j:
                i=(j-1)*n+k;ii=(j-1)*n+(k+1)%n
                faces.extend([i,ii,ii+n,i,ii+n,i+n])
    if cap:
        end=n*(len(a)-1)
        for j in range(1,n-1):
            faces.extend([0,j+1,j,end,end+j,end+j+1])
    m.batches[mat].add(pts,faces,c,None)


def elbow_path(pts,r=.06,n=5):
    """Circular bend tangent to both adjacent straight segments."""
    path=[np.array(pts[0],dtype=float)]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        a,b,c=(np.array(v,dtype=float)for v in (a,b,c))
        u=a-b;v=c-b;du=np.linalg.norm(u);dv=np.linalg.norm(v)
        u/=du;v/=dv
        half=math.acos(float(np.clip(u@v,-1.,1.)))*.5
        if half>pi*.5-.00001:continue
        t=min(r/math.tan(half),du*.45,dv*.45)
        direction=(u+v)/np.linalg.norm(u+v)
        center=b+direction*(t/cos(half))
        normal=(u-v)/np.linalg.norm(u-v)
        for j in range(n+1):
            d=(pi*.5-half)*(1-2*j/n)
            path.append(center+t*math.tan(half)*(normal*sin(d)-direction*cos(d)))
    return path+[np.array(pts[-1],dtype=float)]
