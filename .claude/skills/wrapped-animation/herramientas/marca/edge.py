import numpy as np,sys
n,h,fps,cy,cx,step,i0,i1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]),int(sys.argv[7]),int(sys.argv[8])
a=np.fromfile(n,np.uint8).reshape(-1,h,402,3).astype(float)
print('t  | top edge: y50 width(25-75) plateau | left edge: x50 width | whole-frame mark mass, centroid x')
for i in range(i0,min(i1,len(a)),step):
    f=a[i]; d=np.abs(f-28).max(2)
    col=d[cy-110:cy+5,cx-8:cx+9].mean(1); row=d[cy-8:cy+9,0:cx+5].mean(0)
    def ed(p):
        pl=p[-25:].max(); 
        if pl<15: return None
        def cross(fr):
            k=np.where(p>=pl*fr)[0]; k=k[0]; 
            return k-1+(pl*fr-p[k-1])/(p[k]-p[k-1]) if k>0 else 0.
        return cross(.5),cross(.75)-cross(.25),pl
    e1=ed(col); e2=ed(row); band=d[cy-95:cy+95]; ms=band.sum(); cxm=(band.sum(0)*np.arange(402)).sum()/ms
    print('%.3f | %s | %s | %5.0f %5.1f'%(i/fps,'%5.1f %4.1f %3.0f'%(cy-110+e1[0],e1[1],e1[2]) if e1 else '  --','%5.1f %4.1f'%(e2[0],e2[1]) if e2 else '  --',ms/1000,cxm))
