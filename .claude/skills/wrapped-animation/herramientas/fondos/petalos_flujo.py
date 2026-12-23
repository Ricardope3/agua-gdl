# petalos_flujo.py <rec.raw>: how the petals move. Block matching on the heights 0.4 s apart, then a rotation (vx = -w y + a, vy = w x + b) fitted per fan.
import os,sys,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import petalos_alturas as hh; hh.load(sys.argv[1])
Y,X=np.mgrid[0:437,0:201]; V0=~hh.M; B=20; R=9; DT=0.4
def F(t):
    im,f,er=hh.heights(t,2); return f,V0&(er<30)
rows={'top':[],'bottom':[],'left':[]}
for t0 in np.arange(1.0,6.3,0.5):
    a,va=F(t0); b,vb=F(t0+DT)
    for y0 in range(30,437-B,10):
        for x0 in range(0,201-B,10):
            A=a[y0:y0+B,x0:x0+B]; ok=va[y0:y0+B,x0:x0+B]
            if ok.mean()<.9 or A.std()<.08: continue
            best=None
            for dy in range(-R,R+1):
                for dx in range(-R,R+1):
                    yy,xx=y0+dy,x0+dx
                    if yy<0 or xx<0 or yy+B>437 or xx+B>201: continue
                    m=ok&vb[yy:yy+B,xx:xx+B]
                    if m.mean()<.8: continue
                    e=((b[yy:yy+B,xx:xx+B]-A)**2)[m].mean()
                    if best is None or e<best[0]: best=(e,dx,dy)
            if best is None or abs(best[1])==R or abs(best[2])==R or best[0]>.004: continue
            cy,cx=2*(y0+B/2),2*(x0+B/2); k='top' if cy<330 else ('left' if cy<680 and cx<200 else 'bottom')
            rows[k].append((cx,cy,2*best[1]/DT,2*best[2]/DT))
for k,v in rows.items():
    v=np.array(v)
    if len(v)<8: print(k,'blocks',len(v)); continue
    x,y,vx,vy=v.T; A=np.zeros((2*len(v),3)); A[:len(v),0]=-y; A[:len(v),1]=1; A[len(v):,0]=x; A[len(v):,2]=1
    w,a_,b_=np.linalg.lstsq(A,np.r_[vx,vy],rcond=None)[0]; res=np.r_[vx,vy]-A@np.array([w,a_,b_])
    print('%s: %d blocks; median flow (%.1f, %.1f) px/s, quartiles vx %s vy %s; rotation %.2f deg/s about (%.0f, %.0f); residual rms %.1f px/s (plain mean flow leaves %.1f)'%(k,len(v),np.median(vx),np.median(vy),np.percentile(vx,[25,75]).round(1).tolist(),np.percentile(vy,[25,75]).round(1).tolist(),np.degrees(w),-b_/w,a_/w,np.sqrt((res**2).mean()),np.sqrt(((vx-vx.mean())**2).mean()/2+((vy-vy.mean())**2).mean()/2)))
