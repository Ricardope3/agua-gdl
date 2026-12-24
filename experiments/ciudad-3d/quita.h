// Contornos de los monumentos modelados aparte (hitos/sitios.py): ahí no van edificios ni árboles genéricos.  quita.txt: por renglón, n y sus n puntos
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
static double *QP[256]; static int QN[256], nq;
static void quita(const char *r) { FILE *f = fopen(r, "r"); int n; if (!f) { perror(r); exit(1); } while (fscanf(f, "%d", &n) == 1) { if (nq == 256) { fprintf(stderr, "quita: más de 256 contornos\n"); exit(1); } QP[nq] = malloc(16L*n); for (int i = 0; i < 2*n; i++) if (fscanf(f, "%lf", QP[nq]+i) != 1) exit(1); QN[nq++] = n; } fclose(f); }
// dentro de alguno, o a menos de m metros de su orilla
static int bajo(double x, double y, double m) { for (int k = 0; k < nq; k++) { int d = 0; double *p = QP[k]; for (int i = 0; i+1 < QN[k]; i++) { double *a = p+2*i, *b = a+2, ex = b[0]-a[0], ey = b[1]-a[1], L = ex*ex+ey*ey, t = L > 0 ? ((x-a[0])*ex+(y-a[1])*ey)/L : 0;
    if ((a[1] > y) != (b[1] > y) && x < a[0]+(y-a[1])/ey*ex) d = !d; t = t < 0 ? 0 : t > 1 ? 1 : t; if (m > 0 && hypot(x-a[0]-t*ex, y-a[1]-t*ey) < m) return 1; } if (d) return 1; } return 0; }
