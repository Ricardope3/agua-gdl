# medir_rayos.py <video> <med plate png> [out.npy]: where the rays converge, how many, how wide, how long they live
import numpy as np, subprocess, sys
vid,medp=sys.argv[1:3]; F0,F1=(int(sys.argv[4]),int(sys.argv[5])) if len(sys.argv)>5 else (120,299); W,H=1080,1528
def rd(args,n=-1):
    raw=subprocess.run(['ffmpeg','-v','error']+args+['-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE,stdin=subprocess.DEVNULL).stdout
    return np.frombuffer(raw,dtype=np.uint8).reshape(n,H,W,3)
med=rd(['-i',medp])[0].astype(np.int16)
a=rd(['-i',vid,'-vf',f"select='between(n\\,{F0}\\,{F1})',scale={W}:{H}:flags=area"]).astype(np.int16)
ray=(a[...,0]>205)&(a[...,1]>215)&(med[...,0]<175)&((a[...,0]-med[...,0])>50)
ray[:, :int(.47*H)]=False
F=len(a); print('frames',F,'ray pixel fraction of the scene below .47: %.4f'%ray[:,int(.47*H):].mean())
# lifetime of a lit pixel
sub=ray[:,::5,::5]; runs=[]
d=np.diff(np.concatenate([np.zeros((1,)+sub.shape[1:],np.int8),sub.astype(np.int8),np.zeros((1,)+sub.shape[1:],np.int8)]),axis=0)
for yy,xx in zip(*np.where(sub.any(axis=0))):
    s=np.where(d[:,yy,xx]==1)[0]; e=np.where(d[:,yy,xx]==-1)[0]; runs+=list(e-s)
runs=np.array(runs); print('pixel on-run frames: p25 %d median %d p75 %d p95 %d'%tuple(np.percentile(runs,[25,50,75,95])))
# rays crossing rows, widths
for fy in (.50,.55,.60,.65,.70,.75,.80,.85,.90,.95):
    ws=[];cnt=[]
    for f in range(0,F,4):
        v=ray[f,int(fy*H)].astype(np.int8); dd=np.diff(np.concatenate([[0],v,[0]])); s=np.where(dd==1)[0]; e=np.where(dd==-1)[0]; ws+=list(e-s); cnt.append(len(s))
    ws=np.array(ws) if ws else np.array([0]); print('row %.2f: rays crossing mean %.1f max %d, width px p25 %.0f median %.0f p90 %.0f'%(fy,np.mean(cnt),np.max(cnt),np.percentile(ws,25),np.median(ws),np.percentile(ws,90)))
# direction field: structure tensor of the ray mask per 90 px block, averaged over frames
r=ray.astype(np.float32); gx=r[:,:,2:]-r[:,:,:-2]; gy=r[:,2:,:]-r[:,:-2,:]; gx=gx[:,1:-1]; gy=gy[:,:,1:-1]
B=90; lines=[]
for by in range(int(.48*H),H-B,B):
    for bx in range(0,W-B,B):
        sx=gx[:,by:by+B,bx:bx+B]; sy=gy[:,by:by+B,bx:bx+B]
        jxx=(sx*sx).sum(); jyy=(sy*sy).sum(); jxy=(sx*sy).sum()
        if jxx+jyy<4000: continue
        th=.5*np.arctan2(2*jxy,jxx-jyy)   # gradient direction; the ray runs perpendicular
        coh=np.hypot(jxx-jyy,2*jxy)/(jxx+jyy)
        if coh<.5: continue
        lines.append((bx+B/2,by+B/2,np.cos(th),np.sin(th),coh))
L=np.array(lines); print('blocks with a clear direction',len(L))
n=L[:,2:4]; b=(n*L[:,:2]).sum(1); wgt=L[:,4]
vp=np.linalg.lstsq(n*wgt[:,None],b*wgt,rcond=None)[0]; res=np.abs(n@vp-b)
keep=res<np.percentile(res,75); vp2=np.linalg.lstsq(n[keep],b[keep],rcond=None)[0]
print('vanishing point uv all %s robust %s  residual px median %.0f'%(np.round(vp/[W,H],3),np.round(vp2/[W,H],3),np.median(np.abs(n[keep]@vp2-b[keep]))))
for (x,y,c,s,coh) in L[:0]: print('   block x %.2f y %.2f ray angle from vertical %.0f deg'%(x/W,y/H,np.degrees(np.arctan2(-s,c)) if False else np.degrees(np.arctan(-(-s)/c)) if abs(c)>1e-6 else 90))
print('ray colour mean',np.round(a[ray].mean(axis=0)),' share with R>240:',round(float((a[ray][:,0]>240).mean()),2))
dens=ray.mean(axis=0); print('density by x (rows .5-.95), x1000:',[round(float(dens[int(.5*H):int(.95*H),int(x*W):int((x+.1)*W)].mean()*1000),1) for x in np.arange(0,1,.1)])
if len(sys.argv)>3 and sys.argv[3]!='-': np.save(sys.argv[3],dens.astype(np.float32))
