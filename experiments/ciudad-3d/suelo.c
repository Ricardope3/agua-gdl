// El suelo visto desde arriba, en dos imágenes: el color de cada cosa, sin luz, y la luz (rojo: sol; verde: cielo que se alcanza a ver; azul: 0 agua, .5 lo demás, 1 calle).
// Así el visor puede poner de cerca sus propias sombras.  cc -O3 -ffast-math -DCIUDAD -o suelo suelo.c -lpthread
// QUITA=quita.txt SINCONTORNO=sincontorno.bin ./suelo CARPETA color.ppm luz.ppm x0 y1 metros_por_pixel ancho alto muestras techos
// Con techos = 0 no pinta los edificios (de cerca van en 3D), solo el piso entre ellos. Las capas y las sombras son las del mapa pintado; los colores, propios.
#define main pinta_main
#include "../animacion/terreno-pintado/pinta.c"
#undef main
#include "quita.h"
#include "sincontorno.h"
static double ox, oy, mp; static float *lz; static int TECHOS;
static V rgb(float r, float g, float b) { return v(powf(r, 2.2f), powf(g, 2.2f), powf(b, 2.2f)); }
static inline float techo(float x, float y) { long k = celda(x, y); return k < 0 ? 0 : HV[AL[k]]*(SU[k] == ARBOL ? .75f : 1); }
// qué tanto cielo se ve desde un punto entre casas: el horizonte en ocho rumbos
static float despejado(float x, float y, float z) { float s = 0; for (int a = 0; a < 8; a++) { float c = cosf(a*M_PI/4+.3f), e = sinf(a*M_PI/4+.3f), m = 0; for (float d = 3.5f; d < 70; d *= 1.9f) { float t = (alt(x+c*d, y+e*d)+techo(x+c*d, y+e*d)-z)/d; if (t > m) m = t; } s += 1/(1+m*m); } return s/8; }
// los colores de los techos, en la misma proporción que en el visor («azotea»)
static V azotea(float q, float n) { float m = fmodf(q*17.3f, 1); V u = q < .34f ? mix(rgb(.66f, .39f, .29f), rgb(.73f, .49f, .38f), m) : q < .60f ? mix(rgb(.90f, .88f, .83f), rgb(.80f, .78f, .74f), m) : q < .90f ? mix(rgb(.70f, .68f, .64f), rgb(.60f, .59f, .57f), m) : rgb(.52f, .52f, .52f); return por(u, .9f+.2f*n); }
// el color del punto, su altura y qué es (0 agua, .5 lo demás, 1 calle)
static V que(float x, float y, float *z, float *cl_) {
  long k = celda(x, y); int su = k < 0 ? NADA : SU[k], ci = cel(x, y); float w = aguaS(x, y), g = alt(x, y), n1 = fbm(x/900, y/900), n2 = fbm(x/240+9, y/240), n3 = fbm(x/38, y/38), nn = fbm(x/9, y/9); *cl_ = .5f; *z = g;
  if (su >= EDIF && !TECHOS) su = NADA + 100;
  if (su >= EDIF && su < 256 && su != NADA+100) { *z = g+HV[AL[k]]; float f; V a = azotea((su-EDIF)/239.f, nn); f = via(x, y, 4000)*(HV[AL[k]] < 15); if (f > 0) { a = mix(a, rgb(.80f, .77f, .70f), f*.9f); *cl_ = mp > 6 ? .5f+.5f*f : .5f; } return a; }
  if (su == ARBOL) { *z = g+HV[AL[k]]*(.55f+.6f*hash(k%CW, k/CW)); float q = hash(k%CW/3, k/CW/3); V a = mix(mix(rgb(.30f, .37f, .20f), rgb(.47f, .51f, .27f), q), rgb(.24f, .33f, .19f), nn*.7f); return por(a, .85f+.3f*n3); }
  // campo: llano de parcelas secas, monte y barranca
  float gx = x/430+fbm(x/1500, y/1500)*2.4f, gy = y/330+fbm(y/1300, x/1700)*2.4f; int cx = floorf(gx), cy = floorf(gy); float par = hash(cx+(cy&1)*31, cy), e = 24;
  V n = uni(v(alt(x-e, y)-alt(x+e, y), alt(x, y-e)-alt(x, y+e), 2*e)); float h = g/EX, pend = sqrtf(1-n.z*n.z), sube = h+140*(n1-.5f);
  V a = par < .34f ? rgb(.76f, .68f, .48f) : par < .58f ? rgb(.70f, .65f, .44f) : par < .8f ? rgb(.52f, .55f, .33f) : rgb(.69f, .57f, .41f); a = mix(a, rgb(.62f, .60f, .40f), .3f+.3f*n1);
  V monte = mix(rgb(.45f, .49f, .30f), rgb(.30f, .37f, .23f), cl(n1*1.6f-.3f)), arriba_ = mix(rgb(.27f, .36f, .25f), rgb(.21f, .30f, .23f), n2);
  a = mix(a, monte, cl(ss(1590, 1760, sube)*.85f+ss(.35f, .75f, pend))); a = mix(a, arriba_, ss(1900, 2250, sube)); a = mix(a, mix(rgb(.42f, .48f, .29f), rgb(.63f, .52f, .37f), cl(n2*1.8f-.45f)), ss(1450, 1250, sube)*.8f); a = mix(a, rgb(.66f, .54f, .39f), ss(.62f, .93f, pend)*cl(n2*2.2f-.7f)*.7f); a = por(a, .88f+.24f*n3);
  // piso de la ciudad: patios y banquetas de concreto, con tierra y pasto a trechos
  float col = ci >= 0 && CI[ci] ? urbano(x, y) : 0; V patio = mix(rgb(.70f, .68f, .63f), rgb(.62f, .58f, .52f), n3); patio = mix(patio, rgb(.60f, .52f, .41f), ss(.52f, .7f, n2)*.7f); patio = mix(patio, rgb(.47f, .50f, .31f), ss(.55f, .75f, fbm(x/60+50, y/60))*.6f); a = mix(a, por(patio, .92f+.16f*nn), su == NADA+100 ? 1 : .92f*col);
  if (su == CALLE) { a = mix(rgb(.55f, .545f, .53f), rgb(.50f, .50f, .49f), n3); *cl_ = 1; } if (su == AVENIDA) { a = mix(rgb(.49f, .49f, .49f), rgb(.45f, .45f, .46f), n3); *cl_ = 1; }
  if (su == VERDE) { a = mix(rgb(.45f, .51f, .28f), rgb(.56f, .57f, .34f), n2); a = por(a, .85f+.3f*n3); }
  if (mp > 6 && w < .5f) { float f = via(x, y, 4000); a = mix(a, rgb(.80f, .77f, .70f), f*.9f); if (f > .3f) *cl_ = fmaxf(*cl_, .5f+.5f*f); }
  // agua: lagos y ríos, más marcados mientras más de lejos se ven
  V ag = mix(rgb(.20f, .36f, .44f), rgb(.27f, .45f, .52f), n2); if (w > .02f) { a = mix(a, rgb(.70f, .63f, .50f), ss(.02f, .35f, w)*.8f); a = mix(a, ag, ss(.4f, .6f, w)); if (w > .5f) *cl_ = 0; }
  if (su == AGUA) { a = ag; *cl_ = 0; }
  if (w < .5f) { V r; float f = cauce(x, y, mp > 6 ? 4000 : 0, &r); if (f > 0) { a = mix(a, ag, f*.9f); if (f > .5f) *cl_ = 0; } }
  return a; }
static void *arriba(void *_) { int j; (void)_; while ((j = toma()) < IH) for (int i = 0; i < IW; i++) { V s = v(0, 0, 0); float so = 0, c = 0, ci = 0, m = 0; for (int a = 0; a < SP*SP; a++) { float x = ox+(i+(a%SP+.5)/SP)*mp, y = oy-(j+(a/SP+.5)/SP)*mp, z, q; V u = que(x, y, &z, &q); s = mas(s, u); c += q; long k = celda(x, y); if (!TECHOS && k >= 0 && SU[k] >= EDIF) continue; m++;
      float e = 24+mp, g = alt(x, y); V n = uni(v(alt(x-e, y)-alt(x+e, y), alt(x, y-e)-alt(x, y+e), 2*e)), p = v(x, y, z+.4f); float nl = dot(n, SOL), t; long ke; int ca; if (nl > 0 && (topa(p, SOL, 1, 6000, &t, &ke, &ca) || choca(v(x, y, g+25), SOL, 60, 26000, 45, &t))) nl = 0; so += nl < 0 ? 0 : nl; }
    float x = ox+(i+.5)*mp, y = oy-(j+.5)*mp, z, q; que(x, y, &z, &q); float hu = (alt(x+400, y)+alt(x-400, y)+alt(x, y+400)+alt(x, y-400))/4-alt(x, y), ao = 1-cl(hu/260)*.6f; long k = celda(x, y); ci = (!TECHOS && k >= 0 && SU[k] >= EDIF ? .85f : despejado(x, y, z+.5f))*ao;
    float *w = img+3L*(j*IW+i), *l = lz+3L*(j*IW+i), N = SP*SP; w[0] = s.x/N; w[1] = s.y/N; w[2] = s.z/N; l[0] = m ? so/m : SOL.z; l[1] = ci; l[2] = c/N; } return 0; }
// los monumentos llevan su propio modelo y su sombra: se borran de una copia en memoria, no de los archivos
static void *copia(const char *d, const char *n, size_t b) { char r[999]; snprintf(r, 999, "%s/ciudad/%s", d, n); int f = open(r, O_RDONLY); void *p = f < 0 ? MAP_FAILED : mmap(0, b, PROT_READ|PROT_WRITE, MAP_PRIVATE, f, 0); if (p == MAP_FAILED) { perror(r); exit(1); } close(f); return p; }
static void marca(long c, long r, float m, uint32_t s) { long k = r*CW+c; if (SU[k] < EDIF) { SU[k] = EDIF+s%240; AL[k] = fminf(255, sqrtf(m)*16); } }
static void borra(const char *d) { if (!getenv("QUITA")) return; quita(getenv("QUITA")); size_t N = (size_t)CW*CH; AL = copia(d, "altura.u8", N); SU = copia(d, "suelo.u8", N);
  for (int k = 0; k < nq; k++) { double x0 = 1e9, x1 = 0, y0 = 1e9, y1 = 0; for (int i = 0; i < QN[k]; i++) { double x = QP[k][2*i], y = QP[k][2*i+1]; x0 = fmin(x0, x); x1 = fmax(x1, x); y0 = fmin(y0, y); y1 = fmax(y1, y); }
    for (int r = (CY1-y1)/CC-2; r <= (CY1-y0)/CC+2; r++) for (int c = (x0-CX0)/CC-2; c <= (x1-CX0)/CC+2; c++) { long q = (long)r*CW+c; if ((SU[q] >= EDIF || SU[q] == ARBOL) && bajo(CX0+(c+.5)*CC, CY1-(r+.5)*CC, 2.6)) { AL[q] = 0; SU[q] = NADA; } } } if (getenv("SINCONTORNO")) techos(getenv("SINCONTORNO"), marca); }
static void guarda(const char *r, float *q, float g) { FILE *f = fopen(r, "wb"); if (!f) { perror(r); exit(1); } fprintf(f, "P6\n%d %d\n255\n", IW, IH); for (long i = 0; i < 3L*IW*IH; i++) fputc(powf(cl(q[i]), g)*255+.5f, f); fclose(f); }
int main(int c, char **a) { if (c < 11) return 1; size_t N = (size_t)GW*GH; char *d = a[1]; ox = atof(a[4]); oy = atof(a[5]); mp = atof(a[6]); IW = atoi(a[7]); IH = atoi(a[8]); SP = atoi(a[9]); TECHOS = atoi(a[10]); EX = 1; setenv("EDIFICIOS", "1", 1);
  Z = lee(d, "alturas.f32", N*4); RIO = lee(d, "rio.f32", N*4); AG = lee(d, "agua.u8", N); CI = lee(d, "ciudad.u8", N); prepara(d); borra(d);
  float az = 228*M_PI/180, al = 40*M_PI/180; SOL = v(sinf(az)*cosf(al), cosf(az)*cosf(al), sinf(al)); img = malloc(12L*IW*IH); lz = malloc(12L*IW*IH); corre(arriba); guarda(a[2], img, 1/2.2f); guarda(a[3], lz, 1); return 0; }
