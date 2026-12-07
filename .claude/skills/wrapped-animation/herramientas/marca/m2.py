import numpy as np,sys
W=sys.argv[1]
def load(n,h): return np.fromfile(n,np.uint8).reshape(-1,h,402,3).astype(float)
def run(a,fps,cy,label,step,i0,i1):
    print(label); print('  t   mass  bw   bh   bcx  bcy  markL markR sharp | badge RGB | UL RGB | LR RGB | year RGB')
    Y,X=np.mgrid[0:190,0:402]
    for i in range(i0,min(i1,len(a)),step):
        f=a[i][cy-95:cy+95]; d=np.abs(f-28).max(2); m=d.max(); t=i/fps; b=d[:, :160]
        if m<12 or b.max()<10: print('%.3f  -- max %.0f'%(t,m)); continue
        thr=b.max()*.5; ys,xs=np.where(b>thr)
        bw=xs.max()-xs.min()+1; bh=ys.max()-ys.min()+1; w=b*(b>thr*.4); bcx=(w.sum(0)*np.arange(160)).sum()/w.sum(); bcy=(w.sum(1)*np.arange(190)).sum()/w.sum()
        cols=np.where(d.max(0)>max(8,m*.3))[0]
        gy,gx=np.gradient(f.mean(2)); sharp=np.hypot(gx,gy).sum()/d.sum()
        def mc(msk):
            ww=(d*msk)[...,None]; return tuple((f*ww).sum((0,1))/max(1,ww.sum()))
        print('%.3f %5.0f %3d %3d %5.1f %5.1f %4d %4d  %.3f | %3.0f %3.0f %3.0f | %3.0f %3.0f %3.0f | %3.0f %3.0f %3.0f | %3.0f %3.0f %3.0f'%((t,d.sum()/1000,bw,bh,bcx,bcy,cols.min(),cols.max(),sharp)+mc(X<150)+mc((X<75)&(Y<85))+mc((X>80)&(X<150)&(Y>100))+mc(X>160)))
if __name__=='__main__':
    n,h,fps,cy,step,i0,i1=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]),int(sys.argv[7]),int(sys.argv[8])
    run(load(n,h),fps,cy,n.split('/')[-1],step,i0,i1)
