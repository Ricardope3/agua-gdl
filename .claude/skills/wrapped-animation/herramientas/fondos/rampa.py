import numpy as np
def build(path):
    # path: colours from ground to peak; positions by arc length in colour space
    P=np.array(path,float); d=np.r_[0,np.cumsum(np.sqrt((np.diff(P,axis=0)**2).sum(1)))]; return d/d[-1],P
def lut(K,P): FS=np.linspace(0,1,501); return FS,np.stack([np.interp(FS,K,P[:,i]) for i in range(3)],1)
def inv(img,K,P):
    FS,L=lut(K,P); a=img.reshape(-1,1,3).astype(float); out=np.empty(len(a)); err=np.empty(len(a))
    for i in range(0,len(a),8000):
        d=((a[i:i+8000]-L[None])**2).sum(2); j=d.argmin(1); out[i:i+8000]=FS[j]; err[i:i+8000]=np.sqrt(d[np.arange(len(j)),j])
    return out.reshape(img.shape[:2]),err.reshape(img.shape[:2])
