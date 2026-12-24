// Edificios y árboles en losas de 2 km para web/guadalajara-3d.js.  lo compila hornea.py (usa GEOS); ./losas CARPETA_CIUDAD TRABAJO SALIDA
// Un edificio casi rectangular va como caja con su área real; los demás, con su contorno. Las alturas siguen la regla de ciudad_malla.c.
// Losa: u32 cajas, contornos, vértices, árboles; luego columnas (ver «lee» en guadalajara-3d.js). Los más grandes van primero.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <fcntl.h>
#include <sys/mman.h>
#include "quita.h"
#include "sincontorno.h"
#define W 19600
#define H 19200
#define C 2.5
#define X0 645000.
#define Y1 2303000.
#define LS 2000.
#define NX 25
#define NY 24
#include "recorta.h"
static long caras; typedef struct { double *p; int n; float m, vol; uint32_t s; int caja, cara, pon, cual; float cx, cy, l, w, ang; } E;
typedef struct { E *e; int n, t; } T;
static T losa[NX*NY];
static void *mapa(const char *d, const char *n, size_t b) { char r[999]; snprintf(r, 999, "%s/%s", d, n); int f = open(r, O_RDONLY); void *p = f < 0 ? MAP_FAILED : mmap(0, b, PROT_READ|PROT_WRITE, MAP_PRIVATE, f, 0); if (p == MAP_FAILED) { perror(r); exit(1); } return p; }
static int cmpd(const void *a, const void *b) { double x = *(double *)a, y = *(double *)b; return (x > y) - (x < y); }
static int cmpu(const void *a, const void *b) { return *(uint16_t *)a - *(uint16_t *)b; }
static int cmpe(const void *a, const void *b) { float x = ((E *)a)->vol, y = ((E *)b)->vol; return (x < y) - (x > y); }
static int cmpc(const void *a, const void *b) { int d = ((E *)b)->caja - ((E *)a)->caja; return d ? d : cmpe(a, b); }
static uint16_t *goo; static uint8_t *sue; static void marca(long c, long r, float m, uint32_t s) { uint8_t *q = sue+r*W+c; if (*q < 16) *q = 16+s%240; }
// ¿la pared da a una calle o a un parque? Sale 11 m hacia afuera desde tres puntos; si antes topa con otra casa, es medianera
static int frente(double x, double y, double dx, double dy, double L, double nx, double ny) { for (int k = -1; k < 2; k++) for (double s = 1.25; s < 11; s += 1.25) { int c = floor((x+dx*L*.3*k+nx*s-X0)/C), r = floor((Y1-y-dy*L*.3*k-ny*s)/C); if (c < 0 || r < 0 || c >= W || r >= H) break; int v = sue[(size_t)r*W+c]; if (v == 1 || v == 2 || (v == 3 && s > 2.5)) return 1; if (v >= 16 && s > 3) break; } return 0; }
// pon.txt (faltan.txt): edificios que no trae el mapa de origen. Por renglón, alto, cuántos puntos, los puntos y, por lado, si da a la calle: la lista lo dice porque «suelo.u8» tampoco los conoce. Van siempre como contorno y sin simplificar, para que la pared de uno sea la del otro
static struct { double p[128]; int n, f[64]; float m; } PO[64]; static int npon;
static void pon(const char *d) { char r[999]; snprintf(r, 999, "%s/pon.txt", d); FILE *f = fopen(r, "r"); if (!f) { perror(r); exit(1); } while (fscanf(f, "%f %d", &PO[npon].m, &PO[npon].n) == 2) { int n = PO[npon].n; if (n < 3 || n > 62 || npon == 63) { fprintf(stderr, "pon: un edificio de %d puntos, o más de 63\n", n); exit(1); } for (int i = 0; i < 2*n; i++) if (fscanf(f, "%lf", PO[npon].p+i) != 1) exit(1); for (int i = 0; i < n; i++) if (fscanf(f, "%d", PO[npon].f+i) != 1) exit(1); npon++; } fclose(f); }
// el lado de la lista que va por el mismo renglón que éste; si no hay, lo cortó una calle y da a ella
static int dala(int k, double ax, double ay, double bx, double by) { double x = (ax+bx)/2, y = (ay+by)/2, u = bx-ax, v = by-ay, L = hypot(u, v)+1e-9, me = 1.2; int r = 1; for (int i = 0, n = PO[k].n; i < n; i++) { double *a = PO[k].p+2*i, *b = PO[k].p+2*((i+1)%n), p = b[0]-a[0], q = b[1]-a[1], M = hypot(p, q)+1e-9; if (fabs(u*p+v*q) < .97*L*M) continue; double t = fmax(0, fmin(1, ((x-a[0])*p+(y-a[1])*q)/(M*M))), z = hypot(x-a[0]-t*p, y-a[1]-t*q); if (z < me) { me = z; r = PO[k].f[i]; } } return r; }
static float altura(double *p, int n, float dato, int *cual) { if (dato > 0) { *cual = 0; return dato; }
  static uint16_t v[1<<16]; int k = 0, celdas = 0; double lo = 1e18, hi = -1e18, x[4096]; for (int i = 0; i < n; i++) { lo = fmin(lo, p[2*i+1]); hi = fmax(hi, p[2*i+1]); }
  int r0 = fmax(0, ceil((Y1-hi)/C-.5)), r1 = fmin(H-1, floor((Y1-lo)/C-.5));
  for (int r = r0; r <= r1; r++) { double y = Y1-(r+.5)*C; int q = 0; for (int i = 0; i+1 < n && q < 4096; i++) { double *a = p+2*i, *b = a+2; if ((a[1] <= y) != (b[1] <= y)) x[q++] = a[0]+(y-a[1])/(b[1]-a[1])*(b[0]-a[0]); } qsort(x, q, 8, cmpd);
    for (int i = 0; i+1 < q; i += 2) for (int c = fmax(0, ceil((x[i]-X0)/C-.5)); c <= fmin(W-1, floor((x[i+1]-X0)/C-.5)); c++) { celdas++; uint16_t g = goo[(size_t)r*W+c]; if (g && k < 1<<16) v[k++] = g; } }
  if (!celdas) { double sx = 0, sy = 0; for (int i = 0; i < n; i++) { sx += p[2*i]; sy += p[2*i+1]; } int c = floor((sx/n-X0)/C), r = floor((Y1-sy/n)/C); if (c >= 0 && r >= 0 && c < W && r < H && goo[(size_t)r*W+c]) v[k++] = goo[(size_t)r*W+c]; }
  if (!k) { *cual = 2; return 3; } qsort(v, k, 2, cmpu); float m = v[(int)((k-1)*.75)]/100.f; *cual = 1; return m < 2.2f ? 2.5f : m; }
static int simplifica(double *p, int n, double tol) { // Douglas-Peucker sobre el anillo cerrado
  if (n < 6) return n; char *q = calloc(n, 1); int pila[8192], s = 0, lej = 0; double dm = 0; for (int i = 1; i < n-1; i++) { double d = hypot(p[2*i]-p[0], p[2*i+1]-p[1]); if (d > dm) { dm = d; lej = i; } }
  q[0] = q[lej] = q[n-1] = 1; pila[s++] = 0; pila[s++] = lej; pila[s++] = lej; pila[s++] = n-1;
  while (s) { int b = pila[--s], a = pila[--s], k = -1; double m = tol, dx = p[2*b]-p[2*a], dy = p[2*b+1]-p[2*a+1], L = hypot(dx, dy); for (int i = a+1; i < b; i++) { double ex = p[2*i]-p[2*a], ey = p[2*i+1]-p[2*a+1], d = L > 0 ? fabs(ex*dy-ey*dx)/L : hypot(ex, ey); if (d > m) { m = d; k = i; } }
    if (k > 0) { q[k] = 1; if (s < 8180) { pila[s++] = a; pila[s++] = k; pila[s++] = k; pila[s++] = b; } } }
  int j = 0; for (int i = 0; i < n; i++) if (q[i]) { p[2*j] = p[2*i]; p[2*j+1] = p[2*i+1]; j++; } free(q); return j; }
#define COL(tipo, expr) for (int i = 0; i < nc; i++) { E *e = t->e+i; tipo z = expr; fwrite(&z, sizeof z, 1, f); }
#define PCOL(tipo, expr) for (int i = nc; i < t->n; i++) { E *e = t->e+i; tipo z = expr; fwrite(&z, sizeof z, 1, f); }
// encima.txt (vias.py): los edificios que tapan una avenida
static uint32_t enc[256]; static double ex[256], ey[256]; static int nenc;
static void encima(const char *d) { char r[999]; snprintf(r, 999, "%s/encima.txt", d); FILE *f = fopen(r, "r"); if (!f) { perror(r); exit(1); } while (nenc < 256 && fscanf(f, "%u %lf %lf", enc+nenc, ex+nenc, ey+nenc) == 3) nenc++; fclose(f); }
static int tapa(uint32_t s, double x, double y) { for (int i = 0; i < nenc; i++) if (enc[i] == s && hypot(ex[i]-x, ey[i]-y) < 1) return 1; return 0; }
static long ne, fuera, nca, npo, nve, chicas, sindato; static double at;
// un edificio, o el pedazo que le dejaron las calles: caja o contorno, en su losa
// lo que queda de un contorno de un lado de una recta, x = c o y = c
static int medio(const double *p, int n, double *q, int e, double c, int s) { int m = 0; for (int k = 0; k+1 < n; k++) { const double *a = p+2*k, *b = a+2; double u = s*(a[e]-c), w = s*(b[e]-c); if (u >= 0) { q[2*m] = a[0]; q[2*m+1] = a[1]; m++; } if (u*w < 0) { double g = u/(u-w); q[2*m] = a[0]+g*(b[0]-a[0]); q[2*m+1] = a[1]+g*(b[1]-a[1]); m++; } } if (m < 3) return 0; q[2*m] = q[0]; q[2*m+1] = q[1]; return m+1; }
static void casa(double *o, int n, void *v) {
  // un edificio de sincontorno.py que cruza la orilla de una losa se parte ahí, y se tira la tira de menos de 3 m: la página planta y pone bardas viendo solo las casas de cada losa
  if (CEDE) for (int e = 0; e < 2; e++) { double a = 1e18, b = -1e18; for (int k = 0; k < n; k++) { a = fmin(a, o[2*k+e]); b = fmax(b, o[2*k+e]); } double c = e ? Y1-LS*floor((Y1-a)/LS) : X0+LS*floor((b-X0)/LS); if (c <= a+.1 || c >= b-.1) continue; double *q = malloc(32L*(n+4)); int m; if (b-c >= 3 && (m = medio(o, n, q, e, c, 1))) casa(q, m, v); if (c-a >= 3 && (m = medio(o, n, q, e, c, -1))) casa(q, m, v); free(q); return; }
  double *p = malloc(16L*n); memcpy(p, o, 16L*n); double A = 0, sx = 0, sy = 0; for (int i = 0; i+1 < n; i++) { double x = p[2*i]-p[0], y = p[2*i+1]-p[1], u = p[2*i+2]-p[0], w = p[2*i+3]-p[1], k = x*w-u*y; A += k; sx += (x+u)*k; sy += (y+w)*k; } if (fabs(A) < 1) { fuera++; free(p); return; }
  double cx = p[0]+sx/(3*A), cy = p[1]+sy/(3*A); A = fabs(A)/2; int i = floor((cx-X0)/LS), j = floor((Y1-cy)/LS); if (cx < X0 || cx >= X0+W*C || cy > Y1 || cy <= Y1-H*C || i >= NX || j >= NY) { fuera++; free(p); return; }
  if (!((E *)v)->pon) n = simplifica(p, n, .4); double mejor = 1e18; E e = *(E *)v; for (int k = 0; k+1 < n; k++) { double dx = p[2*k+2]-p[2*k], dy = p[2*k+3]-p[2*k+1], L = hypot(dx, dy); if (L < .5) continue; dx /= L; dy /= L; double u0 = 1e18, u1 = -1e18, v0 = 1e18, v1 = -1e18; for (int q = 0; q < n; q++) { double x = p[2*q]-cx, y = p[2*q+1]-cy, u = x*dx+y*dy, v = -x*dy+y*dx; u0 = fmin(u0, u); u1 = fmax(u1, u); v0 = fmin(v0, v); v1 = fmax(v1, v); }
    double s = (u1-u0)*(v1-v0); if (s < mejor) { mejor = s; double u = (u0+u1)/2, v = (v0+v1)/2; e.cx = cx+u*dx-v*dy-(X0+i*LS); e.cy = Y1-j*LS-(cy+u*dy+v*dx); e.l = u1-u0; e.w = v1-v0; e.ang = atan2(dy, dx); } }
  if (mejor > 1e17) { fuera++; free(p); return; } double q = A/mejor; e.caja = !e.pon && (n <= 5 || q > .9 || A < 70 || (A < 400 && q > .8));
  if (e.caja) { double s = sqrt(fmin(1, q)), x = X0+i*LS+e.cx, y = Y1-j*LS-e.cy, l = e.l*s, w = e.w*s; if (!mete(&x, &y, &l, &w, cos(e.ang), sin(e.ang))) { chicas++; free(p); return; } e.cx = x-X0-i*LS; e.cy = Y1-j*LS-y; e.l = l; e.w = w; nca++; } else { npo++; nve += n-1; }
  e.p = p; e.n = n-1; e.vol = A*e.m; at += A; T *t = losa+j*NX+i; if (t->n == t->t) t->e = realloc(t->e, sizeof(E)*(t->t = t->t*2+256)); t->e[t->n++] = e; ne++; sindato += e.cual == 2; }
// los de una losa y los de las vecinas que se meten en ella, por cuadros de 50 m, para no plantar dentro de una casa ni con la copa saliendo por su techo
#define ALCANCE 14
static T ju_; static T *junta(int i, int j) { ju_.n = 0; for (int b = -1; b < 2; b++) for (int a = -1; a < 2; a++) { if (i+a < 0 || j+b < 0 || i+a >= NX || j+b >= NY) continue; T *o = losa+(j+b)*NX+i+a; for (int k = 0; k < o->n; k++) { E e = o->e[k]; double r = hypot(e.l, e.w)/2+ALCANCE+5; e.cx += a*LS; e.cy += b*LS; if ((a || b) && (e.cx < -r || e.cy < -r || e.cx > LS+r || e.cy > LS+r)) continue;
      if (ju_.n == ju_.t) ju_.e = realloc(ju_.e, sizeof(E)*(ju_.t = ju_.t*2+4096)); ju_.e[ju_.n++] = e; } } return &ju_; }
static int *cab_, *lis_; static void ficha(T *t, int i, int j) { static int c[44*44+2]; cab_ = c; memset(c, 0, sizeof c); free(lis_); lis_ = 0; for (int v = 0; v < 2; v++) { for (int k = 0; k < t->n; k++) { E *e = t->e+k; double x0 = 1e18, y0 = 1e18, x1 = -1e18, y1 = -1e18; if (e->caja) { double r = hypot(e->l, e->w)/2; x0 = e->cx-r; x1 = e->cx+r; y0 = e->cy-r; y1 = e->cy+r; } else for (int q = 0; q < e->n; q++) { double x = e->p[2*q]-X0-i*LS, y = Y1-j*LS-e->p[2*q+1]; x0 = fmin(x0, x); x1 = fmax(x1, x); y0 = fmin(y0, y); y1 = fmax(y1, y); }
      for (int y = fmax(0, (y0-ALCANCE)/50+1); y <= fmin(43, (y1+ALCANCE)/50+1); y++) for (int x = fmax(0, (x0-ALCANCE)/50+1); x <= fmin(43, (x1+ALCANCE)/50+1); x++) if (!v) c[y*44+x+2]++; else lis_[c[y*44+x+1]++] = k; } if (!v) { for (int k = 1; k < 44*44+2; k++) c[k] += c[k-1]; lis_ = malloc(4L*c[44*44+1]+4); } } }
static E *ve_[400]; static int nve_; static void vecinas(T *t, int i, int j, double x, double y) { nve_ = 0; int o = (int)(y/50+1)*44+(int)(x/50+1); for (int k = cab_[o]; k < cab_[o+1] && nve_ < 400; k++) { E *e = t->e+lis_[k]; int si = 0; if (e->caja) { double c = cos(e->ang), s = sin(e->ang), dx = x-e->cx, dy = e->cy-y; si = fabs(dx*c+dy*s) < e->l/2+ALCANCE+5 && fabs(dy*c-dx*s) < e->w/2+ALCANCE+5; } else { double u = X0+i*LS+x, v = Y1-j*LS-y, a = 1e18, b = -1e18, c = 1e18, d = -1e18; for (int q = 0; q < e->n; q++) { a = fmin(a, e->p[2*q]); b = fmax(b, e->p[2*q]); c = fmin(c, e->p[2*q+1]); d = fmax(d, e->p[2*q+1]); } si = u > a-ALCANCE-5 && u < b+ALCANCE+5 && v > c-ALCANCE-5 && v < d+ALCANCE+5; } if (si) ve_[nve_++] = e; } }
static int techado(int i, int j, double x, double y, double m) { for (int k = 0; k < nve_; k++) { E *e = ve_[k]; if (e->caja) { double c = cos(e->ang), s = sin(e->ang), dx = x-e->cx, dy = e->cy-y; if (fabs(dx*c+dy*s) < e->l/2+m && fabs(dy*c-dx*s) < e->w/2+m) return 1; } else if (dentro(e->p, e->n, X0+i*LS+x, Y1-j*LS-y)) return 1; } return 0; }
// de 12 puntos de una copa de radio r, cuántos caen en una casa
static int metida(int i, int j, double x, double y, double r) { static const double P[12][2] = {{.8, 0}, {.566, .566}, {0, .8}, {-.566, .566}, {-.8, 0}, {-.566, -.566}, {0, -.8}, {.566, -.566}, {.37, .15}, {-.15, .37}, {-.37, -.15}, {.15, -.37}}; int n = 0; for (int k = 0; k < 12; k++) n += techado(i, j, x+r*P[k][0], y+r*P[k][1], 0); return n; }
// el visor pone cada árbol en su cuarto de cuadro y lo mueve al azar según su lugar en la lista («vivero» en guadalajara-3d.js): aquí se hace la misma cuenta
static double fr(double x) { return x-floor(x); } static double azar(double x, double y) { return fr(sin(x*12.9898+y*78.233)*43758.5453); }
typedef struct { short x, y; uint8_t mx, mk; } Copa;
static long menos; static int planta(T *t, int i, int j, Copa *a, int na, uint8_t *ar) { double jx = azar(na, 1)*1.6-.8, jy = azar(na, 2)*1.6-.8; vecinas(t, i, j, a->x*10+5, a->y*10+5);
  // con su tamaño, y si no hay lugar con uno menor: a lo más 3 de los 12 puntos de la copa adentro de una casa, y mientras menos, mejor
  for (int g0 = (a->mx > 34 ? 30 : a->mx-4)/2, g = g0;; g = g*2/3) { double r = fmin(5.4, (5+2*g)*.42); int mejor = 1e9, D = 0, X = 0, Y = 0, K = 0; for (int dy = -1; dy < 2; dy++) for (int dx = -1; dx < 2; dx++) { int cx = a->x+dx, cy = a->y+dy; if (cx < 0 || cy < 0 || cx > 199 || cy > 199) continue; for (int k = 0; k < 16; k++) { int u = 4*dx+(k&3)-(a->mk&3), v = 4*dy+(k>>2)-(a->mk>>2), d = u*u+v*v; if (d >= mejor || d > 8) continue; double x = cx*10+((k&3)+.5)*2.5+jx, y = cy*10+((k>>2)+.5)*2.5-jy; if (x < 0 || y < 0 || x >= LS || y >= LS || !libre(X0+i*LS+x, Y1-j*LS-y) || techado(i, j, x, y, .3)) continue; int m = nve_ ? metida(i, j, x, y, r) : 0; if (m > 3 || d+3*m >= mejor) continue; mejor = d+3*m; D = d; X = cx; Y = cy; K = k; } }
    if (mejor < 1e8) { menos += g < g0; ar[3*na] = X; ar[3*na+1] = Y; ar[3*na+2] = g*16+K; return D; } if (!g) return -1; } }
int main(int c, char **a) { if (c < 4) return 1; size_t N = (size_t)W*H; { char q[999]; snprintf(q, 999, "%s/quita.txt", a[2]); quita(q); encima(a[2]); anchos(a[2]); pon(a[2]); } long monumentos = 0, tapan = 0, movidos = 0, sinsitio = 0, cortados = 0, borrados = 0, partidos = 0; goo = mapa(a[1], "alt25.u16", N*2); uint8_t *chm = mapa(a[1], "chm25.u8", N); sue = mapa(a[1], "suelo.u8", N);
  char r[999]; snprintf(r, 999, "%s/sincontorno.bin", a[2]); techos(r, marca); FILE *f; struct { float m; uint32_t s, n; } h; long van[4][2] = {0}, cu[3] = {0}, nar = 0, alt100 = 0, deduce = 0, antes = 0; static double p[1<<18];
  // primero los que traen contorno; luego los que no, a los que la calle nunca les cede
  for (int nuevos = 0; nuevos < 2; nuevos++) { snprintf(r, 999, nuevos ? "%s/sincontorno.bin" : "%s/edificios.bin", a[2]); if (!(f = fopen(r, "rb"))) { perror(r); return 1; } if (nuevos) antes = ne;
  while (fread(&h, 12, 1, f) == 1) { if (h.n > 1<<17 || fread(p, 16, h.n, f) != h.n) return fprintf(stderr, "cortado\n"), 1; if (!nuevos && tapa(h.s, p[0], p[1])) { tapan++; continue; } double A = 0, sx = 0, sy = 0; int n = h.n;
    for (int i = 0; i+1 < n; i++) { double x = p[2*i]-p[0], y = p[2*i+1]-p[1], u = p[2*i+2]-p[0], v = p[2*i+3]-p[1], k = x*v-u*y; A += k; sx += (x+u)*k; sy += (y+v)*k; } if (fabs(A) >= 1 && bajo(p[0]+sx/(3*A), p[1]+sy/(3*A), 0)) { monumentos++; continue; }
    int cual = 1; float m = nuevos ? h.m : altura(p, n, h.m, &cual); if (!nuevos) cu[cual]++; else deduce++; if (m > 250) m = 250; if (m >= 100) alt100++; E e = {0}; e.m = m; e.s = h.s; e.cual = cual; CEDE = nuevos; int k = recorta(p, n, !nuevos && (!cual || (cual == 1 && m > 2.5f)), casa, &e); if (k < 0) casa(p, n, &e); else { cortados++; borrados += !k; A = fabs(A)/2; if (!k) van[A < 20 ? 0 : A < 40 ? 1 : A < 100 ? 2 : 3][cual == 2 || m <= 2.5f ? 0 : 1]++; partidos += k > 1; } } fclose(f); } antes = ne-antes; CEDE = 0;
  for (int i = 0; i < npon; i++) { int n = PO[i].n; memcpy(p, PO[i].p, 16*n); p[2*n] = p[0]; p[2*n+1] = p[1]; E e = {0}; e.m = PO[i].m; e.s = i*7; e.pon = i+1; int k = recorta(p, n+1, 1, casa, &e); if (k < 0) casa(p, n+1, &e); else printf("la calle recortó el %d de pon.txt: quedan %d\n", i+1, k); }
  printf("edificios %ld (altura: OSM %ld, Google %ld, sin dato %ld; fuera %ld; bajo un monumento %ld), área %.0f km2, de 100 m o más %ld\nsin contorno en los mapas, deducidos de las alturas: %ld, y quedan %ld\ncajas %ld, contornos %ld con %ld vértices\n", ne, cu[0], cu[1], cu[2], fuera, monumentos, at/1e6, alt100, deduce, antes, nca, npo, nve);
  printf("la calle recortó %ld, partió %ld y borró %ld (más %ld cajas en las que ya no cabía nada)\nde los que se dibujan, %ld no tienen dato de altura y van de 3 m\n", cortados, partidos, borrados, chicas, sindato);
  printf("la calle le cedió a una casa: la banqueta %ld, el arroyo hasta 3 m %ld y hasta 2 m %ld; enteras %ld; con una avenida encima, sin ceder %ld\n", cedio[1], cedio[2], cedio[3], cedio[4], cedio[0]);
  printf("de los borrados, sin altura propia y con ella: de menos de 20 m2, %ld y %ld; de 20 a 40, %ld y %ld; de 40 a 100, %ld y %ld; de 100 o más, %ld y %ld\n", van[0][0], van[0][1], van[1][0], van[1][1], van[2][0], van[2][1], van[3][0], van[3][1]);
  snprintf(r, 999, "%s/lista.txt", a[2]); FILE *li = fopen(r, "w");
  for (int j = 0; j < NY; j++) for (int i = 0; i < NX; i++) { T *t = losa+j*NX+i; qsort(t->e, t->n, sizeof(E), cmpc); int nc = 0; while (nc < t->n && t->e[nc].caja) nc++; uint32_t cab[4] = {nc, t->n-nc, 0, 0}; for (int k = nc; k < t->n; k++) cab[2] += t->e[k].n;
    // un árbol por cada cuadro de 10 m con copa de 4 m o más: el punto más alto, o lo más cerca de él que dejen el arroyo y las casas
    // donde no hay casas cerca (bosque), uno por cada 20 m: el suelo ya va pintado de árboles
    static uint8_t hay[24][24]; memset(hay, 0, sizeof hay); for (int k = 0; k < t->n; k++) { int u = t->e[k].cx/100+2, w = t->e[k].cy/100+2; for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) if (u+x >= 0 && w+y >= 0 && u+x < 24 && w+y < 24) hay[w+y][u+x] = 1; }
    static uint8_t ar[3*40000]; static Copa co[40000], es[256]; int na = 0, nco = 0, nes = 0, c0 = i*800, r0 = j*800; for (int y = 0; y < 200; y++) for (int x = 0; x < 200; x++) { if (!hay[y/10+2][x/10+2] && ((x|y)&1)) continue; int mx = 3, mk = -1; for (int v = 0; v < 4; v++) for (int u = 0; u < 4; u++) { int cc = c0+x*4+u, rr = r0+y*4+v; if (cc >= W || rr >= H) continue; size_t k = (size_t)rr*W+cc; if (sue[k] == 4 && chm[k] > mx) { mx = chm[k]; mk = v*4+u; } }
      if (mk >= 0 && !bajo(X0+i*LS+x*10+5, Y1-j*LS-y*10-5, 4)) co[nco++] = (Copa){x, y, mx, mk}; }
    // el que no cabe con el azar que le toca espera otro lugar de la lista
    if (t->n >= 200) { T *v = junta(i, j); ficha(v, i, j); for (int k = 0; k < nco; k++) { for (int z = 0, q; z < nes; z++) if ((q = planta(v, i, j, es+z, na, ar)) >= 0) { na++; movidos += q > 0; es[z] = es[--nes]; z = -1; } int q = planta(v, i, j, co+k, na, ar); if (q >= 0) { na++; movidos += q > 0; } else if (nes < 256) es[nes++] = co[k]; else sinsitio++; } sinsitio += nes; }
    cab[3] = t->n >= 200 ? na : 0; if (!t->n) continue; nar += cab[3];
    snprintf(r, 999, "%s/%d-%d.bin", a[3], i, j); f = fopen(r, "wb"); if (!f) { perror(r); return 1; } fwrite(cab, 4, 4, f);
    // posiciones en 1/32 m; medidas en decímetros
    COL(uint16_t, lroundf(fminf(65535, fmaxf(0, e->cx*32)))) COL(uint16_t, lroundf(fminf(65535, fmaxf(0, e->cy*32)))) COL(uint16_t, lroundf(fminf(65535, e->l*10))) COL(uint16_t, lroundf(fminf(65535, e->w*10)))
    // el último byte: semilla del color (4 bits) y cuáles de sus paredes dan a la calle (+x, -x, +y, -y)
    for (int k = 0; k < nc; k++) { E *e = t->e+k; double x = X0+i*LS+e->cx, y = Y1-j*LS-e->cy, c = cos(e->ang), s = sin(e->ang), u = e->l/2, v = e->w/2; 
      #define LADO(px, py, tx, ty, L, nx, ny) (e->pon ? dala(e->pon-1, (px)-(tx)*(L)/2, (py)-(ty)*(L)/2, (px)+(tx)*(L)/2, (py)+(ty)*(L)/2) : frente(px, py, tx, ty, L, nx, ny))
      e->cara = LADO(x+c*u, y+s*u, -s, c, e->w, c, s) | LADO(x-c*u, y-s*u, -s, c, e->w, -c, -s) << 1 | LADO(x-s*v, y+c*v, c, s, e->l, -s, c) << 2 | LADO(x+s*v, y-c*v, c, s, e->l, s, -c) << 3; caras += !!e->cara; }
    COL(uint8_t, (int)lroundf(e->ang/M_PI*256)&255) COL(uint8_t, lroundf(16*sqrtf(e->m))) COL(uint8_t, (e->s%16) << 4 | e->cara)
    if ((nc*3)&1) fputc(0, f); PCOL(uint16_t, e->n) PCOL(uint8_t, lroundf(16*sqrtf(e->m))) PCOL(uint8_t, (e->s%16) << 4)
    // en los contornos, el último bit de x dice si el lado que empieza en ese punto da a la calle
    for (int k = nc; k < t->n; k++) { E *e = t->e+k; double A = 0; for (int q = 0; q < e->n; q++) { double *p = e->p+2*q, *w = e->p+2*((q+1)%e->n); A += (p[0]-X0)*(w[1]-Y1)-(w[0]-X0)*(p[1]-Y1); }
      for (int q = 0; q < e->n; q++) { double *p = e->p+2*q, *w = e->p+2*((q+1)%e->n), dx = w[0]-p[0], dy = w[1]-p[1], L = hypot(dx, dy)+1e-9, g = A > 0 ? 1 : -1; int fr = e->pon ? dala(e->pon-1, p[0], p[1], w[0], w[1]) : frente((p[0]+w[0])/2, (p[1]+w[1])/2, dx/L, dy/L, L, g*dy/L, -g*dx/L);
        for (int s = 0; s < 2; s++) { double v = s ? Y1-j*LS-p[1] : p[0]-(X0+i*LS); int16_t z = lround(fmax(-32000, fmin(32000, (v-1000)*16))); if (!s) z = (z&~1)|fr; fwrite(&z, 2, 1, f); } } }
    fwrite(ar, 3, cab[3], f); fclose(f); fprintf(li, "%d %d %d %u\n", i, j, t->n, cab[3]); }
  fclose(li); printf("%ld edificios que tapaban una avenida; %ld árboles movidos a la orilla, %ld más chicos para que su copa no salga por un techo y %ld sin sitio\n", tapan, movidos, menos, sinsitio); printf("árboles %ld; cajas con alguna pared a la calle %ld\n", nar, caras); return 0; }
