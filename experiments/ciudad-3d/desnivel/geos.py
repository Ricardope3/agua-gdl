"""GEOS (el que trae Postgres.app) desde Python con ctypes: uniones, recortes y triángulos."""
import ctypes as c, struct, os
import numpy as np
P=os.environ.get('GEOS','/Applications/Postgres.app/Contents/Versions/latest/lib/libgeos_c.dylib'); L=c.CDLL(P); v=c.c_void_p
L.GEOS_init_r.restype=v; h=v(L.GEOS_init_r())
def _f(n,r,*a): f=getattr(L,n+'_r'); f.restype=r; f.argtypes=[v,*a]; return lambda *q: f(h,*q)
_rd=_f('GEOSWKBReader_create',v)(); _wr=_f('GEOSWKBWriter_create',v)(); _lee=_f('GEOSWKBReader_read',v,v,c.c_char_p,c.c_size_t); _esc=_f('GEOSWKBWriter_write',v,v,v,c.POINTER(c.c_size_t)); _lib=_f('GEOSFree',None,v); _mata=_f('GEOSGeom_destroy',None,v)
_un=_f('GEOSUnaryUnion',v,v); _buf=_f('GEOSBufferWithStyle',v,v,c.c_double,c.c_int,c.c_int,c.c_int,c.c_double); _int=_f('GEOSIntersection',v,v,v); _dif=_f('GEOSDifference',v,v,v); _cdt=_f('GEOSConstrainedDelaunayTriangulation',v,v); _val=_f('GEOSMakeValid',v,v); _sim=_f('GEOSTopologyPreserveSimplify',v,v,c.c_double); _area=_f('GEOSArea',c.c_int,v,c.POINTER(c.c_double)); _prep=_f('GEOSPrepare',v,v); _pxy=_f('GEOSPreparedContainsXY',c.c_char,v,c.c_double,c.c_double); _pint=_f('GEOSPreparedIntersects',c.c_char,v,v); _den=_f('GEOSDensify',v,v,c.c_double)
class Geo:
    def __init__(s,p): 
        s.p=v(p)
        if not p: raise RuntimeError('GEOS')
    def __del__(s): s.p and _mata(s.p)
    def buf(s,r,q=2,fin=2,junta=2,m=2.5): return Geo(_buf(s.p,r,q,fin,junta,m))      # fin: 1 redondo 2 plano 3 cuadrado; junta: 1 redonda 2 inglete 3 bisel
    def une(s): return Geo(_un(s.p))
    def y(s,o): return Geo(_int(s.p,o.p))
    def menos(s,o): return Geo(_dif(s.p,o.p))
    def valida(s): return Geo(_val(s.p))
    def simple(s,t): return Geo(_sim(s.p,t))
    def densa(s,t): return Geo(_den(s.p,t))
    def tri(s): return Geo(_cdt(s.p))
    def area(s): a=c.c_double(); _area(s.p,a); return a.value
    def wkb(s): n=c.c_size_t(); q=_esc(_wr,s.p,n); b=c.string_at(q,n.value); _lib(q); return b
    def pol(s):   # [[anillo de afuera, hoyos…], …]
        b=s.wkb(); r=[]
        def g(o):
            t,=struct.unpack_from('<I',b,o+1); o+=5
            if t==3:
                k,=struct.unpack_from('<I',b,o); o+=4; a=[]
                for _ in range(k): n,=struct.unpack_from('<I',b,o); a.append(np.frombuffer(b,'<f8',2*n,o+4).reshape(-1,2)); o+=4+16*n
                if a: r.append(a)
            elif t==1: o+=16
            elif t==2: n,=struct.unpack_from('<I',b,o); o+=4+16*n
            else:
                k,=struct.unpack_from('<I',b,o); o+=4
                for _ in range(k): o=g(o)
            return o
        g(0); return r
    def prep(s): return Prep(s)
class Prep:
    def __init__(s,g): s.g=g; s.p=v(_prep(g.p))
    def tiene(s,x,y): return _pxy(s.p,float(x),float(y))==b'\x01'
def wkb(b): return Geo(_lee(_rd,b,len(b)))
def linea(p): p=np.asarray(p,'<f8'); return struct.pack('<BII',1,2,len(p))+p.tobytes()
def poli(a): return struct.pack('<BII',1,3,len(a))+b''.join(struct.pack('<I',len(p))+np.asarray(p,'<f8').tobytes() for p in a)
def junta(bs,t): return wkb(struct.pack('<BII',1,t,len(bs))+b''.join(bs))   # t: 5 líneas, 6 polígonos, 7 lo que sea
lineas=lambda ps: junta([linea(p) for p in ps],5)
polis=lambda ps: junta([poli(a) for a in ps],6)
if __name__=='__main__':
    a=lineas([[[0,0],[100,0]]]).buf(5); b=lineas([[[50,-50],[50,50]]]).buf(4); u=junta([a.wkb(),b.wkb()],7).une(); print(a.area(),b.area(),u.area(),len(u.pol()),len(u.tri().pol()),sum(1 for _ in u.pol()[0][0]),u.prep().tiene(50,40),u.prep().tiene(60,40))
