# petalos_cadena.py <rec.raw> <out.json>: fit the petals (stat slide, 13-22-32) as three chains of ovals that repeat every T seconds.
# The recording's heights repeat every 2.8 s (rms between frames a lag apart: 0.014 at 2.8 s, 0.022 at 2.9, 0.033 at 2.7), so each fan is a chain: the oval with
# index k sits at chain place u = k + (t - 4) / T, and everything about it depends on u only: centre p0 + u * d, half length a0 + a1 u, half width b0 + b1 u,
# tilt g0 + g1 u, height A between u_in and u_out with a ramp one step long at each end. Where two ovals meet the higher one wins.
# Fitted by coordinate descent to the heights at four phases (4.0, 4.7, 5.4, 6.1 s); 1.0, 2.0, 3.0 and 6.6 s are printed as a check and were not fitted.
# petalos_alturas.py says how rec.raw is made and gives heights(t, n) -> image, heights, inversion error at 201 x 437, and M, the interface mask.
import os,sys,json,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import petalos_alturas as hh; hh.load(sys.argv[1])
T=2.8; Y,X=np.mgrid[0:437,0:201]; st=4; ys,xs=Y[::st,::st]*2.+1,X[::st,::st]*2.+1; Mv=~hh.M[::st,::st]; EX=(1.35,.95)
def model(P,t):
    H=np.zeros(xs.shape); ph=(t-4)/T
    for x0,y0,dx,dy,a0,a1,b0,b1,g0,g1,A,ui,uo in P:
        for k in range(-4,8):
            u=k+ph; amp=A*min(1,max(0,u-ui),max(0,uo-u))
            if amp<=0: continue
            r=np.radians(g0+g1*u); c,s=np.cos(r),np.sin(r); ex,ey=xs-(x0+u*dx),ys-(y0+u*dy)
            q=np.hypot((ex*c+ey*s)/max(a0+a1*u,8),(ey*c-ex*s)/max(b0+b1*u,4)); H=np.maximum(H,amp*np.clip(1-np.clip(q,0,1)**EX[0],0,1)**EX[1])
    return H
def data(ts):
    out=[]
    for t in ts:
        im,F,er=hh.heights(t,2); out.append((F[::st,::st],Mv&(er[::st,::st]<30)))
    return out
TS=(4.0,4.7,5.4,6.1); D=data(TS)
def loss(P): return np.mean([((model(P,t)-F)**2)[V].mean() for t,(F,V) in zip(TS,D)])
P=[[39,53,98,-28,230,0,55,0,35,0,1,-1,4.5],[123,808,-84,-42,400,0,76,0,-12,0,.9,-2,2],[10,600,56,28,45,0,11,0,-15,0,.5,-1,3]]
ST=[8,8,6,6,16,8,6,3,4,2,.1,.3,.3]; L=loss(P); print('start rms %.4f'%np.sqrt(L),flush=True); k=1.
for sw in range(150):
    imp=False
    for i in range(3):
        for j in range(13):
            for sg in (1,-1):
                old=P[i][j]; P[i][j]=old+sg*ST[j]*k
                if j==10: P[i][j]=min(max(P[i][j],0),1.05)
                l=loss(P)
                if l<L-1e-7: L=l; imp=True; break
                P[i][j]=old
    if not imp:
        k/=2
        if k<.04: break
print('fitted rms %.4f after %d sweeps'%(np.sqrt(L),sw+1))
for n,p in zip(('top','bottom','left'),P): print(n,json.dumps([round(v,2) for v in p]))
print('fitted moments:',' '.join('%.1f s %.3f'%(t,np.sqrt(((model(P,t)-F)**2)[V].mean())) for t,(F,V) in zip(TS,D)))
C=(1.0,2.0,3.0,6.6); print('not fitted:',' '.join('%.1f s %.3f'%(t,np.sqrt(((model(P,t)-F)**2)[V].mean())) for t,(F,V) in zip(C,data(C))))
json.dump(P,open(sys.argv[2],'w'))
