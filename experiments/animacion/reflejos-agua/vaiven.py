#!/usr/bin/env python3
"""How the water's pattern sways and how fast it stops resembling itself: vaiven.py <video> [frames=150]
Twelve vertical strips (16 px wide, averaged) through the water, at the video's own size scaled to 2160 wide. For each
band and each lag in frames: the vertical shift that best lines a strip up with itself later (median of |shift|, px at
2160), and how well it then matches (correlation, 1 = same pattern). A pattern that only wobbles keeps a high match
at long lags; one that is replaced loses it."""
import sys,subprocess,numpy as np
v=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 150
W,H=2160,3056; FF='/opt/homebrew/bin/ffmpeg'; xs=[int(W*(.12+.07*i)) for i in range(12)]
y0,y1=int(.49*H),int(.73*H); h=y1-y0
r=subprocess.run([FF,'-v','error','-i',v,'-frames:v',str(n),'-vf',f'scale={W}:{H}:flags=bicubic,crop={W}:{h}:0:{y0},format=gray','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE).stdout
g=np.frombuffer(r,np.uint8).reshape(-1,h,W).astype(np.float32); T=len(g)
st=np.stack([g[:,:,x:x+16].mean(2) for x in xs],1)            # T, strips, h
BANDS={'.49-.57':(0,int(.08*H)),'.57-.65':(int(.08*H),int(.16*H)),'.65-.73':(int(.16*H),h)}
print('band      lag  |shift| px   match   match with no shift')
for name,(a,b) in BANDS.items():
    for lag in (2,5,10,20,40,80):
        sh=[];mt=[];m0=[]
        for t in range(0,T-lag,4):
            for s in range(len(xs)):
                p=st[t,s,a:b]; q=st[t+lag,s,a:b]; p=p-p.mean(); q=q-q.mean()
                if p.std()<4 or q.std()<4: continue
                best=(-2,0)
                for d in range(-40,41):
                    pa=p[max(0,d):len(p)+min(0,d)]; qa=q[max(0,-d):len(q)+min(0,-d)]
                    c=float((pa*qa).sum()/(np.sqrt((pa*pa).sum()*(qa*qa).sum())+1e-6))
                    if c>best[0]: best=(c,d)
                    if d==0: m0.append(c)
                sh.append(abs(best[1])); mt.append(best[0])
        print(f'{name}  {lag:3d}   {np.median(sh):5.1f}  p90 {np.percentile(sh,90):5.1f}   {np.mean(mt):.2f}    {np.mean(m0):.2f}')
