#!/usr/bin/env python3
"""A base without the light: limpiar.py <ref dir> <plates dir> <variant>
Where the snapshot plate (soft<n>.png) is lit (glow, sparkle, ray: pale cyan to white), the pixel is taken from the
nearest frame in time where it is not. Shapes stay sharp because whole neighbourhoods come from one frame."""
import sys,subprocess,numpy as np
ref,tex,n=sys.argv[1],sys.argv[2],int(sys.argv[3])
W,H=1080,1528; FF='/opt/homebrew/bin/ffmpeg'; y0,y1=int(.40*H),int(.80*H); h=y1-y0
def png_read(p):
    r=subprocess.run([FF,'-v','error','-i',p,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE).stdout
    return np.frombuffer(r,np.uint8).reshape(H,W,3).copy()
def png_write(a,p): subprocess.run([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-i','-',p],input=a.astype(np.uint8).tobytes())
soft=png_read(f'{tex}/soft{n}.png')
r=subprocess.run([FF,'-v','error','-i',f'{ref}/v{n}.mp4','-vf',f"select='between(n\\,180\\,420)*not(mod(n\\,3))',scale={W}:{H}:flags=area,crop={W}:{h}:0:{y0}",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE).stdout
fr=np.frombuffer(r,np.uint8).reshape(-1,h,W,3); mid=len(fr)//2
def cyan(a):
    a=a.astype(np.int16); R,G,B=a[...,0],a[...,1],a[...,2]
    return ((B>228)&(G>208)&(R<236))|(a.min(axis=-1)>232)
def cream(a):
    a=a.astype(np.int16); R,G,B=a[...,0],a[...,1],a[...,2]
    return (R>222)&(G>212)&(B>165)&(R>=B-4)
def grow(m,k=2):
    o=m.copy()
    for dx in range(-k,k+1):
        for dy in range(-k,k+1): o|=np.roll(np.roll(m,dy,0),dx,1)
    return o
# light is what is pale only some of the time: a pad or a disc that is always pale belongs to the drawing
Lc=np.stack([cyan(f) for f in fr]); Cc=np.stack([cream(f) for f in fr])
fL=Lc.mean(0); fC=Cc.mean(0)
def lit_i(i): return grow((Lc[i]&(fL<.85))|(Cc[i]&(fC<.45)))
base=soft[y0:y1].copy(); b0=base.copy()
need=grow((cyan(base)&(fL<.85))|(cream(base)&(fC<.45))); done=~need; print('lit share of the band',round(float(need.mean()),3))
for i in sorted(range(len(fr)),key=lambda i:abs(i-mid)):
    take=(~done)&(~lit_i(i)); base[take]=fr[i][take]; done|=take
    if done.all(): break
print('left lit',round(float((~done).mean()),4))
# despeckle only what was patched: 3x3 median over space
st=np.stack([np.roll(np.roll(base,dy,0),dx,1) for dy in (-1,0,1) for dx in (-1,0,1)]); medf=np.median(st,axis=0).astype(np.uint8)
gm=grow(need,1); base[gm]=medf[gm]
out=soft.copy(); out[y0:y1]=base; png_write(out,f'{tex}/soft{n}.png')
