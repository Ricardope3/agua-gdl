"""Paso 7. Quita de calles.gz los pedazos de camellón que quedan sobre una zanja abierta o dentro de una rampa: ahí no hay suelo donde plantarlos.
Se corre después de vida.py, de camellones.mjs y de forma.py. Lo que no toca una zanja se queda byte por byte como estaba."""
import gzip,hashlib,json,math,pickle,sys
import numpy as np
from rutas import S, WEB
import geos as g
W=WEB/'capas-3d'
b=gzip.decompress((W/'calles.gz').read_bytes()); o=0
def r():
    global o
    n=0; s=0
    while True:
        c=b[o]; o+=1; n|=(c&127)<<s; s+=7
        if c<128: return n
zz=lambda n: -(n+1)//2 if n&1 else n//2
def camino(mas):
    x=y=0; p=[]
    for _ in range(r()): x+=zz(r()); y+=zz(r()); p.append((x/10,y/10)+((r()/10,) if mas else ()))
    return np.array(p,float)
for _ in range(r()):   # las rutas de los coches: sólo se brincan
    r(); f=r(); r(); r(); r(); r(); camino(f&2)
    for _ in range(r()): r()
corte=o; F=[(r(),camino(1)) for _ in range(r())]; assert o==len(b),'calles.gz no acaba donde debe'
# ---- lo que no tiene suelo: zanjas abiertas, con su remate, y rampas macizas ----
VAN={c[6] for c in pickle.load(open(S+'cintas.pkl','rb'))[0]}   # sólo las hojas que publica forma.py
PARTES,_=pickle.load(open(S+'partes.pkl','rb')); malas=[p for k,t,p,_ in PARTES if t in (0,2) and k in VAN]; assert malas,'nada publicado: corre antes forma.py'; U=g.polis(malas).une(); Z=U.buf(.45,2,2,2); P=Z.prep()
caj=np.array([[*p[0].min(0),*p[0].max(0)] for p in malas])
def cerca(q,w): lo,hi=q.min(0)-w-1,q.max(0)+w+1; return ((caj[:,0]<hi[0])&(caj[:,2]>lo[0])&(caj[:,1]<hi[1])&(caj[:,3]>lo[1])).any()
sal=[]; sobra=[]; quito=0.; toco=0; antes=0.
for t,f in F:
    L=np.r_[0,np.cumsum(np.hypot(*np.diff(f[:,:2],axis=0).T))]; antes+=L[-1] if t<4 else 0
    if t>3 or not cerca(f[:,:2],f[:,2].max()): sal.append((t,f)); continue
    s=np.unique(np.r_[np.arange(0,L[-1],1.),L]); p=np.c_[[np.interp(s,L,f[:,i]) for i in range(3)]].T; u=np.gradient(p[:,:2],s,axis=0) if len(s)>2 else np.repeat([p[-1,:2]-p[0,:2]],len(s),0); u/=np.maximum(np.hypot(*u.T),1e-9)[:,None]; n=np.c_[-u[:,1],u[:,0]]
    lib=[]   # en cada metro, el pedazo libre más ancho de lado a lado
    for q,m in zip(p,n):
        w=q[2]; K=max(3,int(w/.25)); a=np.linspace(-w,w,2*K+1); si=[not P.tiene(*(q[:2]+m*x)) for x in a]
        if all(si): lib.append((0.,w)); continue
        mejor=(0,0); i=0
        while i<len(a):
            j=i
            while j<len(a) and si[j]: j+=1
            if j-i>mejor[1]-mejor[0]: mejor=(i,j)
            i=max(j,i+1)
        i,j=mejor; lib.append(((a[i]+a[j-1])/2,(a[j-1]-a[i])/2) if j-i>1 else (0.,0.))
    lib=np.array(lib); ok=lib[:,1]>=min(.55,f[:,2].max()*.8)
    if ok.all() and (abs(lib[:,0])+p[:,2]-lib[:,1]).max()<.6: sal.append((t,f)); continue   # ya está recortado: volver a correrlo no lo mueve (Z ya le deja .45 m)
    toco+=1; i=0; mios=[]
    while i<len(s):
        j=i
        while j<len(s) and ok[j] and (j==i or abs(lib[j,0]-lib[j-1,0])<.6): j+=1
        if j-i>1 and s[j-1]-s[i]>=5:
            q=np.c_[p[i:j,:2]+n[i:j]*lib[i:j,:1],lib[i:j,1]]; k=[0]   # menos puntos: los que hacen falta para no apartarse 6 cm
            for m in range(2,len(q)):
                a,c=q[k[-1]],q[m]; w=np.linspace(0,1,m-k[-1]+1)[1:-1,None]
                if np.abs(a+(c-a)*w-q[k[-1]+1:m]).max()>.06: k.append(m-1)
            mios.append((t,q[k+[len(q)-1]])); quito-=s[j-1]-s[i]
        i=max(j,i+1)
    quito+=L[-1]; sal.append(mios[0] if mios else None); sobra+=mios[1:]
# cada uno conserva su número, y con él sus plantas (como en camellones.mjs): los pedazos de más toman los lugares vacíos y luego el final
for i in range(len(sal)-1,-1,-1):
    if sal[i] is None:
        if sobra: sal[i]=sobra.pop()
        else: del sal[i]
sal+=sobra
print('camellones',len(F),'tocados',toco,'quedan',len(sal),'quitados',round(quito),'m de',round(antes)); assert toco
out=bytearray(b[:corte])
def v(n):
    n=int(n)
    while n>127: out.append(n&127|128); n>>=7
    out.append(n)
def s_(n): n=int(n); v(2*n if n>=0 else -2*n-1)
v(len(sal))
for t,f in sal:
    v(t); v(len(f)); x=y=0
    for a,c,w in f: a,c=round(a*10),round(c*10); s_(a-x); s_(c-y); x,y=a,c; v(round(w*10))
if '--escribe' in sys.argv:
    (W/'calles.gz').write_bytes(gzip.compress(bytes(out),9,mtime=0)); J=json.loads((W/'vida.json').read_text()); J.pop('version'); J['version']=hashlib.sha1((W/'calles.gz').read_bytes()+(W/'modelos.gz').read_bytes()+json.dumps(J).encode()).hexdigest()[:10]; t=(W/'vida.json').read_text(); (W/'vida.json').write_text(json.dumps(J,ensure_ascii='\\u' in t,separators=(',',':') if '": ' not in t else None)); print('escrito',len(out),J['version'])
