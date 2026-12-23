"""Sigue el canal por los trazos de OpenStreetMap, de la presa Corona a la presa Las Pintas.
Uso: python3 ruta.py CARPETA   (lee osm/canales.json, deja canal.json)"""
import json,math,heapq,sys
D=sys.argv[1]
d=json.load(open(D+'/osm/canales.json'))
def km(a,b):
    p=math.pi/180;return 6371*math.hypot((a[1]-b[1])*p*math.cos(20.45*p),(a[0]-b[0])*p)
W=[(e['id'],e['tags'],[(g['lat'],g['lon']) for g in e['geometry']]) for e in d['elements'] if e['type']=='way']
cor=[(e['lat'],e['lon']) for e in d['elements'] if e['type']=='node'][0]
G={}
for i,t,g in W:
    if t.get('waterway')!='canal':continue
    for p,q in zip(g,g[1:]):
        G.setdefault(p,[]).append((q,km(p,q),i));G.setdefault(q,[]).append((p,km(p,q),i))
N=list(G)
# bridges between nearby endpoints, penalised
ends=[p for p in N if len(G[p])==1]
for p in ends:
    for q in N:
        k=km(p,q)
        if 0<k<1.5:G[p].append((q,k*4,None));G[q].append((p,k*4,None))
pres=[g for i,t,g in W if t.get('name')=='Presa de las Pintas'][0]
s=min(N,key=lambda p:km(p,cor));f=min(N,key=lambda p:min(km(p,x) for x in pres))
print('start gap',km(s,cor),'end gap',min(km(f,x) for x in pres))
Q=[(0,s)];B={s:0};P={}
while Q:
    c,p=heapq.heappop(Q)
    if c>B[p]:continue
    if p==f:break
    for q,k,i in G[p]:
        if c+k<B.get(q,9e9):B[q]=c+k;P[q]=(p,i);heapq.heappush(Q,(c+k,q))
if f not in B:sys.exit('no path')
r=[f];use=[]
while r[-1]!=s:
    p,i=P[r[-1]]
    if i is None:print('BRIDGE',r[-1],p,round(km(r[-1],p),2))
    use.append(i);r.append(p)
r.reverse();json.dump(r,open(D+'/canal.json','w'))
print('pts',len(r),'km',round(sum(map(km,r,r[1:])),1),'ways',len(set(use)))
