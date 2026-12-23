#!/usr/bin/env python3
"""Which colours of the drawing a stretch of water shows, and how fine its pattern is:
tonos_tiempo.py <variant> <video.mp4> [frames=120] [y0 y1 as fractions, default .48 .60]
Every 4th frame at 1080 wide: share of the window in each DRAW colour (base_momento.py's), the share that is light, and the
number of colour changes met along 100 px of a row (a busy tangle of bands scores high, flat areas low)."""
import sys,subprocess,re,os,numpy as np
n=int(sys.argv[1]); v=sys.argv[2]; N=int(sys.argv[3]) if len(sys.argv)>3 else 120
y0,y1=(float(sys.argv[4]),float(sys.argv[5])) if len(sys.argv)>5 else (.48,.60); W,H=1080,1528; FF='/opt/homebrew/bin/ffmpeg'
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'base_momento.py')).read()
DRAW=eval(re.search(r'DRAW=(\{.*?\})\[n\]',src,re.S).group(1))[n]; LIGHT=[c for c,_ in eval(re.search(r'LIGHT=(\{.*?\})\[n\]',src,re.S).group(1))[n]]
K=len(DRAW); cols=np.array(DRAW+LIGHT,np.int32)
r=subprocess.run([FF,'-v','error','-i',v,'-vf',f"select='lt(n\\,{N})*not(mod(n\\,4))',scale={W}:{H}:flags=area,crop={W}:{int((y1-y0)*H)}:0:{int(y0*H)}",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,stdin=subprocess.DEVNULL).stdout
a=np.frombuffer(r,np.uint8).reshape(-1,int((y1-y0)*H),W,3).astype(np.int32)
lab=np.stack([((f[:,:,None,:]-cols)**2).sum(3).argmin(2) for f in a])
sh=[(lab==k).mean() for k in range(K)]; chg=(lab[:,:,1:]!=lab[:,:,:-1]).mean()*100
print('colours '+' '.join('%2d'%round(100*s) for s in sh)+' | light %2d | changes per 100 px %.1f'%(round(100*(lab>=K).mean()),chg))
