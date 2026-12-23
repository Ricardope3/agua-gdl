import sys,subprocess,numpy as np
# tonos.py <video 2160> [y0 y1]: the flat fill colours of the water band: peaks of the colour histogram (4 px bins) over 6 frames
v=sys.argv[1]; y0=float(sys.argv[2]) if len(sys.argv)>2 else .49; y1=float(sys.argv[3]) if len(sys.argv)>3 else .70
W,H=2160,3056; a,b=int(y0*H),int(y1*H)
r=subprocess.run(['/opt/homebrew/bin/ffmpeg','-v','error','-i',v,'-vf',f"select='not(mod(n-30\\,100))',crop={W}:{b-a}:0:{a}",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE).stdout
p=np.frombuffer(r,np.uint8).reshape(-1,3).astype(np.int32)//6
k=p[:,0]*10000+p[:,1]*100+p[:,2]; u,c=np.unique(k,return_counts=True); o=np.argsort(-c); tot=c.sum(); out=[]
for i in o[:400]:
    col=np.array([u[i]//10000,(u[i]//100)%100,u[i]%100])*6+3
    if all(np.abs(col-q[0]).max()>14 for q in out): out.append((col,c[i]/tot))
    else:
        for q in out:
            if np.abs(col-q[0]).max()<=14: q[1].__class__; break
    if len(out)>=18: break
for col,s in out: print(tuple(int(x) for x in col),round(float(s),4))
