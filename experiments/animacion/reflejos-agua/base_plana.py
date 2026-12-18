#!/usr/bin/env python3
"""The base the water shader warps: base_plana.py <plates dir> <variant> [medians=2]
Reads softhd<n>.png (base_nitida.py), writes softfl<n>.png at 1080x1528. The source draws its outlines after the warp
(they keep one width however the shapes stretch, and ring every band), so the base must not carry them: scaled to
half size and passed through a 3x3 median, the thin dark lines go and the fills stay flat with clean borders."""
import sys,subprocess,numpy as np
tex,n=sys.argv[1],int(sys.argv[2]); k=int(sys.argv[3]) if len(sys.argv)>3 else 2
W,H=1080,1528; FF='/opt/homebrew/bin/ffmpeg'
r=subprocess.run([FF,'-v','error','-i',f'{tex}/softhd{n}.png','-vf',f'scale={W}:{H}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE).stdout
a=np.frombuffer(r,np.uint8).reshape(H,W,3)
for _ in range(k):
    p=np.pad(a,((1,1),(1,1),(0,0)),mode='edge'); st=np.stack([p[1+dy:1+dy+H,1+dx:1+dx+W] for dy in (-1,0,1) for dx in (-1,0,1)])
    lum=st.astype(np.int32)@np.array([2,5,1]); o=np.argsort(lum,axis=0)[4]            # the median by brightness, colours kept whole
    a=np.take_along_axis(st,o[None,...,None],0)[0]
subprocess.run([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-i','-',f'{tex}/softfl{n}.png'],input=a.tobytes())
