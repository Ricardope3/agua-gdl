// Hacia dónde corre el agua: rellena los hoyos del terreno (Barnes, cola de prioridad), dirección D8, área que drena y hondura de cada hoyo.
// cc -O3 -o cuenca cuenca.c -lm ; ./cuenca mde5.f32 W H salida
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
typedef struct { float z; int i; } N; static N *h; static int n;
static void mete(float z, int i) { int k = n++; while (k && h[(k-1)/2].z > z) { h[k] = h[(k-1)/2]; k = (k-1)/2; } h[k] = (N){z, i}; }
static N saca(void) { N r = h[0], u = h[--n]; int k = 0; for (;;) { int c = 2*k+1; if (c >= n) break; if (c+1 < n && h[c+1].z < h[c].z) c++; if (h[c].z >= u.z) break; h[k] = h[c]; k = c; } h[k] = u; return r; }
int main(int c, char **a) { int W = atoi(a[2]), H = atoi(a[3]), M = W*H; float *z = malloc(4L*M), *f = malloc(4L*M); FILE *p = fopen(a[1], "rb"); if (!p || fread(z, 4, M, p) != (size_t)M) return 1; fclose(p);
  int *baja = malloc(4L*M), *orden = malloc(4L*M), k = 0; uint8_t *v = calloc(M, 1); h = malloc(sizeof(N)*(M+1L)*2); static const int dx[] = {1,0,-1,0,1,-1,-1,1}, dy[] = {0,1,0,-1,1,1,-1,-1};
  for (int i = 0; i < M; i++) { int x = i%W, y = i/W, borde = !x || !y || x == W-1 || y == H-1; if (z[i] < -9000) { v[i] = 2; continue; } if (!borde) for (int d = 0; d < 8; d++) if (z[i+dx[d]+dy[d]*W] < -9000) borde = 1; if (borde) { v[i] = 1; f[i] = z[i]; baja[i] = -1; mete(z[i], i); } }
  while (n) { N q = saca(); orden[k++] = q.i; int x = q.i%W, y = q.i/W; for (int d = 0; d < 8; d++) { int X = x+dx[d], Y = y+dy[d]; if (X < 0 || Y < 0 || X >= W || Y >= H) continue; int j = X+Y*W; if (v[j]) continue; v[j] = 1; f[j] = fmaxf(z[j], q.z); baja[j] = q.i; mete(f[j], j); } }
  float *ar = calloc(M, 4); for (int i = 0; i < M; i++) if (v[i] == 1) ar[i] = 1; for (int q = k-1; q >= 0; q--) { int i = orden[q]; if (baja[i] >= 0) ar[baja[i]] += ar[i]; else if (0) break; }
  char r[999]; float *hond = malloc(4L*M); for (int i = 0; i < M; i++) hond[i] = v[i] == 1 ? f[i]-z[i] : 0;
  snprintf(r, 999, "%s-area.f32", a[4]); p = fopen(r, "wb"); fwrite(ar, 4, M, p); fclose(p); snprintf(r, 999, "%s-hoyo.f32", a[4]); p = fopen(r, "wb"); fwrite(hond, 4, M, p); fclose(p); snprintf(r, 999, "%s-baja.i32", a[4]); p = fopen(r, "wb"); fwrite(baja, 4, M, p); fclose(p); return 0; }
