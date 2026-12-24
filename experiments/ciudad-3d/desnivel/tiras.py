"""Paso 3, para mirar. El satélite enderezado a lo largo de cada túnel (T) o puente (P), con marcas cada 50 m: de aquí se leen a ojo los tramos techados de techos.py.
python3 tiras.py T|P SALIDA desde hasta [largo mínimo]   (deja SALIDA.jpg y SALIDA.json)"""
import pickle, sys, json, os, subprocess, urllib.request, base64, collections, math, concurrent.futures as cf
import numpy as np
from rutas import S as S_
D=pickle.load(open(S_+'cruces.pkl','rb')); W,P,i0,C,cr=D['W'],D['P'],D['i0'],D['C'].copy(),D['cr']
tipo,sal,a0,a1=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); Lmin=float(sys.argv[5]) if len(sys.argv)>5 else 60
for i,w in enumerate(W):
    if C[i]==0 and w['t'].get('bridge') not in (None,'no'): C[i]=1
S=[i for i,w in enumerate(W) if (C[i]<0 if tipo=='T' else C[i]>0)]
ini=collections.defaultdict(list)
for i in S: n=W[i]['n']; ini[n[0]].append((i,1)); ini[n[-1]].append((i,-1))
def pts(i,s): p=P[i0[i]:i0[i+1]]; return p if s>0 else p[::-1]
usado=set(); cad=[]
for i in sorted(S,key=lambda i:-np.hypot(*np.diff(P[i0[i]:i0[i+1]],axis=0).T).sum()):
    if i in usado: continue
    usado.add(i); c=[(i,1)]
    for lado in (1,-1):
        while True:
            j,s=c[-1] if lado>0 else (c[0][0],-c[0][1]); p=pts(j,s); n=W[j]['n'][-1 if s>0 else 0]; u=p[-1]-p[-2]; u=u/np.hypot(*u); m=None
            for k,t in ini[n]:
                if k in usado: continue
                q=pts(k,t); v=q[1]-q[0]; v=v/np.hypot(*v); 
                if u@v>.85 and (m is None or u@v>m[0]): m=(u@v,k,t)
            if not m: break
            usado.add(m[1]); 
            if lado>0: c.append((m[1],m[2]))
            else: c.insert(0,(m[1],-m[2]))
    p=np.concatenate([pts(j,s)[(0 if q==0 else 1):] for q,(j,s) in enumerate(c)]); L=np.hypot(*np.diff(p,axis=0).T).sum(); cad.append((L,c,p))
# de las que van juntas, una
cad.sort(key=lambda q:-q[0]); ele=[]
def lejos(p,q):
    a,b=q[:-1],q[1:]; d=b-a; m=[]
    for x in p: t=np.clip(((x-a)*d).sum(1)/np.maximum((d*d).sum(1),1e-9),0,1); m.append(np.hypot(*(a+d*t[:,None]-x).T).min())
    return np.median(m)
for L,c,p in cad:
    if L<Lmin or any(lejos(p,q[2])<26 for q in ele): continue
    ele.append((L,c,p))
print(len(cad),'cadenas,',len(ele),'estructuras de',Lmin,'m o más')
json.dump([dict(L=round(L,1),nombre=next((W[j]['t'].get('name') for j,_ in c if W[j]['t'].get('name')),''),clase=W[c[0][0]]['t']['highway'],vias=[W[j]['id'] for j,_ in c],p=p.round(2).tolist()) for L,c,p in ele],open(sal+'.json','w'))
E_=60; e=.4; alto=int(2*32/e)   # tira de 64 m de ancho, .4 m por punto, 60 m más a cada lado
def baja(U,t):
    import time
    for i in range(6):
        try: b=urllib.request.urlopen(U,timeout=90).read(); assert b[:2]==b'\xff\xd8'; open(t,'wb').write(b); return
        except Exception as e: time.sleep(1.5*(i+1))
    print('no baja',U,file=sys.stderr); raise OSError(U)
def tira(k):
    L,c,p=ele[k]; u=p[0]-p[1]; u/=np.hypot(*u); v=p[-1]-p[-2]; v/=np.hypot(*v); p=np.concatenate([[p[0]+u*E_],p,[p[-1]+v*E_]]); s=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(p,axis=0).T))])
    n=int(s[-1]/e); q=np.arange(n)*e; X=np.interp(q,s,p[:,0]); Y=np.interp(q,s,p[:,1]); dx=np.interp(q+4,s,p[:,0])-np.interp(q-4,s,p[:,0]); dy=np.interp(q+4,s,p[:,1])-np.interp(q-4,s,p[:,1]); m=np.hypot(dx,dy); dx/=m; dy/=m
    o=(np.arange(alto)-alto/2)*e; XX=X[None]+o[:,None]*dy[None]; YY=Y[None]-o[:,None]*dx[None]
    x0,x1,y0,y1=XX.min()-2,XX.max()+2,YY.min()-2,YY.max()+2; w,h=int((x1-x0)/e),int((y1-y0)/e); r=min(1,2000/max(w,h)); w,h=int(w*r),int(h*r)
    t=os.path.expanduser(f'~/Movies/agua-gdl/ciudad-3d/satelite-ref/tira_{int(x0)}_{int(y0)}_{w}.jpg')
    if not os.path.exists(t) or os.path.getsize(t)<3000:
        U=f'https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox={x0+672000},{y0+2286500},{x1+672000},{y1+2286500}&bboxSR=32613&imageSR=32613&format=jpg&f=image&size={w},{h}'
        baja(U,t)
    I=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',t,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,stdin=subprocess.DEVNULL).stdout,np.uint8).reshape(h,w,3)
    J=I[np.clip(((y1-YY)/(y1-y0)*h).astype(int),0,h-1),np.clip(((XX-x0)/(x1-x0)*w).astype(int),0,w-1)]
    f=sal+f'-{k}.jpg'; subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{n}x{alto}','-i','-','-q:v','3',f],input=J.tobytes()); return k,n,f
def segura(k):
    try: return tira(k)
    except Exception as e: print('falta',k,str(e)[:90],file=sys.stderr); return None
with cf.ThreadPoolExecutor(3) as ex: R=[r for r in ex.map(segura,range(a0,min(a1,len(ele)))) if r]
AN=1840; y=0; s=[]
for k,n,f in R:
    L,c,p=ele[k]; m=p[len(p)//2]; filas=-(-n//AN); b=base64.b64encode(open(f,'rb').read()).decode()
    s.append(f'<text x="4" y="{y+13}" font-size="13" font-family="Helvetica" font-weight="bold">{tipo}{k} {next((W[j]["t"].get("name") for j,_ in c if W[j]["t"].get("name")),"—")} · {W[c[0][0]]["t"]["highway"]} · {L:.0f} m · centro {m[0]:.0f},{m[1]:.0f}</text>'); y+=17
    for r in range(filas):
        s.append(f'<svg x="0" y="{y}" width="{AN}" height="{alto}" viewBox="{r*AN} 0 {AN} {alto}"><image href="data:image/jpeg;base64,{b}" width="{n}" height="{alto}"/>')
        for q in range(-50,int(L)+60,50):
            x=(q+E_)/e
            if r*AN<=x<(r+1)*AN: s.append(f'<path d="M{x} 0v10M{x} {alto}v-10" stroke="#ff0" stroke-width="2"/><text x="{x+3}" y="12" font-size="12" font-family="Helvetica" fill="#ff0" stroke="#000" stroke-width="3" paint-order="stroke">{q}</text>')
        for x in (E_/e,(E_+L)/e): s.append(f'<path d="M{x} 0V{alto}" stroke="#f0f" stroke-width="1.5" stroke-dasharray="6 6"/>')
        s.append('</svg>'); y+=alto+3
    y+=4
open(sal+'.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {AN} {y}" width="{AN}" height="{y}"><rect width="{AN}" height="{y}" fill="#fff"/>'+''.join(s)+'</svg>'); print(AN,y)
