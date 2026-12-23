/* prune44.c -- PRUNE hook for nauty's geng that keeps exactly the (4,4)-graphs
   (no K4 and no independent set of size 4).

   The property is hereditary, so it suffices to examine the 4-sets through the newest
   vertex n-1: reject if its neighbourhood contains a triangle or its non-neighbourhood an
   independent triple.

   If the environment variable LEVELS is set (a file prefix), every graph accepted at an
   intermediate order k < maxn is also written in graph6 to LEVELS<k>.g6, so that a single
   run of "geng 17" writes the (4,4)-graphs of every order 1..16 as well (order 17 goes to
   standard output).  geng calls PRUNE once per isomorphism class, after its own
   isomorph rejection.

   Build (from a compiled nauty source directory N):
     cc -O3 -o geng44 -IN -DMAXN=WORDSIZE -DWORDSIZE=32 -DPRUNE=prune44 N/geng.c prune44.c \
        N/gtoolsW.o N/nautyW1.o N/nautilW1.o N/naugraphW1.o N/schreierW.o N/naurng.o       */
#include "gtools.h"
static FILE *out[64]; static int init = 0; static char *pref = NULL;
static int bad(graph *g, int n) {
  int v = n - 1, a, b; setword all = 0, N, M, T, U;
  if (n < 4) return 0;
  for (int i = 0; i < v; i++) all |= bit[i];
  N = g[v] & all; M = all & ~g[v];
  T = N; while (T) { TAKEBIT(a, T); U = N & g[a] & T; while (U) { TAKEBIT(b, U); if (N & g[a] & g[b]) return 1; } }
  T = M; while (T) { TAKEBIT(a, T); U = M & ~g[a] & T; while (U) { TAKEBIT(b, U); if (M & ~g[a] & ~g[b] & ~bit[a] & ~bit[b]) return 1; } }
  return 0;
}
int prune44(graph *g, int n, int maxn) {
  if (bad(g, n)) return 1;
  if (!init) { init = 1; pref = getenv("LEVELS"); }
  if (pref && n < maxn) {
    if (!out[n]) { char fn[512]; snprintf(fn, sizeof fn, "%s%d.g6", pref, n); out[n] = fopen(fn, "w"); }
    fputs(ntog6(g, 1, n), out[n]);
  }
  return 0;
}
