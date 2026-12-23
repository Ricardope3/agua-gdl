import numpy as np,sys; S=sys.argv[1]; sys.path.insert(0,S+'/x'); import ra
a=np.load(S+'/x/a.npy'); R=np.load(S+'/x/a_ramp.npy'); K,P=R[:,0],R[:,1:]
CT=(10,-172); CB=(450,715)
print('t  rTop rms  rBot rms (201-scale)')
for i in range(11,71,3):
    F,er=ra.inv(a[i],K,P); top=[];bot=[]
    for x in range(2,200,3):
        c=(F[:,x]>.5)&(er[:,x]<30)
        ys=np.where(c[:210])[0]
        if len(ys): top.append((x,ys.max()))
        if x>=96:
            ys=np.where(c[250:])[0]
            if len(ys): bot.append((x,250+ys.min()))
    o=[]
    for pts,C in ((top,CT),(bot,CB)):
        if len(pts)<5: o.append('  --  --'); continue
        p=np.array(pts,float); d=np.hypot(p[:,0]-C[0],p[:,1]-C[1]); o.append('%6.1f %.1f'%(d.mean(),d.std()))
    print('%.2f'%(i/15),*o)
h=np.fromfile(S+'/x/a3.raw',np.uint8).reshape(-1,874,402,3).astype(float).mean(0)
Y,X=np.mgrid[0:874,0:402]; tm=np.zeros((874,402),bool)
for x0,x1,y0,y1 in ((0,402,0,60),(8,60,62,112),(180,224,66,110),(344,396,62,112),(0,402,380,490),(10,80,770,860),(0,402,812,826)): tm|=(X>=x0)&(X<=x1)&(Y>=y0)&(Y<=y1)
# radii at t=3.0 (frame 45): refit on this mean frame
F,er=ra.inv(h[::2,::2].astype(np.uint8),K,P)
def rr(C,lo):
    pts=[]
    for x in range(2,200,3):
        c=(F[:,x]>.5)&(er[:,x]<30)
        if lo:
            if x>=96:
                ys=np.where(c[250:])[0]
                if len(ys): pts.append((x,250+ys.min()))
        else:
            ys=np.where(c[:210])[0]
            if len(ys): pts.append((x,ys.max()))
    p=np.array(pts,float); return np.hypot(p[:,0]-C[0],p[:,1]-C[1]).mean()
for name,C,lo,sel,rng in (('TOP',CT,0,Y<440,(-290,40)),('BOT',CB,1,Y>500,(-190,40))):
    r=rr(C,lo)*2; d=np.hypot(X-2*C[0],Y-2*C[1])-r; out=[]
    for b in range(rng[0],rng[1],5):
        m=sel&~tm&(d>=b)&(d<b+5)
        out.append('------' if m.sum()<20 else '%02x%02x%02x'%tuple(np.median(h[m],0).astype(int)))
    print(name,'r(402-scale)=%.0f'%r,'from d=%d step 5:'%rng[0]); print(' '.join(out))
