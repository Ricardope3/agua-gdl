// La ciudad sobre el relieve: edificios, árboles, calles y ríos (cc -DCIUDAD pinta.c). Capas de ciudad_malla.c y ciudad_campos.py
#include <fcntl.h>
#include <unistd.h>
#include <sys/mman.h>
#define CW 19600
#define CH 19200
#define CC 2.5f
#define CX0 645000.
#define CY1 2303000.
#define BL 32
#define BW ((CW+BL-1)/BL)
#define BH ((CH+BL-1)/BL)
#define RW 5600
#define RH 7600
#define UW 1633
#define UH 1600
enum { NADA, AVENIDA, CALLE, VERDE, ARBOL, AGUA, EDIF = 16 };
static unsigned char *AL, *SU, *RC; static float *RD, *VD, *UB, MX[BH*BW], HV[256], EH = 3, ANR = 1; // alturas ya multiplicadas; EH: exageración de los edificios; ANR: grueso de los ríos
static void *mapa(const char *d, const char *n, size_t b) { char r[999]; snprintf(r, 999, "%s/ciudad/%s", d, n); int f = open(r, O_RDONLY); void *p = f < 0 ? MAP_FAILED : mmap(0, b, PROT_READ, MAP_SHARED, f, 0); if (p == MAP_FAILED) { perror(r); exit(1); } close(f); return p; }
static void prepara(const char *d) { char *e; EH = EX; if ((e = getenv("EDIFICIOS"))) EH = atof(e); if ((e = getenv("RIOS"))) ANR = atof(e); size_t N = (size_t)CW*CH; AL = mapa(d, "altura.u8", N); SU = mapa(d, "suelo.u8", N); RD = mapa(d, "rios_d.f32", 4L*RW*RH); RC = mapa(d, "rios_c.u8", (size_t)RW*RH); VD = mapa(d, "avenidas_d.f32", 4L*RW*RH); UB = mapa(d, "construido.f32", 4L*UW*UH);
  for (int i = 0; i < 256; i++) HV[i] = i*i/256.f*EH; static unsigned char m[BH*BW]; char r[999]; snprintf(r, 999, "%s/ciudad/bloques.u8", d); FILE *f = fopen(r, "rb"); if (!f || fread(m, 1, sizeof m, f) != sizeof m) { if (f) fclose(f); for (int j = 0; j < CH; j++) for (int i = 0; i < CW; i++) { unsigned char *q = m+(j/BL)*BW+i/BL, v = AL[(size_t)j*CW+i]; if (v > *q) *q = v; }
    f = fopen(r, "wb"); if (f) fwrite(m, 1, sizeof m, f); } if (f) fclose(f); for (int i = 0; i < BH*BW; i++) MX[i] = HV[m[i]]; }
static inline long celda(float x, float y) { int c = floor((x-CX0)/CC), r = floor((CY1-y)/CC); return c < 0 || r < 0 || c >= CW || r >= CH ? -1 : (long)r*CW+c; }
static inline float alto(long k, int c, int r) { float h = HV[AL[k]]; return SU[k] == ARBOL ? h*(.55f+.6f*hash(c, r)) : h; }
// Primer edificio o árbol en el rayo, entre t0 y t1. cara: 0 techo, 1 pared este-oeste, 2 pared norte-sur
static int topa(V o, V d, float t0, float t1, float *ts, long *ks, int *cara) {
  double ox = o.x-CX0, oy = CY1-o.y; float dx = d.x, dy = -d.y, ix = fabsf(dx) > 1e-7f ? 1/dx : 1e9f, iy = fabsf(dy) > 1e-7f ? 1/dy : 1e9f, t = t0; int lado = 0;
  float aa = 0, bb = t1; { float u = -ox*ix, w = (CW*CC-ox)*ix; aa = fmaxf(aa, fminf(u, w)); bb = fminf(bb, fmaxf(u, w)); u = -oy*iy; w = (CH*CC-oy)*iy; aa = fmaxf(aa, fminf(u, w)); bb = fminf(bb, fmaxf(u, w)); }
  if (t < aa) t = aa; if (t >= bb) return 0; int c = floor((ox+dx*(t+.01f))/CC), r = floor((oy+dy*(t+.01f))/CC), sc = dx > 0 ? 1 : -1, sr = dy > 0 ? 1 : -1;
  while (t < bb) { if (c < 0 || r < 0 || c >= CW || r >= CH) return 0; int bc = c/BL, br = r/BL; float ex = ((bc+(dx > 0))*BL*CC-ox)*ix, ey = ((br+(dy > 0))*BL*CC-oy)*iy, te = fminf(fminf(ex, ey), bb), mx = MX[br*BW+bc];
    float x = o.x+dx*t, y = o.y-dy*t, g0 = alt(x, y), g1 = alt(o.x+dx*te, o.y-dy*te), gm = fmaxf(g0, g1)+6*EX, zb = o.z+d.z*(d.z < 0 ? te : t);
    if (mx <= 0 || zb > gm+mx) { if (d.z > 0 && zb > gm+560*EH/3) return 0; t = te; if (ex < ey) { lado = 1; c = (bc+(dx > 0))*BL-(dx < 0); r = floor((oy+dy*t)/CC); int q = br*BL; r = r < q ? q : r > q+BL-1 ? q+BL-1 : r; } else { lado = 2; r = (br+(dy > 0))*BL-(dy < 0); c = floor((ox+dx*t)/CC); int q = bc*BL; c = c < q ? q : c > q+BL-1 ? q+BL-1 : c; } continue; }
    while (t < bb && c >= 0 && r >= 0 && c < CW && r < CH && c/BL == bc && r/BL == br) { float tx = ((c+(dx > 0))*CC-ox)*ix, ty = ((r+(dy > 0))*CC-oy)*iy, tn = fminf(tx, ty); if (tn < t) tn = t; long k = (long)r*CW+c;
      if (AL[k]) { float h = alto(k, c, r), za = o.z+d.z*t, zn = o.z+d.z*tn; if (fminf(za, zn) < gm+h) { float ga = alt(o.x+dx*t, o.y-dy*t)+h; if (za < ga) { *ts = t; *ks = k; *cara = lado; return 1; } float gn = alt(o.x+dx*tn, o.y-dy*tn)+h; if (zn < gn) { float a = za-ga, b = gn-zn; *ts = t+(tn-t)*a/(a+b+1e-6f); *ks = k; *cara = 0; return 1; } } }
      t = tn; if (tx < ty) { c += sc; lado = 1; } else { r += sr; lado = 2; } } }
  return 0; }
static int sombraE(V p) { float t; long k; int c; return topa(p, SOL, 1.5f, 6000, &t, &k, &c); }
// qué tan urbano es el lugar (0 a 1), por lo construido a unos 250 m a la redonda: una colonia sin casas se pinta como campo
static float urbano(float x, float y) { float u = (x-CX0)/30-.5f, w = (CY1-y)/30-.5f; if (u < 0 || w < 0 || u >= UW-1 || w >= UH-1) return 0; int i = u, j = w; float a = u-i, b = w-j; const float *p = UB+(long)j*UW+i; return ss(.03f, .13f, (p[0]*(1-a)+p[1]*a)*(1-b)+(p[UW]*(1-a)+p[UW+1]*a)*b); }
// el tono de la colonia, para que de lejos la ciudad se lea por colonias
static V colonia(float x, float y) { int k = cel(x, y), i = k < 0 ? 0 : CI[k]; float q = hash(i, 5), r = hash(i, 11); V u = q < .42f ? hex(0xfaf0d8) : q < .66f ? hex(0xf3d9b4) : q < .86f ? hex(0xeec3a0) : hex(0xe6d8cc); return por(u, .95f+.1f*r); }
static V tono(int su, float h, float n) { float q = (su-EDIF)/239.f, m = fmodf(q*17.3f, 1); V u;
  if (h > 20) u = mix(hex(0xf1f3f3), hex(0xb9cbd8), m); else if (h > 9) u = q < .5f ? mix(hex(0xfaf1dd), hex(0xeadbc2), m) : mix(hex(0xf0e2d2), hex(0xd3d6d8), m);
  else u = q < .44f ? mix(hex(0xfcf4e2), hex(0xf2e3c8), m) : q < .62f ? mix(hex(0xdf9b7a), hex(0xd0836a), m) : q < .84f ? mix(hex(0xecd2af), hex(0xe2bf98), m) : mix(hex(0xdcd8d1), hex(0xc2c6ca), m);
  return por(u, .94f+.12f*n); }
// suelo de la ciudad y su mezcla con el campo
static V piso(V a, long k, float col, float n, float t) { int s = k < 0 ? NADA : SU[k]; float f = ss(3000, 14000, t); if (s == AVENIDA) return mix(hex(0x8d95a6), hex(0xfbf0d8), f); if (s == CALLE) return mix(hex(0xc6b8a6), hex(0xf0e2ca), f); if (s == VERDE) return mix(hex(0x93b06c), hex(0xadc07a), n); if (s == AGUA) return hex(0x2f6ac6); return mix(a, hex(0xe8d4b2), .8f*col); }
static V bosque(long k, float n) { float q = hash(k%CW/3, k/CW/3); return mix(mix(hex(0x5c8a57), hex(0x86a75f), q), hex(0x40705c), n*.6f); }
// Ríos: el ancho crece con la distancia para que se vean. Devuelve cuánto cubre (0 a 1) y el color
static float malla15(const float *m, float x, float y) { float u = (x-X0)/15-.5f, w = (Y1-y)/15-.5f; if (u < 0 || w < 0 || u >= RW-1 || w >= RH-1) return 9999; int i = u, j = w; float a = u-i, b = w-j; const float *p = m+(long)j*RW+i; return (p[0]*(1-a)+p[1]*a)*(1-b)+(p[RW]*(1-a)+p[RW+1]*a)*b; }
static float via(float x, float y, float t) { float an = 6+t*.00055f; return ss(an*1.25f, an*.8f, malla15(VD, x, y))*ss(5000, 20000, t); }
static float cauce(float x, float y, float t, V *c) { float u = (x-X0)/15-.5f, w = (Y1-y)/15-.5f; if (u < 0 || w < 0 || u >= RW-1 || w >= RH-1) return 0; int i = u, j = w; float a = u-i, b = w-j; const float *p = RD+(long)j*RW+i; float r = (p[0]*(1-a)+p[1]*a)*(1-b)+(p[RW]*(1-a)+p[RW+1]*a)*b, an = ANR*(9+t*.00165f);
  if (r > an*1.5f) return 0; int k = RC[(long)(j+(b > .5f))*RW+i+(a > .5f)]; *c = k == 2 ? hex(0x4a8fe0) : k == 3 ? hex(0x2a86cf) : hex(0x1b57d2); if (k == 2) return ss(an*1.2f, an*.85f, r)*.8f; *c = mix(*c, hex(0xf4f1e2), ss(an*.95f, an*1.12f, r)*.8f); return ss(an*1.5f, an*1.25f, r); }
