import numpy as np
K=[0,.05,.10,.15,.20,.25,.31,.36,.41,.46,.50,.54,.60,.65,.70,.75,.80,.84,.90,.95,1.0]
A="1c1c1a 24281e 273b1e 2f5120 3a6b25 4b7827 616c2a 796d2c 8f662e b45d34 d05436 e84f38 cd5878 a45e8d 8f66a6 8d72e1 8487fc 899cfc 97c7f7 90dfef 62cfdf".split()
B="1c1c1c 2f2120 452628 692d2f a1383e b04244 9a5c44 815940 7b7247 688648 4f9b48 17d34a 20c863 20ae83 2d8fa1 2875eb 3182eb 4694f3 6bbbf9 9ddafc 9abbfc".split()
h2=lambda L:np.array([[int(h[i:i+2],16) for i in (0,2,4)] for h in L],float)
CA,CB=h2(A),h2(B); KX=np.array(K); FS=np.linspace(0,1,501)
def lut(e): C=CA*(1-e)+CB*e; return np.stack([np.interp(FS,KX,C[:,i]) for i in range(3)],1)
def col(F,e): L=lut(e); return L[np.clip((F*500).round().astype(int),0,500)]
def inv(img,e):
    L=lut(e); a=img.reshape(-1,1,3).astype(float); out=np.empty(len(a)); err=np.empty(len(a))
    for i in range(0,len(a),10000):
        d=((a[i:i+10000]-L[None])**2).sum(2); j=d.argmin(1); out[i:i+10000]=FS[j]; err[i:i+10000]=np.sqrt(d[np.arange(len(j)),j])
    return out.reshape(img.shape[:2]),err.reshape(img.shape[:2])
