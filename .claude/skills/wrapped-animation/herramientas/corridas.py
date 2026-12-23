import sys,re
# runs.py file thr gap minlen : print motion runs (t0,t1,dur,peak,peak_t,sum)
f,thr,gap,minlen=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4])
ts=[];vs=[]
for l in open(f):
    m=re.search(r'pts_time:([\d.]+)',l)
    if m: ts.append(float(m.group(1)))
    elif '=' in l: vs.append(float(l.split('=')[1]))
runs=[];cur=None
for t,v in zip(ts,vs):
    if v>=thr:
        if cur and t-cur[1]<=gap: cur[1]=t; cur[4]+=v
        else:
            if cur: runs.append(cur)
            cur=[t,t,v,t,v]
        if v>cur[2]: cur[2]=v;cur[3]=t
if cur: runs.append(cur)
n=0
for r in runs:
    if r[1]-r[0]>=minlen:
        n+=1; print(f"{r[0]:8.3f} {r[1]:8.3f} dur {r[1]-r[0]:6.3f} peak {r[2]:6.2f} at {r[3]:8.3f} sum {r[4]:8.1f}")
print("runs",n,"frames",len(vs),"median",sorted(vs)[len(vs)//2])
