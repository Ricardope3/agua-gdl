#!/usr/bin/env python3
"""The water's base plate at the source's full size, without the light: base_nitida.py <ref dir> <plates dir> <variant>
Writes softhd<n>.png (2160x3056). The drawing under the light is sharp, with dark outlines, and it shifts slowly, so a
time median blurs it and any single frame carries that frame's glow. This cuts the band into blocks and takes each
block from the moment of the clip when it is least lit (fewest glow-cyan, sparkle and ray pixels, most dark outline showing), preferring the same
moment for neighbouring blocks so outlines run on across them; seams are feathered and each block's tone is brought to its neighbourhood's. Where the page covers the scene
it falls back to soft<n>.png doubled."""
import sys,subprocess,numpy as np
ref,tex,n=sys.argv[1],sys.argv[2],int(sys.argv[3])
W,H=2160,3056; FF='/opt/homebrew/bin/ffmpeg'; y0,y1=int(.27*H),int(.82*H); h=y1-y0; A,B,STEP=30,570,9; BW,BH=180,120
def rd(args,shape):
    r=subprocess.run([FF,'-v','error']+args+['-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE).stdout
    return np.frombuffer(r,np.uint8).reshape(shape)
old=rd(['-i',f'{tex}/soft{n}.png','-vf',f'scale={W}:{H}:flags=bicubic'],(H,W,3)).copy()
fr=rd(['-i',f'{ref}/v{n}.mp4','-vf',f"select='between(n\\,{A}\\,{B})*not(mod(n-{A}\\,{STEP}))',crop={W}:{h}:0:{y0}",'-fps_mode','passthrough'],(-1,h,W,3))
T=len(fr); ny,nx=h//BH,W//BW; print('frames',T,'blocks',ny,'x',nx)
def blocks(m): return m[:ny*BH,:nx*BW].reshape(ny,BH,nx,BW).mean((1,3))
S=np.zeros((T,ny,nx),np.float32); PG=[]; DK=[]
for i in range(T):
    a=fr[i].astype(np.int16); R,G,Bc=a[...,0],a[...,1],a[...,2]; mn=np.minimum(np.minimum(R,G),Bc)
    page=mn>244; lit=np.clip((G-150)/70.,0,1)*(R<115)        # glow on a fill, haze included: green up, red still low (pale shapes have red)
    hot=((Bc>238)&(G>226)&~page)|((R>222)&(G>212)&(Bc>165)&~page)   # sparkle cores and cream (rays; discs too, the same in every frame)
    dark=(G<142)&(R<70)&(Bc>140)                              # the drawing's dark-blue outlines: plain to see only where no light hazes them
    S[i]=blocks(lit)+5.*blocks(hot)-6.*blocks(dark); PG.append(blocks(page)); DK.append(float(dark.mean()))
pick=S.argmin(0)
for it in range(6):                                           # neighbours agree unless it costs light
    cost=S.copy()
    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
        nb=np.roll(pick,(dy,dx),(0,1)); cost+=.05*(np.arange(T)[:,None,None]!=nb[None])
    pick=cost.argmin(0)
used=np.unique(pick); print('outline share per frame: min',round(min(DK),3),'max',round(max(DK),3)); print('moments used',len(used),'mean lit share: picked',round(float(np.take_along_axis(S,pick[None],0).mean()),3),'middle frame',round(float(S[T//2].mean()),3))
def blur(a,r):
    c=np.cumsum(np.pad(a,((r+1,r),(0,0)),mode='edge'),0); a=(c[2*r+1:]-c[:-2*r-1])/(2*r+1)
    c=np.cumsum(np.pad(a,((0,0),(r+1,r)),mode='edge'),1); return (c[:,2*r+1:]-c[:,:-2*r-1])/(2*r+1)
acc=np.zeros((h,W,3),np.float32); wsum=np.zeros((h,W),np.float32); pagew=np.zeros((h,W),np.float32)
up=lambda m: np.pad(np.repeat(np.repeat(m,BH,0),BW,1),((0,h-ny*BH),(0,W-nx*BW)),mode='edge')
# blocks from different moments differ in tone: bring each to the tone of its neighbourhood (block means, smoothed)
bm=lambda a: a[:ny*BH,:nx*BW].reshape(ny,BH,nx,BW,3).mean((1,3))
BM={f:bm(fr[f].astype(np.float32)) for f in used}
M=np.zeros((ny,nx,3),np.float32)
for f in used: M[pick==f]=BM[f][pick==f]
Tg=M.copy()
for _ in range(2):
    p=np.pad(Tg,((1,1),(1,1),(0,0)),mode='edge'); Tg=sum(p[1+dy:1+dy+ny,1+dx:1+dx+nx] for dy in (-1,0,1) for dx in (-1,0,1))/9.
for f in used:
    w=blur(up((pick==f).astype(np.float32)),7); a=fr[f].astype(np.float32)
    g=np.clip((Tg+16.)/(BM[f]+16.),.8,1.25); g=np.dstack([blur(up(g[...,c]),45) for c in range(3)])
    acc+=np.clip((a+16.)*g-16.,0,255)*w[...,None]; wsum+=w; pagew+=w*(fr[f].min(2)>244)
base=(acc/np.maximum(wsum,1e-6)[...,None]); pg=np.clip(blur((pagew/np.maximum(wsum,1e-6)>.3).astype(np.float32),2)*3,0,1)[...,None]
out=old.astype(np.float32); band=out[y0:y1]; band[:]=base*(1-pg)+band*pg
k=40; ramp=np.linspace(0,1,k)[:,None,None]
out[y0:y0+k]=old[y0:y0+k]*(1-ramp)+out[y0:y0+k]*ramp; out[y1-k:y1]=out[y1-k:y1]*(1-ramp[::-1])+old[y1-k:y1]*ramp[::-1]
subprocess.run([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-i','-',f'{tex}/softhd{n}.png'],input=np.clip(out,0,255).astype(np.uint8).tobytes())
