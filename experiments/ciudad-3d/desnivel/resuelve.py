"""Paso 5. Qué tan arriba o abajo del suelo va cada muestra: un programa lineal por cada grupo de cruces (HiGHS, de scipy), con pendiente de 7 %, curvas suaves y 6.3 m de paso libre. Lee lo de los pasos 1, 2 y 4; deja o.npy, techo.npy y arr.pkl."""
import pickle, sys, time, collections, math, json
import numpy as np
from scipy import sparse as sp
from scipy.sparse.csgraph import dijkstra, connected_components
from scipy.optimize import linprog
from multiprocessing import get_context
from rutas import S, REPO
from anchos import justo
t0=time.time()
Z=np.load(S+'muestras.npz'); xy,A,B,dw,de,en,C,tag,mw,link,clavo,mueve,clase=[Z[k] for k in 'xy A B dw de en C tag mw link clavo mueve clase'.split()]; N=len(xy)
D=pickle.load(open(S+'cruces.pkl','rb')); W,cr=D['W'],D['cr']; tren=pickle.load(open(S+'tren.pkl','rb'))
C=C.copy(); tag=tag.copy()
for i,w in enumerate(W):
    if w['id'] in (813318853,1559160815): C[i]=0; tag[i]=0     # la planta baja del aeropuerto: no es túnel
H,HV,PEN,RAD=6.3,7.8,.07,450.
# el tablero del Puente Matute Remus ya está modelado como monumento: aquí va a su altura exacta
PUENTE={805802346,732729802,732729801,142721796}; FIJO={}
sys.path.insert(0,str(REPO/'experiments/ciudad-3d/hitos'))
for m in ('mathutils','mathutils.geometry'): sys.modules.setdefault(m,type(sys)(m))
sys.modules['mathutils'].Vector=sys.modules['mathutils.geometry'].tessellate_polygon=tuple
from puente import tierra,zp,U as U0,GIRO,CENTRO
def tablero(p): q=p-np.array(CENTRO); a=math.radians(GIRO); x,y=q[:,0]*math.cos(a)+q[:,1]*math.sin(a)+U0,-q[:,0]*math.sin(a)+q[:,1]*math.cos(a); return np.where((abs(y)<14)&(x>-430)&(x<516),[max(0,zp(v)-tierra(v)) for v in x],0.)
en_puente=np.array([w['id'] in PUENTE for w in W])[de]; nn=np.unique(np.r_[A[en_puente],B[en_puente]]); FIJO=dict(zip(nn.tolist(),tablero(xy[nn]).tolist())); print('tablero del Matute Remus',len(FIJO),'muestras, hasta',round(max(FIJO.values()),2))
# las rampas del túnel de La Minerva suben más despacio que el 7 % de las demás. Lo medido, en la foto aérea y en el terreno del INEGI, es su largo; la pendiente sale de él y de la hondura calculada. Calle, pendiente y de qué y a qué y: más allá la misma calle ya baja a otro paso
SUAVE={826216405:[(.033,140,1e9)],131822656:[(.033,140,1e9)],284557002:[(.033,-1e9,1290)],284557003:[(.033,-1e9,1290)],131823474:[(.053,-1e9,1e9)]}
# Vallarta sobre Patria: dónde toca el suelo cada rampa y dónde acaba de subir o bajar sale del ancho de la sombra de sus muros en la foto aérea
SUAVE|={k:[(.046,-1e9,800),(.018,800,1e9)] for k in (643528922,103336998)}|{k:[(.05,-1e9,1000),(.018,1000,1190)] for k in (103336992,103336999)}|{k:[(.043,-1e9,905),(.052,905,1e9)] for k in (216571854,216571855)}
pen=np.full(len(A),PEN); ym=(xy[A][:,1]+xy[B][:,1])/2
for i,w in enumerate(W):
    for q,y0,y1 in SUAVE.get(w['id'],()): e=np.nonzero((de==i)&(ym>y0)&(ym<y1))[0]; pen[e]=q; mueve[A[e]]=mueve[B[e]]=True
PIE=np.zeros(N,bool); e=np.isin(de,[i for i,w in enumerate(W) if w['id'] in (216571854,216571855)]); PIE[A[e]]=PIE[B[e]]=True   # su etiqueta de puente abarca también las rampas: en la punta va a ras
G=sp.csr_matrix((np.r_[dw,dw],(np.r_[A,B],np.r_[B,A])),(N,N))
TE=json.load(open(S+'techos.json')); viaid={w['id']:i for i,w in enumerate(W)}
def sobre(p,q):   # metros a lo largo de la línea p del punto más cercano a cada q
    p=np.array(p); a,b=p[:-1],p[1:]; d=b-a; L2=np.maximum((d*d).sum(1),1e-9); s0=np.r_[0,np.cumsum(np.sqrt(L2))]; t=np.clip(((q[:,None]-a)*d).sum(2)/L2,0,1); e=np.hypot(*np.moveaxis(q[:,None]-(a+t[...,None]*d),2,0)); k=e.argmin(1); r=np.arange(len(q)); return s0[k]+t[r,k]*np.sqrt(L2[k])
techo=tag[de]<0; medio=(xy[A]+xy[B])/2
for vs,p,iv in TE['techo']:
    e=np.nonzero(np.isin(de,[viaid[v] for v in vs]))[0]
    if not len(e): continue
    s=sobre(p,medio[e]); techo[e]=np.any([(s>=a)&(s<=b) for a,b in iv],0) if iv else False
tc=np.zeros(N,bool); tc[A[techo]]=tc[B[techo]]=True; np.save(S+'techo.npy',techo)
tp=np.zeros(N,bool); tn=np.zeros(N,bool); tl=np.zeros(N,bool)
m=tag[de]>0; tp[A[m]]=tp[B[m]]=True; m=tag[de]<0; tn[A[m]]=tn[B[m]]=True; m=tag[de]==0; tl[A[m]]=tl[B[m]]=True
# donde las laterales ya se juntaron con la rampa, el piso va a ras: el pie de oriente del puente de República
for x_,y_,r_ in ((992.4,849.6,9.),): k=np.hypot(*(xy-(x_,y_)).T)<r_; clavo=clavo|k; print('a ras',int(k.sum()),'muestras')
# calles que en la foto aérea van a ras junto a una zanja: el programa las hundía con ella, porque sus anchos se tocan. Patria sur y su vuelta a Vallarta
ARAS=np.zeros(N,bool)
for i,w in enumerate(W):
    if w['id'] in (483606755,154533851): k=np.unique(np.r_[A[de==i],B[de==i]]); clavo[k]=True; ARAS[k]=True
libre=mueve&~clavo                      # las que pueden subir o bajar; las demás van a ras
m=mueve[A]|mueve[B]; E=np.nonzero(m&(libre[A]|libre[B]))[0]
# cada cruce amarra dos calles: las muestras de cada una bajo o sobre el ancho de la otra
arr=[]; ady=collections.defaultdict(list)
for e in np.nonzero(m)[0]: ady[A[e]].append((B[e],dw[e],de[e])); ady[B[e]].append((A[e],dw[e],de[e]))
def cerca(n,w,r):   # muestras de la misma calle a r metros o menos por la red, sin doblar
    v={n:0.}; cola=[(n,None)]
    while cola:
        a,p=cola.pop()
        for b,d,q in ady[a]:
            if b in v or v[a]+d>r: continue
            if p is not None:
                u=xy[a]-xy[p]; k=xy[b]-xy[a]
                if u@k<.7*math.hypot(*u)*math.hypot(*k): continue
            v[b]=v[a]+d; cola.append((b,a))
    return list(v)
for q,(a,k,t,b,l,u,x,y,s) in enumerate(cr):
    na,nb=en[q]
    if C[a]==C[b]: 
        if tag[a]==tag[b]: continue
        a,b,na,nb=(a,b,na,nb) if tag[a]>tag[b] else (b,a,nb,na)
    elif C[a]<C[b]: a,b,na,nb=b,a,nb,na
    s=max(.35,s); arr.append((q,a,b,cerca(na,a,min(40,(mw[b]+3)/s)),cerca(nb,b,min(40,(mw[a]+3)/s)),1 if tag[a]>0 else -1))
print('cruces',len(arr),round(time.time()-t0,1))
# componentes: por calle, por cruce
U=[];V=[]
for e in E: 
    if libre[A[e]] and libre[B[e]]: U.append(A[e]);V.append(B[e])
for _,a,b,sa,sb,_t in arr:
    s=[n for n in sa+sb if libre[n]]; U+=s[:-1]; V+=s[1:]
nc,co=connected_components(sp.csr_matrix((np.ones(len(U)),(U,V)),(N,N)),directed=False)
vivos=np.nonzero(libre)[0]; tam=collections.Counter(co[vivos].tolist()); print('componentes',len(tam),'la mayor',tam.most_common(3),round(time.time()-t0,1))
# piso debajo de lo largo del puente o del túnel: distancia a donde acaba la etiqueta
def alfin(t): 
    f=np.nonzero(t&(tl|clavo))[0]; ee=np.nonzero(t[A]&t[B])[0]; g=sp.csr_matrix((np.r_[dw[ee],dw[ee]],(np.r_[A[ee],B[ee]],np.r_[B[ee],A[ee]])),(N,N)); return dijkstra(g,indices=f,min_only=True) if len(f) else np.full(N,np.inf)
fp,fn=alfin(tp),alfin(tn)
# puentes que sí pasan sobre algo (calle o vía); los demás son de arroyo y van al ras
gg=np.nonzero((tag[de]!=0))[0]; _,ct=connected_components(sp.csr_matrix((np.ones(len(gg)),(A[gg],B[gg])),(N,N)),directed=False)
conalgo=set(); 
for q,a,b,sa,sb,t in arr: conalgo|={ct[n] for n in (en[q] if True else [])}
conalgo|={ct[n] for n,_ in tren}
porco=collections.defaultdict(list)
for k,(q,a,b,sa,sb,t) in enumerate(arr):
    s=[n for n in sa+sb if libre[n]]
    if s: porco[co[s[0]]].append(k)
ladoE=collections.defaultdict(list)
for e in E: ladoE[co[A[e] if libre[A[e]] else B[e]]].append(e)
# calles que van juntas: la otra dirección del mismo puente o túnel, y la rampa que apenas se separa de la suya, a la misma altura
from scipy.spatial import cKDTree
via=np.full(N,-1); via[A]=de; via[B]=de; rum=np.zeros((N,2)); v=xy[B]-xy[A]; v/=np.maximum(np.hypot(*v.T),1e-9)[:,None]; rum[A]=v; rum[B]=v
JU=np.array([justo(w['t'],mw[i]) for i,w in enumerate(W)]); Lb=np.nonzero(libre)[0]; To=np.nonzero(via>=0)[0]; Tk=cKDTree(xy[To]); cruzan={frozenset((a,b)) for _,a,b,_,_,_ in arr}; pares=collections.defaultdict(list); np_=0
for i,js in zip(Lb,Tk.query_ball_point(xy[Lb],14.5)):
    mejor={}
    for j in To[js]:
        if ARAS[j] or (libre[j] and (j<=i or co[i]!=co[j])) or via[i]==via[j] or C[via[i]]!=C[via[j]] or frozenset((via[i],via[j])) in cruzan: continue
        if abs(rum[i]@rum[j])<.9: continue
        q=xy[j]-xy[i]; l=abs(q@rum[i]); d=abs(q[0]*rum[i][1]-q[1]*rum[i][0])
        if l>4: continue
        junto=d<JU[via[i]]+JU[via[j]]; mismo=libre[j] and tag[via[i]]!=0 and tag[via[i]]==tag[via[j]]
        if (junto or mismo) and (via[j] not in mejor or l<mejor[via[j]][0]): mejor[via[j]]=(l,j,6. if junto else 1.5)
    for l,j,cs in mejor.values(): pares[co[i]].append((i,j,cs)); np_+=1
print('pares',np_,round(time.time()-t0,1))
trenco=collections.defaultdict(list)
for n,s in tren:
    if libre[n]: trenco[co[n]].append((n,s))
nodos=collections.defaultdict(list)
for n in vivos: nodos[co[n]].append(n)
# donde la calle de arriba no tiene lugar para subir, va pareja y la de abajo es la que se hunde (visto en el satélite)
HUNDE=[(-4286,19),(-3690,-1167),(-3591,-1240),(-3827,-1107),(-4042,-986),(-2830,7428),(305,6493),(448,6422),(7285,-2934),(-1224,4121),(11313,-5904),(-11128,-12255),(18024,-22315),(19069,-10480),(13754,-10361),(-3396,7590)]
hunde={k for k,(q,*_r) in enumerate(arr) if min(math.hypot(cr[q][6]-x,cr[q][7]-y) for x,y in HUNDE)<32}; print('hundidas',len(hunde))
fnmax=collections.defaultdict(float)
for m_ in np.nonzero(tn&np.isfinite(fn))[0]: fnmax[ct[m_]]=max(fnmax[ct[m_]],fn[m_])
valle=set(); loma=set()
def resuelve(c):
    es=ladoE[c]; ns=nodos[c]
    if not porco[c] and not trenco[c]: return c,ns,np.zeros(len(ns)),0,0,0.
    I={n:i for i,n in enumerate(ns)}; n=len(ns); fil=[];col=[];val=[];cota=[]; r=0; costo=[1.]*(2*n); extra=0; topes={}   # o = p - q
    def O(k,s): return [(I[k],s),(I[k]+n,-s)] if k in I else []
    def nueva(cs): nonlocal extra; costo.append(cs); extra+=1; return 2*n+extra-1
    def renglon(t,b):
        nonlocal r
        for j,v in t: fil.append(r);col.append(j);val.append(v)
        cota.append(b); r+=1
    for e in es:
        a,b=A[e],B[e]; d=dw[e]; s=nueva(30.); topes[s]=.025*d; s2=nueva(900.); t=O(a,1.)+O(b,-1.); renglon(t+[(s,-1.),(s2,-1.)],pen[e]*d); renglon([(j,-v) for j,v in t]+[(s,-1.),(s2,-1.)],pen[e]*d)
    # curvatura: en cada muestra, con la vecina que sigue derecho
    for k in ns:
        v=ady[k]
        for i in range(len(v)):
            for j in range(i):
                (a,da,_),(b,db,_)=v[i],v[j]; ua,ub=xy[a]-xy[k],xy[b]-xy[k]
                if ua@ub>-.8*math.hypot(*ua)*math.hypot(*ub): continue
                if len(v)>2 and ua@ub>-.95*math.hypot(*ua)*math.hypot(*ub): continue
                h=(da+db)/2; s=nueva(70.); t=O(a,1./da*h)+O(b,1./db*h)+O(k,-h*(1./da+1./db)); K=h*h/RAD; renglon(t+[(s,-1.)],K); renglon([(q,-w) for q,w in t]+[(s,-1.)],K)
    for k in porco[c]:
        q,a,b,sa,sb,t=arr[k]; T=nueva(0.); T2=nueva(0.); f=nueva(400.)   # el plano que los separa, libre de signo; f, lo que falte
        for m in sa: renglon([(j,-v) for j,v in O(m,1.)]+[(T,1.),(T2,-1.),(f,-1.)],-H)
        for m in sb: renglon(O(m,1.)+[(T,-1.),(T2,1.)],0.)
        quieta=sa if k in hunde else sb if tag[b]==0 and tag[a]>0 else sa if tag[a]==0 and tag[b]<0 else ()   # la que no lleva la etiqueta se queda donde está
        for m in quieta:
            if m in I: v=12. if t<0 and k not in hunde else 60.; costo[I[m]]+=v; costo[I[m]+n]+=v
    for m,s in trenco[c]:
        f=nueva(400.); renglon([(j,-s*v) for j,v in O(m,1.)]+[(f,-1.)],-(HV if s>0 else H))
    for m in ns:
        if m in FIJO: f=nueva(900.); renglon(O(m,1.)+[(f,-1.)],FIJO[m]); renglon([(j,-v) for j,v in O(m,1.)]+[(f,-1.)],-FIJO[m])
    for m in ns:                                                  # a lo largo de la etiqueta no toca el piso
        if ct[m] not in conalgo: continue
        if tp[m] and math.isfinite(fp[m]): s=nueva(2.5); renglon([(j,-v) for j,v in O(m,1.)]+[(s,-1.)],-(min(6.3,.042*fp[m]) if PIE[m] else min(4.6,1.4+.07*fp[m])))
        if m in valle: s=nueva(9.); renglon(O(m,1.)+[(s,-1.)],-5.4)
        elif m in loma: s=nueva(9.); renglon([(j,-v) for j,v in O(m,1.)]+[(s,-1.)],-5.)
        if tc[m]: s=nueva(8. if fnmax[ct[m]]>30 else .5); renglon(O(m,1.)+[(s,-1.)],-5.8)
        elif tn[m] and math.isfinite(fn[m]): s=nueva(1.5); renglon(O(m,1.)+[(s,-1.)],-min(5.2,1.+.07*fn[m]))
    for a,b,cs in pares.get(c,()): s=nueva(cs); t=O(a,1.)+O(b,-1.); renglon(t+[(s,-1.)],.02); renglon([(j,-v) for j,v in t]+[(s,-1.)],.02)
    M=sp.csr_matrix((val,(fil,col)),(r,2*n+extra)); q=linprog(costo,A_ub=M,b_ub=cota,bounds=[(0,topes.get(j)) for j in range(2*n+extra)],method='highs')
    if q.x is None: return c,ns,None,0,0,0.
    x=q.x; return c,ns,x[:n]-x[n:2*n],n,r,float(q.fun)
if __name__=='__main__':
    cs=sorted(tam,key=lambda c:-tam[c]); o=np.zeros(N); mal=0
    def vuelta(cs):
        global mal
        with get_context('fork').Pool(7) as P:
            for c,ns,v,n,r,f in P.imap_unordered(resuelve,cs,chunksize=1):
                if v is None: print('sin solución',c,len(ns)); continue
                o[ns]=v
    vuelta(cs)
    # lo que se hunde dos veces seguidas no sube a tomar aire en medio, ni un puente baja entre dos claros
    def tramos(s):
        r=set()
        for n0 in np.nonzero(libre&(o*s>4.4))[0]:
            for b0,d0,_ in ady[n0]:
                if o[b0]*s>4.4 or not libre[b0]: continue
                a,b,L,cam=n0,b0,d0,[b0]
                while L<230:
                    u=xy[b]-xy[a]; mejor=None
                    for c,d,_ in ady[b]:
                        k=xy[c]-xy[b]; v=(u@k)/(math.hypot(*u)*math.hypot(*k)+1e-9)
                        if c!=a and v>.8 and (mejor is None or v>mejor[0]): mejor=(v,c,d)
                    if mejor is None or not libre[mejor[1]]: break
                    a,b=b,mejor[1]; L+=mejor[2]
                    if o[b]*s>4.4: r|=set(cam); break
                    cam.append(b)
        return r
    valle|=tramos(-1); loma|=tramos(1); print('entre dos hundidos',len(valle),'entre dos claros',len(loma),round(time.time()-t0,1)); vuelta(sorted({co[n] for n in valle|loma},key=lambda c:-tam[c]))
    # la lateral que sale del suelo y vuelve al suelo se queda en el suelo: el programa la arrimaba a la rampa en el pie, donde sus anchos se enciman
    plana=0; encima={a for _,a,b,_,_,_ in arr}
    for i in np.unique(de[o[A]>.05]):
        if tag[i] or i in encima: continue
        e=np.nonzero(de==i)[0]
        k=np.r_[A[e],B[e]]; g=np.bincount(np.unique(k,return_inverse=True)[1]); u=np.unique(k)
        if .05<o[u].max()<1.2 and o[u].min()>-.05 and (g==1).any() and abs(o[u[g==1]]).max()<.05: o[u]=0.; plana+=1
    print('laterales que no suben',plana)
    print('listo',round(time.time()-t0,1),'sin solución',mal,'arriba',(o>.1).sum(),'abajo',(o<-.1).sum(),o.min(),o.max())
    np.save(S+'o.npy',o); p=np.abs(o[A]-o[B])/dw; q=(np.abs(o[A])+np.abs(o[B])>.05)&(dw>1); print('pendiente',np.percentile(p[q],[50,90,95,99,100]).round(3),'metros con más de 8%, 10%, 14%',[round(dw[q&(p>x)].sum()) for x in (.08,.10,.14)])
    libra=[]
    for q,a,b,sa,sb,t in arr: libra.append(min(o[sa])-max(o[sb]))
    libra=np.array(libra); print('libra',np.percentile(libra,[0,1,3,5,10,50]).round(2),'faltan',(libra<6).sum()); pickle.dump((arr,libra),open(S+'arr.pkl','wb'))
