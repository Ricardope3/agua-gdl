import numpy as np,sys
a=np.fromfile(sys.argv[1]+'/marca/ref.raw',np.uint8).reshape(-1,874,402,3).astype(float); cy=420
Y,X=np.mgrid[0:190,0:402]
def geom(t):
    f=a[int(round(t*60))][cy-95:cy+95]; d=np.abs(f-28).max(2)
    m=(d>60)&(X<150); ys,xs=np.where(m); g=[(xs.min()+xs.max())/2,(ys.min()+ys.max())/2,(xs.max()-xs.min()+ys.max()-ys.min())/4]
    m=(d>60)&(X>150); ys,xs=np.where(m); return g,[xs.min(),xs.max()-5,ys.min(),ys.max()-5]
G13=geom(1.3)
def prof(t,kind):
    i=int(round(t*60)); f=a[i-1:i+2].mean(0)[cy-95:cy+95]; lum=f.mean(2); out=[]
    s=(0.935+0.072*(t-1))/(0.935+0.072*.3)   # the mark's slow growth, about the mark's centre (205, 96)
    (cx,cyy,R),(x0,x1,y0,y1)=G13; sc=lambda v,c:c+(v-c)*s
    if kind=='b':
        cx,cyy,R=sc(cx,205),sc(cyy,96),R*s; p=((X-cx)+(Y-cyy))/np.sqrt(2)/R; ins=np.hypot(X-cx,Y-cyy)<R*.9; e=np.linspace(-.9,.9,10)
    else:
        x0,x1,y0,y1=sc(x0,205),sc(x1,205),sc(y0,96),sc(y1,96); p=((X-x0)/(x1-x0)+(Y-y0)/(y1-y0))-1; ins=(X>=x0)&(X<=x1)&(Y>=y0)&(Y<=y1); e=np.linspace(-.9,.9,10)
    for k in range(9):
        mm=ins&(p>=e[k])&(p<e[k+1])
        if mm.sum()<6: out.append(None); continue
        l=lum[mm]; dd=np.abs(f[mm]-28).max(1); sel=(l>=np.percentile(l,60)) if kind=='b' else (dd>max(40,.45*dd.max())); c=np.median(f[mm][sel],0) if sel.sum()>3 else None; out.append(c)
    return out
L=lambda c:c.mean()
def fix(row,t,kind):
    r=list(row)
    for k in range(9):
        if r[k] is None: r[k]=r[k-1] if k and r[k-1] is not None else None
    for k in range(7,-1,-1):
        if r[k] is None: r[k]=r[k+1]
    if any(c is None for c in r): r=[np.array([28.,28,28]) if c is None else c for c in r]
    if kind=='y' and t<.87: r[8]=r[7]
    if t<.72:
        for k in range(7,-1,-1):
            if L(r[k])<.85*L(r[k+1]) and L(r[k+1])>90 and r[k+1][2]>r[k+1][0]: r[k]=r[k+1]
    return r
T=[.6+i/30 for i in range(16)]+[1.167,1.3,1.6,2.0,2.4,2.5,2.567,2.633,2.7,2.767,2.833,2.9]
for kind,name in (('b','MARK_B'),('y','MARK_Y')):
    rows=[]
    for t in T:
        r=fix(prof(t,kind),t,kind); rows.append('[%.3f,"%s"]'%(t,' '.join('%02x%02x%02x'%tuple(int(v) for v in c) for c in r)))
    print('const '+name+' = ['+', '.join(rows)+'];')
print('geom at 1.3:',G13)
