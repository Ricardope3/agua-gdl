# petalos_alturas.py: heights of the petals recording (stat slide, 13-22-32). Used by petalos_cadena.py.
# Frames: ffmpeg -t 6.9 -i <recording> -vf fps=30,scale=201:437 -f rawvideo -pix_fmt rgb24 rec.raw
# The ramp is PET_RAMP of plantilla.html; M masks the interface (status bar, three round buttons, the text block, the «next» button and the progress bar).
# Inversion error at 1.0, 2.5, 4.0, 5.5 and 6.6 s: median 0.9-1.0 of 255, 90th percentile 13.4-14.5, 1.0-1.5 % of pixels above 30.
import os,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import rampa
PR=[[0,"1c1c1c"],[.05,"2a1f1f"],[.1,"432525"],[.17,"833830"],[.24,"b75333"],[.31,"928536"],[.4,"2aba5e"],[.5,"22a0a8"],[.6,"2a86e0"],[.75,"3784f1"],[.87,"5daaf5"],[.95,"92d1fb"],[1,"a6c4fc"]]
K=np.array([k for k,_ in PR]); P=np.array([[int(c[i:i+2],16) for i in (0,2,4)] for _,c in PR],float)
Y,X=np.mgrid[0:437,0:201]
M=(Y<30)|(np.hypot(X-16,Y-44)<13)|(np.hypot(X-100.5,Y-44)<12)|(np.hypot(X-184.5,Y-44)<13)|((Y>185)&(Y<248)&(X>8)&(X<193))|((np.hypot(X-30,Y-412)<17))|((Y>386)&(Y<398)&(X>18)&(X<42))|((Y>405)&(Y<418)&(X<195)&(X>5))
r=None
def load(path):
    global r; r=np.fromfile(path,np.uint8).reshape(-1,437,201,3)
def heights(t,n=6):
    i=int(round(t*30)); im=r[max(0,i-n):i+n+1].astype(float).mean(0); F,er=rampa.inv(im,K,P); return im,F,er
