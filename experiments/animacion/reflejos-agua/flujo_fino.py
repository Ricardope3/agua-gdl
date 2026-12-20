#!/usr/bin/env python3
"""Fine flow: the moving part only (frame minus the pixel's time median), 64 px patches at 1080 wide, shift from one
frame to the next. flujo_fino.py <video> [frames=120] [slice png]. Prints, per zone, velocity px/frame and how steady
its direction is; writes zoomed space-time slices (time down, 4 px per frame)."""
import sys,subprocess,numpy as np
W,H=1080,1528; FF='/opt/homebrew/bin/ffmpeg'
n=int(sys.argv[2]) if len(sys.argv)>2 else 120
r=subprocess.run([FF,'-v','error','-i',sys.argv[1],'-frames:v',str(n),'-vf',f'scale={W}:{H}:flags=area,crop={W}:{int(H*.56)}:0:{int(H*.44)}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE).stdout
h=int(H*.56); rgb=np.frombuffer(r,np.uint8).reshape(-1,h,W,3); Y=rgb[...,0]*.299+rgb[...,1]*.587+rgb[...,2]*.114
Y=Y.astype(np.float32); D=Y-np.median(Y,axis=0)
y0=int(H*.44)
ZON={'surf .48-.56':(.48,.56),'surf .56-.64':(.56,.64),'surf .64-.72':(.64,.72),'rocks .76-.88':(.76,.88),'floor .90-.99':(.90,.99)}
B=64; wy=np.hanning(B)[:,None]*np.hanning(B)[None,:]
def shift(a,b):
    A=np.fft.rfft2(a*wy); Bf=np.fft.rfft2(b*wy); R=A.conj()*Bf; R/=np.abs(R)+1e-3
    c=np.fft.irfft2(R,s=a.shape); i=np.unravel_index(np.argmax(c),c.shape); dy,dx=i
    if dy>B//2: dy-=B
    if dx>B//2: dx-=B
    return dx,dy,c[i]
print('zone            locked   dx      dy     |v|   same-dir-as-prev  right% left% down% up%')
for z,(a,b) in ZON.items():
    r0=int(a*H)-y0; r1=int(b*H)-y0; v=[]
    for py in range(r0,r1-B+1,B):
        for px in range(0,W-B+1,B):
            prev=None
            for t in range(0,n-1):
                p=D[t,py:py+B,px:px+B]; q=D[t+1,py:py+B,px:px+B]
                if np.abs(p).mean()<3 or np.abs(q).mean()<3: prev=None; continue
                dx,dy,pk=shift(p,q)
                if pk<.12 or (abs(dx)>20 or abs(dy)>20): prev=None; v.append((np.nan,np.nan,0)); continue
                same=np.nan if prev is None or (dx==0 and dy==0) or prev==(0,0) else float(dx*prev[0]+dy*prev[1]>0)
                v.append((dx,dy,same)); prev=(dx,dy)
    v=np.array(v,dtype=np.float64); ok=~np.isnan(v[:,0])
    if ok.sum()<10: print(f'{z:15s} too little motion'); continue
    dx,dy=v[ok,0],v[ok,1]; mv=(dx!=0)|(dy!=0)
    print(f'{z:15s} {ok.mean():5.2f}  {dx.mean():+5.2f}  {dy.mean():+5.2f}  {np.hypot(dx,dy).mean():5.2f}   {np.nanmean(v[ok,2]):5.2f}            {(dx>0).mean():4.2f} {(dx<0).mean():4.2f} {(dy>0).mean():4.2f} {(dy<0).mean():4.2f}   moving {mv.mean():.2f}')
if len(sys.argv)>3:
    xs=rgb[:,int(H*.56)-y0,270:810]; ys=rgb[:,int(H*.47)-y0:int(H*.75)-y0,540]
    xs=np.repeat(xs,4,axis=0); ys=np.repeat(ys,4,axis=0)
    pad=np.zeros((xs.shape[0],8,3),np.uint8); img=np.concatenate([xs,pad,ys],1)
    subprocess.run([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{img.shape[1]}x{img.shape[0]}','-i','-',sys.argv[3]],input=img.tobytes())
