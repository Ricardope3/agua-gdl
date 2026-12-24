"""Paso 2. La red cerca de los cruces, en muestras de 6 m o menos: qué calle es, qué puntos se quedan a ras (clavos) y dónde pasa el tren. Lee cruces.pkl, deja muestras.npz y tren.pkl."""
import pickle, sys, time, collections, math, gzip, json, struct
import numpy as np
from scipy import sparse as sp
from scipy.sparse.csgraph import dijkstra, connected_components
from scipy.optimize import linprog
from rutas import S, REPO
t0=time.time(); R_=str(REPO)+'/'
D=pickle.load(open(S+'cruces.pkl','rb')); W,P,i0,C,cr=D['W'],D['P'],D['i0'],D['C'].copy(),D['cr']
CL=dict(busway=7,living_street=5,residential=6,unclassified=6,road=6,tertiary=7,secondary=8,primary=9,trunk=10,motorway=11); clase=np.array([CL[w['t']['highway'].replace('_link','')] for w in W]); link=np.array(['_link' in w['t']['highway'] for w in W])
MED=np.array([0,0,0,0,1.8,2,4.4,3.6,5.25,5.4,5.55,5.7]); mw=MED[clase]; si=lambda w,k: w['t'].get(k) not in (None,'no')
C=np.array([1. if si(w,'bridge') and c<=0 else -1. if si(w,'tunnel') and c>=0 else c for w,c in zip(W,C)]); tag=np.array([1 if si(w,'bridge') else -1 if si(w,'tunnel') else 0 for w in W]); tag=np.where((tag==0)&(C>0),1,np.where((tag==0)&(C<0),-1,tag))
H,HR,PEN,PEN2,RAD,LEJOS=6.3,7.6,.07,.06,500.,300.
# ---- muestras: cada calle a 300 m o menos de un cruce, partida en pedazos de 6 m o menos ----
X=np.array([o[6:8] for o in cr]); cel=set(); 
for x,y in np.concatenate([X]+[P[i0[i]:i0[i+1]] for i in np.nonzero(tag)[0]]): cel.update((int(x//100)+a,int(y//100)+b) for a in range(-3,4) for b in range(-3,4))
nodo={}; xy=[]; A=[];B=[];dw=[];ss=[]; de=[]   # nodos de la red y las muestras de en medio
def pon(p): xy.append(p); return len(xy)-1
corte=collections.defaultdict(list)            # los cruces también son muestra
for q,(a,k,t,b,l,u,x,y,s) in enumerate(cr): corte[a,k].append((t,q,0)); corte[b,l].append((u,q,1))
en=np.full((len(cr),2),-1)
for i,w in enumerate(W):
    for k in range(i0[i],i0[i+1]-1):
        p,q=P[k],P[k+1]
        if (int(p[0]//100),int(p[1]//100)) not in cel and (int(q[0]//100),int(q[1]//100)) not in cel and (i,k-i0[i]) not in corte: continue
        n0,n1=w['n'][k-i0[i]],w['n'][k-i0[i]+1]; L=math.hypot(*(q-p))
        if L<.02 and n0!=n1: L=.02
        T=sorted([(0,-1,0),(1,-1,0)]+corte.get((i,k-i0[i]),[])); ant=None
        for (ta,qa,la),(tb,qb,lb) in zip(T,T[1:]):
            m=max(1,math.ceil((tb-ta)*L/6-.01))
            for j in range(m+1):
                if j==0 and ant is not None: continue
                t=ta+(tb-ta)*j/m
                if t<=0: v=nodo.get(n0); v=v if v is not None else nodo.setdefault(n0,pon(p))
                elif t>=1 and tb==1 and j==m: v=nodo.get(n1); v=v if v is not None else nodo.setdefault(n1,pon(q))
                else: v=pon(p+(q-p)*t)
                if ant is not None: A.append(ant);B.append(v);dw.append(max(.05,L*(tb-ta)/m));de.append(i)
                ant=v
            if qb>=0: en[qb,lb]=ant
xy=np.array(xy);A=np.array(A);B=np.array(B);dw=np.array(dw);de=np.array(de); N=len(xy); print('muestras',N,'pedazos',len(A),'sin sitio',(en<0).sum(),round(time.time()-t0,1))
G=sp.csr_matrix((np.r_[dw,dw],(np.r_[A,B],np.r_[B,A])),(N,N)); d0=dijkstra(G,indices=np.unique(en[en>=0]),min_only=True,limit=LEJOS)
pt=np.zeros(N); np.maximum.at(pt,A,(tag[de]>0)*1.); np.maximum.at(pt,B,(tag[de]>0)*1.); nt=np.zeros(N); np.maximum.at(nt,A,(tag[de]<0)*1.); np.maximum.at(nt,B,(tag[de]<0)*1.)
vivo=np.isfinite(d0); print('vivas',vivo.sum(),round(time.time()-t0,1))
np.savez(S+'muestras.npz',xy=xy,A=A,B=B,dw=dw,de=de,en=en,vivo=vivo,d0=d0,C=C,tag=tag,mw=mw,link=link)
# ---- clavos: donde otra calle cruza o sale a más de 35 grados, el piso va a ras ----
ady=collections.defaultdict(list)
for e,(a,b) in enumerate(zip(A.tolist(),B.tolist())): ady[a].append((b,e)); ady[b].append((a,e))
grado=np.bincount(np.r_[A,B],minlength=N); clavo=np.zeros(N,bool)
def rumbo(n,m,e):   # hacia dónde sale, vista a 12 m para que un quiebre corto no engañe
    s=0; a=n; b=m; 
    while True:
        s+=dw[e]
        if s>12 or grado[b]!=2: break
        q=[(c,f) for c,f in ady[b] if f!=e]
        if not q: break
        a,(b,e)=b,q[0]
    v=xy[b]-xy[n]; return v/(np.hypot(*v)+1e-9)
for n in np.nonzero((grado>=3)&vivo)[0]:
    q=ady[n]; r=[rumbo(n,m,e) for m,e in q]; tg=[tag[de[e]] for _,e in q]; lk=[link[de[e]] for _,e in q]
    if all(t!=0 for t in tg): continue
    for i in range(len(q)):
        if tg[i] or lk[i]: continue
        # ¿sale de lado de todas las demás que no son rampa?
        o=[abs(float(r[i]@r[j])) for j in range(len(q)) if j!=i]
        c=[float(r[i]@r[j]) for j in range(len(q)) if j!=i]
        if sum(x<.82 for x in o)>=2 or (sum(x<.82 for x in o)>=1 and not any(x<-.82 for x in c)): clavo[n]=True; break
cru=np.unique(en); 
# ---- la zona que se mueve: desde los cruces y las etiquetas, sin pasar de un clavo ----
sem=set(cru.tolist())|set(np.unique(np.r_[A[tag[de]!=0],B[tag[de]!=0]]).tolist()); ok=vivo.copy(); 
libre=~clavo; m=libre[A]&libre[B]; G2=sp.csr_matrix((np.r_[dw[m],dw[m]],(np.r_[A[m],B[m]],np.r_[B[m],A[m]])),(N,N)); s0=np.array([s for s in cru if libre[s]]); d2=dijkstra(G2,indices=s0,min_only=True,limit=220); mueve=np.isfinite(d2)
print('clavos',clavo.sum(),'se mueven',mueve.sum(),round(time.time()-t0,1))
np.savez(S+'muestras.npz',xy=xy,A=A,B=B,dw=dw,de=de,en=en,C=C,tag=tag,mw=mw,link=link,clavo=clavo,mueve=mueve,d2=d2,clase=clase)
# ---- vías del tren en la superficie ----
def trazos(f,i,j):
    b=gzip.open(f).read(); nl,npt,nr,nq=struct.unpack_from('<4I',b,0); o=16; cl=np.frombuffer(b,np.uint8,nl,o); o+=nl+nr
    def par(n,s):
        global _o; v=np.frombuffer(b,np.uint8,n,_o).astype(int)|np.frombuffer(b,np.uint8,n,_o+n).astype(int)<<8; _o+=2*n; return np.cumsum(v).astype(np.int64).astype(np.int16) if s else v
    global _o; _o=o; cu=par(nl+nr,0); x=par(npt,1); y=par(npt,1); c=np.cumsum(np.r_[0,cu[:nl]]); X0=645000+2000*i-672000+1000; Y0=2303000-2000*j-2286500-1000
    return [(np.c_[X0+x[c[k]:c[k+1]]/16,Y0+y[c[k]:c[k+1]]/16]) for k in np.nonzero(cl==12)[0]]
import glob,os,re
R=[]
for f in glob.glob(R_+'web/ciudad/c*.gz'): i,j=map(int,re.findall(r'c(\d+)-(\d+)',f)[0]); R+=trazos(f,i,j)
ra=np.concatenate([r[:-1] for r in R]); rb=np.concatenate([r[1:] for r in R]); print('vías',len(R),len(ra),round(np.hypot(*(rb-ra).T).sum()/1000,1),'km')
G3=collections.defaultdict(list)
for i,(p,q) in enumerate(zip(ra,rb)):
    for x in range(int(min(p[0],q[0])//100),int(max(p[0],q[0])//100)+1):
        for y in range(int(min(p[1],q[1])//100),int(max(p[1],q[1])//100)+1): G3[x,y].append(i)
tren=[]
for e in np.nonzero(tag[de]!=0)[0]:
    p,q=xy[A[e]],xy[B[e]]; d=q-p
    for i in set(G3.get((int(p[0]//100),int(p[1]//100)),[]))|set(G3.get((int(q[0]//100),int(q[1]//100)),[])):
        f=rb[i]-ra[i]; r=ra[i]-p; Z=d[0]*f[1]-d[1]*f[0]
        if abs(Z)<1e-9: continue
        t=(r[0]*f[1]-r[1]*f[0])/Z; u=(r[0]*d[1]-r[1]*d[0])/Z
        if 0<=t<=1 and 0<=u<=1: tren.append((int(e),int(A[e] if t<.5 else B[e]),int(tag[de[e]])))
tren={(n,s) for _,n,s in tren}; print('cruces con la vía',len(tren),collections.Counter(s for _,s in tren))
pickle.dump(tren,open(S+'tren.pkl','wb'))
