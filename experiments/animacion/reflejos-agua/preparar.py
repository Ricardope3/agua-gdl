# preparar.py <dir con v1..v3.mp4> <dir tex>: placas y paleta por video para el shader.
# Las placas salen de la obra de referencia: se quedan fuera del repo.
import numpy as np, subprocess, sys, json
D,T=sys.argv[1],sys.argv[2]
W,H=1080,1528
def png(a,name):
    subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-i','-',f'{T}/{name}.png'],input=np.ascontiguousarray(np.clip(a,0,255).astype(np.uint8)).tobytes(),check=True)
def frames(n,vf):
    raw=subprocess.run(['ffmpeg','-v','error','-i',f'{D}/v{n}.mp4','-vf',vf,'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE,stdin=subprocess.DEVNULL).stdout
    return np.frombuffer(raw,dtype=np.uint8).reshape(-1,H,W,3)
def box(a,r):
    if r<=0: return a
    c=np.cumsum(np.pad(a,[(r+1,r)]+[(0,0)]*(a.ndim-1),mode='edge'),axis=0); a=(c[2*r+1:]-c[:-2*r-1])/(2*r+1)
    c=np.cumsum(np.pad(a,[(0,0),(r+1,r)]+[(0,0)]*(a.ndim-2),mode='edge'),axis=1); return (c[:,2*r+1:]-c[:,:-2*r-1])/(2*r+1)
def kmeans(x,k,it=25,seed=1):
    rng=np.random.default_rng(seed); c=x[rng.choice(len(x),k,replace=False)].astype(np.float32)
    for _ in range(it):
        d=((x[:,None,:]-c[None])**2).sum(2); l=d.argmin(1)
        for j in range(k):
            m=l==j
            if m.any(): c[j]=x[m].mean(0)
    cnt=np.bincount(l,minlength=k); o=np.argsort(-cnt); return c[o],cnt[o]/len(x)
stds={}; par={}
yy=(np.arange(H)/H)[:,None]
for n in (1,2,3):
    a=frames(n,f'fps=10,scale={W}:{H}:flags=area')
    lum=lambda x:x[...,0]*.299+x[...,1]*.587+x[...,2]*.114
    med=np.median(a,axis=0); Y=lum(a.astype(np.float32))
    ray=np.zeros(a.shape[:3],bool)
    if n==1:
        ray=(a[...,0]>205)&(a[...,1]>215)&(med[...,0]<175)[None]&((a[...,0].astype(np.int16)-med[...,0])>50); ray[:,:int(.47*H)]=False
    # dark and lit plates: the frame at the 10th and 96th luma rank of each pixel, rays left out
    Yr=np.where(ray,lum(med)[None],Y); order=np.argsort(Yr,axis=0); Tn=len(a)
    pick=lambda q:np.take_along_axis(a,order[int(q*(Tn-1))][None,...,None],axis=0)[0].astype(np.float32)
    lo,q80,hi=pick(.10),pick(.80),pick(.97)
    if n==1:   # rays cross the lighter rocks undetected: no lit plates above the floor, a lower rank on it
        hi=pick(.92)
    png(lo,f'lo{n}'); png(hi,f'hi{n}'); png(med,f'med{n}'); png(q80,f'q80{n}'); png(pick(.50),f'q50{n}')
    cov=(a.min(axis=3)<236).mean(axis=0)
    stds[n]=a.astype(np.float32).std(axis=0).mean(axis=2)
    Ylo=lum(lo); Yhi=lum(hi)
    span=Yhi-Ylo; lit=((Yr-Ylo)>(span*.5)).mean(axis=0); lit=np.where(span>10,lit,0.)
    s=frames(n,f"select='eq(n\\,300)+eq(n\\,314)+eq(n\\,328)+eq(n\\,342)',scale={W}:{H}:flags=area").astype(np.float32)
    base=s[0].copy()
    if n==1:   # rays out of the snapshot: lit pixels take the same pixel from a later frame
        for k in (1,2,3):
            rm=(base[...,0]>200)&(base[...,1]>210)&(med[...,0]<190)&((base[...,0]-med[...,0])>40)&(yy>.455)
            for dx,dy in ((2,0),(-2,0),(0,2),(0,-2),(4,0),(-4,0)): rm|=np.roll(np.roll(rm,dy,0),dx,1)
            base[rm]=s[k][rm]
    png(base,f'base{n}')
    # smooth base for the warp: time median (no baked ripple) with some of the mean, holes above the water filled outward
    soft=base.copy(); ok=(base.min(axis=2)<236)|(yy>.50)
    for cand in (pick(.30),lo):   # a hole takes the pixel's own colour from a frame where the water covered it
        m=(~ok)&(cand.min(axis=2)<236); soft[m]=cand[m]; ok=ok|m
    for _ in range(60):
        acc=np.zeros_like(soft); cnt=np.zeros((H,W,1))
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            o=np.roll(np.roll(ok,dy,0),dx,1); acc+=np.roll(np.roll(soft,dy,0),dx,1)*o[...,None]; cnt+=o[...,None]
        new=(~ok)&(cnt[...,0]>0); soft[new]=(acc/np.maximum(cnt,1))[new]; ok=ok|new
    png(soft,f'soft{n}')
    # glow: share of time a water pixel is bright cyan (r) or has a pale core (g)
    Ymed=lum(med); br=(a[...,1]>225)&(a[...,2]>235)&(a[...,0]<236)&(Ymed<200)[None]
    fx=np.zeros((H,W,3),np.float32); fx[...,0]=br.mean(axis=0)*255; fx[...,1]=(br&(a[...,0]>170)).mean(axis=0)*255
    rd=box(ray.mean(axis=0)[...,None],14)[...,0]; fx[...,2]=np.clip(rd/max(np.percentile(rd,99.5),1e-6),0,1)*255
    gb=box(fx[...,:1]/255,18)[...,0]; gbn=np.clip(gb/max(np.percentile(gb,99.7),1e-6),0,1)*255
    png(fx,f'fx{n}'); print(n,'glow share rows',[round(float(fx[int(H*y),:,0].mean()/255),3) for y in (.46,.5,.55,.6,.65,.7)])
    # text: always covered, above the waterline; outline = mask boundary
    tm=(cov>.97)&(yy<.452); 
    er=tm.copy()
    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)): er&=np.roll(np.roll(tm,dy,0),dx,1)
    aux2=np.zeros((H,W,3),np.float32); aux2[...,0]=tm*255; aux2[...,1]=(tm&~er)*255; aux2[...,2]=gbn; png(aux2,f'txt{n}')
    aux=np.zeros((H,W,3),np.float32); aux[...,0]=cov*255; aux[...,1]=lit*255
    np.save(f'{T}/aux{n}.npy',aux)
    # palette of the water band and text, from spread frames
    px=a[::12][:, int(.30*H):int(.72*H):3, ::3].reshape(-1,3).astype(np.float32); px=px[px.min(1)<236]
    rng=np.random.default_rng(0); px=px[rng.choice(len(px),40000,replace=False)]
    c,f=kmeans(px,24)
    # outline colour: darkest frequent cluster
    par[n]={'pal':[[round(float(v)/255,4) for v in col] for col in c],'frac':[round(float(v),3) for v in f]}
    print(n,'palette',' '.join('#%02x%02x%02x'%tuple(int(v) for v in col) for col in c))
m=box(stds[3][...,None],6)[...,0]
wm=np.clip((m-5)/(14-5),0,1)*np.clip((0.74-yy)/0.06,0,1)
for n in (1,2,3):
    aux=np.load(f'{T}/aux{n}.npy'); aux[...,2]=wm*255; png(aux,f'aux{n}')
json.dump(par,open(f'{T}/params.json','w'))
