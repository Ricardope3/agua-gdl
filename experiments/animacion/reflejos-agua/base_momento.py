#!/usr/bin/env python3
"""A drawing for the water shader, taken whole from one moment: base_momento.py <ref dir> <plates dir> <variant> [frame]
The source's shapes change slowly but completely (a patch is another shape two seconds later), so a base pieced
together from different moments (base_nitida.py) cuts every large shape at its block seams. This one takes the
moment with the least light on the water (rays, glow, sparkles; rows .50-.72) and the per-pixel median by brightness
of 13 consecutive frames there (a ray lasts about 4 frames, the drawing moves a few px in 13), at 2160x3056.
Near water (above row .60): flat fills without outlines (see DRAW below); far water (below .64) barely moves and is
shown as drawn. Page pixels fall back to soft<n>.png. Writes softmo<n>.png and prints the frame it chose; with
a frame given and OUT=mb, mc or md it writes one of the other three drawn moments the shader takes turns with.
The setting used in the end is HYBRID=1 FAR0=.95: the centre frame as drawn everywhere, and only the pixels that
are light take the flat fill under them (README, «How the picture is made»)."""
import sys,subprocess,numpy as np
ref,tex,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); W,H=2160,3056; FF='/opt/homebrew/bin/ffmpeg'
def rd(args,w,h):
    r=subprocess.run([FF,'-v','error']+args+['-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,stdin=subprocess.DEVNULL).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,h,w,3)
LUM=np.array([2,5,1])
if len(sys.argv)>4: f0=int(sys.argv[4])
else:
    a=rd(['-i',f'{ref}/v{n}.mp4','-vf','scale=270:382:flags=area'],270,382)[:,int(.50*382):int(.72*382)].astype(np.int16)
    lit=((a[...,1]>225)&(a[...,2]>238))|((a[...,0]>225)&(a[...,1]>225)); s=lit.reshape(len(a),-1).mean(1)
    k=np.convolve(s,np.ones(13)/13,'valid'); f0=int(np.argmin(k[20:-20]))+20+6
    print('light share per frame: min %.4f median %.4f max %.4f; least-lit 13 frames centred on %d (%.4f)'%(s.min(),np.median(s),s.max(),f0,k.min()))
y0,y1=int(.27*H)//2*2,int(.83*H)//2*2; h=y1-y0
st=rd(['-i',f'{ref}/v{n}.mp4','-vf',f"select='between(n\\,{f0-6}\\,{f0+6})',crop={W}:{h}:0:{y0}",'-fps_mode','passthrough'],W,h)
srt=np.argsort((st.astype(np.int32)@LUM).astype(np.int16),axis=0); o=srt[len(st)//2]
# light is always brighter than the drawing and comes and goes: a pale pixel whose darkest frames of the 13 are much
# darker is light (a thick ray stays 8 frames and survives the median); it becomes unknown and is filled from around it
dark=np.take_along_axis(st,srt[2][None,...,None],0)[0]
import os
FARRAW=os.environ.get('FARRAW')=='1'; FARWHITE=os.environ.get('FARWHITE')=='1'
# FARRAW=1: the far water is the centre frame as drawn (its white dots and dashes are drawing, not light; only where the far water has no rays or glow)
# FARWHITE=1: darker frame as below, but white that survives it stays (dots that hold still)
far=st[len(st)//2].copy() if FARRAW else np.take_along_axis(st,srt[4][None,...,None],0)[0].copy()   # far water barely moves: a darker frame of the 13 drops most of its rays
import os
# HYBRID=1: the plate is the centre frame as drawn (its outlines, textures and steady white dots), and only the pixels that are
# light (a ray or glint that flickers, or a pixel nearest a LIGHT colour that names a fill) take the flat fill found under them
HYBRID=os.environ.get('HYBRID')=='1'
raw=st[len(st)//2].copy() if HYBRID else np.take_along_axis(st,o[None,...,None],0)[0]; del st
# flat fills: every pixel takes the nearest colour of the drawing (DRAW), or of the light over it (LIGHT, which names the
# fill it lies on; -1 = unknown: white cores, the page). A majority vote in a 7x7 window, twice, removes the thin
# outlines and speckle; unknown pixels take the majority of what surrounds them, growing 6 px a pass. The shader reads
# the result with linear filtering and no posterise: a posterise after a colour blur invents a third colour along every
# edge (cream beside blue went grey and the cream shapes shrank; pale share at rows .52-.56 of video 3: 44 % against 64 %).
DRAW={1:[(3,159,201),(33,177,213),(69,177,213),(123,195,219),(189,201,219),(183,207,201),(255,243,213),(236,241,228),(237,171,153),(135,207,3),(75,171,129),(40,149,125),(136,184,163)],
      2:[(93,177,213),(129,189,219),(237,177,159),(201,201,201),(3,135,183),(45,159,195),(255,243,213),(93,171,135),(134,195,57),(28,142,121),(183,207,195)],
      3:[(195,207,213),(249,237,207),(75,177,207),(93,183,213),(135,195,213),(165,201,213)]}[n]
LIGHT={1:[((105,228,248),2),((165,240,252),3),((255,255,255),-1)],2:[((105,228,248),0),((165,240,252),1),((255,255,255),-1)],
       3:[((123,207,231),3),((129,225,243),3),((153,255,255),4),((189,255,255),4),((255,255,255),-1)]}[n]
cols=np.array(DRAW+[c for c,_ in LIGHT],np.int32); tgt=np.array(list(range(len(DRAW)))+[t for _,t in LIGHT],np.int16)
lab=np.empty((h,W),np.int16); isl=np.zeros((h,W),bool)
for r0 in range(0,h,128):
    d=((raw[r0:r0+128].astype(np.int32)[:,:,None,:]-cols)**2).sum(3); a=d.argmin(2); lab[r0:r0+128]=tgt[a]; isl[r0:r0+128]=(a>=len(DRAW))&(tgt[a]>=0)
page=raw.min(2)>235; lab[page]=-1
flick=(raw[...,0]>200)&((raw.astype(np.int32)@LUM-dark.astype(np.int32)@LUM)>8*int(os.environ.get('FLICK','40'))); lab[flick]=-1; del dark
isl|=flick
if HYBRID: page=page.copy()
def box(m,r):
    c=np.cumsum(np.pad(m.astype(np.int32),((r+1,r),(0,0))),0); m=c[2*r+1:]-c[:-2*r-1]
    c=np.cumsum(np.pad(m,((0,0),(r+1,r))),1); return c[:,2*r+1:]-c[:,:-2*r-1]
def vote(lab,r,only_unknown=False):
    best=np.zeros(lab.shape,np.int32); out=lab.copy()
    for k in range(len(DRAW)):
        c=box(lab==k,r); m=c>best; best[m]=c[m]; out[m]=k
    out[best==0]=-1
    return np.where(lab<0,out,lab) if only_unknown else np.where(best>0,out,lab)
R=int(os.environ.get('VOTE','3'))
for _ in range(2): lab=vote(lab,R)
for _ in range(int(os.environ.get('GROW','30'))):
    if not (lab<0).any(): break
    lab=vote(lab,6,True)
near=np.array(DRAW,np.float32)[np.maximum(lab,0)]
if HYBRID:
    isl=box(isl,2)>0   # the light's soft rim goes with it
    big=box(page,12)>375   # the page is a large white area; small steady white dots are drawing and stay
    near=np.where(isl[...,None],near,raw.astype(np.float32)); lab=np.where(isl,lab,np.where(big,-1,0))
yy=(np.arange(h)[:,None,None]+y0)/H; F0=float(os.environ.get('FAR0','.60')); f=np.clip((yy-F0)/.04,0,1); f=f*f*(3-2*f)
# the far water keeps its drawing, but light still in it (a pixel nearest a LIGHT colour) is put back to the fill under it
for r0 in range(0,h,128):
    d=((far[r0:r0+128].astype(np.int32)[:,:,None,:]-cols)**2).sum(3).argmin(2); m=d>=len(DRAW)
    if FARRAW: m[:]=False
    if FARWHITE: m&=np.array([t for _,t in LIGHT]+[0])[np.minimum(d-len(DRAW),len(LIGHT)).clip(0)]>=0
    far[r0:r0+128][m]=np.array(DRAW,np.uint8)[np.maximum(lab[r0:r0+128],0)][m]
band=near*(1-f)+far*f
soft=np.repeat(np.repeat(rd(['-i',f'{tex}/soft{n}.png'],W//2,H//2)[0],2,0),2,1).copy()
soft[y0:y1]=np.where((lab<0)[...,None]&((f<.999)|(not(FARRAW or FARWHITE))),soft[y0:y1],np.clip(band+.5,0,255).astype(np.uint8))
print('unknown left: %.4f'%(lab<0).mean())
subprocess.run([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-i','-',f"{tex}/{os.environ.get('OUT','softmo')}{n}.png"],input=soft.tobytes())
