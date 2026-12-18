#!/usr/bin/env python3
"""Rays unrolled: polar.py <video> <out.png> [frames=300] [vx=.5 vy=.30]
Left half: angle (across, -0.9..0.9 rad) against time (down) on arcs at radius .38 and .58 of the width.
Right half: radius (across, .2...9) against time along the rays at angles -0.45, -0.12, 0.10, 0.40 rad."""
import sys,subprocess,numpy as np
W,H=1080,1528; FF='/opt/homebrew/bin/ffmpeg'
n=int(sys.argv[3]) if len(sys.argv)>3 else 300
vx=float(sys.argv[4]) if len(sys.argv)>4 else .5; vy=float(sys.argv[5]) if len(sys.argv)>5 else .30
r=subprocess.run([FF,'-v','error','-i',sys.argv[1],'-frames:v',str(n),'-vf',f'scale={W}:{H}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE).stdout
a=np.frombuffer(r,np.uint8).reshape(-1,H,W,3)
def samp(ang,rr):
    x=np.clip((vx*W+np.sin(ang)*rr*W).astype(int),0,W-1); y=np.clip((vy*H+np.cos(ang)*rr*W).astype(int),0,H-1); return a[:,y,x]
ang=np.linspace(-.9,.9,540); tiles=[samp(ang,np.full(540,r_)) for r_ in (.38,.58)]
left=np.concatenate(tiles,0)
rr=np.linspace(.2,.9,270); t2=[samp(np.full(270,g),rr) for g in (-.45,-.12,.10,.40)]
right=np.concatenate([np.concatenate(t2[:2],1),np.concatenate(t2[2:],1)],0)
img=np.concatenate([left,right],1)
subprocess.run([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{img.shape[1]}x{img.shape[0]}','-i','-',sys.argv[2]],input=img.tobytes())
print(img.shape)
