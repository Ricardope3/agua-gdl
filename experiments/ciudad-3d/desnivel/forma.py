"""Paso 6. De las alturas a la forma: pisos, orillas, techos, columnas, camellones y carriles de cada paso a desnivel, y el archivo que lee la página (web/capas-3d/niveles.gz)."""
import pickle, sys, time, collections, math, json, gzip, struct, glob, re, pathlib, hashlib
import numpy as np
from scipy import sparse as sp
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree, Delaunay
from rutas import S, WEB
from anchos import uno as un_sentido, carriles as cuantos, medio
import geos as g
t0=time.time(); R_=str(WEB/'ciudad')+'/'
Z=np.load(S+'muestras.npz'); xy,A,B,dw,de,en,C,tag,mw,link,clase=[Z[k] for k in 'xy A B dw de en C tag mw link clase'.split()]; o=np.load(S+'o.npy'); techo=np.load(S+'techo.npy'); N=len(xy)
_D=pickle.load(open(S+'cruces.pkl','rb')); W=_D['W']
# ---- donde lo pintado va en otro lado que OpenStreetMap (el Periférico, hasta 4 metros), los coches van sobre lo pintado (eje.py) y la zanja se corre con ellos, para que empate con la calle en sus dos puntas ----
COR_={int(k):v for k,v in json.loads((pathlib.Path(__file__).parent/'corrido.json').read_text()).items()}; mue=np.zeros((N,2)); sabe=np.zeros(N,bool)
for i,w_ in enumerate(W):
    if not any(n in COR_ for n in w_['n']): continue
    p=_D['P'][_D['i0'][i]:_D['i0'][i+1]]; q=np.array([COR_.get(n,(0,0)) for n in w_['n']],float); e_=np.flatnonzero(de==i)
    if not len(e_): continue
    k=np.unique(np.r_[A[e_],B[e_]]); d_=p[1:]-p[:-1]; L2=np.maximum((d_**2).sum(1),1e-9); t=np.clip(((xy[k][:,None]-p[:-1])*d_).sum(2)/L2,0,1); j=np.hypot(*np.moveaxis(xy[k][:,None]-(p[:-1]+t[...,None]*d_),2,0)).argmin(1); t=t[np.arange(len(k)),j][:,None]; mue[k]=q[j]*(1-t)+q[j+1]*t; sabe[k]=True
if sabe.any():   # el Mi Macro, que no lleva coches, se corre lo que las calles de su lado
    bus=np.array([w_['t'].get('highway')=='busway' for w_ in W])[de]; k=np.setdiff1d(np.unique(np.r_[A[bus],B[bus]]),np.flatnonzero(sabe)); f=np.flatnonzero(sabe); Tf=cKDTree(xy[f])
    for n,l in zip(k,Tf.query_ball_point(xy[k],24)):
        l=f[np.array(l,int)]; l=l[abs(o[l]-o[n])<1.5]
        if len(l): p_=1/np.maximum(np.hypot(*(xy[l]-xy[n]).T),1)**2; mue[n]=(mue[l]*p_[:,None]).sum(0)/p_.sum()
    xy=xy+mue; print('muestras corridas a lo pintado',int((np.hypot(*mue.T)>.05).sum()),'la que más',round(float(np.hypot(*mue.T).max()),1),'m')
# ---- el túnel de Avenida Hidalgo: en OpenStreetMap dobla en puntos sueltos, hasta casi siete grados de golpe; aquí la vuelta se reparte en unos cincuenta metros ----
_i=np.array([w['id'] for w in W])[de]; _e=np.concatenate([np.flatnonzero(_i==v) for v in (43990253,284770138,43990256)]); _k=np.r_[A[_e[0]],B[_e]]; assert (A[_e[1:]]==B[_e[:-1]]).all(),'el túnel de Hidalgo ya no es una sola línea'
_s=np.r_[0,np.cumsum(np.hypot(*np.diff(xy[_k],axis=0).T))]; _t=np.linspace(0,_s[-1],int(_s[-1]/2)+1); _q=np.c_[np.interp(_t,_s,xy[_k,0]),np.interp(_t,_s,xy[_k,1])]; _r=np.minimum(28,np.minimum(_s,_s[-1]-_s))+1e-6; _p=np.maximum(0,1-abs(_s[:,None]-_t)/_r[:,None]); _n=np.einsum('ij,jk',_p,_q)/np.maximum(_p.sum(1),1e-9)[:,None]; _n[[0,-1]]=xy[_k[[0,-1]]]; print('Hidalgo sin quinas: se corre a lo más',np.hypot(*(_n-xy[_k]).T).max().round(2),'m'); xy[_k]=_n
# ---- el suelo, como lo pinta la página ----
sys.path.append(str(pathlib.Path(__file__).resolve().parent.parent)); from empaca import lee
d=json.load(open(R_+'indice.json'))['denso']; REL=lee(R_)
def cota(x,y):
    u=np.clip((x-d['x'])/d['c'],0,d['w']-1.001); w=np.clip((d['y']-y)/d['c'],0,d['h']-1.001); i=u.astype(int); j=w.astype(int); a=u-i; c=w-j; return (REL[j,i]*(1-a)+REL[j,i+1]*a)*(1-c)+(REL[j+1,i]*(1-a)+REL[j+1,i+1]*a)*c
X0,Y1=645000-672000,2303000-2286500
def altura(p):
    p=np.asarray(p,float); u=p[:,0]-X0; w=Y1-p[:,1]; c=np.where(u<48000,2000,1000)/64; h=31.25; a=np.floor(u/c); e=np.floor(w/h); i=u/c-a; j=w/h-e; X=X0+a*c; Y=Y1-e*h; P=cota(X+c,Y); Q=cota(X,Y-h); O=cota(X,Y); D=cota(X+c,Y-h)
    return np.where(i+j<1,O+(P-O)*i+(Q-O)*j,D+(Q-D)*(1-i)+(P-D)*(1-j))
G0=altura(xy)
# ---- pedazos que suben o bajan ----
m=np.maximum(abs(o[A]),abs(o[B]))>.02; _,cc=connected_components(sp.csr_matrix((np.ones(m.sum()),(A[m],B[m])),(N,N)),directed=False); mx=np.zeros(cc.max()+1); np.maximum.at(mx,cc,abs(o)); o=np.where(mx[cc]<.35,0,o)
act=np.nonzero(np.maximum(abs(o[A]),abs(o[B]))>.05)[0]; print('pedazos con desnivel',len(act),round(dw[act].sum()/1000,1),'km',round(time.time()-t0,1))
# rasante lisa: el suelo promediado a 40 m por la calle, y el suelo tal cual donde apenas empieza la rampa
ady=collections.defaultdict(list)
for e in act: ady[A[e]].append((B[e],dw[e],e)); ady[B[e]].append((A[e],dw[e],e))
def liso(n):
    v={n:0.}; q=[n]; s=w=0.
    while q:
        a=q.pop(0); k=1-v[a]/42; s+=k*G0[a]; w+=k
        for c,l,_ in ady[a]:
            if c not in v and v[a]+l<42: v[c]=v[a]+l; q.append(c)
    return s/w
SU=G0.copy()
for n in ady: SU[n]=liso(n)
f=np.clip(abs(o)/2,0,1); f=f*f*(3-2*f); z=G0+(SU-G0)*f+o
# ---- hojas: cada una es un piso sin encimarse consigo mismo ----
c0=(xy[A]+xy[B])/2; HW=mw+.45; hw=HW[de]; T=cKDTree(c0[act]); choca=collections.defaultdict(set)
for i,js in enumerate(T.query_ball_point(c0[act],13.5)):
    e=act[i]
    for j in js:
        f_=act[j]
        if f_<=e: continue
        if abs((o[A[e]]+o[B[e]])-(o[A[f_]]+o[B[f_]]))<2.4: continue
        if np.hypot(*(c0[e]-c0[f_]))<hw[e]+hw[f_]+2: choca[e].add(f_); choca[f_].add(e)
hoja=np.full(len(A),-1); nh=0; orden=sorted(act.tolist(),key=lambda e:-abs(o[A[e]]+o[B[e]]))
sg=np.sign(o[A]+o[B])
for e0 in orden:
    if hoja[e0]>=0: continue
    q=collections.deque([e0]); veda=set(); vistos={e0}
    while q:
        e=q.popleft()
        if e in veda: continue
        hoja[e]=nh; veda|=choca[e]
        for n in (A[e],B[e]):
            for _,_,f_ in ady[n]:
                if hoja[f_]<0 and f_ not in vistos and f_ not in veda and sg[f_]==sg[e]: vistos.add(f_); q.append(f_)
    nh+=1
print('hojas',nh,round(time.time()-t0,1))
dirn=xy[B]-xy[A]; dirn/=np.maximum(np.hypot(*dirn.T),1e-9)[:,None]; parj=collections.defaultdict(list); jun=collections.Counter()
for i,js in enumerate(T.query_ball_point(c0[act],19)):   # parejas: los dos sentidos del mismo piso
    e=act[i]; mejor={}
    for j in js:
        f_=act[j]
        if f_==e or sg[f_]!=sg[e] or de[f_]==de[e] or f_ in choca[e] or abs(dirn[e]@dirn[f_])<.9: continue
        q=c0[f_]-c0[e]; l=abs(q@dirn[e]); D=q[0]*dirn[e][1]-q[1]*dirn[e][0]     # D: a la derecha es positivo
        if l>4.5 or abs(o[A[e]]+o[B[e]]-o[A[f_]]-o[B[f_]])>1.4: continue
        h_=abs(D)-hw[e]-hw[f_]; c=(np.sign(D),de[f_])
        if h_<(8. if sg[e]<0 else 3.2) and (c not in mejor or l<mejor[c][0]): mejor[c]=(l,f_,D,h_)
    for l,f_,D,h_ in mejor.values():
        parj[e].append((f_,D,h_)); a,b=sorted((hoja[e],hoja[f_])); jun[a,b]+=1
veda=collections.defaultdict(set)
for e in choca:
    for f_ in choca[e]: veda[hoja[e]].add(hoja[f_])
pad=list(range(nh)); miem={h:{h} for h in range(nh)}
def raiz(h):
    while pad[h]!=h: h=pad[h]
    return h
for (a,b),n_ in jun.most_common():
    a,b=raiz(a),raiz(b)
    if a==b or n_<4 or any(y in miem[b] for x in miem[a] for y in veda[x]): continue
    pad[b]=a; miem[a]|=miem.pop(b)
hoja=np.array([raiz(h) if h>=0 else -1 for h in hoja]); print('hojas ya juntas',len(miem),'parejas',sum(map(len,parj.values())),round(time.time()-t0,1))
porh=collections.defaultdict(list)
for e in act: porh[hoja[e]].append(e)
flojas=[h for h,es in porh.items() if max(np.maximum(abs(o[A[es]]),abs(o[B[es]])))<.6]   # las que ni a sesenta centímetros llegan van al ras, pintadas
for h in flojas: hoja[porh.pop(h)]=-1
act=np.array([e for e in act if hoja[e]>=0]); T=cKDTree(c0[act]); print('hojas al ras',len(flojas),'quedan',len(porh))
# al pie de una rampa, por donde los coches dan la vuelta, no hay pretil: el centro y a cuántos metros
SIN_PRETIL=[((-4036.,-1442.7),3.),((-3853.9,-1050.),5.),((-3853.4,-1110.),5.),((-3861.5,-1111.),3.),((-3853.8,-1044.),2.),((-3861.9,-1044.),2.)]
SIN_PRETIL+=[((x,y),r) for x,y,r in json.loads((pathlib.Path(__file__).parent/'pies.json').read_text())]   # los que encontró pies.mjs al recorrer los carriles
# ni barrera en medio cuando los dos sentidos ya casi van al ras y no cabe: las vías y a qué altura empieza
SIN_BARRERA={125711848:1.3,834816976:1.3}
# ---- anchos: los de sus carriles, y menos del lado donde otra calle va pegada a distinta altura ----
RW=np.array([medio(w['t'],mw[i]) for i,w in enumerate(W)]); oe=(o[A]+o[B])/2; vivo=np.zeros(len(A),bool); vivo[act]=True
lado=np.repeat(RW[de][:,None],2,1); TT=cKDTree(c0); arriba=np.zeros(len(A),bool); arriba[act]=np.minimum(o[A[act]],o[B[act]])>4.3; apretadas=0
for e,l in parj.items():   # entre los dos sentidos de un mismo piso queda una barrera de un metro: lo que sobre es de los carriles
    if hoja[e]<0: continue
    for f_,D,h_ in l:
        k_=0 if D>0 else 1; g_=abs(D)/2-.55
        if hoja[f_]==hoja[e] and dirn[e]@dirn[f_]<-.9 and abs(oe[e]-oe[f_])<.35 and lado[e,k_]<g_<lado[e,k_]+.8: lado[e,k_]=g_
for e,js in zip(act,TT.query_ball_point(c0[act],15)):   # lado 0, la derecha; 1, la izquierda
    for j in js:
        if de[j]==de[e]: continue
        co_=dirn[e]@dirn[j]
        if abs(co_)<.9: continue
        q=c0[j]-c0[e]
        if abs(q@dirn[e])>4.5: continue
        D=q[0]*dirn[e][1]-q[1]*dirn[e][0]; k_=0 if D>0 else 1; D=abs(D); dif=abs(oe[e]-oe[j]); w1,w2=RW[de[e]],RW[de[j]]
        if dif<.35:
            if co_>0 or not vivo[j]: continue
            r_=D/2-.3                                                # el otro sentido de la misma calle: la barrera va en medio
        else:
            bajo,alto=(e,j) if oe[e]<oe[j] else (j,e)
            if arriba[alto] or (techo[bajo] and oe[alto]>-.5) or (dif>4.4 and D<2.6): continue
            r_=(D-.8-(.45 if vivo[j] else 0))*w1/(w1+w2)
        r_=max(1.9,r_)
        if r_<lado[e,k_]-.01: lado[e,k_]=r_; apretadas+=1
# donde el tránsito no va por el centro de la rampa, el piso lo sigue: vía, dónde y a cuántos metros a la redonda, cuánto piso lleva a la derecha. 688489143, una entrada que se junta y se abre hacia afuera; 356682093, los carriles van metro y medio a la derecha del trazo; 834816976, el pie de Mariano Otero; 105857082, el pie de poniente de República, a la izquierda
for v_,x_,y_,m_,r_,k_ in ((688489143,-3453.,7598.,50,4.4,0),(356682093,-3516.,-1283.,60,7.,0),(834816976,-4022.6,-1437.7,9,3.95,0),(105857082,750.,841.4,45,2.8,1)):
    q=[e for e in act if W[de[e]]['id']==v_ and np.hypot(*(c0[e]-(x_,y_)))<m_]; lado[q,k_]=np.maximum(lado[q,k_],r_); print('piso a la medida del tránsito',v_,len(q),'pedazos')
    if not q: raise SystemExit(f'ya no hay rampa de la vía {v_} en ({x_:.0f}, {y_:.0f})')
# en estos puentes el ancho cambia a cuatro centímetros por metro, sin quiebres en el barandal ni en las rayas; en el de Jorge Álvarez del Castillo, además, los dos sentidos dejan setenta centímetros en medio, para sus barandales
for n_,x_,y_ in (('República',860.,846.),('Juan Pablo II',3943.,2452.),('Álvarez del Castillo',-1692.,3795.),('Vallarta',-5263.,447.),('Hidalgo',190.,820.)):
    q=np.array([e for e in act if (n_ in W[de[e]]['t'].get('name','') or n_=='República' and W[de[e]]['id'] in (89819896,105857082,851415164)) and np.hypot(*(c0[e]-(x_,y_)))<(470 if n_=='Hidalgo' else 420) and (o[A[e]]+o[B[e]]<0 if n_=='Hidalgo' else o[A[e]]+o[B[e]]>2.4)])
    if n_[0]=='Á':
        for e in q:
            for f_,D,h_ in parj.get(e,[]):
                if dirn[e]@dirn[f_]<-.9: k_=0 if D>0 else 1; lado[e,k_]=min(lado[e,k_],abs(D)/2-.35)
    h_=np.hypot(*np.moveaxis(c0[q][:,None]-c0[q][None],2,0)); h_[(dirn[q]@dirn[q].T)<.9]=1e9; a_=lado[q]; lado[q]=(a_[None]+.04*np.maximum(0,h_-6)[:,:,None]).min(1); print('se abre poco a poco',n_,len(q),'pedazos, lo que más',(a_-lado[q]).max().round(2))
grado=collections.Counter(); [grado.update((int(A[e]),int(B[e]))) for e in act]
def sigue(n): return grado[int(n)]==2
# en cada punto que no es horquilla los dos pedazos comparten ancho, y el ancho cambia poco a poco (15 cm por metro)
RUMBO={}   # por punto: hacia dónde va la calle ahí
nd=collections.defaultdict(list)
for e in act: nd[int(A[e])].append(int(e)); nd[int(B[e])].append(int(e))
ANCHO=np.zeros((len(A),2,2))   # pedazo, punta (A, B), lado (derecha, izquierda) viendo de A a B
for e in act: ANCHO[e,0]=ANCHO[e,1]=lado[e]
def cara(e,n):   # el ancho del pedazo e en su punta n, visto saliendo de n
    q=ANCHO[e,0 if A[e]==n else 1]; return q if A[e]==n else q[::-1]
def fija(e,n,v):
    if A[e]==n: ANCHO[e,0]=v
    else: ANCHO[e,1]=v[::-1]
juntas=[(n,l[0],l[1]) for n,l in nd.items() if len(l)==2]
for vez in range(60):
    mueve_=0
    for n,e,f_ in juntas:
        a_,b_=cara(e,n),cara(f_,n)[::-1]; v_=np.minimum(a_,b_)
        if (a_>v_+1e-6).any() or (b_>v_+1e-6).any(): fija(e,n,v_); fija(f_,n,v_[::-1]); mueve_+=1
    q=ANCHO[act]; t_=.15*dw[act][:,None]; q0=np.minimum(q[:,0],q[:,1]+t_); q1=np.minimum(q[:,1],q[:,0]+t_); mueve_+=int((abs(q0-q[:,0])>1e-6).sum()+(abs(q1-q[:,1])>1e-6).sum()); ANCHO[act,0]=q0; ANCHO[act,1]=q1
    if not mueve_: break
print('anchos: apretadas',apretadas,'vueltas',vez+1,'medio, percentiles',np.percentile(ANCHO[act].ravel(),[0,5,10,25,50,75,100]).round(2),round(time.time()-t0,1))
ORI=np.zeros((len(A),2,2))   # la normal a la derecha en cada punta, con inglete
for e in act:
    for k_,n in ((0,A[e]),(1,B[e])):
        t_=dirn[e]; l=nd[int(n)]
        if len(l)==2:
            f_=l[0] if l[1]==e else l[1]; m_=B[f_] if A[f_]==n else A[f_]; v_=xy[m_]-xy[n] if k_ else xy[n]-xy[m_]; v_=v_/max(np.hypot(*v_),1e-9); u_n=t_+v_; k2=np.hypot(*u_n)
            if t_@v_>.5: t_=u_n/k2*min(1.2,2/k2)
        ORI[e,k_]=t_[1],-t_[0]
def tiras(es,pedazos=False):   # los pedazos seguidos de una misma calle, en líneas de puntos (o los pedazos)
    r=[]; k=None
    for e in sorted(es,key=lambda e:(de[e],e)):
        if k is not None and de[e]==de[k] and e==k+1 and A[e]==B[k]: r[-1].append(e)
        else: r.append([e])
        k=e
    return r if pedazos else [[A[l[0]]]+[B[e] for e in l] for l in r]
def disco(p,r,n=20): a=np.arange(n+1)*2*math.pi/n; return np.c_[p[0]+r*np.cos(a),p[1]+r*np.sin(a)]
GU=.45   # la guarnición, de cada lado
def silueta(es,mas=0.):   # un cuadro por pedazo, con su ancho en cada punta y de cada lado, y un disco en las horquillas
    b=[]; gr=collections.defaultdict(list)
    for e in es:
        p,q=xy[A[e]],xy[B[e]]; n,m=ORI[e]; (a,a2),(c,c2)=ANCHO[e]+GU+mas; r=np.array([p+n*a,p-n*a2,q-m*c2,q+m*c,p+n*a]); x=r[:4]; y=np.roll(x,-1,0); z_=np.roll(x,-2,0); k=(y[:,0]-x[:,0])*(z_[:,1]-y[:,1])-(y[:,1]-x[:,1])*(z_[:,0]-y[:,0])
        if (k>0).all() or (k<0).all(): b.append(g.poli([r]))
        else: b.append(g.lineas([[p,q]]).buf(min(a,a2,c,c2),3,2,1).wkb())
        gr[A[e]].append(min(a,a2)); gr[B[e]].append(min(c,c2))
    q=[[disco(xy[n],min(v)-.01)] for n,v in gr.items() if len(v)>2]
    return g.junta(b+([g.polis(q).wkb()] if q else []),7).une()
class Piso:   # la altura en cualquier punto de una hoja: la de su calle más cercana, y entre dos calles juntas la mezcla
    def __init__(s,es): s.es=np.array(es); s.a=xy[A[s.es]]; s.d=xy[B[s.es]]-s.a; s.l=np.maximum((s.d**2).sum(1),1e-9); s.v=de[s.es]; s.T=cKDTree(c0[s.es])
    def __call__(s,p):
        p=np.asarray(p,float); r=np.zeros((len(p),2)); dd,kk=s.T.query(p,k=min(24,len(s.es))); 
        if kk.ndim==1: dd=dd[:,None]; kk=kk[:,None]
        a,dv,l=s.a[kk],s.d[kk],s.l[kk]; t=np.clip(((p[:,None]-a)*dv).sum(2)/l,0,1); q=a+t[...,None]*dv; h=np.hypot(*np.moveaxis(p[:,None]-q,2,0)); e=s.es[kk]; zz=z[A[e]]*(1-t)+z[B[e]]*t; oo=o[A[e]]*(1-t)+o[B[e]]*t; vv=s.v[kk]
        for i in range(len(p)):
            m={}
            for j in np.argsort(h[i]):
                if vv[i,j] not in m: m[vv[i,j]]=j
            j=np.array(list(m.values())); j=j[h[i,j]<h[i].min()+9]; w=1/(h[i,j]**2+.3)**2; w/=w.sum(); r[i]=(w@zz[i,j],w@oo[i,j])
        return r
# ---- partes: rampas, claros y zanjas ----
W_=[w['t'] for w in W]; uno=np.array([un_sentido(t) for t in W_])
relleno=collections.defaultdict(list); entre=collections.defaultdict(list)   # entre: de qué dos pedazos es cada relleno
for e,l in parj.items():
    for f_,D,h_ in l:
        if hoja[e]<0 or hoja[f_]!=hoja[e]: continue
        k_=0 if D>0 else 1; mio=ANCHO[e,:,k_].mean(); j_=k_ if dirn[e]@dirn[f_]<0 else 1-k_; hueco=abs(D)-mio-ANCHO[f_,:,j_].mean()-2*GU
        if hueco<(8. if sg[e]<0 else 3.6) and abs(D)>1.2: q=np.array([xy[A[e]],xy[B[e]],xy[A[f_]],xy[B[f_]]]); m=q.mean(0); q=q[np.argsort(np.arctan2(q[:,1]-m[1],q[:,0]-m[0]))]; relleno[hoja[e]].append([np.r_[q,q[:1]]]); entre[hoja[e]].append((e,f_))
print('parejas',sum(map(len,parj.values())),'rellenos',sum(map(len,relleno.values())),round(time.time()-t0,1))
# ---- arriba de qué pasa cada pedazo: claros de puente y techos que hace la calle de arriba ----
tren=pickle.load(open(S+'tren.pkl','rb')); claro=np.zeros(len(A),bool); claro[act]=np.minimum(o[A[act]],o[B[act]])>4.3
porv=collections.defaultdict(list)
for e in range(len(A)): porv[de[e]].append(e)
porv={k:np.array(v) for k,v in porv.items()}; arr,_=pickle.load(open(S+'arr.pkl','rb')); techos_extra=[]; D_=pickle.load(open(S+'cruces.pkl','rb'))['cr']; quien=collections.defaultdict(list)
for q,a,b_,sa,sb,t in arr:
    x=np.array(D_[q][6:8]); s=max(.35,D_[q][8]); na,nb=en[q]
    es=porv[a]; k=es[np.hypot(*(c0[es]-x).T)<(mw[b_]+4.)/s+3]
    if o[na]>.35: claro[k[np.maximum(o[A[k]],o[B[k]])>.3]]=True
    elif o[nb]<-2.5: r=es[np.hypot(*(c0[es]-x).T)<(mw[b_]+3.)/s+9]; techos_extra.append((r,mw[a]+1.9,x,b_))
for nn,s in tren:
    if s>0: 
        for _,_,e in ady[nn]: k=porv[de[e]]; k=k[np.hypot(*(c0[k]-xy[nn]).T)<8]; claro[k[np.maximum(o[A[k]],o[B[k]])>.3]]=True
Tx=cKDTree([x for *_,x,_ in techos_extra]) if techos_extra else None; print('claros',claro.sum(),'calles que hacen techo',len(techos_extra),round(time.time()-t0,1))
def anillos(p): 
    r=[]
    for k,a in enumerate(p):
        ar=((a[:-1,0]*a[1:,1]-a[1:,0]*a[:-1,1]).sum())/2
        r.append(a if (ar>0)==(k==0) else a[::-1])
    return r
def densa(a):   # cada cinco metros donde la rampa toca el suelo; cada diez, lejos de él
    r=[]; t=np.where(abs(oe[act[T.query(a)[1]]])<.8,5.,10.)
    for p,q,u,v in zip(a,a[1:],t,t[1:]): m=max(1,math.ceil(np.hypot(*(q-p))/min(u,v))); r+=[p+(q-p)*i/m for i in range(m)]
    return np.array(r+[a[-1]])
PARTES=[]; HONDO=[]   # tipo 0 rampa maciza, 1 claro de puente, 2 zanja abierta, 3 zanja techada; en HONDO, el piso de la zanja que le pasa por encima, si le pasa una
SIL={}
for k,es in porh.items():
    es=np.array(es); s=silueta(es)
    if relleno[k]: s=g.junta([s.wkb(),g.polis(relleno[k]).une().wkb()],7).une()
    s=s.simple(.05); ar=lambda r: abs(np.dot(r[:-1,0],r[1:,1])-np.dot(r[1:,0],r[:-1,1]))/2
    s=g.polis([[r for j,r in enumerate(p) if not j or ar(np.asarray(r))>12] for p in s.pol()]).une()   # el huequito entre una rampa y su calle, de menos de doce metros cuadrados, es calle: no se deja como isla
    SIL[k]=(s,es)
# ---- una zanja debajo de otra: ahí la de abajo va techada justo bajo el piso de la otra, y no hasta el suelo ----
debajo=collections.defaultdict(set); BAJO={}; AIRE={}
# donde la calle de arriba se abre en un crucero, el techo a su ancho no alcanza para quien da la vuelta: de dónde a dónde y cuánto a cada lado
TECHO_MAS=[((-3683.5,-1159.),(-3690.,-1170.),4.),((-3599.,-1250.),(-3592.,-1240.),4.),((-3588.,-1233.),(-3578.,-1215.),5.)]
for e in act:
    for f_ in choca[e]:
        if hoja[f_]>=0 and hoja[f_]!=hoja[e] and oe[f_]<-.3 and oe[f_]-oe[e]>3.9: debajo[hoja[e]].add(int(f_))
for k,fs in debajo.items():
    fs=np.array(sorted(fs)); U_=Piso(fs)
    for p in silueta(fs).y(SIL[k][0]).pol():
        a=g.polis([p]).area()
        if a>4: BAJO.setdefault(k,[]).append((g.polis([p]),U_)); print('debajo de otra zanja: hoja',k,'bajo',sorted({int(hoja[f_]) for f_ in fs[np.hypot(*(c0[fs]-p[0].mean(0)).T)<12]}),'en',p[0].mean(0).round().astype(int).tolist(),'área',round(a))
for k,(s,es) in SIL.items():
    if sg[es[0]]>0: esp=es[claro[es]]; m=.6; tipos=(0,1); extra=[g.polis([q]).buf(m,3,2,1).wkb() for q,(e,f_) in zip(relleno[k],entre[k]) if claro[e] and claro[f_]]   # lo que junta dos claros también es claro: macizo sería un muro de lado a lado de la calle que pasa abajo
    else:
        esp=es[techo[es]]; m=2.6; tipos=(2,3); lo,hi=c0[es].min(0)-20,c0[es].max(0)+20; dentro=set(np.unique(de[es]).tolist())
        extra=[g.lineas([xy[t] for t in tiras(r)]).buf(w,3,2,1).wkb() for r,w,x,b_ in techos_extra if len(r) and b_ in dentro and (x>lo).all() and (x<hi).all()]+[g.lineas([np.array([a,b])]).buf(w,3,2,1).wkb() for a,b,w in TECHO_MAS if (np.array(a)>lo).all() and (np.array(a)<hi).all()]
    if len(esp) or extra:
        z_=g.junta(([silueta(esp,m).wkb()] if len(esp) else [])+extra,7).une(); trozos=((tipos[1],s.y(z_)),(tipos[0],s.menos(z_)))
    else: trozos=((tipos[0],s),)
    trozos=[(t,q,None) for t,q in trozos]
    if k in BAJO: H=g.junta([q.wkb() for q,_ in BAJO[k]],7).une(); trozos=[(t,q.menos(H),None) for t,q,_ in trozos]; trozos+=[(3,q,U_) for q,U_ in BAJO[k]]
    if sg[es[0]]<0: AIRE[k]=[q.prep() for t,q,_ in trozos if t==2 and q.area()>0]
    for t,q,tz in trozos:
        for p in q.pol():
            a=g.polis([p]).area()
            if a<6: continue
            PARTES.append((k,t,anillos(p),a)); HONDO.append(tz)
print('partes',len(PARTES),collections.Counter(t for _,t,_,_ in PARTES),{t:round(sum(a for _,q,_,a in PARTES if q==t)) for t in range(4)},round(time.time()-t0,1))
pickle.dump((PARTES,{k:es for k,(s,es) in SIL.items()}),open(S+"partes.pkl","wb"))
# ---- triángulos y orillas ----
GRUESO=1.5   # de la rasante a la panza del puente
def pega(z_,o_,p):   # cerca del suelo la rampa sigue al suelo pintado; arriba, a su propia rasante
    f=np.clip(abs(o_)/2,0,1); f=f*f*(3-2*f); return (altura(p)+o_)*(1-f)+z_*f
PREP={k:s.prep() for k,(s,es) in SIL.items()}; caj={k:(c0[es].min(0)-12,c0[es].max(0)+12) for k,(s,es) in SIL.items()}; pisos={}
def piso_de(k):
    if k not in pisos: pisos[k]=Piso(SIL[k][1])
    return pisos[k]
cel=collections.defaultdict(set)
for k,(s,es) in SIL.items():
    for x,y in np.unique((c0[es]//40).astype(int),axis=0):
        for a in (-1,0,1):
            for b in (-1,0,1): cel[x+a,y+b].add(k)
# el puente de Jorge Álvarez del Castillo son dos, uno por sentido, y cada uno lleva su barandal también en medio: en la foto se ve el de tubos y desde el satélite, dos líneas
DOBLE={k for k,(s,es) in SIL.items() if any('Álvarez del Castillo' in W[de[e]]['t'].get('name','') for e in es)}
def vecina(k,p,zp):   # otra hoja al mismo nivel del otro lado de la orilla
    for h in cel.get((int(p[0]//40),int(p[1]//40)),()):
        if h!=k and not (h in DOBLE and k in DOBLE) and PREP[h].tiene(*p):
            z_,o_=piso_de(h)(p[None])[0]
            if abs(pega(z_,o_,p[None])[0]-zp)<.9: return True
    return False
def otra(k,p,zp):   # otra zanja abierta que pasa por el punto a distinta altura: la más cercana en altura, y a cuánto queda su piso
    r=None
    for h in cel.get((int(p[0]//40),int(p[1]//40)),()):
        if h!=k and h in AIRE and any(q.tiene(*p) for q in AIRE[h]):
            z_,o_=piso_de(h)(p[None])[0]; d=pega(z_,o_,p[None])[0]-zp
            if r is None or abs(d)<abs(r): r=d
    return r
fallas=0
def triangula(an):
    global fallas
    q=g.polis([an])
    try: return q.tri().pol()
    except RuntimeError: pass
    fallas+=1; P=np.unique(np.concatenate(an),axis=0); D=Delaunay(P); pr=q.valida().prep(); return [[np.r_[P[s],P[s][:1]]] for s in D.simplices if pr.tiene(*P[s].mean(0))]
SAL=[]; cuenta=collections.Counter()
for (k,t,an,a),tz in zip(PARTES,HONDO):
    es=SIL[k][1]; F=piso_de(k); an=[densa(r) for r in an]; tri=triangula(an); V={}; pts=[]; sal=[]
    for r in an:
        for p in r[:-1]:
            q=(p[0],p[1])
            if q not in V: V[q]=len(pts); pts.append(q)
    P=np.array(pts); zo=F(P); zz=pega(zo[:,0],zo[:,1],P)
    ix=[]
    for tr in tri:
        q=[V.get((x,y),-1) for x,y in tr[0][:3]]
        if min(q)<0: cuenta['punto perdido']+=1; continue
        (a1,b1),(a2,b2),(a3,b3)=(P[i] for i in q); ix.append((q,(a2-a1)*(b3-b1)-(a3-a1)*(b2-b1)))
    gira=sum(np.sign(s) for _,s in ix); ix=[q if (s if abs(s)>1e-4 else gira)>0 else q[::-1] for q,s in ix]   # las astillas se quedan: sin ellas, lo que tienen del otro lado se pierde
    rs=[]
    for r in an:
        ii=[V[p[0],p[1]] for p in r[:-1]]; fl=[]
        for i,j in zip(ii,ii[1:]+ii[:1]):
            p,q=P[i],P[j]; d_=q-p; L=np.hypot(*d_); n_=np.array([d_[1],-d_[0]])/max(L,1e-9); m_=(p+q)/2; oo=(zo[i,1]+zo[j,1])/2; f_=0
            if L<1e-6: pass
            elif PREP[k].tiene(*(m_+n_*.3)):
                f_={3:4,1:5}.get(t,0)
                if t==3:
                    if not any(q.tiene(*(m_+n_*.3)) for q in AIRE.get(k,())): f_=6 if tz and k in BAJO else 0   # de techada a techada no hay boca; si el techo cambia de altura, un escalón
                    elif tz and (otra(k,m_-n_*.3,(zz[i]+zz[j])/2) or 0)>3: f_=0   # la de arriba también va abierta: su canto lo lleva ella
            elif abs(oo)<.18 or abs(oo)<1.1 and any(np.hypot(*(m_-q))<r for q,r in SIN_PRETIL): f_=0
            elif vecina(k,m_+n_*.5,(zz[i]+zz[j])/2): f_=0
            else:
                f_={0:1,1:1,2:2,3:3}[t]; dz=otra(k,m_+n_*.3,(zz[i]+zz[j])/2) if t==2 else None
                if dz is not None: f_=7 if dz<0 else 0; cuenta['junto a otra, '+('más honda' if dz<0 else 'más alta')]+=1   # 7: pretil, y muro que baja al piso de la otra
            fl.append(f_); cuenta[t,f_]+=1
        rs.append((ii,fl))
    SAL.append(dict(k=k,t=t,h=tz(P)[:,0]-.9 if tz else None,P=P,z=zz,o=zo[:,1],ix=np.array(ix,int).reshape(-1,3),r=rs))
print('sin GEOS',fallas,'vértices',sum(len(s['P']) for s in SAL),'triángulos',sum(len(s['ix']) for s in SAL),dict(cuenta),round(time.time()-t0,1))
# ---- columnas ----
def cadenas(es):   # los pedazos en líneas seguidas, sin importar en qué vía de OSM cambian
    ad=collections.defaultdict(list)
    for e in es: ad[A[e]].append((B[e],e)); ad[B[e]].append((A[e],e))
    usado=set(); r=[]
    def anda(n,e):
        cam=[n]; m=B[e] if A[e]==n else A[e]; usado.add(e); cam.append(m)
        while True:
            u=xy[cam[-1]]-xy[cam[-2]]; mejor=None
            for c,f in ad[cam[-1]]:
                if f in usado: continue
                v=xy[c]-xy[cam[-1]]; k=(u@v)/(math.hypot(*u)*math.hypot(*v)+1e-9)
                if k>.8 and (mejor is None or k>mejor[0]): mejor=(k,c,f)
            if mejor is None: return cam
            usado.add(mejor[2]); cam.append(mejor[1])
    for n in sorted(ad,key=lambda n:len(ad[n])!=1):
        for c,e in ad[n]:
            if e not in usado: r.append(anda(n,e))
    return r
# ---- vías del tren, para no parar columnas en ellas ----
def rieles():
    r=[]
    for f in glob.glob(R_+'c*.gz'):
        i,j=map(int,re.findall(r'c(\d+)-(\d+)',f)[0]); b=gzip.open(f).read(); nl,npt,nr,nq=struct.unpack_from('<4I',b,0); cl=np.frombuffer(b,np.uint8,nl,16)
        if not (cl==12).any(): continue
        q=16+nl+nr
        def par(n,s):
            nonlocal q; v=np.frombuffer(b,np.uint8,n,q).astype(int)|np.frombuffer(b,np.uint8,n,q+n).astype(int)<<8; q+=2*n; return np.cumsum(v).astype(np.int64).astype(np.int16) if s else v
        cu=par(nl+nr,0); x=par(npt,1); y=par(npt,1); c=np.cumsum(np.r_[0,cu[:nl]]); X=645000+2000*i-672000+1000; Y=2303000-2000*j-2286500-1000
        for k in np.nonzero(cl==12)[0]:
            p=np.c_[X+x[c[k]:c[k+1]]/16,Y+y[c[k]:c[k+1]]/16]
            for a,b_ in zip(p,p[1:]): m=max(1,int(np.hypot(*(b_-a))//3)); r+=[a+(b_-a)*t/m for t in range(m)]
    return np.array(r)
RI=cKDTree(rieles()); TODO=cKDTree(c0); print('rieles',RI.n,round(time.time()-t0,1))
zc=(z[A]+z[B])/2
def tapado(p,zt,k,r=1.15):
    for j in TODO.query_ball_point(p,11):
        if zc[j]>zt-3: continue
        a=xy[A[j]]; d_=xy[B[j]]-a; t=np.clip((p-a)@d_/max(d_@d_,1e-9),0,1)
        if np.hypot(*(p-a-t*d_))<mw[de[j]]+r: return True
    return bool(RI.query_ball_point(p,3.2))
COL=[]; TRAMO=[]; sin=0; PUENTE={805802346,732729802,732729801,142721796}; MONUMENTO={k for k,(s,es) in SIL.items() if sum(dw[e] for e in es if W[de[e]]['id'] in PUENTE)>.6*dw[es].sum()}; print('del Puente Matute Remus, que ya está modelado:',[(k,len(SIL[k][1])) for k in MONUMENTO])
for k,(s,es) in SIL.items():
    if sg[es[0]]<0 or k in MONUMENTO: continue
    for cam in cadenas(es[claro[es]]):
        p=xy[cam]; l=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; L=l[-1]
        if L<24: continue
        zz=z[cam]; va=0.
        while L-va>38:   # una cada treinta metros; si ahí estorba, la más cercana entre 20 y 46 de la anterior
            q0=va+(L-va)/math.ceil((L-va)/34); ok=False
            for q in sorted(np.arange(va+20,min(va+46.1,L-6),1.),key=lambda q:abs(q-q0)):
                c=np.array([np.interp(q,l,p[:,0]),np.interp(q,l,p[:,1])]); zt=float(np.interp(q,l,zz))
                if tapado(c,zt,k): continue
                u=np.array([np.interp(min(L,q+2),l,p[:,0])-np.interp(max(0,q-2),l,p[:,0]),np.interp(min(L,q+2),l,p[:,1])-np.interp(max(0,q-2),l,p[:,1])]); j=int(np.searchsorted(l,q)); 
                if zt-altura(c[None])[0]<3.4: continue
                an_=[f for _,_,f in ady[cam[min(j,len(cam)-1)]] if vivo[f]]; f=an_[0]; w=ANCHO[f].sum(1).mean()/2+GU
                COL.append((c[0],c[1],zt-GRUESO,math.atan2(u[0],u[1])%math.pi,w,k)); ok=True; break
            sin+=not ok; TRAMO.append(q-va if ok else 99.); va=q if ok else q0
print('columnas',len(COL),'sin lugar',sin,'metros entre columnas',np.percentile([t for t in TRAMO if t<99],[0,10,50,90,100]).round(1).tolist(),round(time.time()-t0,1))
# ---- camellón: la barrera entre los dos sentidos ----
BAR=[]; pt={}
for e,l in parj.items():
    c=[(abs(D),f_,D,h_) for f_,D,h_ in l if D<0 and uno[de[e]] and uno[de[f_]] and dirn[e]@dirn[f_]<-.9 and hoja[e]==hoja[f_]]
    if c and de[e]<de[min(c)[1]] and hoja[e] not in MONUMENTO: _,f_,D,h_=min(c); u1,u2=ANCHO[e,:,1].mean(),ANCHO[f_,:,1].mean(); pt[e]=(c0[e]+np.array([dirn[e][1],-dirn[e][0]])*-(u1+(-D-u1-u2)/2),max(.28,(-D-u1-u2)/2))
# una rampa que corre junto a su avenida también tiene enfrente el otro sentido, pero entre los dos va la avenida: ahí no hay barrera
def encima(p,e):
    for j in TT.query_ball_point(p,9):
        q=p-c0[j]
        if vivo[j] and de[j]!=de[e] and hoja[j]==hoja[e] and abs(q@dirn[j])<5 and (lambda l: -ANCHO[j,:,1].mean()+.6<l<ANCHO[j,:,0].mean()-.6)(q[0]*dirn[j][1]-q[1]*dirn[j][0]): return True
    return False
q_=len(pt); pt={e:v for e,v in pt.items() if not encima(v[0],e)}; print('barreras encima de carriles, fuera',q_-len(pt),'de',q_)
# y si entre los dos sentidos va otra calle (los carriles del Mi Macro), el camellón es sólo el hueco más ancho que queda libre, una vez
def hueco(p,w,e):
    n=np.array([dirn[e][1],-dirn[e][0]]); x=np.linspace(-w,w,max(3,int(w/.1)*2+1)); si=np.ones(len(x),bool)
    for j in TT.query_ball_point(p,w+12):
        if not vivo[j] or hoja[j]!=hoja[e] or abs(dirn[j]@dirn[e])<.9: continue
        q=p+n*x[:,None]-c0[j]; l=q[:,0]*dirn[j][1]-q[:,1]*dirn[j][0]; si&=~((abs(q@dirn[j])<5)&(l>-ANCHO[j,:,1].mean()+.1)&(l<ANCHO[j,:,0].mean()-.1))
    if (~si).sum()*(x[1]-x[0])<.6: return p,w
    k=np.flatnonzero(np.diff(np.r_[0,si,0])); c=k.reshape(-1,2); a,b=c[(c[:,1]-c[:,0]).argmax()] if len(c) else (0,0); return (p+n*(x[a]+x[b-1])/2,(x[b-1]-x[a])/2) if b-a>1 else (p,0.)
q_=0; ya=[]
for e in sorted(pt,key=lambda e:pt[e][1]):
    p,w=hueco(*pt[e],e); q_+=w<pt[e][1]-.01
    if w<.28 or w<pt[e][1]-.01 and any(np.hypot(*(p-q))<max(w,v)+1 and de[k]!=de[e] and hoja[k]==hoja[e] for q,v,k in ya): pt.pop(e); continue
    pt[e]=(p,w); ya.append((p,w,e))
print('camellones angostados al hueco libre',q_)
for e in sorted(pt,key=lambda e:(de[e],e)):
    p,w=pt[e]; zo=piso_de(hoja[e])(p[None])[0]; q=(p[0],p[1],pega(zo[0],zo[1],p[None])[0],w,e)
    if abs(zo[1])<SIN_BARRERA.get(W[de[e]]['id'],.25): continue
    if BAR and de[BAR[-1][-1][4]]==de[e] and e-BAR[-1][-1][4]<=2 and (BAR[-1][-1][3]>.9)==(w>.9) and np.hypot(BAR[-1][-1][0]-p[0],BAR[-1][-1][1]-p[1])<14: BAR[-1].append(q)
    else: BAR.append([q])
# donde la calle cambia de tramo en OpenStreetMap la barrera sigue: dos pedazos que se continúan son uno solo
def sigue(a,b):
    d=np.subtract(b[0][:2],a[-1][:2]); l=np.hypot(*d)
    if l>9 or hoja[a[-1][4]]!=hoja[b[0][4]] or (a[-1][3]>.9)!=(b[0][3]>.9): return False
    return all(np.subtract(c[-1][:2],c[0][:2])@d>.97*l*np.hypot(*np.subtract(c[-1][:2],c[0][:2])) for c in (a[-4:],b[:4]) if len(c)>1)
q_=len(BAR); i=0
while i<len(BAR):
    for j in range(len(BAR)):
        if j!=i and (n_:=next((x+y for x,y in ((BAR[i],BAR[j]),(BAR[i],BAR[j][::-1]),(BAR[i][::-1],BAR[j])) if sigue(x,y)),None)): BAR[i]=n_; BAR.pop(j); i-=j<i; break
    else: i+=1
print('barreras unidas donde cambia el tramo',q_-len(BAR))
BAR=[b for b in BAR if len(b)>1]; print('camellones',len(BAR),round(sum(np.hypot(b[i+1][0]-b[i][0],b[i+1][1]-b[i][1]) for b in BAR for i in range(len(b)-1))),'m',round(time.time()-t0,1))
# ---- carriles: cada calle como una cinta, con qué orillas y qué rayas lleva en cada punto ----
CIN=[]; Ta=cKDTree(c0[act])
def tapada(q,i,k):   # otra calle de la misma hoja pasa por encima de este punto
    r=np.zeros(len(q),bool)
    for j,l in enumerate(Ta.query_ball_point(q,9)):
        for f_ in l:
            f_=act[f_]
            if de[f_]==i or hoja[f_]!=k: continue
            a=xy[A[f_]]; dd_=xy[B[f_]]-a; tt=((q[j]-a)@dd_)/max(dd_@dd_,1e-9)
            if 0<=tt<=1 and np.hypot(*(q[j]-a-tt*dd_))<ANCHO[f_,:,0 if (q[j]-a)@np.array([dd_[1],-dd_[0]])>0 else 1].mean()-.25: r[j]=True; break
    return r
def de_concreto(es):   # todo un piso es de lo mismo: de lo que OpenStreetMap dice de más metros suyos
    c=n_=0.
    for e in es:
        s_f=W_[de[e]].get('surface','')
        if s_f: n_+=dw[e]; c+=dw[e]*s_f.startswith('concrete')
    return bool(c>n_/2)
CON={k:de_concreto(es) for k,(s,es) in SIL.items()}; print('de concreto',sum(CON.values()),'de',len(CON))
for k,(s,es) in SIL.items():
    F=piso_de(k); por_=collections.defaultdict(list)
    for t in tiras(es,True):
        i=de[t[0]]; n=cuantos(W_[i],mw[i]); q0=np.array([xy[A[t[0]]]]+[xy[B[e]] for e in t]); nn=np.array([ORI[t[0],0]]+[ORI[e,1] for e in t]); an=np.array([ANCHO[t[0],0]]+[ANCHO[e,1] for e in t]); p=q0+nn*((an[:,0]-an[:,1])/2)[:,None]; w=an.sum(1)/2; l_=np.hypot(*nn.T); nn=nn/l_[:,None]
        der,izq,cen=tapada(p+nn*(w-.15)[:,None],i,k),tapada(p-nn*(w-.15)[:,None],i,k),tapada(p,i,k); zo=F(p); zz=pega(zo[:,0],zo[:,1],p)
        CIN.append((p,zz,der*1+izq*2+cen*4,w,n,int(uno[i])+2*CON[k]+4*(k in MONUMENTO),k,W_[i]))
def adelgaza(q,fl):   # quita los puntos que quedan en línea con los demás: 4 cm de lado, 2 de alto, 4 de ancho
    s_=np.r_[0,np.cumsum(np.hypot(*np.diff(q[:,:2],axis=0).T))]; tol=np.array([.04,.04,.02,.04]); si=np.zeros(len(q),bool); si[[0,-1]]=True; c=np.nonzero(np.diff(fl))[0]; si[c]=si[c+1]=True; f=np.nonzero(si)[0]; pila=list(zip(f,f[1:]))
    while pila:
        a,b=pila.pop()
        if b-a<2: continue
        t=((s_[a+1:b]-s_[a])/max(s_[b]-s_[a],1e-9))[:,None]; d_=(abs(q[a+1:b]-q[a]-(q[b]-q[a])*t)/tol).max(1); k=int(d_.argmax())
        if d_[k]>1: k+=a+1; si[k]=True; pila+=[(a,k),(k,b)]
    return si
total=sum(len(c[0]) for c in CIN)
for j,(p,zz,fl,w,*r_) in enumerate(CIN): si=adelgaza(np.c_[p,zz,w],fl); CIN[j]=(p[si],zz[si],fl[si],w[si],*r_)
print('puntos de cinta',total,'quedan',sum(len(c[0]) for c in CIN))
print('cintas',len(CIN),sum(len(c[0]) for c in CIN),'puntos',round(sum(np.hypot(*np.diff(c[0],axis=0).T).sum() for c in CIN)),'m',round(time.time()-t0,1))
# ---- cruces: hojas que se tocan, se enciman o van pegadas. Se publican enteros, y nada más los de listos.json, que ya se vieron de lejos, de cerca y manejando; con --todo van todos ----
ks=sorted(SIL); ik={k:i for i,k in enumerate(ks)}; uv=set()
def une(h,j):
    if h!=j and h in ik and j in ik: uv.add((ik[h],ik[j]))
for e in act:
    for f_ in choca[e]: une(hoja[e],hoja[f_])
    for n in (A[e],B[e]):
        for *_,f_ in ady[n]: une(hoja[e],hoja[f_])
for i,j in cKDTree(c0[act]).query_pairs(16):
    a,b_=act[i],act[j]
    if np.hypot(*(c0[a]-c0[b_]))<mw[de[a]]+mw[de[b_]]+1: une(hoja[a],hoja[b_])
uv=np.array(sorted(uv)); NC,cruce=connected_components(sp.csr_matrix((np.ones(len(uv)),(uv[:,0],uv[:,1])),(len(ks),len(ks))),directed=False); cruce={k:int(cruce[i]) for k,i in ik.items()}
LISTOS=json.loads((pathlib.Path(__file__).parent/'listos.json').read_text()); ea=act[np.isin(hoja[act],ks)]; Tc=cKDTree(c0[ea]); van={}
for n,(x,y,*solo) in LISTOS.items():   # con "puente" al final, de ese cruce sólo va lo que pasa por arriba; con "pintado", va corrido a la calle pintada (corrido.json)
    d_,j=Tc.query((x,y)); assert d_<30,('no hay cruce en',n,d_); van[cruce[hoja[ea[j]]]]=(n,solo==['puente'])
print('cruces',NC,'listos',len(van),'de',len(LISTOS),{n:sum(1 for k in ks if cruce[k]==c) for c,(n,_) in van.items()}); TODO_='--todo' in sys.argv; ZANJA={s['k'] for s in SAL if s['t']>1}
va_=lambda k: TODO_ or cruce[k] in van and not (van[cruce[k]][1] and k in ZANJA)
SAL=[s for s in SAL if va_(s['k'])]; COL=[c for c in COL if va_(c[5])]; BAR=[b for b in BAR if va_(hoja[b[0][4]])]; CIN=[c for c in CIN if va_(c[6])]; print('van',len(SAL),'partes',len(COL),'columnas',len(BAR),'camellones',len(CIN),'cintas')
# ---- orillas.json: por dónde van los muros de las rampas y las zanjas, en decímetros, con su lado de afuera a la derecha: trafico.py aparta de ellos los carriles de la calle de junto ----
ORL=[[round(float(v)*10) for v in (*s['P'][i],*s['P'][j])] for s in SAL if s['t'] in (0,2) for ii,fl in s['r'] for i,j,f_ in zip(ii,ii[1:]+ii[:1],fl) if f_ in (1,2,7) and abs(s['o'][i]+s['o'][j])>.7]
(pathlib.Path(__file__).parent/'orillas.json').write_text('[\n'+',\n'.join(json.dumps(q,separators=(',',':')) for q in ORL)+'\n]\n'); print('orillas',len(ORL))
# ---- archivo: ocho corrientes, cada una con lo suyo, que así se comprime mejor ----
COR=[bytearray() for _ in range(8)]; T_,X_,Y_,Z_,F_,C_,D_c,A_=range(8); ant=[0]*6   # cuentas, x, y, z, orillas, triángulos, otros puntos, anchos
def u_(v,c=T_):
    v=int(v); out=COR[c]
    while v>127: out.append(v&127|128); v>>=7
    out.append(v)
def s_(v,c=T_): v=int(v); u_(v*2 if v>=0 else -v*2-1,c)
def salta(): ant[3:]=[0,0,0]
def pun(*p):   # cada punto se dice como lo que se aparta de seguir derecho
    for i,v in enumerate(p): v=round(float(v)*(25 if i<2 else 50)); d_=v-ant[i]; s_(d_-ant[3+i],X_+i); ant[i]=v; ant[3+i]=d_
def corridas(fl,c=F_):
    j=0
    while j<len(fl):
        m=j
        while m<len(fl) and fl[m]==fl[j]: m+=1
        u_(int(fl[j])+8*(m-j),c); j=m
def anchos_(w):
    v=0
    for q in w: q=round(float(q)*20); s_(q-v,A_); v=q
def teje(ix,anillos):   # los triángulos, uno pegado a otro: 0 sigue al de adelante, 1 al de atrás, 2 no hay, 3 otro
    sig,pre={},{}; c=0
    for ii in anillos:
        for j in range(len(ii)): sig[c+j]=c+(j+1)%len(ii); pre[c+j]=c+(j-1)%len(ii)
        c+=len(ii)
    pos=collections.defaultdict(list); c=0
    for ii in anillos:
        for i in ii: pos[i].append(c); c+=1
    lado={}
    for t_,tr in enumerate(ix):
        for a_,b_ in ((0,1),(1,2),(2,0)): lado[int(tr[a_]),int(tr[b_])]=t_
    pid=[i for ii in anillos for i in ii]; hecho=set(); cod=[]; sem=[]
    def cerca(i,refs):   # el lugar del anillo de un punto repetido: el más próximo a los que ya van
        l=pos[i]; return l[0] if len(l)==1 else min(l,key=lambda q:min(abs(q-r) for r in refs))
    for a0 in range(len(pid)):
        t_=lado.get((pid[a0],pid[sig[a0]]))
        if t_ is None or t_ in hecho: continue
        sem.append(a0); pila=[(a0,sig[a0])]
        while pila:
            a_,b_=pila.pop(); t_=lado.get((pid[a_],pid[b_]))
            if t_ is None or t_ in hecho: cod.append((2,)); continue
            hecho.add(t_); c_=next(int(q) for q in ix[t_] if q!=pid[a_] and q!=pid[b_])
            if pid[sig[b_]]==c_: c_=sig[b_]; cod.append((0,))
            elif pid[pre[a_]]==c_: c_=pre[a_]; cod.append((1,))
            else: c_=cerca(c_,(a_,b_)); cod.append((3,c_))
            if c_!=pre[a_]: pila.append((a_,c_))
            if c_!=sig[b_]: pila.append((c_,b_))
    return sem,cod,len(ix)-len(hecho)
NOMBRE=lambda k: collections.Counter(W_[de[e]].get('name','') for e in SIL[k][1]).most_common(1)[0][0]
BARAND=json.loads((pathlib.Path(__file__).parent/'barandales.json').read_text()) if (pathlib.Path(__file__).parent/'barandales.json').exists() else {}
def estilo(k):   # el barandal: 1, tres tubos blancos; 0, parapeto de concreto con un tubo; 17, celosía de acero en zigzag, como en las fotos del de República
    n=NOMBRE(k)
    if any(q in n for q in ('República','Hidalgo')): return 17
    if any(q in n for q in ('Vallarta','Juan Pablo','Matute','Patria','Álvarez del Castillo')): return 1
    if any(q in n for q in ('Mariano Otero','Perif')): return 0
    # sin foto, uno u otro según el número de sus calles en OpenStreetMap. Queda escrito en barandales.json: el de un puente publicado no cambia porque se agreguen más
    q=sorted(int(W[de[e]]['id']) for e in SIL[k][1]); return BARAND.setdefault(f'{q[0]}-{q[-1]}',q[0]%2)
u_(len(SAL)); perd=0
for s in SAL:
    u_(s['t']+4*estilo(s['k'])+8*CON[s['k']]+16*(s['k'] in MONUMENTO)+32*(s['h'] is not None)); u_(len(s['r']))
    for ii,fl in s['r']:
        u_(len(ii)); salta()
        for i in ii: pun(*s['P'][i],s['z'][i])
        corridas(fl)   # lo que lleva cada orilla
    if s['h'] is not None:   # debajo de otra zanja: la altura del techo en cada punto, en decímetros
        v=0
        for i in (i for ii,_ in s['r'] for i in ii): q=round(float(s['h'][i])*10); s_(q-v,A_); v=q
    sem,cod,p_=teje(s['ix'],[ii for ii,_ in s['r']]); perd+=p_; u_(len(sem)); w=0
    for a0 in sem: u_(a0-w); w=a0
    u_(len(cod))
    for j in range(0,len(cod),3): c_=[q[0] for q in cod[j:j+3]]+[0,0]; COR[C_].append(c_[0]+4*c_[1]+16*c_[2])   # 0, 1, 2 y 3 van de tres en tres por byte
    w=0
    for q in cod:
        if q[0]==3: s_(q[1]-w,D_c); w=q[1]
if not TODO_: (pathlib.Path(__file__).parent/'barandales.json').write_text('{\n'+',\n'.join(f' {json.dumps(q)}: {v}' for q,v in sorted(BARAND.items()))+'\n}\n')
print('triángulos perdidos',perd); u_(len(COL))
for x,y,zt,a,w,_ in COL: salta(); pun(x,y,zt); u_(round(a/math.pi*180)); u_(round(w*10))
u_(len(BAR))
for b in BAR: u_(len(b)); salta(); [pun(*q[:3]) for q in b]; anchos_([q[3] for q in b])   # la z de las cintas va en cuartos de metro: sólo dice en qué piso van
u_(len(CIN))
for p,zz,fl,w,n,q,*_ in CIN: u_(len(p)); u_(n); u_(q); salta(); [pun(*r,z_/12.5) for r,z_ in zip(p,zz)]; corridas(fl); anchos_(w)
pickle.dump((CIN,COL,BAR),open(S+'cintas.pkl','wb'))
out=struct.pack('<8I',*map(len,COR))+b''.join(map(bytes,COR)); zz=gzip.compress(out,9,mtime=0); (WEB/'capas-3d/niveles.gz').write_bytes(zz)
J=WEB/'guadalajara-3d-niveles.js'; js,n_=re.subn(r'niveles\.gz\?v=\w+','niveles.gz?v='+hashlib.sha256(zz).hexdigest()[:8],J.read_text(encoding='utf8')); assert n_==1,'la página no pide niveles.gz con su versión'; J.write_text(js,encoding='utf8')   # el archivo se guarda un día en el navegador: la versión va en quien lo pide
print('archivo',len(out),'por corriente',[(len(c),len(gzip.compress(bytes(c),9))) for c in COR],len(zz),round(time.time()-t0,1))
json.dump(dict(partes=len(SAL),tri=sum(len(s['ix']) for s in SAL),area=sum(a for *_,a in PARTES),col=len(COL),bar=len(BAR),cin=len(CIN)),open(S+'cuentas.json','w'))
