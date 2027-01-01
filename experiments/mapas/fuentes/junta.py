"""Junta las teselas de relieve: python3 junta.py CARPETA_DE_TESELAS dem.npz"""
import sys
import zlib,struct,glob,os,numpy as np
T,O=sys.argv[1:]
def png(p):
    b=open(p,'rb').read();i=8;d=b''
    while i<len(b):
        n,=struct.unpack('>I',b[i:i+4]);t=b[i+4:i+8];c=b[i+8:i+8+n];i+=12+n
        if t==b'IHDR':w,h,bd,ct=struct.unpack('>IIBB',c[:10])
        if t==b'IDAT':d+=c
    assert bd==8 and ct in(2,6);q=3 if ct==2 else 4
    r=np.frombuffer(zlib.decompress(d),np.uint8).reshape(h,w*q+1);o=np.zeros((h,w*q),np.uint8);pv=np.zeros(w*q,int)
    for y in range(h):
        f=r[y,0];l=r[y,1:].astype(int)
        if f==1: l=np.cumsum(l.reshape(w,q),0).ravel()&255
        elif f==2:l=(l+pv)&255
        elif f in(3,4):
            l=l.tolist();u=pv.tolist()
            for k in range(w*q):
                a=l[k-q] if k>=q else 0
                if f==3:l[k]=(l[k]+(a+u[k])//2)&255
                else:
                    c=u[k-q] if k>=q else 0;e=a+u[k]-c;x,y1,z=abs(e-a),abs(e-u[k]),abs(e-c);l[k]=(l[k]+(a if x<=y1 and x<=z else u[k] if y1<=z else c))&255
            l=np.array(l)
        o[y]=l;pv=l
    o=o.reshape(h,w,q).astype(np.float32);return o[...,0]*256+o[...,1]+o[...,2]/256-32768
fs=[tuple(map(int,os.path.basename(f)[:-4].split('_'))) for f in glob.glob(T+'/*.png')]
x0=min(a for a,_ in fs);y0=min(b for _,b in fs);x1=max(a for a,_ in fs);y1=max(b for _,b in fs)
z=np.full(((y1-y0+1)*256,(x1-x0+1)*256),np.nan,np.float32)
for a,b in fs:z[(b-y0)*256:(b-y0+1)*256,(a-x0)*256:(a-x0+1)*256]=png(f'{T}/{a}_{b}.png')
np.savez(O,z=z,x0=x0,y0=y0);print(z.shape,np.isnan(z).sum(),np.nanmin(z),np.nanmax(z),x0,y0)
