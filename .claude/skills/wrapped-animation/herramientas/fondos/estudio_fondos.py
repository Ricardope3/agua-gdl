# estudio_fondos.py <step> ...: the measurements behind trazar_fondos.py (fifth loop, 2 Dec 2026). Run them in this order on a new background.
#   tiras   <rec.mp4> <out.png> <x1,x2,...> [rows]   time-position strips: for each column x (402 wide), the top `rows` rows (default 430) over time, 20 fps,
#                                                     6 px per frame, time to the right. Bands that tilt alike move together; bands that merge do not.
#   botones <rec.mp4> <t1,t2,...>                     how the two round buttons darken the background: out = k * background + c across each rim.
#   medio   <rec.mp4> rings|petals <t0> <t1>          how far a held-out frame midway between two keyframes is from their blend, for spacings 0.2 and 0.4 s:
#                                                     plain crossfade, and with the picture carried along a flow (rings: radial from (20, -344); petals: a
#                                                     search over (vx, vy) per fan). Tells how many keyframes are needed and whether a flow helps.
#   bucle   <rec.mp4> petals <t0> <t1> <lag>          mean difference between cleaned frames `lag` s apart, and 0.1 s apart for scale.
#   nuestro <rec.mp4> rings|petals <frame.png> <rec-time> <row0> <row1>   ours against the recording: mean abs colour difference (of 255) over cell rows
#                                                     row0-row1 (4 px each) on the cells the recording shows. The frame is a 1080 x 1920 shot of plantilla.html.
# Everything works on cleaned 4 px cells (trazar_fondos.clean). Needs numpy and scipy; ffmpeg on the path.
import sys,os,subprocess,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import png,trazar_fondos as tf
from scipy.ndimage import map_coordinates
step,REC=sys.argv[1:3]; A=sys.argv[3:]
gy,gx=np.mgrid[0:218,0:100].astype(float); PX=gx*4+2; PY=gy*4+2
def samp(G,dx,dy): return np.stack([map_coordinates(G[...,c],[gy+dy/4,gx+dx/4],order=1,mode='nearest') for c in range(3)],-1)
def grids(name,t0,t1):
    a=tf.load(REC); ts=np.round(np.arange(t0,t1+1e-6,.1),2); out=[]
    for t in ts: g,seen=tf.clean(a,name,t); out.append(g)
    return np.array(out),seen
if step=='tiras':
    raw=subprocess.run(['ffmpeg','-v','error','-nostdin','-i',REC,'-vf','fps=20,scale=402:874:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    a=np.frombuffer(raw,np.uint8).reshape(-1,874,402,3); rows=int(A[2]) if len(A)>2 else 430; ks=[]
    for x in map(int,A[1].split(',')): ks+=[np.repeat(a[:,:rows,x-2:x+3].mean(2).transpose(1,0,2),6,axis=1),np.full((rows,6,3),255.)]
    png.save(A[0],np.concatenate(ks,1).astype(np.uint8)); print('frames',len(a),'| strips at x =',A[1])
elif step=='botones':
    a=tf.load(REC); Y,X=tf.Y,tf.X
    for cx in (32,370):
        ins=[];out=[]
        for t in map(float,A[0].split(',')):
            i=int(round(t*60)); im=a[i-4:i+5].astype(float).mean(0); ang=np.arctan2(Y-88,X-cx); r=np.hypot(X-cx,Y-88)
            for k in range(24):
                s=(ang>=-np.pi+k*np.pi/12)&(ang<-np.pi+(k+1)*np.pi/12); ins.append(im[s&(r>13.5)&(r<16.5)].mean(0)); out.append(im[s&(r>23)&(r<26)].mean(0))
        ins=np.array(ins).ravel(); out=np.array(out).ravel(); M=np.vstack([out,np.ones_like(out)]).T; k,c=np.linalg.lstsq(M,ins,rcond=None)[0]
        print('button at x %d: k %.3f c %.1f residual %.1f (of 255)'%(cx,k,c,np.sqrt(((M@[k,c]-ins)**2).mean())))
elif step=='medio':
    name=A[0]; g,seen=grids(name,float(A[1]),float(A[2])); n=len(g)
    def mid(sp,reg,flow):
        es=[]
        for k in range(0,n-sp,sp):
            dx,dy=flow(sp*.05); es.append(np.abs(.5*samp(g[k],-dx,-dy)+.5*samp(g[k+sp],dx,dy)-g[k+sp//2])[reg].mean())
        return np.mean(es)
    if name=='rings':
        reg=seen&(PY<452); rx=PX-20; ry=PY+344; rn=np.hypot(rx,ry)
        for sp in (2,4):
            for v in (0,8,12,16,22): print('rings, spacing %.1f s, radial %2d px/s: mid-frame error %.2f of 255'%(sp*.1,v,mid(sp,reg,lambda d:(rx/rn*d*v,ry/rn*d*v))))
        for lo,hi in ((0,400),(400,450),(450,500),(500,550),(550,620),(620,760)):
            band=reg&(rn>=lo)&(rn<hi)
            if band.sum()>=50: e,v=min((mid(4,band,lambda d:(rx/rn*d*v,ry/rn*d*v)),v) for v in range(0,60,4)); print(' %d-%d px from the centre: best radial speed %d px/s (error %.2f, %d cells)'%(lo,hi,v,e,band.sum()))
    else:
        for sp in (2,4):
            for nm,reg in (('top',seen&(PY<260)),('bottom',seen&(PY>660)),('left',seen&(PY>500)&(PY<=660))):
                res=[(mid(sp,reg,lambda d:(d*vx,d*vy)),vx,vy) for vx in range(-50,51,10) for vy in range(-40,41,10)]; b=min(res); z=[e for e,vx,vy in res if vx==0 and vy==0][0]
                print('petals %s, spacing %.1f s: crossfade %.2f of 255; best flow (%d, %d) px/s %.2f'%(nm,sp*.1,z,b[1],b[2],b[0]))
elif step=='bucle':
    g,seen=grids(A[0],float(A[1]),float(A[2])); L=int(round(float(A[3])*10))
    print('frames %s s apart differ by (mean abs of 255):'%A[3],' '.join('%.2f'%np.abs(g[i]-g[i+L])[seen].mean() for i in range(0,len(g)-L,8)),'| 0.1 s apart: %.2f'%np.abs(g[0]-g[1])[seen].mean())
elif step=='nuestro':
    name,frame,t,r0,r1=A[0],A[1],float(A[2]),int(A[3]),int(A[4]); a=tf.load(REC)
    ga,seen=tf.clean(a,name,np.floor(t*10)/10); gb,_=tf.clean(a,name,np.floor(t*10)/10+.1); w=t*10-np.floor(t*10); ref=ga*(1-w)+gb*w
    raw=subprocess.run(['ffmpeg','-v','error','-nostdin','-i',frame,'-vf','scale=400:872:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    o=np.frombuffer(raw,np.uint8).reshape(872,400,3).astype(float).reshape(218,4,100,4,3).mean((1,3)); d=np.abs(o-ref).mean(2)[r0:r1]
    print('%s at %.3f s, cell rows %d-%d: ours differs by %.1f of 255 on %d seen cells'%(name,t,r0,r1,d[seen[r0:r1]].mean(),seen[r0:r1].sum()))
