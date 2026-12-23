import numpy as np,os,sys
sys.path.insert(0,os.path.dirname(__file__)); from png import png
W=os.path.expanduser('~/Movies/agua-gdl/inundacion/'); w,h=4800,3800; X0,Y1=650000,2295000
z=np.fromfile(W+'mde5.f32','<f4').reshape(h,w); ar=np.fromfile(W+'c-area.f32','<f4').reshape(h,w); ho=np.fromfile(W+'c-hoyo.f32','<f4').reshape(h,w); b=np.fromfile(W+'c-baja.i32','<i4')
cx,cy=666692.6,2284876; c,r=int((cx-X0)/5),int((Y1-cy)/5)
print('altura cruce',z[r,c],'hoyo',ho[r,c])
for R in (10,20,40):
    s=ar[r-R:r+R+1,c-R:c+R+1]; i=np.unravel_index(s.argmax(),s.shape); print('a',R*5,'m: drena',(s.max()*25/1e6).round(2),'km2 en',X0+5*(c-R+i[1]),Y1-5*(r-R+i[0]),'hoyo max',ho[r-R:r+R+1,c-R:c+R+1].max().round(2))
# cuenca del punto de mayor area a 20 m del cruce
R=4; s=ar[r-R:r+R+1,c-R:c+R+1]; i=np.unravel_index(s.argmax(),s.shape); o=(r-R+i[0])*w+c-R+i[1]
m=np.zeros(w*h,bool); m[o]=True; sig=np.where(b<0,np.arange(w*h),b)
# salto de punteros: cada celda llega a la salida?
des=np.arange(w*h); p=sig.copy(); p[o]=o
for _ in range(16): p=p[p]
m=(p==o).reshape(h,w); ys,xs=np.nonzero(m); print('cuenca km2',(m.sum()*25/1e6).round(2),'x',X0+5*xs.min(),X0+5*xs.max(),'y',Y1-5*ys.max(),Y1-5*ys.min(),'alturas',z[m].min().round(1),z[m].max().round(1),'toca vacío',bool((z[ys.min()-1:ys.max()+2,xs.min()-1:xs.max()+2]<-9000).any()))
np.save(W+'cuenca.npy',m)
x0,x1,y0,y1=(658000-X0)//5,(670000-X0)//5,(Y1-2290000)//5,(Y1-2280000)//5
Z=np.where(z<-9000,np.nan,z)[y0:y1,x0:x1]; gy,gx=np.gradient(Z,5); sh=np.nan_to_num(np.clip(.62+(-gx*.6+gy*.6)*5,0,1),nan=0); img=np.stack([sh*235]*3,-1)
A=ar[y0:y1,x0:x1]*25/1e6; t=np.clip((np.log10(A+1e-9)+1.7)/2.5,0,1)[...,None]; img=img*(1-t)+np.array([20,90,220])*t
q=m[y0:y1,x0:x1,None]*.18; img=img*(1-q)+np.array([255,150,0])*q; d=np.clip(ho[y0:y1,x0:x1]/2,0,1)[...,None]*.8; img=img*(1-d)+np.array([200,0,90])*d
cc,rr=c-x0,r-y0; img[rr-12:rr+13,cc]=[255,0,0]; img[rr,cc-12:cc+13]=[255,0,0]; png(W+'cuenca.png',img)
