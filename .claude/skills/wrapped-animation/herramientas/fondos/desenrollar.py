import sys,numpy as np; S=sys.argv[1]; sys.path.insert(0,S+'/n'); sys.path.insert(0,S+'/l'); import png,lr
CX,CY=208.,42.
def asp(b): return np.interp(b,[0,68,145,400],[2.8,2.8,1.7,1.7])
Y,X=np.mgrid[0:874,0:402]; M=np.zeros((874,402),bool)
for x0,x1,y0,y1 in ((84,256,8,56),(250,298,8,56),(24,78,16,48),(292,384,18,48),(80,322,62,114)): M|=(X>=x0)&(X<=x1)&(Y>=y0)&(Y<=y1)
for cx,cy in ((31,88),(369,88)): M|=np.hypot(X-cx,Y-cy)<25
r=np.load(S+'/l/rec.npy')
TH=np.arange(-110,111,5); B=np.arange(0,174,6)
def table(t,e):
    i=int(round((t-3.5)*30)); im=r[i-6:i+7].astype(float).mean(0)[:125]; F,er=lr.inv(im.astype(np.uint8),e)
    th=np.radians(TH); T=np.full((len(B),len(TH)),np.nan)
    for bi,b in enumerate(B):
        for ti,a in enumerate(th):
            acc=[]
            for db in (-2,0,2):
                for da in (-.03,0,.03):
                    x=CX+asp(b+db)*(b+db)*np.sin(a+da); y=CY+(b+db)*np.cos(a+da)
                    if 0<=x<402 and 0<=y<249 and not M[int(y),int(x)]:
                        xi=min(199,int(x*200/402)); yi=min(124,int(y*436/874))
                        if er[yi,xi]<40: acc.append(F[yi,xi])
            if len(acc)>=3: T[bi,ti]=np.mean(acc)
    return T
def fill(T):
    T=T.copy(); n=len(TH)
    for bi in range(len(B)):
        v=~np.isnan(T[bi])
        if v.sum()>=2: T[bi]=np.interp(np.arange(n),np.where(v)[0],T[bi][v])
    ok=[bi for bi in range(len(B)) if not np.isnan(T[bi]).any()]
    for bi in range(len(B)):
        if np.isnan(T[bi]).any(): T[bi]=T[min(ok,key=lambda k:abs(k-bi))]
    return T
out={}
for t,e in ((4.6,0),(5.4,0),(6.3,0),(7.2,1),(8.0,1),(8.8,1)):
    T=table(t,e); print(t,'valid %.0f%%'%(100*(~np.isnan(T)).mean())); out[t]=fill(T)
np.save(S+'/l/tabs.npy',np.array([out[k] for k in sorted(out)]))
ks=sorted(out); print('rms between keyframes:',' '.join('%.3f'%np.sqrt(((out[a]-out[b])**2).mean()) for a,b in zip(ks,ks[1:])),'| first-last %.3f'%np.sqrt(((out[ks[0]]-out[ks[-1]])**2).mean()))
# best theta/b shift between 4.6 and 6.3
a,b=out[4.6],out[6.3]
for s in (-2,-1,0,1,2):
    print('theta shift',s*5,'deg rms %.3f'%np.sqrt(((np.roll(a,s,1)[:,3:-3]-b[:,3:-3])**2).mean()),'| b shift',s*6,'rms %.3f'%np.sqrt(((np.roll(a,s,0)[3:-3]-b[3:-3])**2).mean()))
img=np.concatenate([np.repeat(np.repeat((out[k]*255).astype(np.uint8),8,0),8,1) for k in ks],1); png.save(S+'/l/tabs.png',np.stack([img]*3,2))
