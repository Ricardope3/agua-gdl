#!/usr/bin/env python3
"""Where does the moving light go? deriva.py <video> <y0> <y1> [x0 x1] [frames=150]
Cross-correlates the moving part (frame minus the time median) of a region with itself a few frames later and
prints the shift of the peak: px per frame at 1080 wide, + is right / down. A light that changes in place gives 0
at every lag; one that travels gives the same speed at every lag. 'keeps' is how much of the pattern survives."""
import sys,subprocess,numpy as np
v=sys.argv[1]; y0,y1=float(sys.argv[2]),float(sys.argv[3])
x0=float(sys.argv[4]) if len(sys.argv)>4 else 0.; x1=float(sys.argv[5]) if len(sys.argv)>5 else 1.
N=int(sys.argv[6]) if len(sys.argv)>6 else 150
W,H=540,764; FF='/opt/homebrew/bin/ffmpeg'
r=subprocess.run([FF,'-v','error','-i',v,'-frames:v',str(N),'-vf',f'scale={W}:{H}:flags=area','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE).stdout
f=np.frombuffer(r,np.uint8).reshape(-1,H,W)[:,int(y0*H):int(y1*H),int(x0*W):int(x1*W)].astype(np.float32)
f=f-np.median(f,axis=0); h,w=f.shape[1:]
win=np.outer(np.hanning(h),np.hanning(w)).astype(np.float32); F=np.fft.rfft2(f*win)
a0=float((np.fft.irfft2(F*np.conj(F),s=(h,w))[:,0,0]).mean())
for lag in (2,4,8,16):
    c=np.fft.irfft2((F[lag:]*np.conj(F[:-lag])).mean(axis=0),s=(h,w)); c=np.fft.fftshift(c)
    cy,cx=h//2,w//2; R=24; sub=c[cy-R//2:cy+R//2+1,cx-R:cx+R+1]
    iy,ix=np.unravel_index(np.argmax(sub),sub.shape); dy=iy-R//2; dx=ix-R
    def par(m,z,p): 
        d=m-2*z+p; return 0. if d==0 else .5*(m-p)/d
    if 0<ix<sub.shape[1]-1: dx+=par(sub[iy,ix-1],sub[iy,ix],sub[iy,ix+1])
    if 0<iy<sub.shape[0]-1: dy+=par(sub[iy-1,ix],sub[iy,ix],sub[iy+1,ix])
    print(f'lag {lag:2d}: dx {2*dx/lag:+.2f} dy {2*dy/lag:+.2f} px/frame   keeps {sub.max()/a0:.2f}   in place {c[cy,cx]/a0:.2f}')
