import zlib,struct,numpy as np
def png(ruta,a):
    a=np.clip(a,0,255).astype(np.uint8); h,w=a.shape[:2]; k=1 if a.ndim==2 else a.shape[2]
    f=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(ruta,'wb').write(b'\x89PNG\r\n\x1a\n'+f(b'IHDR',struct.pack('>IIBBBBB',w,h,8,{1:0,3:2,4:6}[k],0,0,0))+f(b'IDAT',zlib.compress(np.hstack([np.zeros((h,1),np.uint8),a.reshape(h,-1)]).tobytes(),6))+f(b'IEND',b''))
