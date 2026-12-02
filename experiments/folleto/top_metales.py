import csv, sys, unicodedata
from collections import defaultdict
MET = ('ARSENICO','CADMIO','CROMO','MERCURIO','NIQUEL','PLOMO')
B = ('EL SALTO','ZAPOTLANEJO','PONCITLAN','OCOTLAN','JUANACATLAN')
def plain(s): return ''.join(c for c in unicodedata.normalize('NFD', s.upper()) if unicodedata.category(c)!='Mn')
def fac(u):
    u=u.strip().lower(); return 1000.0 if u.startswith('ton') else 1.0 if u.startswith('kg') else 0.001
KEYS=['ZOLTEK','CUERVO','CELANESE','HILASAL','QUIMIKAO','MEXICHEM','GRIVATEC','ZF ','HERSHEY','VIRBAC','URREA','EMPAQUES MODERNOS','IBM','HONDA','NESTL','CROWN','ENVASES UNIVERSALES','PETROQUIMICAS','PRECITUBO','SANMINA','PEMEX']
tot=defaultdict(float); yrs=defaultdict(set); muns=defaultdict(set); other=defaultdict(float); units=set()
for r in csv.DictReader(open(sys.argv[1],encoding='utf-8')):
    m=plain(r['municipio'])
    if m not in B: continue
    s=plain(r['sustancia'])
    if not s.startswith(MET): continue
    n=plain(r['nombre']); k=next((k for k in KEYS if k in n), n[:40])
    kg=float(r['agua'].replace(',',''))*fac(r['unidad']); units.add(r['unidad'])
    if kg<=0: continue
    tot[k]+=kg; yrs[k].add(int(r['year'])); muns[k].add(m)
print('units',units)
for i,(k,v) in enumerate(sorted(tot.items(),key=lambda kv:-kv[1])[:12],1):
    print(i, '%.2f'%v, k, sorted(muns[k]), min(yrs[k]),'-',max(yrs[k]))
print()
by=defaultdict(lambda: defaultdict(float))
for r in csv.DictReader(open(sys.argv[1],encoding='utf-8')):
    m=plain(r['municipio'])
    if m not in B or not plain(r['sustancia']).startswith(MET): continue
    n=plain(r['nombre']); k=next((k for k in KEYS if k in n), n[:40])
    by[k][int(r['year'])]+=float(r['agua'].replace(',',''))*fac(r['unidad'])
for k,v in sorted(tot.items(),key=lambda kv:-kv[1])[:12]:
    print(k, ' '.join('%d:%.0f'%(y,x) for y,x in sorted(by[k].items())))
print('\nrule: hold a company-year > 10x its next-largest year')
clean={}; held=[]
for k,ys in by.items():
    s=sorted(ys.values(),reverse=True)
    t=0
    for y,x in ys.items():
        if len(s)>1 and x==s[0] and x>10*s[1]: held.append((k,y,round(x,2))); continue
        t+=x
    clean[k]=t
for i,(k,v) in enumerate(sorted(clean.items(),key=lambda kv:-kv[1])[:10],1): print(i,'%.2f'%v,k,sorted(muns[k]),min(yrs[k]),'-',max(yrs[k]))
print('held',sorted(held,key=lambda h:-h[2])[:8])
