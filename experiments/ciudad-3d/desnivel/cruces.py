"""Paso 1. Dónde se cruzan dos calles de OpenStreetMap sin tocarse, y con qué capa pasa cada una. Lee red_*.json, deja cruces.pkl."""
import pickle, json, sys, collections, math, time
from rutas import CASA, OSM, REPO
sys.path.insert(0,str(REPO/'experiments/ciudad-3d'))
import numpy as np
from calles import utm
t0=time.time()
V={}
for f in sorted(OSM.glob('red_*.json')):
    for w in json.loads(f.read_text())['elements']:
        if w['type']=='way' and w['id'] not in V: V[w['id']]=dict(id=w['id'],n=w['nodes'],g=[(a['lon'],a['lat']) for a in w['geometry']],t=w.get('tags',{}))
V=list(V.values())
MAL={None,'footway','path','steps','cycleway','pedestrian','corridor','construction','proposed','bridleway','track','platform','elevator','raceway','rest_area','services'}
W=[w for w in V if w['t'].get('highway') not in MAL]
g=np.array([q for w in W for q in w['g']],float); P=np.asarray(utm(g[:,1],g[:,0]))-np.array([672000,2286500]); i0=np.cumsum([0]+[len(w['g']) for w in W])
def capa(t):
    try: l=float(t.get('layer','0').split(';')[0])
    except ValueError: l=0
    if t.get('bridge') not in (None,'no') and l<=0: l=1 if 'layer' not in t else l
    if t.get('tunnel') not in (None,'no') and l>=0: l=-1
    return l
C=np.array([capa(w['t']) for w in W])
esp=np.array([w['t'].get('bridge') not in (None,'no') or w['t'].get('tunnel') not in (None,'no') or c!=0 for w,c in zip(W,C)])
# segmentos
A=[];B=[];w_=[];k_=[]
for i,w in enumerate(W):
    a,b=i0[i],i0[i+1]; A.append(P[a:b-1]); B.append(P[a+1:b]); w_+= [i]*(b-a-1); k_+=list(range(b-a-1))
A=np.concatenate(A);B=np.concatenate(B);w_=np.array(w_);k_=np.array(k_); print(len(W),len(A),esp.sum(),time.time()-t0)
# índice de cuadros de 100 m
G=collections.defaultdict(list); lo=np.minimum(A,B)//100; hi=np.maximum(A,B)//100
for i,(l,h) in enumerate(zip(lo.astype(int),hi.astype(int))):
    for x in range(l[0],h[0]+1):
        for y in range(l[1],h[1]+1): G[x,y].append(i)
G={k:np.array(v) for k,v in G.items()}
R=set(); out=[]
for i in np.nonzero(esp[w_])[0]:
    l,h=lo[i].astype(int),hi[i].astype(int); q=np.unique(np.concatenate([G[x,y] for x in range(l[0],h[0]+1) for y in range(l[1],h[1]+1)])); q=q[w_[q]!=w_[i]]
    d=B[i]-A[i]; e=B[q]-A[q]; r=A[q]-A[i]; D=d[0]*e[:,1]-d[1]*e[:,0]; ok=np.abs(D)>1e-9
    with np.errstate(all='ignore'): t=(r[:,0]*e[:,1]-r[:,1]*e[:,0])/D; u=(r[:,0]*d[1]-r[:,1]*d[0])/D
    for j in np.nonzero(ok&(t>=0)&(t<=1)&(u>=0)&(u<=1))[0]:
        a,b=w_[i],w_[q[j]]
        if set(W[a]['n'][k_[i]:k_[i]+2])&set(W[b]['n'][k_[q[j]]:k_[q[j]]+2]): continue
        x=A[i]+d*t[j]; key=(min(a,b),max(a,b),round(x[0]/4),round(x[1]/4))
        if key in R: continue
        R.add(key); out.append((int(a),int(k_[i]),float(t[j]),int(b),int(k_[q[j]]),float(u[j]),round(float(x[0]),1),round(float(x[1]),1),abs(float(D[j]))/(math.hypot(*d)*math.hypot(*e[j])+1e-9)))
print(len(out),'cruces a desnivel',time.time()-t0)
print(collections.Counter(tuple(sorted((C[o[0]],C[o[3]]))) for o in out))
pickle.dump(dict(W=W,P=P,i0=i0,C=C,cr=out),open(CASA/'cruces.pkl','wb'))
raro=[o for o in out if C[o[0]]==C[o[3]]]
for o in raro[:25]: print(o[6:],[(W[k]['id'],W[k]['t'].get('highway'),W[k]['t'].get('name'),C[k],W[k]['t'].get('bridge'),W[k]['t'].get('tunnel')) for k in (o[0],o[3])])
