# trazar_caja.py <playlists/albums recording.mp4> <outdir> [layers]: trace the crate slide's own background (plantilla.html, CR_*).
# The picture moves fast (a frame differs from the one 0.5 s later by about 19 of 255) and is neither a colour cycle over a fixed shape (one colour loop with
# a phase per pixel: 58 of 255 left over) nor exactly periodic (near-repeat at 6.67 s, 11 left over; a periodic series with six harmonics leaves 8; the grain
# floor is 1.6). So the stretch our scene uses is traced as it is: 35.1-41.7 s of the recording at 15 fps, scaled to 201 x 437, a cell every 3 px (6 px of
# 402) for rows 52-349, each the mean of 3 x 3 px. Hidden cells (the covers' box, the pill and buttons, the texts and anything bright beside them) are filled per frame by diffusion from the
# cells around them (58 % of the grid, most of it behind the covers). The frames x cells x 3 table is then cut to its mean and its strongest layers (singular vectors): each layer is one picture and one
# curve over time. Frames where a swinging cover crosses the side strips are left out of the layers and their curve values are interpolated.
# Prints what the layers leave over on the cells the recording shows, for several counts, and writes cr.js for the count asked for (default 10; plantilla.html uses 14).
import sys,subprocess,base64,numpy as np
np.seterr(all='ignore')   # this numpy build warns on every matrix product (divide by zero, overflow) although the results are finite
REC,OUT=sys.argv[1:3]; R=int(sys.argv[3]) if len(sys.argv)>3 else 10; T0,DUR,FPS=35.1,6.6,15
raw=subprocess.run(['ffmpeg','-v','error','-nostdin','-ss',str(T0),'-t',str(DUR),'-i',REC,'-vf','fps=%d,scale=201:437'%FPS,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
r=np.frombuffer(raw,np.uint8).reshape(-1,437,201,3).astype(np.float32); n=len(r); print('frames read:',n)
P=np.pad(r,((0,0),(1,1),(1,1),(0,0)),mode='edge'); b=sum(P[:,i:i+437,j:j+201] for i in range(3) for j in range(3))/9
ys=np.arange(52,352,3); xs=np.arange(0,201,3); g=b[:,ys][:,:,xs]; GH,GW=len(ys),len(xs); Yc,Xc=np.meshgrid(ys,xs,indexing='ij')
hid=((Xc>=26)&(Xc<=178)&(Yc>=93)&(Yc<=251))|((Yc<=64)&(Xc>=44)&(Xc<=160))|((Yc<=64)&((Xc<=30)|(Xc>=170)))
# under the covers the texts sit on ground: there a cell is hidden only when something bright is within 4 px of it (a glyph, or a band's end), frame by frame
lum=b.mean(3)>36;   # ground is 28; a text line fading in is dim, and none of it may stay in the trace
Pd=np.pad(lum,((0,0),(4,4),(4,4))); near=np.zeros_like(lum)
for i in range(9):
    for j in range(9): near|=Pd[:,i:i+437,j:j+201]
hid=hid[None]|(near[:,ys][:,:,xs]&((Yc>=250)&(Xc>=12)&(Xc<=189))[None])
print('grid %d x %d; hidden cells %.1f %%'%(GW,GH,100*hid.mean()))
cen=r[:,110:240,45:160].reshape(n,-1); d=np.r_[0,np.abs(np.diff(cen,axis=0)).mean(1)]; tt=T0+np.arange(n)/FPS
sw=(d>3)&(tt>39.5); ok=np.ones(n,bool)
for i in np.where(sw)[0]: ok[max(0,i-3):i+6]=0
print('frames left out (cover swinging):',' '.join('%.2f'%x for x in tt[~ok]))
F=g.copy(); h3=hid[...,None]
for _ in range(600):
    Q=np.pad(F,((0,0),(1,1),(1,1),(0,0)),mode='edge'); F=np.where(h3,(Q[:,:-2,1:-1]+Q[:,2:,1:-1]+Q[:,1:-1,:-2]+Q[:,1:-1,2:])/4,g)
A=F.reshape(n,-1).astype(np.float64); mean=A[ok].mean(0); U,sv,Vt=np.linalg.svd(A[ok]-mean,full_matrices=False); seen=np.repeat(~hid.any(0).reshape(-1),3)
print('left over on seen cells, by layers kept (mean abs of 255):',' '.join('%d:%.1f'%(k,np.abs((U[:,:k]*sv[:k])@Vt[:k]-(A[ok]-mean))[:,seen].mean()) for k in (0,2,4,6,8,10,12,16,20)))
V=Vt[:R]; cur=(A-mean)@V.T; idx=np.arange(n)
for k in range(R): cur[~ok,k]=np.interp(idx[~ok],idx[ok],cur[ok,k])
sc=np.abs(V).max(1); Vq=np.round(V/sc[:,None]*127).astype(np.int8); mq=np.clip(mean.round(),0,255).astype(np.uint8)
rec=mq+(cur*sc/127)@Vq.astype(np.float64); print('after rounding to bytes, %d layers, all frames, seen cells: %.1f'%(R,np.abs(rec-A)[:,seen].mean()))
e=np.abs(rec-A)[:,seen].reshape(n,-1).mean(1); print('per frame, every 0.33 s:',' '.join('%.1f:%.1f'%(tt[i],e[i]) for i in range(0,n,5)))
np.save(OUT+'/cr_rec.npy',rec.reshape(n,GH,GW,3).astype(np.float32))
b64=lambda a:base64.b64encode(a.tobytes()).decode()
open(OUT+'/cr.js','w').write('const CR_GW = %d, CR_GH = %d, CR_FPS = %d, CR_N = %d, CR_K = [%s];\n'%(GW,GH,FPS,n,', '.join('%.4g'%(s/127) for s in sc))
 +'const CR_M = b64("'+b64(mq)+'"), CR_V = Int8Array.from(b64("'+b64(Vq.astype(np.uint8))+'"), x => x << 24 >> 24);\n'
 +'const CR_C = ['+', '.join('['+', '.join('%.0f'%x for x in cur[:,k])+']' for k in range(R))+'];\n')
print('bytes of cr.js:',len(open(OUT+'/cr.js').read()))
