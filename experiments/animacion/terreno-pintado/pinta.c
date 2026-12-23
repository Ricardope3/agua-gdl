// Pinta el relieve como gouache. cc -O3 -ffast-math -o pinta pinta.c -lpthread
// pinta CARPETA salida.ppm trazo(0 nada,1 canal,2 acueducto) camX camY camZ miraX miraY miraZ fov exag foco nitidez solAz solAlt muestras [W H] < puntos "x y sube"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <pthread.h>
#define GW 2800
#define GH 3800
#define C 30.f
#define X0 636000.f
#define Y1 2326000.f
typedef struct { float x, y, z; } V;
static inline V v(float x, float y, float z) { V a = {x, y, z}; return a; }
static inline V mas(V a, V b) { return v(a.x+b.x, a.y+b.y, a.z+b.z); }
static inline V por(V a, float k) { return v(a.x*k, a.y*k, a.z*k); }
static inline V mul(V a, V b) { return v(a.x*b.x, a.y*b.y, a.z*b.z); }
static inline float dot(V a, V b) { return a.x*b.x+a.y*b.y+a.z*b.z; }
static inline V uni(V a) { return por(a, 1/sqrtf(dot(a, a))); }
static inline V cruz(V a, V b) { return v(a.y*b.z-a.z*b.y, a.z*b.x-a.x*b.z, a.x*b.y-a.y*b.x); }
static inline float cl(float x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
static inline float ss(float a, float b, float x) { x = cl((x-a)/(b-a)); return x*x*(3-2*x); }
static inline V mix(V a, V b, float t) { return mas(por(a, 1-t), por(b, t)); }
static inline V hex(int h) { float r = (h>>16&255)/255.f, g = (h>>8&255)/255.f, b = (h&255)/255.f; return v(powf(r, 2.2f), powf(g, 2.2f), powf(b, 2.2f)); }
static float *Z, *RIO, *TR; static unsigned char *AG, *CI;
static float AV = 999, GR = 0, JI = .5f; // km de trazo ya dibujado, trazo apagado (0 a 1), temblor de la pincelada
static float EX = 3, FOV, FOCO, NIT; static int T, IW = 1080, IH = 1920, SP = 3;
static V cam, F, R, U, SOL; static float *img, *prof;
static float hash(int x, int y) { unsigned n = x*374761393u + y*668265263u; n = (n^(n>>13))*1274126177u; return ((n^(n>>16))&0xffffff)/16777216.f; }
static float ruido(float x, float y) { int i = floorf(x), j = floorf(y); float a = x-i, b = y-j; a = a*a*(3-2*a); b = b*b*(3-2*b);
  return (hash(i,j)*(1-a)+hash(i+1,j)*a)*(1-b)+(hash(i,j+1)*(1-a)+hash(i+1,j+1)*a)*b; }
static float fbm(float x, float y) { return .5f*ruido(x,y)+.27f*ruido(x*2.1f+7,y*2.1f)+.15f*ruido(x*4.3f,y*4.3f+3)+.08f*ruido(x*9,y*9); }
static float muestra(const float *m, float x, float y) { float c = (x-X0)/C-.5f, r = (Y1-y)/C-.5f; c = c < 0 ? 0 : c > GW-1.01f ? GW-1.01f : c; r = r < 0 ? 0 : r > GH-1.01f ? GH-1.01f : r;
  int i = c, j = r; float a = c-i, b = r-j; const float *p = m+(long)j*GW+i; return (p[0]*(1-a)+p[1]*a)*(1-b)+(p[GW]*(1-a)+p[GW+1]*a)*b; }
static float cub(float a, float b, float c, float d, float t) { return ((1-t)*(1-t)*(1-t)*a + (3*t*t*t-6*t*t+4)*b + (-3*t*t*t+3*t*t+3*t+1)*c + t*t*t*d)/6; }
static float alt(float x, float y) { float c = (x-X0)/C-.5f, r = (Y1-y)/C-.5f; c = c < 1 ? 1 : c > GW-3 ? GW-3 : c; r = r < 1 ? 1 : r > GH-3 ? GH-3 : r;
  int i = c, j = r; float a = c-i, b = r-j, q[4]; for (int k = 0; k < 4; k++) { const float *p = Z+(long)(j+k-1)*GW+i-1; q[k] = cub(p[0], p[1], p[2], p[3], a); } return cub(q[0], q[1], q[2], q[3], b)*EX; }
static int cel(float x, float y) { int c = (x-X0)/C, r = (Y1-y)/C; if (c < 0 || r < 0 || c >= GW || r >= GH) return -1; return r*GW+c; }
static float aguaS(float x, float y) { float c = (x-X0)/C-.5f, r = (Y1-y)/C-.5f; if (c < 0 || r < 0 || c >= GW-1 || r >= GH-1) return 0; int i = c, j = r; float a = c-i, b = r-j; unsigned char *p = AG+(long)j*GW+i;
  return (p[0]*(1-a)+p[1]*a)*(1-b)+(p[GW]*(1-a)+p[GW+1]*a)*b; }
static int choca(V o, V d, float t0, float tm, float paso, float *t) { float zm = 2960*EX, a = t0, ant = t0;
  if (d.z < 0 && o.z > zm) { float s = (zm-o.z)/d.z; if (s > a) ant = a = s; }
  while (a < tm) { float px = o.x+d.x*a, py = o.y+d.y*a, pz = o.z+d.z*a; if (d.z > 0 && pz > zm) return 0;
    if (px < X0+60 || px > X0+GW*C-90 || py > Y1-60 || py < Y1-GH*C+90) return 0;
    float h = pz-muestra(Z, px, py)*EX;
    if (h < 0) { float lo = ant, hi = a; for (int k = 0; k < 9; k++) { float m = (lo+hi)/2; if (o.z+d.z*m < alt(o.x+d.x*m, o.y+d.y*m)) hi = m; else lo = m; } *t = hi; return 1; }
    ant = a; float s = h*.28f; float mn = paso+a*.0006f; a += s > mn ? s : mn; }
  return 0; }
static V cielo(V d) { return por(mix(hex(0xf6ecd0), hex(0x9fc0e0), ss(.0f, .3f, d.z)), 1.45f); }
static V bruma(V s, float t) { return mix(s, hex(0xd6dbd6), (1-expf(-powf(t/135000, 1.9f)))*.85f); }
#define SOMB v(.40f, .37f, .46f) // sombra entre casas: rebota la luz cálida de los techos
#ifdef CIUDAD
#include "ciudad.h"
#endif
static V color(V o, V d, float *pz) { float t; int hay = choca(o, d, 200, 190000, 14, &t);
#ifdef CIUDAD
  { float te, sube = d.z < -.02f ? 1.4f*560*EH/3/-d.z : 30000; long ke; int ca; if (topa(o, d, hay ? fmaxf(200, t-sube) : 200, hay ? t : 90000, &te, &ke, &ca)) { *pz = te; V p = mas(o, por(d, te)); int su = SU[ke]; float h = HV[AL[ke]]/EH, nn = fbm(p.x/260, p.y/260), nl, ar, w; V a, n = ca == 1 ? v(d.x > 0 ? -1 : 1, 0, 0) : ca == 2 ? v(0, d.y > 0 ? -1 : 1, 0) : v(0, 0, 1);
      if (su == ARBOL) { a = bosque(ke, nn); n = uni(v(n.x*.5f+(hash(ke, 3)-.5f)*.5f, n.y*.5f+(hash(ke, 7)-.5f)*.5f, 1)); } else { a = mix(tono(su, h, nn), colonia(p.x, p.y), h < 12 ? .3f+.35f*ss(4000, 25000, te) : .15f); if (ca) a = mix(a, hex(0xc9b196), .2f); else { w = via(p.x, p.y, te)*(h < 15); a = mix(a, hex(0xfff6e0), w*.9f); } }
      nl = dot(n, SOL); nl = nl < 0 ? 0 : nl; float som = 1, q; V o2 = mas(p, por(n, 1.2f)); if (nl > 0 && (sombraE(o2) || choca(mas(p, v(0, 0, 25+te*.0004f)), SOL, 60, 26000, 45, &q))) som = 0; ar = ca ? .72f+.28f*cl((p.z-alt(p.x, p.y))/(h*EH+1)) : 1;
      { float g = dot(a, v(.3f, .59f, .11f)); a = mas(v(g, g, g), por(mas(a, v(-g, -g, -g)), 1.22f)); a = v(fmaxf(a.x, 0), fmaxf(a.y, 0), fmaxf(a.z, 0)); }
      V s = mul(a, mas(por(v(1.34f, 1.14f, .80f), nl*som*1.32f), por(SOMB, ar*(ca ? 1.02f : .62f+.5f*n.z)))); V ag; if (h < 15 && (w = cauce(p.x, p.y, te, &ag)) > 0) s = mix(s, por(ag, 1.12f*(.72f+.28f*som)), w); return bruma(s, te); } }
#endif
  if (!hay) { *pz = 190000; return cielo(d); }
  *pz = t; V p = mas(o, por(d, t)); float x = p.x, y = p.y, e = 24+t*.0005f;
  V n = uni(v(alt(x-e, y)-alt(x+e, y), alt(x, y-e)-alt(x, y+e), 2*e)); float h = p.z/EX, pend = sqrtf(1-n.z*n.z);
  float n1 = fbm(x/900, y/900), n2 = fbm(x/240+9, y/240);
  // llano: retazos de parcelas
  float gx = x/430+fbm(x/1500, y/1500)*2.4f, gy = y/330+fbm(y/1300, x/1700)*2.4f; int ci = floorf(gx), cj = floorf(gy); float par = hash(ci+(cj&1)*31, cj);
  V llano = par < .34f ? hex(0xe3cf95) : par < .58f ? hex(0xc9bd78) : par < .8f ? hex(0x9fa968) : hex(0xd9b377); llano = mix(llano, hex(0xb9b577), .35f+.3f*n1);
  V monte = mix(hex(0x6f8a5a), hex(0x3f6650), cl(n1*1.6f-.3f)); V alto = mix(hex(0x3d6459), hex(0x2c4c58), n2);
  float sube = h+140*(n1-.5f); V a = mix(llano, monte, cl(ss(1590, 1760, sube)*.85f+ss(.35f, .75f, pend)));
  a = mix(a, alto, ss(1900, 2250, sube)); a = mix(a, mix(hex(0x5f8063), hex(0xb98f5e), cl(n2*1.8f-.45f)), ss(1450, 1250, sube)*.8f);
  a = mix(a, hex(0xc9a06b), ss(.62f, .93f, pend)*cl(n2*2.2f-.7f)*.7f);
  int k = cel(x, y), urb = 0; float w = aguaS(x, y);
#ifdef CIUDAD
  { long kc = celda(x, y); int su = kc < 0 ? NADA : SU[kc]; float col = k >= 0 && CI[k] ? urbano(x, y) : 0; a = piso(a, kc, col, n2, t); if (su == NADA || su == CALLE) a = mix(a, colonia(x, y), col*(su ? .3f : .6f)); if (w < .5f) a = mix(a, hex(0xfff6e0), via(x, y, t)*.9f); urb = col > .5f || su == CALLE || su == AVENIDA; }
  if (0) {
#else
  if (k >= 0 && CI[k] && w < .5f) {
#endif
    float q = hash(CI[k], 5), m = hash((int)(x/95), (int)(y/95)), r = hash((int)(x/55), (int)(y/55)+77); V u = q < .4f ? hex(0xf3e7cb) : q < .7f ? hex(0xecd3ae) : hex(0xe2b995);
    u = mix(u, m > .8f ? hex(0xc9785a) : m < .22f ? hex(0x8fa5b5) : hex(0xfbf4e2), .42f*(m > .8f || m < .22f ? 1 : r)); a = mix(a, u, .9f); }
  float som = 1, q; V o2 = mas(p, por(n, 25+t*.0004f)); if (choca(o2, SOL, 30, 26000, 45, &q)) som = 0;
#ifdef CIUDAD
  if (som && sombraE(mas(p, v(0, 0, .8f)))) som = 0;
#endif
  
  float hu = (alt(x+400, y)+alt(x-400, y)+alt(x, y+400)+alt(x, y-400))/4-p.z; float ao = 1-cl(hu/(260*EX))*.6f;
  float nl = dot(n, SOL); nl = nl < 0 ? 0 : nl; 
  if (w > .02f) { float on = fbm(x/5200+y/9000, y/1500); V ag = mix(hex(0x1d49ab), hex(0x4f82cf), ss(.3f, .75f, on)); a = mix(a, hex(0xf2e7c9), ss(.02f, .35f, w)); a = mix(a, ag, ss(.4f, .6f, w)); if (w > .5f) { nl = SOL.z; ao = 1; } }
#ifndef CIUDAD
  if (k >= 0) { float r = muestra(RIO, x, y); a = mix(a, hex(0x3f73c8), ss(75, 45, r)*(w < .3f)); }
#endif
  { float g = dot(a, v(.3f, .59f, .11f)); a = mas(v(g, g, g), por(mas(a, v(-g, -g, -g)), 1.22f)); a = v(fmaxf(a.x, 0), fmaxf(a.y, 0), fmaxf(a.z, 0)); }
  V luz = mas(por(v(1.34f, 1.14f, .80f), nl*som*1.32f), por(urb ? SOMB : v(.17f, .25f, .50f), ao*(.62f+.5f*n.z)));
  V s = mul(a, luz);
  if (T && k >= 0) { float an = 60+t*.0013f, r = muestra(TR, x, y), km = TR[(long)GW*GH+k]; if (r < an*2.2f && km < AV) { V tz = T == 2 && km < 25.92f ? hex(0xd9512c) : hex(0x1c4fd0); tz = mix(tz, hex(0x6f6a63), GR); float f = .82f+.18f*som;
      s = mix(s, por(hex(0xfff6df), 1.12f*f), ss(an*1.95f, an*1.6f, r)); s = mix(s, por(tz, 1.25f*f), ss(an*1.12f, an*.88f, r)); } }
#ifdef CIUDAD
  { V ag; float c = w < .5f ? cauce(x, y, t, &ag) : 0; if (c > 0) s = mix(s, por(ag, 1.12f*(.72f+.28f*som)), c); }
#endif
  return bruma(s, t); }
static int sig; static pthread_mutex_t mx = PTHREAD_MUTEX_INITIALIZER;
static int toma(void) { pthread_mutex_lock(&mx); int r = sig++; pthread_mutex_unlock(&mx); return r; }
static void *hilo(void *_) { int j; float tf = tanf(FOV*M_PI/360); while ((j = toma()) < IH) for (int i = 0; i < IW; i++) { V s = v(0,0,0); float zz = 0;
    for (int a = 0; a < SP*SP; a++) { float u = (i+(a%SP+.5f)/SP)/IW*2-1, w = 1-(j+(a/SP+.5f)/SP)/IH*2, z; V c = color(cam, uni(mas(F, mas(por(R, u*tf*IW/IH), por(U, w*tf)))), &z); s = mas(s, c); zz += z; }
    float *q = img+3L*(j*IW+i); q[0] = s.x/(SP*SP); q[1] = s.y/(SP*SP); q[2] = s.z/(SP*SP); prof[j*IW+i] = zz/(SP*SP); } return 0; }
// gouache: Kuwahara de ocho sectores
static float *sal; static int RK;
static void *kuwa(void *_) { int j; while ((j = toma()) < IH) for (int i = 0; i < IW; i++) { float m[8][3] = {{0}}, n[8] = {0};
    for (int b = -RK; b <= RK; b++) for (int a = -RK; a <= RK; a++) { if (a*a+b*b > RK*RK) continue; int x = i+a, y = j+b; if (x < 0 || y < 0 || x >= IW || y >= IH) continue; float *p = img+3L*(y*IW+x); int s = ((int)((atan2f(b, a)+M_PI)*4/M_PI+JI*hash(i/9, j/9)))&7;
      for (int c = 0; c < 3; c++) m[s][c] += p[c]; n[s]++; if (!a && !b) for (int z = 0; z < 8; z++) { if (z == s) continue; for (int c = 0; c < 3; c++) m[z][c] += p[c]; n[z]++; } }
    float t[3] = {0}, tw = 0; for (int s = 0; s < 8; s++) { if (n[s] < 1) continue; float l = 0; for (int c = 0; c < 3; c++) m[s][c] /= n[s]; l = m[s][0]*.3f+m[s][1]*.59f+m[s][2]*.11f; 
      float mu = sqrtf(l), va = 0; int cnt = 0; // variación a lo largo del eje del sector
      for (int r = 1; r <= RK; r += 2) { float an = (s+.5f)*M_PI/4-M_PI; int x = i+lroundf(cosf(an)*r), y = j+lroundf(sinf(an)*r); if (x < 0 || y < 0 || x >= IW || y >= IH) continue; float *p = img+3L*(y*IW+x); float e = sqrtf(p[0]*.3f+p[1]*.59f+p[2]*.11f)-mu; va += e*e; cnt++; } va /= cnt ? cnt : 1;
      float w = 1/powf(1e-4f+va, 2.f); tw += w; for (int c = 0; c < 3; c++) t[c] += w*m[s][c]; }
    for (int c = 0; c < 3; c++) sal[3L*(j*IW+i)+c] = t[c]/tw; } return 0; }
static void *foca(void *_) { int j; while ((j = toma()) < IH) for (int i = 0; i < IW; i++) { float z = prof[j*IW+i], r = NIT*fabsf(1/FOCO-1/z)*FOCO*IW/1080; r = r < .7f ? 0 : r > 16 ? 16 : r; float t[3] = {0}, tw = 0; int R = ceilf(r);
    for (int b = -R; b <= R; b++) for (int a = -R; a <= R; a++) { if (a*a+b*b > r*r+.1f) continue; int x = i+a, y = j+b; if (x < 0 || y < 0 || x >= IW || y >= IH) continue; float *p = img+3L*(y*IW+x); float w = 1+2*(p[0]+p[1]+p[2]); for (int c = 0; c < 3; c++) t[c] += w*p[c]; tw += w; }
    for (int c = 0; c < 3; c++) sal[3L*(j*IW+i)+c] = t[c]/tw; } return 0; }
static void corre(void *(*f)(void *)) { pthread_t h[10]; sig = 0; for (int i = 0; i < 10; i++) pthread_create(h+i, 0, f, 0); for (int i = 0; i < 10; i++) pthread_join(h[i], 0); }
static void *lee(const char *d, const char *n, size_t b) { char r[999]; snprintf(r, 999, "%s/%s", d, n); FILE *f = fopen(r, "rb"); void *p = malloc(b); if (!f || fread(p, 1, b, f) != b) { fprintf(stderr, "no se lee %s\n", r); exit(1); } fclose(f); return p; }
int main(int c, char **a) { if (c < 17) return fprintf(stderr, "faltan argumentos\n"), 1; size_t N = (size_t)GW*GH; char *e; if ((e = getenv("AVANCE"))) AV = atof(e); if ((e = getenv("GRIS"))) GR = atof(e); if ((e = getenv("TEMBLOR"))) JI = atof(e); char *d = a[1]; T = atoi(a[3]); float q[14]; for (int i = 0; i < 13; i++) q[i] = atof(a[4+i]);
  if (c > 18) { IW = atoi(a[17]); IH = atoi(a[18]); } Z = lee(d, "alturas.f32", N*4); RIO = lee(d, "rio.f32", N*4); AG = lee(d, "agua.u8", N); CI = lee(d, "ciudad.u8", N); if (T) TR = lee(d, T == 1 ? "canal.f32" : "acueducto.f32", N*8);
  FOV = q[6]; EX = q[7]; FOCO = q[8]; NIT = q[9]; SP = q[12]; float az = q[10]*M_PI/180, al = q[11]*M_PI/180; SOL = v(sinf(az)*cosf(al), cosf(az)*cosf(al), sinf(al));
  
#ifdef CIUDAD
  prepara(d);
#endif
  cam = v(q[0], q[1], q[2]); F = uni(v(q[3]-q[0], q[4]-q[1], q[5]*EX-q[2])); R = uni(cruz(F, v(0, 0, 1))); U = cruz(R, F);
  img = malloc(12L*IW*IH); sal = malloc(12L*IW*IH); prof = malloc(4L*IW*IH); { char *cr = getenv("CRUDO"); FILE *f = cr ? fopen(cr, "rb") : 0; size_t A = 3L*IW*IH, B = (size_t)IW*IH; // CRUDO: guarda lo trazado, o lo lee, para probar pinceles sin volver a trazar
    if (!(f && fread(img, 4, A, f) == A && fread(prof, 4, B, f) == B)) { corre(hilo); if (cr) { if (f) fclose(f); f = fopen(cr, "wb"); fwrite(img, 4, A, f); fwrite(prof, 4, B, f); } } if (f) fclose(f); }
  float pc = 5; if ((e = getenv("PINCEL"))) pc = atof(e); RK = lroundf(pc*IW/1080); if (RK < (e ? 1 : 2)) RK = e ? 1 : 2; corre(kuwa); float *t = img; img = sal; sal = t; corre(foca);
  FILE *f = fopen(a[2], "wb"); fprintf(f, "P6\n%d %d\n255\n", IW, IH); for (long i = 0; i < 3L*IW*IH; i++) { float x = sal[i]; x = x*.74f; x = x*(1+x*.1f)/(1+x*.42f)*1.22f; x = powf(cl(x), 1/2.2f); x = mix(v(x,0,0), v(x*x*(3-2*x),0,0), .45f).x; fputc(x*255+.5f, f); } fclose(f);
  float x, y, s, tf = tanf(FOV*M_PI/360); while (scanf("%f %f %f", &x, &y, &s) == 3) { V p = v(x, y, alt(x, y)+s), e = mas(p, por(cam, -1)); float z = dot(e, F), D = sqrtf(dot(e, e)), h; int tapa = choca(cam, uni(e), 200, D-250, 14, &h);
    printf("%.1f %.1f %.0f %d\n", (dot(e, R)/z/tf*IH/IW+1)/2*IW, (1-dot(e, U)/z/tf)/2*IH, D, tapa); } return 0; }
