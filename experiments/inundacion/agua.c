// Lluvia sobre el terreno y las calles: aguas someras sin convección (Bates 2010; amortiguado como de Almeida 2012), con las casas como muros.
// cc -O3 -march=native -ffast-math -o agua agua.c ; ./agua CARPETA CELDA MILIMETROS MINUTOS SALIDA [drenaje mm/h] [n de Manning]
// La lluvia de los techos cae a la calle más cercana. No hay red de drenaje: el quinto dato la imita quitando una lámina pareja por hora.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <dispatch/dispatch.h>
#define TX0 650000.
#define TY1 2295000.
#define TW 4800
#define TH 3800
static const double X0 = 660100, Y1 = 2287900, AN = 8000, AL = 4400, PX = 666692.6, PY = 2284876;
static int W, H; static float *z, *h, *qx, *qy, *nx, *ny, *mx, *peso, *rap; static uint8_t *muro, *verde;
static void lee(const char *d, const char *n, void *p, size_t b) { char r[999]; snprintf(r, 999, "%s/%s", d, n); FILE *f = fopen(r, "rb"); if (!f || fread(p, 1, b, f) != b) { perror(r); exit(1); } fclose(f); }
static int cmp(const void *a, const void *b) { double x = *(double *)a, y = *(double *)b; return (x > y) - (x < y); }
int main(int c, char **a) { if (c < 6) return 1; double C = atof(a[2]), mm = atof(a[3]), dur = atof(a[4])*60, dren = c > 6 ? atof(a[6])/3.6e6 : 0, man = c > 7 ? atof(a[7]) : .03; W = AN/C; H = AL/C; int M = W*H;
  z = malloc(4L*M); h = calloc(M, 4); qx = calloc(M+W, 4); qy = calloc(M+W, 4); nx = calloc(M+W, 4); ny = calloc(M+W, 4); mx = calloc(M, 4); rap = calloc(M, 4); peso = calloc(M, 4); muro = calloc(M, 1); verde = calloc(M, 1);
  float *t = malloc(4L*TW*TH); lee(a[1], "mde5.f32", t, 4L*TW*TH);
  for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) { double u = (X0+(i+.5)*C-TX0)/5-.5, v = (TY1-(Y1-(j+.5)*C))/5-.5; int p = u, q = v; u -= p; v -= q; float *s = t+(long)q*TW+p; z[j*W+i] = (s[0]*(1-u)+s[1]*u)*(1-v)+(s[TW]*(1-u)+s[TW+1]*u)*v; } free(t);
  // casas: 2×2 muestras por celda, muro si tapan la mitad
  uint8_t *cu = calloc(M, 1); char r[999]; snprintf(r, 999, "%s/../ciudad-3d/edificios.bin", a[1]); FILE *f = fopen(r, "rb"); if (!f) { perror(r); return 1; } struct { float m; uint32_t s, n; } e; static double p[2*70000]; long casas = 0; double S = C/2;
  while (fread(&e, 12, 1, f) == 1) { if (e.n > 70000 || fread(p, 16, e.n, f) != e.n) return fprintf(stderr, "cortado\n"), 1; double x0 = 1e18, x1 = -1e18, y0 = 1e18, y1 = -1e18; for (unsigned i = 0; i < e.n; i++) { x0 = fmin(x0, p[2*i]); x1 = fmax(x1, p[2*i]); y0 = fmin(y0, p[2*i+1]); y1 = fmax(y1, p[2*i+1]); }
    if (x1 < X0 || x0 > X0+AN || y0 > Y1 || y1 < Y1-AL) continue; casas++; for (int s = fmax(0, ceil((Y1-y1)/S-.5)); s < 2*H && (s+.5)*S <= Y1-y0; s++) { double y = Y1-(s+.5)*S, x[512]; int k = 0; for (unsigned i = 0; i+1 < e.n && k < 512; i++) { double *u = p+2*i, *v = u+2; if ((u[1] <= y) != (v[1] <= y)) x[k++] = u[0]+(y-u[1])/(v[1]-u[1])*(v[0]-u[0]); } qsort(x, k, 8, cmp);
      for (int i = 0; i+1 < k; i += 2) for (int q = fmax(0, ceil((x[i]-X0)/S-.5)); q < 2*W && X0+(q+.5)*S < x[i+1]; q++) { uint8_t *g = cu+(s/2)*W+q/2; if (*g < 4) (*g)++; } } } fclose(f);
  for (int i = 0; i < M; i++) muro[i] = cu[i] >= 2;
  // bebe el suelo sin tapar: 1 en lo verde y en el cerro (casi nada construido a 100 m), medio bajo los árboles, que también cubren calles
  { char v[999]; snprintf(v, 999, "%s/../mapa-pintado/ciudad/suelo.u8", a[1]); FILE *g = fopen(v, "rb"); if (!g) { perror(v); return 1; } static uint8_t fila[19600]; int q = -1; long cl[256] = {0}; for (int j = 0; j < H; j++) { int s = (2303000-(Y1-(j+.5)*C))/2.5; if (s != q) { fseek(g, 19600L*s, SEEK_SET); if (fread(fila, 1, 19600, g) != 19600) return 1; q = s; } for (int i = 0; i < W; i++) { uint8_t k = fila[(int)((X0+(i+.5)*C-645000)/2.5)]; cl[k]++; verde[j*W+i] = k; } } fclose(g); (void)cl;
    int R = 100/C; long *ac = calloc((long)(W+1)*(H+1), 8); for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) { uint8_t k = verde[j*W+i]; ac[(j+1)*(W+1)+i+1] = ac[j*(W+1)+i+1]+ac[(j+1)*(W+1)+i]-ac[j*(W+1)+i]+(muro[j*W+i] || k == 1 || k == 2 || k >= 16); }
    long nv = 0; for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) { int a0 = i < R ? 0 : i-R, a1 = i+R >= W ? W : i+R+1, b0 = j < R ? 0 : j-R, b1 = j+R >= H ? H : j+R+1; double fr = (double)(ac[b1*(W+1)+a1]-ac[b0*(W+1)+a1]-ac[b1*(W+1)+a0]+ac[b0*(W+1)+a0])/((a1-a0)*(b1-b0)); uint8_t k = verde[j*W+i]; verde[j*W+i] = k == 3 || (fr < .1 && k != 5) ? 2 : k == 4 ? 1 : 0; nv += verde[j*W+i]; } free(ac); fprintf(stderr, "suelo que bebe: %.1f%%\n", 50.*nv/M); }
  // patios cerrados de menos de 1500 m2: se tapan, para que su lluvia salga a la calle
  int *pila = malloc(4L*M); uint8_t *vi = calloc(M, 1); long patios = 0; for (int i = 0; i < M; i++) if (!muro[i] && !vi[i]) { int n = 0, k = 0; pila[n++] = i; vi[i] = 1; while (k < n) { int q = pila[k++], x = q%W, y = q/W; if (x && !muro[q-1] && !vi[q-1]) { vi[q-1] = 1; pila[n++] = q-1; } if (x < W-1 && !muro[q+1] && !vi[q+1]) { vi[q+1] = 1; pila[n++] = q+1; } if (y && !muro[q-W] && !vi[q-W]) { vi[q-W] = 1; pila[n++] = q-W; } if (y < H-1 && !muro[q+W] && !vi[q+W]) { vi[q+W] = 1; pila[n++] = q+W; } } if (n*C*C < 1500) { patios += n; for (k = 0; k < n; k++) muro[pila[k]] = 1; } }
  int *de = malloc(4L*M), n = 0, k = 0; long nm = 0; for (int i = 0; i < M; i++) { nm += muro[i]; de[i] = -1; if (!muro[i]) { de[i] = i; pila[n++] = i; } } while (k < n) { int q = pila[k++], x = q%W, y = q/W; peso[de[q]]++; if (x && de[q-1] < 0) { de[q-1] = de[q]; pila[n++] = q-1; } if (x < W-1 && de[q+1] < 0) { de[q+1] = de[q]; pila[n++] = q+1; } if (y && de[q-W] < 0) { de[q-W] = de[q]; pila[n++] = q-W; } if (y < H-1 && de[q+W] < 0) { de[q+W] = de[q]; pila[n++] = q+W; } }
  fprintf(stderr, "%d x %d, casas %ld, muro %.1f%%, patios tapados %.1f%%\n", W, H, casas, 100.*nm/M, 100.*patios/M);
  if (mm <= 0) { snprintf(r, 999, "%s-muro.u8", a[5]); f = fopen(r, "wb"); fwrite(muro, 1, M, f); fclose(f); snprintf(r, 999, "%s-z.f32", a[5]); f = fopen(r, "wb"); fwrite(z, 4, M, f); fclose(f); return 0; }
  // la medida: el punto más hondo a 40 m del cruce
  int gc = (PX-X0)/C, gr = (Y1-PY)/C, gR = 40/C; double fin = dur+3600, T = 0, sig = 0, cayo = 0, chupo = 0, salio = 0, maxg = 0, tg = 0; const int B = 32; dispatch_queue_t cola = dispatch_get_global_queue(QOS_CLASS_USER_INITIATED, 0); long pasos = 0; double hm = .01; snprintf(r, 999, "%s-hondo.u8", a[5]); FILE *cu8 = c > 8 ? fopen(r, "wb") : 0; double sc = 0; int cuadros = 0;
  while (T < fin) { float dt = fmin(2, .6*C/sqrt(9.81*fmax(hm, .02))); if (T+dt > fin) dt = fin-T+1e-3; double x = T/dur, in = x < 1 ? mm/1000/dur*2*(x < .4 ? x/.4 : (1-x)/.6) : 0; float ll = in*dt, dr = dren*dt, inf = 20/3.6e6*dt; __block double *su = calloc(B*4, 8);
    dispatch_apply(B, cola, ^(size_t b) { double cc = 0, ch = 0, sa = 0; for (int j = H*b/B; j < (int)(H*(b+1)/B); j++) for (int i = 0; i < W; i++) { int q = j*W+i; if (muro[q]) continue; float g = ll*peso[q]; cc += g; g += h[q]; float s = fminf(g, dr*peso[q]+inf*.5f*verde[q]); ch += s; g -= s; if (!i || !j || i == W-1 || j == H-1) { sa += g; g = 0; } h[q] = g; } su[4*b] = cc; su[4*b+1] = ch; su[4*b+2] = sa; });
    for (int b = 0; b < B; b++) { cayo += su[4*b]; chupo += su[4*b+1]; salio += su[4*b+2]; }
    float gg = 9.81f*dt, m2 = 9.81f*man*man*dt, L = C; const float th = .8f;
    dispatch_apply(B, cola, ^(size_t b) { for (int j = H*b/B; j < (int)(H*(b+1)/B); j++) for (int i = 0; i < W; i++) { int q = j*W+i;
      if (i < W-1) { float v = 0; if (!muro[q] && !muro[q+1] && (h[q] > 1e-4f || h[q+1] > 1e-4f)) { float e0 = z[q]+h[q], e1 = z[q+1]+h[q+1], hf = fmaxf(e0, e1)-fmaxf(z[q], z[q+1]); if (hf > 1e-4f) { float q0 = qx[q], qp = th*q0+(1-th)*.5f*((i ? qx[q-1] : 0)+qx[q+1]), h73 = hf*hf*cbrtf(hf); v = (qp-gg*hf*(e1-e0)/L)/(1+m2*fabsf(q0)/h73); float lim = .9f*hf*sqrtf(9.81f*hf); v = v > lim ? lim : v < -lim ? -lim : v; } } nx[q] = v; }
      if (j < H-1) { float v = 0; if (!muro[q] && !muro[q+W] && (h[q] > 1e-4f || h[q+W] > 1e-4f)) { float e0 = z[q]+h[q], e1 = z[q+W]+h[q+W], hf = fmaxf(e0, e1)-fmaxf(z[q], z[q+W]); if (hf > 1e-4f) { float q0 = qy[q], qp = th*q0+(1-th)*.5f*((j ? qy[q-W] : 0)+qy[q+W]), h73 = hf*hf*cbrtf(hf); v = (qp-gg*hf*(e1-e0)/L)/(1+m2*fabsf(q0)/h73); float lim = .9f*hf*sqrtf(9.81f*hf); v = v > lim ? lim : v < -lim ? -lim : v; } } ny[q] = v; } } });
    // nadie da más agua de la que tiene
    float dl = dt/L; dispatch_apply(B, cola, ^(size_t b) { for (int j = H*b/B; j < (int)(H*(b+1)/B); j++) for (int i = 0; i < W; i++) { int q = j*W+i; float s = fmaxf(nx[q], 0)+fmaxf(ny[q], 0)+(i ? fmaxf(-nx[q-1], 0) : 0)+(j ? fmaxf(-ny[q-W], 0) : 0); rap[q] = s*dl > h[q] ? h[q]/(s*dl) : 1; } });
    dispatch_apply(B, cola, ^(size_t b) { double m = 0; for (int j = H*b/B; j < (int)(H*(b+1)/B); j++) for (int i = 0; i < W; i++) { int q = j*W+i; if (i < W-1) qx[q] = nx[q]*(nx[q] > 0 ? rap[q] : rap[q+1]); if (j < H-1) qy[q] = ny[q]*(ny[q] > 0 ? rap[q] : rap[q+W]); } su[4*b+3] = m; });
    dispatch_apply(B, cola, ^(size_t b) { float m = 0; for (int j = H*b/B; j < (int)(H*(b+1)/B); j++) for (int i = 0; i < W; i++) { int q = j*W+i; if (muro[q]) continue; float v = h[q]+dl*((i ? qx[q-1] : 0)-(i < W-1 ? qx[q] : 0)+(j ? qy[q-W] : 0)-(j < H-1 ? qy[q] : 0)); h[q] = v < 0 ? 0 : v; if (v > mx[q]) mx[q] = v; if (v > m) m = v; } su[4*b+3] = m; });
    hm = 0; for (int b = 0; b < B; b++) hm = fmax(hm, su[4*b+3]); free(su); T += dt; pasos++;
    if (T >= sig) { sig += 60; float g = 0; int gi = 0; for (int j = gr-gR; j <= gr+gR; j++) for (int i = gc-gR; i <= gc+gR; i++) if (h[j*W+i] > g) { g = h[j*W+i]; gi = j*W+i; } if (g > maxg) { maxg = g; tg = T/60; } if ((int)(T/60)%10 == 0) fprintf(stderr, "min %3.0f  cruce %.2f m en %.0f,%.0f  más hondo %.1f\n", T/60, g, X0+(gi%W+.5)*C, Y1-(gi/W+.5)*C, hm); }
    if (cu8 && T >= sc) { sc += 60; cuadros++; uint8_t *o = malloc(M); for (int i = 0; i < M; i++) o[i] = fminf(255, h[i]*100+.5f); fwrite(o, 1, M, cu8); free(o); } }
  double q = 0; for (int i = 0; i < M; i++) q += h[i]; double A = C*C; printf("%.0f mm en %.0f min, celda %.1f, drenaje %s: cruce %.2f m (min %.0f) | cayó %.0f m3, bebió %.0f, salió %.0f, queda %.0f, error %.2f%% | %ld pasos, %d cuadros\n", mm, dur/60, C, c > 6 ? a[6] : "0", maxg, tg, cayo*A, chupo*A, salio*A, q*A, 100*(cayo-chupo-salio-q)/cayo, pasos, cuadros);
  snprintf(r, 999, "%s-max.f32", a[5]); f = fopen(r, "wb"); fwrite(mx, 4, M, f); fclose(f); if (cu8) fclose(cu8); return 0; }
