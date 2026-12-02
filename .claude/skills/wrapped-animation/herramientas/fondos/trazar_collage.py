# trazar_collage.py <playlists recording.mp4> <outdir>: trace the collage slide's own background (plantilla.html, COL_G, COL_LOW, COL_S).
# The whirlpool is fully visible only for about 0.1 s, between the end of the slide push and the first tile. One frame is used: 17.033 s (the push still has
# 34 px to go, so the settled picture is this frame moved up 34 px of 874; measured below). Colours are kept as they are (5 x 5 mean against the grain), not
# turned into heights: the list's ramp inverts this frame with a median error of 4 of 255 but turns the broad orange glow red (the picture is blurred after
# the ramp, so mixed colours fall off it). Removed by diffusion from the cells around: the title (rows 206-246, x 72-330) and the progress bar (rows 848-868, x 10-64).
# Two grids: every 3 px for rows 138-642 (the rings) and every 12 px for rows 618-858 (the faint green lower part).
# Motion: later frames are compared with the traced frame scaled about (201, 420 - 34) on the strips that tiles and text never cover (rows 205-223 and 558-595),
# every 0.5 s; the best scale per moment is COL_S. Prints the difference with and without the scale.
import sys,subprocess,base64,numpy as np
REC,OUT=sys.argv[1:3]
def grab(ss,t,fps):
    vf=('fps=%d,'%fps if fps else '')+'scale=402:874'
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-nostdin','-ss',str(ss),'-t',str(t),'-i',REC,'-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout,np.uint8).reshape(-1,874,402,3)
def blur(a,k=2):
    P=np.pad(a,((k,k),(k,k),(0,0)),mode='edge'); return sum(P[i:i+a.shape[0],j:j+a.shape[1]] for i in range(2*k+1) for j in range(2*k+1))/(2*k+1)**2
r6=grab(16.95,.4,0); base=blur(r6[5].astype(np.float32)); print('60 fps frames read:',len(r6),'| traced frame: 16.95 + 5/60 s')
Yg,Xg=np.mgrid[0:874,0:402]; hid=((Yg>=206)&(Yg<=246)&(Xg>=72)&(Xg<=330))|((Yg>=848)&(Yg<=868)&(Xg>=10)&(Xg<=64)); G=base.copy()
for _ in range(1500):
    P=np.pad(G,((1,1),(1,1),(0,0)),mode='edge'); G=np.where(hid[...,None],(P[:-2,1:-1]+P[2:,1:-1]+P[1:-1,:-2]+P[1:-1,2:])/4,base)
print('cells filled: %.1f %% of rows 138-858'%(100*hid[138:859].mean()))
g1=G[138:643:3,0:402:3]; lo=blur(G,5)[618:859:12,0:402:12]
def samp(img,x,y):
    x=np.clip(x,0,400.999); y=np.clip(y,0,872.999); i=x.astype(int); j=y.astype(int); fx=(x-i)[...,None]; fy=(y-j)[...,None]
    return img[j,i]*(1-fx)*(1-fy)+img[j,i+1]*fx*(1-fy)+img[j+1,i]*(1-fx)*fy+img[j+1,i+1]*fx*fy
r=grab(16.9,5.4,10).astype(np.float32); ys=np.r_[205:224:2,558:596:2]; Y,X=np.meshgrid(ys.astype(np.float32),np.arange(1,402,2,dtype=np.float32),indexing='ij')
def c(T,s,dy): return np.abs(samp(base,(X-201)/s+201,(Y-420)/s+420-dy)-T).mean()
tab=[]
for k in range(6,52,5):
    T=r[k-1:k+2].mean(0)[ys][:,1:402:2]; b=min((c(T,s,dy),s,dy) for s in np.arange(.97,1.09,.0025) for dy in (-36,-35,-34,-33,-32)); tab.append((16.9+k/10,b[1]))
    print('%.1f s: scale %.4f, shift %d px, difference %.1f of 255 (unscaled %.1f)'%(16.9+k/10,b[1],b[2],b[0],c(T,1,-34)))
b64=lambda a:base64.b64encode(np.clip(a.round(),0,255).astype(np.uint8).tobytes()).decode()
open(OUT+'/col_g.js','w').write('const COL_GW = %d, COL_GH = %d, COL_LW = %d, COL_LH = %d, COL_S = [[17.03, 1], %s];\n'%(g1.shape[1],g1.shape[0],lo.shape[1],lo.shape[0],', '.join('[%.1f, %.4g]'%x for x in tab))
 +'const COL_G = b64u8("'+b64(g1)+'"), COL_LOW = b64u8("'+b64(lo)+'");\n')
print('grids',g1.shape,lo.shape)
