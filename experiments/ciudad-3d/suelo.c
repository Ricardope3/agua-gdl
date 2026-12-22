// El suelo visto desde arriba, con los colores del mapa pintado y sombras a escala real.  cc -O3 -ffast-math -DCIUDAD -o suelo suelo.c -lpthread
// QUITA=quita.txt ./suelo CARPETA salida.ppm x0 y1 metros_por_pixel ancho alto muestras
#define main pinta_main
#include "../animacion/terreno-pintado/pinta.c"
#undef main
#include "quita.h"
static double ox, oy, mp; static float REAL = 1;
static void *arriba(void *_) { int j; (void)_; while ((j = toma()) < IH) for (int i = 0; i < IW; i++) { V s = v(0, 0, 0); float z; for (int a = 0; a < SP*SP; a++) { V o = v(ox+(i+(a%SP+.5)/SP)*mp, oy-(j+(a/SP+.5)/SP)*mp, 0); o.z = alt(o.x, o.y)+400; s = mas(s, color(o, uni(v(1e-5f, 1e-5f, -1)), &z)); } s = por(s, 1.f/(SP*SP)); float *q = img+3L*(j*IW+i); q[0] = s.x; q[1] = s.y; q[2] = s.z; } return 0; }
// los monumentos llevan su propio modelo y su sombra: se borran de una copia en memoria, no de los archivos
static void *copia(const char *d, const char *n, size_t b) { char r[999]; snprintf(r, 999, "%s/ciudad/%s", d, n); int f = open(r, O_RDONLY); void *p = f < 0 ? MAP_FAILED : mmap(0, b, PROT_READ|PROT_WRITE, MAP_PRIVATE, f, 0); if (p == MAP_FAILED) { perror(r); exit(1); } close(f); return p; }
static void borra(const char *d) { if (!getenv("QUITA")) return; quita(getenv("QUITA")); size_t N = (size_t)CW*CH; AL = copia(d, "altura.u8", N); SU = copia(d, "suelo.u8", N);
  for (int k = 0; k < nq; k++) { double x0 = 1e9, x1 = 0, y0 = 1e9, y1 = 0; for (int i = 0; i < QN[k]; i++) { double x = QP[k][2*i], y = QP[k][2*i+1]; x0 = fmin(x0, x); x1 = fmax(x1, x); y0 = fmin(y0, y); y1 = fmax(y1, y); }
    for (int r = (CY1-y1)/CC-2; r <= (CY1-y0)/CC+2; r++) for (int c = (x0-CX0)/CC-2; c <= (x1-CX0)/CC+2; c++) { long q = (long)r*CW+c; if ((SU[q] >= EDIF || SU[q] == ARBOL) && bajo(CX0+(c+.5)*CC, CY1-(r+.5)*CC, 2.6)) { AL[q] = 0; SU[q] = NADA; } } } }
int main(int c, char **a) { if (c < 9) return 1; size_t N = (size_t)GW*GH; char *d = a[1]; ox = atof(a[3]); oy = atof(a[4]); mp = atof(a[5]); IW = atoi(a[6]); IH = atoi(a[7]); SP = atoi(a[8]); EX = REAL; setenv("EDIFICIOS", "1", 1);
  Z = lee(d, "alturas.f32", N*4); RIO = lee(d, "rio.f32", N*4); AG = lee(d, "agua.u8", N); CI = lee(d, "ciudad.u8", N); prepara(d); borra(d);
  float az = 228*M_PI/180, al = 40*M_PI/180; SOL = v(sinf(az)*cosf(al), cosf(az)*cosf(al), sinf(al)); img = malloc(12L*IW*IH); corre(arriba);
  FILE *f = fopen(a[2], "wb"); fprintf(f, "P6\n%d %d\n255\n", IW, IH); for (long i = 0; i < 3L*IW*IH; i++) { float x = img[i]*.60f; x = x*(1+x*.1f)/(1+x*.42f)*1.22f; x = powf(cl(x), 1/2.2f); x = x+(x*x*(3-2*x)-x)*.45f; fputc(x*255+.5f, f); } fclose(f); return 0; }
