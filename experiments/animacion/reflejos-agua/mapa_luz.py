#!/usr/bin/env python3
"""Where the light on the water falls: mapa_luz.py <a.mp4> [b.mp4] [frames]
Share of lit pixels (bright cyan or white: G>225 and B>238) in a grid of 7 row bands (.44-.72) by 10 columns, in per cent,
over every 3rd frame; with two videos, a's table then b's. Both are read at 540 px wide."""
import sys,subprocess,numpy as np
n=int(sys.argv[3]) if len(sys.argv)>3 else 150
def lit(p):
    r=subprocess.run(['/opt/homebrew/bin/ffmpeg','-v','error','-i',p,'-vf',"select='not(mod(n\\,3))*lt(n\\,%d)',scale=540:764:flags=area"%n,'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,stdin=subprocess.DEVNULL).stdout
    a=np.frombuffer(r,np.uint8).reshape(-1,764,540,3); m=((a[...,1]>225)&(a[...,2]>238)).mean(0)
    return np.array([[100*m[int(y*764):int((y+.04)*764),x*54:(x+1)*54].mean() for x in range(10)] for y in np.arange(.44,.72,.04)])
for p in sys.argv[1:3]:
    if p.isdigit(): break
    print(p.split('/')[-1]); t=lit(p)
    for i,row in enumerate(t): print('%.2f '%(.44+.04*i)+' '.join('%5.1f'%v for v in row))
