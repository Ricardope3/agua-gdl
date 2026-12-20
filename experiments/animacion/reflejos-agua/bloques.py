#!/usr/bin/env python3
"""Is the water one picture being displaced, or a picture being redrawn? bloques.py <video.mp4> [frames=150] [y0 y1 as fractions, default .48 .62] [block=24]
At 1080 wide, for lags of 2, 5, 10 and 20 frames: every block of the band is searched for in the later frame within
+-16 px. Prints, per lag, the blocks' median correlation as they lie and after the best shift (a displaced picture
comes back, a redrawn one does not), the median shift across and down, the share of blocks that moved at all, and
how alike the shifts of neighbouring blocks are, one block and four blocks apart (water wrinkles block by block;
a sheet that sways moves whole neighbourhoods together)."""
import sys,subprocess,numpy as np
v=sys.argv[1]; N=int(sys.argv[2]) if len(sys.argv)>2 else 150
y0,y1=(float(sys.argv[3]),float(sys.argv[4])) if len(sys.argv)>4 else (.48,.62); B=int(sys.argv[5]) if len(sys.argv)>5 else 24
W,H=1080,1528; R=16; FF='/opt/homebrew/bin/ffmpeg'; h=int((y1-y0)*H)//B*B; w=(W-2*R-40)//B*B; top=int(y0*H); x0=(W-w)//2
r=subprocess.run([FF,'-v','error','-i',v,'-vf',f"select='lt(n\\,{N})',scale={W}:{H}:flags=area,crop={w+2*R}:{h+2*R}:{x0-R}:{top-R}",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,stdin=subprocess.DEVNULL).stdout
a=np.frombuffer(r,np.uint8).reshape(-1,h+2*R,w+2*R,3).astype(np.int16); n=len(a); by,bx=h//B,w//B
def blk(m): return m.reshape(by,B,bx,B,-1).sum((1,3,4))
def corr(p,q):
    p=p.reshape(by,B,bx,B).transpose(0,2,1,3).reshape(by,bx,-1).astype(np.float64); q=q.reshape(by,B,bx,B).transpose(0,2,1,3).reshape(by,bx,-1).astype(np.float64)
    p-=p.mean(2,keepdims=True); q-=q.mean(2,keepdims=True); return (p*q).sum(2)/np.sqrt((p*p).sum(2)*(q*q).sum(2)+1e-6)
print(f'{n} frames, band rows {y0}-{y1}, {by}x{bx} blocks of {B} px')
print('lag | corr as it lies, after best shift | median |dx| |dy| px | moved | neighbours alike: 1 block, 4 blocks')
for L in (2,5,10,20):
    c0=[];c1=[];DX=[];DY=[]
    for t in range(0,n-L,max(1,(n-L)//12)):
        A=a[t,R:R+h,R:R+w]; best=np.full((by,bx),1e18); sx=np.zeros((by,bx),int); sy=np.zeros((by,bx),int)
        for dy in range(-R,R+1,2):
            for dx in range(-R,R+1,2):
                s=blk(np.abs(A-a[t+L,R+dy:R+dy+h,R+dx:R+dx+w]))+.3*(abs(dx)+abs(dy))*B     # a small price on distance: a flat block stays put
                k=s<best; best[k]=s[k]; sx[k]=dx; sy[k]=dy
        g=a[t].sum(2); g2=a[t+L].sum(2); c0.append(corr(g[R:R+h,R:R+w],g2[R:R+h,R:R+w]))
        m=np.zeros((h,w))
        for j in range(by):
            for i in range(bx): m[j*B:(j+1)*B,i*B:(i+1)*B]=g2[R+sy[j,i]+j*B:R+sy[j,i]+(j+1)*B,R+sx[j,i]+i*B:R+sx[j,i]+(i+1)*B]
        c1.append(corr(g[R:R+h,R:R+w],m)); DX.append(sx); DY.append(sy)
    c0,c1,DX,DY=map(np.array,(c0,c1,DX,DY)); mv=(DX!=0)|(DY!=0)
    def alike(d):     # mean distance between two blocks' shifts d blocks apart sideways, over the mean shift length (0 = move together, about 1.4 = unrelated)
        e=np.hypot(DX[:,:,d:]-DX[:,:,:-d],DY[:,:,d:]-DY[:,:,:-d]).mean(); return e/max(np.hypot(DX,DY).mean(),1e-6)
    print('%3d | %.2f  %.2f | %4.1f %4.1f | %2d%% | %.2f %.2f'%(L,np.median(c0),np.median(c1),np.median(np.abs(DX[mv])) if mv.any() else 0,np.median(np.abs(DY[mv])) if mv.any() else 0,round(100*mv.mean()),alike(1),alike(4)))
