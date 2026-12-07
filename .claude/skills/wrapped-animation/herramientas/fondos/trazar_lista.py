# trazar_lista.py <genres-list recording.mp4> <outdir>: trace the top of the list's background (plantilla.html, ARC_TT and ARC_T).
# Reads 6 s of the recording from 3.5 s at 30 fps, scaled to 402 x 874, top 260 rows. For each moment in TT: mean of 13 frames, colours turned back into heights
# (rampa_lista.inv; e = 0 before the palette cut at 6.685 s, 1 after it), then a grid every 4 px (101 x 63), one byte per cell, base64.
# What the recording shows of the background: everything except the island, the record dot, the clock, the status icons, the pill's text and the buttons' glyphs.
# The pill and the two round buttons only darken what is under them: out = 0.35 * background + 19.2 per channel (least squares on pixel pairs across the pill's
# top and bottom edges at four moments: 0.348-0.372 and 16.9-19.6), so they are undone before inverting. Cells with a large inversion error count as hidden.
# Hidden cells are filled by diffusion from the cells around them (4-neighbour mean, 4000 passes). Rows from 200 px down are ground (the title sits there).
# Writes arc_t.js (the two lines for plantilla.html), tabs.npy, tabs.png (heights; hidden cells marked in the lower row) and prints how much was seen.
import sys,subprocess,base64,numpy as np,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import png,rampa_lista as lr
REC,OUT=sys.argv[1:3]; H,Wd=260,402
raw=subprocess.run(['ffmpeg','-v','error','-nostdin','-ss','3.5','-t','6','-i',REC,'-vf','fps=30,scale=402:874,crop=402:260:0:0','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
r=np.frombuffer(raw,np.uint8).reshape(-1,H,Wd,3); print('frames read:',len(r))
Y,X=np.mgrid[0:H,0:Wd]
def rr(x0,x1,y0,y1,rad):   # rounded rectangle
    dx=np.maximum(np.maximum(x0+rad-X,X-(x1-rad)),0); dy=np.maximum(np.maximum(y0+rad-Y,Y-(y1-rad)),0); return (np.hypot(dx,dy)<=rad)&(X>=x0)&(X<=x1)&(Y>=y0)&(Y<=y1)
HARD=rr(87,251,11,53,21)|(np.hypot(X-274,Y-32)<22)|((X>=28)&(X<=74)&(Y>=22)&(Y<=42))|((X>=296)&(X<=378)&(Y>=22)&(Y<=42))
TT=[(4.1,0),(4.5,0),(4.9,0),(5.3,0),(5.7,0),(6.1,0),(6.45,0),(7.15,1),(7.5,1),(7.9,1),(8.3,1),(8.7,1),(9.1,1)]
def trace(t,e):
    i=int(round((t-3.5)*30)); im=r[i-6:i+7].astype(float).mean(0); p0,p1=(86,316) if e==0 else (99,302)
    pill_out=rr(p0-2,p1+2,66,110,22); pill_in=rr(p0+3,p1-3,71,105,17); text=(X>=p0+6)&(X<=p1-6)&(Y>=78)&(Y<=99)
    b_out=(np.hypot(X-32,Y-88)<23)|(np.hypot(X-369,Y-88)<23); b_in=(np.hypot(X-32,Y-88)<17)|(np.hypot(X-369,Y-88)<17); glyph=((abs(X-32)<12)|(abs(X-369)<12))&(abs(Y-88)<13)
    dark=(pill_in&~text)|(b_in&~glyph); src=np.where(dark[...,None],np.clip((im-19.2)/.35,0,255),im)
    F,er=lr.inv(src,e); hid=HARD|((pill_out|b_out)&~dark)|(er>(32 if e else 28))
    low=Y>=200; F[low]=0; hid&=~low; seen=~hid
    G=np.where(seen,F,F[seen].mean())
    for _ in range(4000):
        P=np.pad(G,1,mode='edge'); G=np.where(seen,F,(P[:-2,1:-1]+P[2:,1:-1]+P[1:-1,:-2]+P[1:-1,2:])/4)
    P=np.pad(G,1,mode='edge'); G=sum(P[a:a+H,b:b+Wd] for a in range(3) for b in range(3))/9
    return G[0:252:4,0:404:4],hid[0:252:4,0:404:4],100*seen[:200].mean(),np.median(er[seen&~low&~dark]),np.median(er[dark&seen])
tabs=[];hs=[]
for t,e in TT:
    g,h,pc,e1,e2=trace(t,e); tabs.append(g); hs.append(h); print('%.2f s: background seen on %.1f %% of the top 200 rows; inversion error (median of 255) in the open %.1f, under pill and buttons %.1f'%(t,pc,e1,e2))
A=np.clip(np.array(tabs),0,1); np.save(OUT+'/tabs.npy',A); print('grid',A.shape[2],'x',A.shape[1],'| rms height change between neighbours:',' '.join('%.3f'%np.sqrt(((a-b)**2).mean()) for a,b in zip(A,A[1:])))
q=(A*255).round().astype(np.uint8)
open(OUT+'/arc_t.js','w').write('const ARC_TT = ['+', '.join('%g'%t for t,_ in TT)+'], ARC_GW = %d, ARC_GH = %d;   // recording times of the grids below; each grid is ARC_GW by ARC_GH cells, 4 recording px apart\n'%(A.shape[2],A.shape[1])
 +'const ARC_T = ['+', '.join('"'+base64.b64encode(g.tobytes()).decode()+'"' for g in q)+'].map(s => Uint8Array.from(atob(s), c => c.charCodeAt(0)));\n')
row=lambda L:np.concatenate([np.repeat(np.repeat(x,2,0),2,1) for x in L],1)
png.save(OUT+'/tabs.png',np.stack([np.concatenate([row(list(q)),row([np.where(h,255,g//2).astype(np.uint8) for g,h in zip(q,hs)])],0)]*3,2))
