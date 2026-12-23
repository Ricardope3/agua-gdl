#!/usr/bin/env python3
"""Rays left in a drawn moment: sin_rayos.py <plates dir> <variant> <plate name>...
base_momento.py takes the light off a frame, but away from the least-lit moment pieces of the cream rays survive.
A ray is thin and a drawn dot or the page is not: cream that an opening of R px removes and that lies more than G px
from what it keeps is replaced, with 3 px around it, by the same pixel of the base moment, softmo<n>.png. Rewrites <name><n>.png and prints the share replaced."""
import sys,subprocess,numpy as np
tex,n,names=sys.argv[1],sys.argv[2],sys.argv[3:]; W,H=2160,3056; R=12; G=14; FF='/opt/homebrew/bin/ffmpeg'
def rd(p): return np.frombuffer(subprocess.run([FF,'-v','error','-i',p,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,stdin=subprocess.DEVNULL).stdout,np.uint8).reshape(H,W,3).copy()
def box(m,r):   # how many pixels of m lie in the (2r+1) square around each pixel
    c=np.pad(m.astype(np.int32),((r+1,r),(r+1,r))).cumsum(0).cumsum(1); k=2*r+1
    return c[k:,k:]-c[:-k,k:]-c[k:,:-k]+c[:-k,:-k]
base=rd(f'{tex}/softmo{n}.png')
for name in names:
    a=rd(f'{tex}/{name}{n}.png'); cream=a[...,:2].min(2)>224
    solid=box(box(cream,R)==(2*R+1)**2,R)>0            # what an opening keeps (a square one: a round dot loses its corners)
    for _ in range(G): solid=(box(solid,1)>0)&cream     # ... grown back inside the cream, so a dot is whole again and a ray joined to the page keeps only a stub
    thin=box(cream&~solid,3)>0
    a[thin]=base[thin]
    subprocess.run([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-i','-',f'{tex}/{name}{n}.png'],input=a.tobytes())
    print(f'{name}{n}: cream {cream.mean():.4f}, replaced {thin.mean():.4f}')
