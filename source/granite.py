from architecture import *
def monument(m,x,y):
    # Measured silhouette ratios in the publicly visible south-elevation photographs.
    # Keep a shallow planar facet behind the inscription while the back rounds away.
    heights=[0,.35,1.29,2.26,3.54,4.7,5.9,6.59,7.55,8.75,9.74,10.22,10.53]
    left=[-2.98,-3.12,-3.2,-3.03,-2.84,-2.59,-2.17,-1.85,-1.58,-1.32,-.99,-.89,-.63]
    right=[1.0,1.89,2.54,3.2,3.45,2.83,2.33,1.65,1.1,.64,.04,-.33,-.55]
    deep=[2,2.1,2.09,2.16,2.22,2,1.81,1.71,1.57,1.22,.93,.64,.1]
    rows=[]
    for j,h in enumerate(seq(-.03,10.53,65)):
        l,b,d=[np.interp(h,heights,s) for s in [left,right,deep]]
        a=(l+b)*.5
        r=(b-l)*.5
        row=[]
        for t in seq(0,2*pi,78)[:-1]:
            n=(.058*sin(3*t+h*.63)+.03*sin(8*t+h*1.29)+.02*sin(17*t-h*2.1)+.012*cos(33*t+h*3.9))
            u=np.sign(cos(t))*abs(cos(t))**.74
            v=np.sign(sin(t))*abs(sin(t))**.69
            xx=a+r*u*(1+n)
            yy=d*v*(1+n)+1.37-d
            # Thin irregular indentations and gentle planar wear at the face
            if v>0:
                k=max(0,min(1,(1.53-abs(xx+.43))*1.74))*min(1,v*3)
                yy=yy*(1-k)+1.4*k
            row.append((x+xx,y+yy,h))
        rows.append(row)
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        for i in range(78):
            q=(i+1)%78
            u=i/78;v=(i+1)/78;w=j/65;W=(j+1)/65
            m.face([a[i],a[q],b[q],b[i]],'fff4da','rock',[(u*3,w*1.8),(v*3,w*1.8),(v*3,W*1.8),(u*3,W*1.8)])
    m.poly(Polygon([v[:2] for v in rows[-1]]),10.53,'d2b784')
    sign(m,'monolith','广东工业大学',x-.43,y+1.424,1.42,1.26,6.67,(-1,0),'b02b16',kai=True,vertical=True)
    for dx in [-2.6,2.6]:
        m.box(x+dx,y+2.5,.15,.42,.47,.25,'424748')
        m.box(x+dx,y+2.5,.4,.37,.43,.05,'fff2bc')
