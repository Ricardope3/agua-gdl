// Edificios y árboles en losas de 2 km para web/guadalajara-3d.js.  cc -O3 -o losas losas.c -lm ; ./losas CARPETA_CIUDAD TRABAJO SALIDA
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
#define W 19600
#define H 19200
#define C 2.5
#define X0 645000.
#define Y1 2303000.
#define LS 2000.
#define NX 25
#define NY 24
static long caras; typedef struct { double *p; int n; float m, vol; uint32_t s; int caja, cara; float cx, cy, l, w, ang; } E;
typedef struct { E *e; int n, t; } T;
static T losa[NX*NY];
static void *mapa(const char *d, const char *n, size_t b) { char r[999]; snprintf(r, 999, "%s/%s", d, n); int f = open(r, O_RDONLY); void *p = f < 0 ? MAP_FAILED : mmap(0, b, PROT_READ, MAP_SHARED, f, 0); if (p == MAP_FAILED) { perror(r); exit(1); } return p; }
static int cmpd(const void *a, const void *b) { double x = *(double *)a, y = *(double *)b; return (x > y) - (x < y); }
static int cmpu(const void *a, const void *b) { return *(uint16_t *)a - *(uint16_t *)b; }
static int cmpe(const void *a, const void *b) { float x = ((E *)a)->vol, y = ((E *)b)->vol; return (x < y) - (x > y); }
static int cmpc(const void *a, const void *b) { int d = ((E *)b)->caja - ((E *)a)->caja; return d ? d : cmpe(a, b); }
static uint16_t *goo; static uint8_t *sue;
// ¿la pared da a una calle o a un parque? Sale 11 m hacia afuera desde tres puntos; si antes topa con otra casa, es medianera
static int frente(double x, double y, double dx, double dy, double L, double nx, double ny) { for (int k = -1; k < 2; k++) for (double s = 1.25; s < 11; s += 1.25) { int c = floor((x+dx*L*.3*k+nx*s-X0)/C), r = floor((Y1-y-dy*L*.3*k-ny*s)/C); if (c < 0 || r < 0 || c >= W || r >= H) break; int v = sue[(size_t)r*W+c]; if (v == 1 || v == 2 || (v == 3 && s > 2.5)) return 1; if (v >= 16 && s > 3) break; } return 0; }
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
// vias.txt (vias.py): dónde hay asfalto de avenida, para no plantar ahí; los camellones se lo quitan. encima.txt: las casas que tapan una avenida
static uint8_t *via; static uint32_t enc[256]; static double ex[256], ey[256]; static int nenc;
static void vias(const char *d) { char r[999]; int t; double x, y, u, v, w; via = calloc((size_t)W*H, 1); snprintf(r, 999, "%s/vias.txt", d); FILE *f = fopen(r, "r"); if (!f) { perror(r); exit(1); }
  while (fscanf(f, "%d %lf %lf %lf %lf %lf", &t, &x, &y, &u, &v, &w) == 6) for (int j = fmax(0, (Y1-fmax(y, v)-w)/C); j <= fmin(H-1, (Y1-fmin(y, v)+w)/C); j++) for (int i = fmax(0, (fmin(x, u)-w-X0)/C); i <= fmin(W-1, (fmax(x, u)+w-X0)/C); i++) { double a = u-x, b = v-y, L = a*a+b*b, p = X0+(i+.5)*C-x, q = Y1-(j+.5)*C-y, k = L > 0 ? fmin(1, fmax(0, (p*a+q*b)/L)) : 0; if (hypot(p-k*a, q-k*b) <= w) via[(size_t)j*W+i] = t; } fclose(f);
  snprintf(r, 999, "%s/encima.txt", d); if (!(f = fopen(r, "r"))) { perror(r); exit(1); } while (nenc < 256 && fscanf(f, "%u %lf %lf", enc+nenc, ex+nenc, ey+nenc) == 3) nenc++; fclose(f); }
static int tapa(uint32_t s, double x, double y) { for (int i = 0; i < nenc; i++) if (enc[i] == s && hypot(ex[i]-x, ey[i]-y) < 1) return 1; return 0; }
int main(int c, char **a) { if (c < 4) return 1; size_t N = (size_t)W*H; { char q[999]; snprintf(q, 999, "%s/quita.txt", a[2]); quita(q); vias(a[2]); } long monumentos = 0, tapan = 0, movidos = 0, sinsitio = 0; goo = mapa(a[1], "alt25.u16", N*2); uint8_t *chm = mapa(a[1], "chm25.u8", N); sue = mapa(a[1], "suelo.u8", N);
  char r[999]; snprintf(r, 999, "%s/edificios.bin", a[2]); FILE *f = fopen(r, "rb"); if (!f) { perror(r); return 1; } struct { float m; uint32_t s, n; } h; long ne = 0, fuera = 0, cu[3] = {0}, nca = 0, npo = 0, nve = 0, nar = 0, alt100 = 0; double at = 0, ad = 0;
  while (fread(&h, 12, 1, f) == 1) { double *p = malloc(16L*h.n); if (fread(p, 16, h.n, f) != h.n) return fprintf(stderr, "cortado\n"), 1; if (tapa(h.s, p[0], p[1])) { tapan++; free(p); continue; } double A = 0, sx = 0, sy = 0; int n = h.n;
    for (int i = 0; i+1 < n; i++) { double x = p[2*i]-p[0], y = p[2*i+1]-p[1], u = p[2*i+2]-p[0], v = p[2*i+3]-p[1], k = x*v-u*y; A += k; sx += (x+u)*k; sy += (y+v)*k; } if (fabs(A) < 1) { fuera++; free(p); continue; }
    double cx = p[0]+sx/(3*A), cy = p[1]+sy/(3*A); A = fabs(A)/2; int i = floor((cx-X0)/LS), j = floor((Y1-cy)/LS); if (cx < X0 || cx >= X0+W*C || cy > Y1 || cy <= Y1-H*C || i >= NX || j >= NY) { fuera++; free(p); continue; } if (bajo(cx, cy, 0)) { monumentos++; free(p); continue; }
    int cual; float m = altura(p, n, h.m, &cual); cu[cual]++; if (m > 250) m = 250; if (m >= 100) alt100++; n = simplifica(p, n, .4);
    double mejor = 1e18; E e = {0}; for (int k = 0; k+1 < n; k++) { double dx = p[2*k+2]-p[2*k], dy = p[2*k+3]-p[2*k+1], L = hypot(dx, dy); if (L < .5) continue; dx /= L; dy /= L; double u0 = 1e18, u1 = -1e18, v0 = 1e18, v1 = -1e18; for (int q = 0; q < n; q++) { double x = p[2*q]-cx, y = p[2*q+1]-cy, u = x*dx+y*dy, v = -x*dy+y*dx; u0 = fmin(u0, u); u1 = fmax(u1, u); v0 = fmin(v0, v); v1 = fmax(v1, v); }
      double s = (u1-u0)*(v1-v0); if (s < mejor) { mejor = s; double u = (u0+u1)/2, v = (v0+v1)/2; e.cx = cx+u*dx-v*dy-(X0+i*LS); e.cy = Y1-j*LS-(cy+u*dy+v*dx); e.l = u1-u0; e.w = v1-v0; e.ang = atan2(dy, dx); } }
    if (mejor > 1e17) { fuera++; free(p); continue; } double q = A/mejor; e.caja = n <= 5 || q > .9 || (A < 70) || (A < 400 && q > .8); if (e.caja) { double s = sqrt(fmin(1, q)); e.l *= s; e.w *= s; nca++; } else { npo++; nve += n-1; }
    e.p = p; e.n = n-1; e.m = m; e.s = h.s; e.vol = A*m; at += A; T *t = losa+j*NX+i; if (t->n == t->t) t->e = realloc(t->e, sizeof(E)*(t->t = t->t*2+256)); t->e[t->n++] = e; ne++; } fclose(f);
  printf("edificios %ld (altura: OSM %ld, Google %ld, sin dato %ld; fuera %ld; bajo un monumento %ld), área %.0f km2, de 100 m o más %ld\ncajas %ld, contornos %ld con %ld vértices\n", ne, cu[0], cu[1], cu[2], fuera, monumentos, at/1e6, alt100, nca, npo, nve);
  snprintf(r, 999, "%s/lista.txt", a[2]); FILE *li = fopen(r, "w");
  for (int j = 0; j < NY; j++) for (int i = 0; i < NX; i++) { T *t = losa+j*NX+i; qsort(t->e, t->n, sizeof(E), cmpc); int nc = 0; while (nc < t->n && t->e[nc].caja) nc++; uint32_t cab[4] = {nc, t->n-nc, 0, 0}; for (int k = nc; k < t->n; k++) cab[2] += t->e[k].n;
    // un árbol por cada cuadro de 10 m con copa de 4 m o más: el punto más alto
    // donde no hay casas cerca (bosque), uno por cada 20 m: el suelo ya va pintado de árboles
    static uint8_t casa[24][24]; memset(casa, 0, sizeof casa); for (int k = 0; k < t->n; k++) { int u = t->e[k].cx/100+2, w = t->e[k].cy/100+2; for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) if (u+x >= 0 && w+y >= 0 && u+x < 24 && w+y < 24) casa[w+y][u+x] = 1; }
    static uint8_t ar[3*40000]; int na = 0, c0 = i*800, r0 = j*800; for (int y = 0; y < 200; y++) for (int x = 0; x < 200; x++) { if (!casa[y/10+2][x/10+2] && ((x|y)&1)) continue; int mx = 3, mk = -1; for (int v = 0; v < 4; v++) for (int u = 0; u < 4; u++) { int cc = c0+x*4+u, rr = r0+y*4+v; if (cc >= W || rr >= H) continue; size_t k = (size_t)rr*W+cc; if (sue[k] == 4 && chm[k] > mx) { mx = chm[k]; mk = v*4+u; } } 
      if (mk >= 0 && via[(size_t)(r0+y*4+mk/4)*W+c0+x*4+mk%4]) { int m0 = mk, mejor = 99, alto = 0; mk = -1; for (int v = 0; v < 4; v++) for (int u = 0; u < 4; u++) { size_t k = (size_t)(r0+y*4+v)*W+c0+x*4+u; int d = abs(v-m0/4)+abs(u-m0%4); if (r0+y*4+v >= H || c0+x*4+u >= W || via[k] || sue[k] >= 16) continue; if (d < mejor || (d == mejor && chm[k] > alto)) { mejor = d; alto = chm[k]; mk = v*4+u; } } if (mk < 0) sinsitio++; else movidos++; }
      if (mk >= 0 && !bajo(X0+i*LS+x*10+5, Y1-j*LS-y*10-5, 4)) { ar[3*na] = x; ar[3*na+1] = y; ar[3*na+2] = (mx > 34 ? 30 : mx-4)/2*16+mk; na++; } }
    cab[3] = t->n >= 200 ? na : 0; if (!t->n) continue; nar += cab[3];
    snprintf(r, 999, "%s/%d-%d.bin", a[3], i, j); f = fopen(r, "wb"); if (!f) { perror(r); return 1; } fwrite(cab, 4, 4, f);
    // posiciones en 1/32 m; medidas en decímetros
    COL(uint16_t, lroundf(fminf(65535, fmaxf(0, e->cx*32)))) COL(uint16_t, lroundf(fminf(65535, fmaxf(0, e->cy*32)))) COL(uint16_t, lroundf(fminf(65535, e->l*10))) COL(uint16_t, lroundf(fminf(65535, e->w*10)))
    // el último byte: semilla del color (4 bits) y cuáles de sus paredes dan a la calle (+x, -x, +y, -y)
    for (int k = 0; k < nc; k++) { E *e = t->e+k; double x = X0+i*LS+e->cx, y = Y1-j*LS-e->cy, c = cos(e->ang), s = sin(e->ang), u = e->l/2, v = e->w/2; e->cara = frente(x+c*u, y+s*u, -s, c, e->w, c, s) | frente(x-c*u, y-s*u, -s, c, e->w, -c, -s) << 1 | frente(x-s*v, y+c*v, c, s, e->l, -s, c) << 2 | frente(x+s*v, y-c*v, c, s, e->l, s, -c) << 3; caras += !!e->cara; }
    COL(uint8_t, (int)lroundf(e->ang/M_PI*256)&255) COL(uint8_t, lroundf(16*sqrtf(e->m))) COL(uint8_t, (e->s%16) << 4 | e->cara)
    if ((nc*3)&1) fputc(0, f); PCOL(uint16_t, e->n) PCOL(uint8_t, lroundf(16*sqrtf(e->m))) PCOL(uint8_t, (e->s%16) << 4)
    // en los contornos, el último bit de x dice si el lado que empieza en ese punto da a la calle
    for (int k = nc; k < t->n; k++) { E *e = t->e+k; double A = 0; for (int q = 0; q < e->n; q++) { double *p = e->p+2*q, *w = e->p+2*((q+1)%e->n); A += (p[0]-X0)*(w[1]-Y1)-(w[0]-X0)*(p[1]-Y1); }
      for (int q = 0; q < e->n; q++) { double *p = e->p+2*q, *w = e->p+2*((q+1)%e->n), dx = w[0]-p[0], dy = w[1]-p[1], L = hypot(dx, dy)+1e-9, g = A > 0 ? 1 : -1; int fr = frente((p[0]+w[0])/2, (p[1]+w[1])/2, dx/L, dy/L, L, g*dy/L, -g*dx/L);
        for (int s = 0; s < 2; s++) { double v = s ? Y1-j*LS-p[1] : p[0]-(X0+i*LS); int16_t z = lround(fmax(-32000, fmin(32000, (v-1000)*16))); if (!s) z = (z&~1)|fr; fwrite(&z, 2, 1, f); } } }
    fwrite(ar, 3, cab[3], f); fclose(f); fprintf(li, "%d %d %d %u\n", i, j, t->n, cab[3]); }
  fclose(li); printf("%ld edificios que tapaban una avenida; %ld árboles movidos del asfalto a la orilla y %ld sin sitio\n", tapan, movidos, sinsitio); printf("árboles %ld; cajas con alguna pared a la calle %ld\n", nar, caras); return 0; }
