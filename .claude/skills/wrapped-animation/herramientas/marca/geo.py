import numpy as np,sys
n,h,fps,cy=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
a=np.fromfile(n,np.uint8).reshape(-1,h,402,3).astype(float); Y,X=np.mgrid[0:190,0:402]
print(n.split('/')[-1],'t | badge left right top bottom (d>60, upper-left half for size) -> cx cy R | year x0 (left) y0 (top) x1 (right, top 30%) | scale-free: mark centre')
for t in [float(x) for x in sys.argv[5].split(',')]:
    f=a[int(round(t*fps))][cy-95:cy+95]; d=np.abs(f-28).max(2); m=d>60
    b=m&(X<150); ys,xs=np.where(b); L,T=xs.min(),ys.min()
    # radius from the upper-left quadrant only: chord at top and left
    rows=np.where(b[:, :150].any(1))[0]; cols=np.where(b.any(0))[0]
    # fit circle to upper-left boundary points
    pts=[]
    for y in range(T,T+60,3):
        x=np.where(b[y])[0]
        if len(x): pts.append((x.min(),y))
    p=np.array(pts,float); A=np.c_[2*p[:,0],2*p[:,1],np.ones(len(p))]; sol=np.linalg.lstsq(A,(p**2).sum(1),rcond=None)[0]; cx,cyy=sol[0],sol[1]; R=np.sqrt(sol[2]+cx*cx+cyy*cyy)
    yb=m&(X>150); ys,xs=np.where(yb); y0=ys.min(); x0=xs.min(); top=yb[y0:y0+35]; x1=np.where(top.any(0))[0].max()
    print('%.2f | L %d T %d | c %.1f %.1f R %.1f | year x0 %d y0 %d x1 %d bottom(all) %d | badge-left %.1f'%(t,L,T,cx,cyy,R,x0,y0,x1,ys.max(),cx-R))
