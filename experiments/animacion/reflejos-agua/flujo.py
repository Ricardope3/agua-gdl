#!/usr/bin/env python3
"""Does the picture flow or jiggle? flujo.py <ref.mp4> <mine.mp4|-> <out prefix> [frames=150]
Per zone: frame-to-frame shift by phase correlation (px per frame at 540 wide), how far a patch travels in 30 frames
when the shifts are added up (a jiggle adds up to about zero), and space-time slices (time runs down)."""
import sys,subprocess,numpy as np
W,H=540,764
FF='/opt/homebrew/bin/ffmpeg'
def load(p,n):
    r=subprocess.run([FF,'-v','error','-i',p,'-frames:v',str(n),'-vf',f'scale={W}:{H}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE).stdout
    a=np.frombuffer(r,np.uint8).reshape(-1,H,W,3).astype(np.float32)
    return a[...,0]*.299+a[...,1]*.587+a[...,2]*.114, a
ZON={'surf-top':(.47,.55),'surf-mid':(.55,.63),'surf-low':(.63,.72),'rocks':(.74,.88),'floor':(.90,.99)}
def shift(a,b):
    wy=np.hanning(a.shape[0])[:,None]; wx=np.hanning(a.shape[1])[None,:]
    A=np.fft.rfft2((a-a.mean())*wy*wx); B=np.fft.rfft2((b-b.mean())*wy*wx)
    R=A.conj()*B; R/=np.abs(R)+1e-6; c=np.fft.irfft2(R,s=a.shape)
    i=np.unravel_index(np.argmax(c),c.shape); dy,dx=i
    if dy>a.shape[0]//2: dy-=a.shape[0]
    if dx>a.shape[1]//2: dx-=a.shape[1]
    return dx,dy,c[i]
def flow(Y,lag=1):
    out={}
    for z,(y0,y1) in ZON.items():
        r0,r1=int(y0*H),int(y1*H); res=[]
        for cx in range(0,W-96+1,74):
            d=[shift(Y[t,r0:r1,cx:cx+96],Y[t+lag,r0:r1,cx:cx+96]) for t in range(0,len(Y)-lag,1)]
            res.append(d)
        d=np.array(res,dtype=np.float64)   # patch, t, (dx,dy,peak)
        ok=d[...,2]>.08
        dx=np.where(ok,d[...,0],0); dy=np.where(ok,d[...,1],0)
        n=dx.shape[1]//30*30
        tx=np.abs(dx[:,:n].reshape(dx.shape[0],-1,30).sum(2)).mean(); ty=dy[:,:n].reshape(dy.shape[0],-1,30).sum(2)
        out[z]=(ok.mean(),np.abs(dx[ok]).mean() if ok.any() else 0,dy[ok].mean() if ok.any() else 0,(dy[ok]>0).mean() if ok.any() else 0,(dy[ok]<0).mean() if ok.any() else 0,tx,ty.mean())
    return out
n=int(sys.argv[4]) if len(sys.argv)>4 else 150
names=[sys.argv[1]]+([] if sys.argv[2]=='-' else [sys.argv[2]])
data=[load(p,n) for p in names]
print('zone       who   locked |dx|/f  dy/f   down%  up%   |x| travel/30f  y travel/30f')
fl=[flow(d[0]) for d in data]
for z in ZON:
    for k,f in enumerate(fl):
        v=f[z]; print(f'{z:10s} {"ref " if k==0 else "mine"}  {v[0]:5.2f}  {v[1]:5.2f}  {v[2]:+5.2f}  {v[3]:5.2f} {v[4]:5.2f}   {v[5]:6.1f}        {v[6]:+6.1f}')
# slices: y-t at three columns (rows .44-1 of the frame), x-t at four rows
cols=[.25,.5,.75]; rows=[.50,.58,.66,.80]
def yt(rgb,x): return rgb[:, int(.44*H):, int(x*W)].transpose(0,1,2)     # t, y, 3 -> time down, y across
def xt(rgb,y): return rgb[:, int(y*H), :]                                   # t, x, 3
for nm,fn,keys in (('yt',yt,cols),('xt',xt,rows)):
    tiles=[]
    for k in keys:
        tiles.append(np.concatenate([fn(d[1],k) for d in data],1))
    img=np.concatenate(tiles,0).astype(np.uint8)
    subprocess.run([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{img.shape[1]}x{img.shape[0]}','-i','-',f'{sys.argv[3]}-{nm}.png'],input=img.tobytes())
    print(nm,'slices',img.shape[1],'x',img.shape[0],'rows are',keys,'(ref left)')
