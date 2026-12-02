# trazar_fondos.py <rings recording.mp4> <petals recording.mp4> <outdir>: trace the rings' top set and the petals (plantilla.html: RINGT, PETA, PETB).
# Each recording is read at 60 fps, scaled to 402 x 874. A moment is the mean of 5 frames. The two round buttons only darken what is under them
# (out = 0.33 * background + 22: least squares on pixel pairs across their rims at five moments gave 0.29-0.36 and 19-26) and are undone; the island, the clock,
# the status icons, the round logo, the buttons' glyphs and rims, the rings recording's scrubber at the right edge, its lower left below 770 px (no effect: only the top 95 rows are kept) and the petals recording's «next» button and
# label are hidden. The picture is cut into 4 x 4 px cells (100 x 218); a cell with fewer than 6 seen pixels is hidden and filled by diffusion (1,500 passes).
# Rings: the top 95 rows at the times in TT. Petals: a 2.8 s loop of 14 grids 0.2 s apart, each the mean of two moments 2.8 s apart; rows 0-69 and 120-217.
# Colours are stored as one byte into a 255-colour palette (k-means). Writes tablas.js (the four lines for plantilla.html) and prints the palette errors.
import sys,subprocess,base64,numpy as np
from scipy.cluster.vq import kmeans2
def load(p):
    raw=subprocess.run(['ffmpeg','-v','error','-nostdin','-i',p,'-vf','fps=60,scale=402:874:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,874,402,3)
Y,X=np.mgrid[0:874,0:402]
def rr(x0,x1,y0,y1,rad):
    dx=np.maximum(np.maximum(x0+rad-X,X-(x1-rad)),0); dy=np.maximum(np.maximum(y0+rad-Y,Y-(y1-rad)),0); return (np.hypot(dx,dy)<=rad)&(X>=x0)&(X<=x1)&(Y>=y0)&(Y<=y1)
rb=np.minimum(np.hypot(X-32,Y-88),np.hypot(X-370,Y-88)); glyph=((abs(X-32)<13)|(abs(X-370)<14))&(abs(Y-88)<13)
DARK=(rb<17.5)&~glyph
HARD=rr(122,281,11,54,21)|((X>=36)&(X<=98)&(Y>=19)&(Y<=45))|((X>=288)&(X<=383)&(Y>=19)&(Y<=45))|(np.hypot(X-201,Y-88)<20)|((rb<23)&~DARK)
EXTRA={'rings':(X>=391)&(Y<330)|(Y>770)&(X<300),'petals':(np.hypot(X-44,Y-826)<27)|((X>=18)&(X<=70)&(Y>=768)&(Y<=803))}
def clean(a,name,t):
    i=int(round(t*60)); im=a[i-2:i+3].astype(float).mean(0); im=np.where(DARK[...,None],np.clip((im-22)/.33,0,255),im); hid=HARD|EXTRA[name]
    w=(~hid)[:872,:400].reshape(218,4,100,4).sum((1,3)); s=(im*(~hid)[...,None])[:872,:400].reshape(218,4,100,4,3).sum((1,3))
    seen=w>=6; F=np.where(seen[...,None],s/np.maximum(w,1)[...,None],0); G=np.where(seen[...,None],F,F[seen].mean(0))
    for _ in range(1500):
        P=np.pad(G,((1,1),(1,1),(0,0)),mode='edge'); G=np.where(seen[...,None],F,(P[:-2,1:-1]+P[2:,1:-1]+P[1:-1,:-2]+P[1:-1,2:])/4)
    return G,seen
def vq(frames,name):
    pts=frames.reshape(-1,3); np.random.seed(1); cb,_=kmeans2(pts[::7],255,minit='++',iter=25)
    cb=np.clip(cb.round(),0,255); idx=np.empty(len(pts),np.uint8)
    for s in range(0,len(pts),20000): idx[s:s+20000]=((pts[s:s+20000,None,:]-cb[None])**2).sum(2).argmin(1)
    print(name,frames.shape,'palette error %.2f of 255 (mean abs)'%np.abs(cb[idx]-pts).mean()); return cb.astype(np.uint8),idx.reshape(frames.shape[:-1])
def js(name,cb,idx):
    return 'const %s_P = "%s", %s = [%s].map(b64);\n'%(name,base64.b64encode(cb.tobytes()).decode(),name,', '.join('"'+base64.b64encode(g.tobytes()).decode()+'"' for g in idx))
def main(RINGS,PETALS,OUT):
    out=''
    a=load(RINGS); TT=[1.0,1.2,1.4,1.6,1.9,2.2,2.5,2.8,3.1,3.4,3.7,4.0,4.3,4.6]; F=[]
    for t in TT: g,seen=clean(a,'rings',t); F.append(g[:95])
    print('rings: seen %.1f %% of the cells in the top 95 rows'%(100*seen[:95].mean()))
    cb,idx=vq(np.array(F),'RINGT'); out+='const RINGT_TT = [%s], RINGT_GW = 100, RINGT_GH = 95;\n'%', '.join('%g'%t for t in TT)+js('RINGT',cb,idx)
    a=load(PETALS); L=[]; dif=[]
    for k in range(14):
        g0,seen=clean(a,'petals',1.2+.2*k); g1,_=clean(a,'petals',4.0+.2*k); L.append((g0+g1)/2); dif.append(np.abs(g0-g1).mean())
    print('petals: seen %.1f %% of the cells in rows 0-69, %.1f %% in rows 120-217; twins 2.8 s apart differ by (mean abs of 255):'%(100*seen[:70].mean(),100*seen[120:].mean()),' '.join('%.1f'%d for d in dif))
    L=np.array(L)
    for nm,sl in (('PETA',slice(0,70)),('PETB',slice(120,218))): cb,idx=vq(L[:,sl],nm); out+=js(nm,cb,idx)
    open(OUT+'/tablas.js','w').write(out); print('tablas.js:',len(out),'bytes')
if __name__=='__main__': main(*sys.argv[1:4])
