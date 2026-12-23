// Pasa edificios, calles, parques y árboles a dos mallas de 2.5 m: altura.u8 (16·√metros) y suelo.u8 (qué hay en cada celda).
// cc -O3 -o malla ciudad_malla.c -lm ; ./malla CARPETA   (lee formas.bin, alt25.u16 y chm25.u8)
// Escribe en .tmp y les pone su nombre al final, altura.u8 de última: si se corta a medias, no deja una capa que parezca terminada.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/mman.h>
#define W 19600
#define H 19200
#define C 2.5
#define X0 645000.
#define Y1 2303000.
enum { NADA, AVENIDA, CALLE, VERDE, ARBOL, AGUA, EDIF = 16 };
static uint8_t *alt, *sue, *chm; static uint16_t *goo;
static void *mapa(const char *d, const char *n, size_t b, int nuevo) { char r[999]; snprintf(r, 999, "%s/%s", d, n); int f = open(r, nuevo ? O_RDWR|O_CREAT|O_TRUNC : O_RDONLY, 0644); if (f < 0 || (nuevo && ftruncate(f, b))) { perror(r); exit(1); }
  void *p = mmap(0, b, nuevo ? PROT_READ|PROT_WRITE : PROT_READ, MAP_SHARED, f, 0); if (p == MAP_FAILED) { perror(r); exit(1); } close(f); return p; }
static double *px; static int npx, *fin, nan_; // puntos y final de cada anillo
static int cmp(const void *a, const void *b) { double x = *(double *)a, y = *(double *)b; return x < y ? -1 : x > y; }
static int cmpu(const void *a, const void *b) { return *(uint16_t *)a - *(uint16_t *)b; }
static uint32_t *cel; static int ncel, tcel;
static void junta(int c, int r) { if (c < 0 || r < 0 || c >= W || r >= H) return; if (ncel == tcel) cel = realloc(cel, 4L*(tcel *= 2)); cel[ncel++] = (uint32_t)r*W+c; }
static void poligono(void) { ncel = 0; double lo = 1e18, hi = -1e18, sx = 0, sy = 0; for (int i = 0; i < npx; i++) { double y = px[2*i+1]; lo = fmin(lo, y); hi = fmax(hi, y); sx += px[2*i]; sy += y; }
  static double *x; static int tx; int r0 = ceil((Y1-hi)/C-.5), r1 = floor((Y1-lo)/C-.5); if (r0 < 0) r0 = 0; if (r1 >= H) r1 = H-1;
  for (int r = r0; r <= r1; r++) { double y = Y1-(r+.5)*C; int n = 0, i0 = 0; for (int a = 0; a < nan_; a++) { for (int i = i0; i+1 < fin[a]; i++) { double *p = px+2*i, *q = p+2; if ((p[1] <= y) != (q[1] <= y)) { if (n >= tx) x = realloc(x, 8L*(tx = tx*2+64)); x[n++] = p[0]+(y-p[1])/(q[1]-p[1])*(q[0]-p[0]); } } i0 = fin[a]; }
    qsort(x, n, 8, cmp); for (int i = 0; i+1 < n; i += 2) for (int c = ceil((x[i]-X0)/C-.5); c <= floor((x[i+1]-X0)/C-.5); c++) junta(c, r); }
  if (!ncel && npx) junta(floor((sx/npx-X0)/C), floor((Y1-sy/npx)/C)); } // la casa más chica ocupa al menos una celda
static void linea(double an, uint8_t v) { int i0 = 0; for (int a = 0; a < nan_; a++) { for (int i = i0; i+1 < fin[a]; i++) { double *p = px+2*i, *q = p+2, dx = q[0]-p[0], dy = q[1]-p[1], L = dx*dx+dy*dy, m = an/2;
      int c0 = floor((fmin(p[0], q[0])-m-X0)/C), c1 = ceil((fmax(p[0], q[0])+m-X0)/C), r0 = floor((Y1-fmax(p[1], q[1])-m)/C), r1 = ceil((Y1-fmin(p[1], q[1])+m)/C); if (c0 < 0) c0 = 0; if (r0 < 0) r0 = 0; if (c1 >= W) c1 = W-1; if (r1 >= H) r1 = H-1;
      for (int r = r0; r <= r1; r++) for (int c = c0; c <= c1; c++) { double x = X0+(c+.5)*C-p[0], y = Y1-(r+.5)*C-p[1], t = L > 0 ? (x*dx+y*dy)/L : 0; t = t < 0 ? 0 : t > 1 ? 1 : t; x -= t*dx; y -= t*dy; if (x*x+y*y <= m*m) sue[(size_t)r*W+c] = v; } } i0 = fin[a]; } }
// formas.bin: tipo(1 área, 2 línea, 3 edificio), valor, dato (ancho o altura; 0 = no se sabe), semilla, anillos, puntos; luego finales y coordenadas
typedef struct { uint8_t tipo, valor, _[2]; float dato; uint32_t semilla, na, np; } R;
int main(int c, char **a) { if (c < 2) return 1; size_t N = (size_t)W*H; char r[999]; goo = mapa(a[1], "alt25.u16", N*2, 0); chm = mapa(a[1], "chm25.u8", N, 0); alt = mapa(a[1], "altura.tmp", N, 1); sue = mapa(a[1], "suelo.tmp", N, 1);
  tcel = 1<<20; cel = malloc(4L*tcel); snprintf(r, 999, "%s/formas.bin", a[1]); FILE *f = fopen(r, "rb"); if (!f) { perror(r); return 1; } R h; long ne = 0, no = 0, ng = 0, ns = 0, fuera = 0, cap = 0, capf = 0; double suma = 0; static uint16_t v[1<<16]; long hist[8] = {0};
  while (fread(&h, sizeof h, 1, f) == 1) { if (h.np > cap) px = realloc(px, 16L*(cap = h.np*2)); if (h.na > capf) fin = realloc(fin, 4L*(capf = h.na*2)); npx = h.np; nan_ = h.na; if (fread(fin, 4, h.na, f) != h.na || fread(px, 16, h.np, f) != h.np) { fprintf(stderr, "formas.bin cortado\n"); return 1; }
    if (h.tipo == 2) { linea(h.dato, h.valor); continue; } poligono(); if (h.tipo == 1) { for (int i = 0; i < ncel; i++) sue[cel[i]] = h.valor; continue; }
    if (!ncel) { fuera++; continue; } ne++; float m = h.dato; if (m > 0) no++; else { int n = 0; for (int i = 0; i < ncel && n < 1<<16; i++) if (goo[cel[i]]) v[n++] = goo[cel[i]]; if (n) { qsort(v, n, 2, cmpu); m = v[(int)((n-1)*.75)]/100.f; } if (m < 2.2f) { if (m > 0) ng++; else ns++; m = m > 0 ? 2.5f : 3; } else ng++; }
    if (m > 250) m = 250; suma += m; hist[m < 4 ? 0 : m < 7 ? 1 : m < 10 ? 2 : m < 15 ? 3 : m < 25 ? 4 : m < 50 ? 5 : m < 100 ? 6 : 7]++; uint8_t q = lroundf(16*sqrtf(m)), t = EDIF+h.semilla%(256-EDIF); for (int i = 0; i < ncel; i++) if (q > alt[cel[i]]) { alt[cel[i]] = q; sue[cel[i]] = t; } }
  long na = 0, nb = 0; for (size_t i = 0; i < N; i++) { if (sue[i] >= EDIF) nb++; else if (chm[i] >= 3 && sue[i] != AGUA) { int m = chm[i] > 35 ? 35 : chm[i]; alt[i] = lroundf(16*sqrtf(m)); sue[i] = ARBOL; na++; } }
  printf("edificios %ld (altura: OSM %ld, Google %ld, sin dato %ld; fuera del recuadro %ld), media %.1f m\n<4 m %ld · 4–7 %ld · 7–10 %ld · 10–15 %ld · 15–25 %ld · 25–50 %ld · 50–100 %ld · >100 %ld\nárea construida %.0f km2, árboles de 3 m o más %.0f km2\n", ne, no, ng, ns, fuera, suma/ne, hist[0], hist[1], hist[2], hist[3], hist[4], hist[5], hist[6], hist[7], nb*6.25/1e6, na*6.25/1e6);
  const char *n[] = {"suelo", "altura"}; for (int i = 0; i < 2; i++) { char s[999]; snprintf(r, 999, "%s/%s.tmp", a[1], n[i]); snprintf(s, 999, "%s/%s.u8", a[1], n[i]); if (rename(r, s)) { perror(s); return 1; } } return 0; }
