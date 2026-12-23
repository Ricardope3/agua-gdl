# comparar.py <ref.mp4> <mine.mp4> <outprefix>: numbers and a side-by-side sheet (reference left, recreation right)
import numpy as np, subprocess, sys
ref,mine,out=sys.argv[1:4]; w,h=270,382
def load(p):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f'scale={w}:{h}:flags=area','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE,stdin=subprocess.DEVNULL).stdout
    return np.frombuffer(raw,dtype=np.uint8).reshape(-1,h,w,3).astype(np.float32)
A,B=load(ref),load(mine); n=min(len(A),len(B)); A,B=A[:n],B[:n]
bands={'text':(105,172),'surf':(172,235),'mid':(235,300),'rock':(300,382)}
def stats(a):
    g=a.mean(axis=3); d=np.abs(np.diff(g,axis=0)); o={}
    for k,(y0,y1) in bands.items():
        o[k]=dict(mot=d[:,y0:y1].mean(),std=g[:,y0:y1].std(axis=0).mean(),rgb=a[:,y0:y1].mean(axis=(0,1,2)),
                  lag=[np.abs(g[l:,y0:y1]-g[:n-l,y0:y1]).mean() for l in (2,5,10,30,60)],
                  white=(a[:,y0:y1].min(axis=3)>235).mean(), sat=(a[:,y0:y1].max(axis=3)-a[:,y0:y1].min(axis=3)).mean(),
                  grad=(np.abs(np.diff(g[::20,y0:y1],axis=2)).mean()+np.abs(np.diff(g[::20,y0:y1],axis=1)).mean()))
    return o
sa,sb=stats(A),stats(B)
print(f'{"band":5s} {"":4s} motion  tstd   white  sat    grad   rgb              lag2  lag5  lag10 lag30 lag60')
for k in bands:
    for nm,s in (('ref',sa[k]),('mine',sb[k])):
        print(f'{k:5s} {nm:4s} {s["mot"]:6.2f} {s["std"]:6.2f} {s["white"]:6.3f} {s["sat"]:6.1f} {s["grad"]:6.2f} {np.round(s["rgb"]).astype(int)}  '+' '.join(f'{x:5.2f}' for x in s['lag']))
# plates: median, std, max of each, mean abs difference
for nm,f in (('median',lambda x:np.median(x[::6],axis=0)),('tstd',lambda x:x[::3].std(axis=0)),('p95',lambda x:np.percentile(x[::6],95,axis=0)),('p05',lambda x:np.percentile(x[::6],5,axis=0))):
    pa,pb=f(A),f(B); print(f'plate {nm:6s} mean abs diff: all {np.abs(pa-pb)[105:].mean():5.2f}  '+'  '.join(f'{k} {np.abs(pa-pb)[y0:y1].mean():5.2f}' for k,(y0,y1) in bands.items()))
# colour histogram distance (16^3 bins) per band
for k,(y0,y1) in bands.items():
    def hist(a):
        q=(a[::10,y0:y1].reshape(-1,3)//16).astype(np.int64); hh=np.bincount(q[:,0]*256+q[:,1]*16+q[:,2],minlength=4096).astype(np.float64); return hh/hh.sum()
    print(f'colour histogram overlap {k}: {np.minimum(hist(A),hist(B)).sum():.3f}')
subprocess.run(['ffmpeg','-v','error','-y','-i',ref,'-i',mine,'-filter_complex',"[0]scale=540:764[a];[1]scale=540:764[b];[a][b]hstack,select='eq(n\\,60)+eq(n\\,300)+eq(n\\,540)',crop=iw:ih*0.74:0:ih*0.26,tile=1x3",'-frames:v','1','-update','1',out+'-sheet.png'],stdin=subprocess.DEVNULL)
