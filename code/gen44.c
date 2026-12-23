/* gen44.c -- independent generator of all (4,4)-graphs (no K4, no independent 4-set) and
   of the threshold table T_H(4) for every graph H on 6 and on 7 vertices.

   No nauty, no catalogue: graphs are built one vertex at a time (every (4,4)-graph on n+1
   vertices is a (4,4)-graph on n vertices plus a vertex whose neighbourhood N spans no triangle
   and whose non-neighbourhood spans no independent triple), and isomorphs are removed with a
   home-made canonical form (individualisation-refinement, exhaustive over the search tree,
   no automorphism pruning; the canonical form is the lexicographically least adjacency
   matrix among the leaves).

   T_H(4) = 1 + max{ n : some (4,4)-graph on n vertices has no induced copy of H }.
   (Induced-H-freeness is hereditary, so the set of such n is an initial segment.)

   Usage:
     gen44 gen [maxn]          generate levels 1..maxn (default 17), print counts, set
                               fingerprints, the table for 6- and 7-vertex types, and witnesses;
                               if the environment variable GEN44_DUMP names a file, every
                               generated graph (all orders) is also written there in graph6
     gen44 cg6 < file.g6       print the canonical form (graph6) of every input graph
     gen44 types < file.g6     list the 6- and 7-vertex types induced by every input graph
     gen44 canon < file.g6     canonise every graph6 line, check it is a (4,4)-graph, and print
                               per-order counts and set fingerprints (to compare with "gen")
   Type codes: the bits of H are read in the order 01,02,..,0(k-1),12,..; the code of a type is
   the least such integer over all k! labellings (6 vertices: 4 hex digits; 7 vertices: 6).   */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXN 20
typedef uint32_t set;
static inline int pc(set x) { return __builtin_popcount(x); }
static inline int ctz(set x) { return __builtin_ctz(x); }

/* ------------------------------------------------------------------ canonical form */
static int CN; static const set *CA;
static set bestrow[MAXN]; static int havebest;

static void refine(set *cells, int *nc, set *q, int nq) {
  int qh = 0;
  while (qh < nq) {
    set W = q[qh++];
    for (int c = 0; c < *nc; c++) {
      set C = cells[c];
      if (pc(C) == 1) continue;
      int cnt[32], mn = 99, mx = -1; set T = C;
      while (T) { int v = ctz(T); T &= T - 1; int k = pc(CA[v] & W); cnt[v] = k; if (k < mn) mn = k; if (k > mx) mx = k; }
      if (mn == mx) continue;
      set frag[MAXN]; int nf = 0;
      for (int k = mn; k <= mx; k++) {
        set F = 0; T = C;
        while (T) { int v = ctz(T); T &= T - 1; if (cnt[v] == k) F |= 1u << v; }
        if (F) frag[nf++] = F;
      }
      memmove(&cells[c + nf], &cells[c + 1], (size_t)(*nc - c - 1) * sizeof(set));
      for (int i = 0; i < nf; i++) cells[c + i] = frag[i];
      *nc += nf - 1;
      int found = -1;
      for (int i = qh; i < nq; i++) if (q[i] == C) { found = i; break; }
      if (found >= 0) { q[found] = frag[0]; for (int i = 1; i < nf; i++) q[nq++] = frag[i]; }
      else for (int i = 0; i < nf; i++) q[nq++] = frag[i];
      c += nf - 1;
    }
  }
}

static void search(const set *cells0, int nc, const set *q0, int nq) {
  set cl[MAXN], qq[256];
  memcpy(cl, cells0, (size_t)nc * sizeof(set));
  memcpy(qq, q0, (size_t)nq * sizeof(set));
  refine(cl, &nc, qq, nq);
  if (nc == CN) {
    int lab[MAXN], inv[32]; set row[MAXN];
    for (int i = 0; i < CN; i++) { lab[i] = ctz(cl[i]); inv[lab[i]] = i; }
    for (int i = 0; i < CN; i++) {
      set r = 0, T = CA[lab[i]];
      while (T) { int v = ctz(T); T &= T - 1; r |= 1u << inv[v]; }
      row[i] = r;
    }
    if (!havebest) { memcpy(bestrow, row, sizeof(set) * CN); havebest = 1; return; }
    for (int i = 0; i < CN; i++)
      if (row[i] != bestrow[i]) { if (row[i] < bestrow[i]) memcpy(bestrow, row, sizeof(set) * CN); return; }
    return;
  }
  int t = 0; while (pc(cl[t]) == 1) t++;
  set C = cl[t], T = C;
  while (T) {
    int v = ctz(T); T &= T - 1;
    set c2[MAXN];
    memcpy(c2, cl, (size_t)t * sizeof(set));
    c2[t] = 1u << v; c2[t + 1] = C & ~(1u << v);
    memcpy(&c2[t + 2], &cl[t + 1], (size_t)(nc - t - 1) * sizeof(set));
    set q2[1] = { 1u << v };
    search(c2, nc + 1, q2, 1);
  }
}

static void canon(int n, const set *adj, set *out) {
  CN = n; CA = adj; havebest = 0;
  set all = (1u << n) - 1, cells[1] = { all }, q[1] = { all };
  search(cells, 1, q, 1);
  memcpy(out, bestrow, sizeof(set) * n);
}

/* ------------------------------------------------------------------ keys and hash sets */
typedef struct { uint64_t w[3]; } key_t;
static key_t pack(int n, const set *row) {
  key_t k = { { 0, 0, 0 } }; int b = 0;
  for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++, b++)
    if (row[i] >> j & 1) k.w[b >> 6] |= 1ull << (b & 63);
  k.w[2] |= 1ull << 63;                       /* occupancy marker (at most 136 bits used) */
  return k;
}
static void unpack(int n, key_t k, set *row) {
  int b = 0; memset(row, 0, sizeof(set) * n);
  for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++, b++)
    if (k.w[b >> 6] >> (b & 63) & 1) { row[i] |= 1u << j; row[j] |= 1u << i; }
}
static inline uint64_t mix(uint64_t x) {
  x += 0x9e3779b97f4a7c15ull; x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ull;
  x = (x ^ (x >> 27)) * 0x94d049bb133111ebull; return x ^ (x >> 31);
}
static inline uint64_t khash(key_t k) { return mix(k.w[0] ^ mix(k.w[1] ^ mix(k.w[2]))); }

typedef struct { key_t *t; size_t cap, cnt; } hset;
static void hs_init(hset *h, size_t cap) { h->cap = cap; h->cnt = 0; h->t = calloc(cap, sizeof(key_t)); if (!h->t) { perror("calloc"); exit(1); } }
static int hs_add(hset *h, key_t k);
static void hs_grow(hset *h) {
  hset g; hs_init(&g, h->cap * 2);
  for (size_t i = 0; i < h->cap; i++) if (h->t[i].w[2]) hs_add(&g, h->t[i]);
  free(h->t); *h = g;
}
static int hs_add(hset *h, key_t k) {
  if (2 * (h->cnt + 1) > h->cap) hs_grow(h);
  size_t m = h->cap - 1, i = khash(k) & m;
  while (h->t[i].w[2]) {
    if (!memcmp(&h->t[i], &k, sizeof k)) return 0;
    i = (i + 1) & m;
  }
  h->t[i] = k; h->cnt++; return 1;
}

/* order-independent fingerprint of a set of canonical graphs */
typedef struct { uint64_t cnt, sum, xr; } fp_t;
static void fp_add(fp_t *f, int n, key_t k) { uint64_t h = khash(k) ^ mix((uint64_t)n); f->cnt++; f->sum += h; f->xr ^= mix(h + 12345); }

/* ------------------------------------------------------------------ types of 6- and 7-vertex graphs */
static int pidx6[6][6], pidx7[7][7];
static int16_t *typ6, *typ7; static int ntyp6, ntyp7; static int code6[200], code7[1100];
static int permlist[5040][7]; static int nperm;
static void genperm(int *a, int k, int K) {
  if (k == K) { memcpy(permlist[nperm++], a, sizeof(int) * K); return; }
  for (int i = k; i < K; i++) { int t = a[k]; a[k] = a[i]; a[i] = t; genperm(a, k + 1, K); t = a[k]; a[k] = a[i]; a[i] = t; }
}
static void build_types(int K, int pidx[][K], int16_t **typ, int *ntyp, int *code) {
  int P = K * (K - 1) / 2, k = 0;
  for (int i = 0; i < K; i++) for (int j = i + 1; j < K; j++) { pidx[i][j] = pidx[j][i] = k++; }
  int a[7] = { 0, 1, 2, 3, 4, 5, 6 }; nperm = 0; genperm(a, 0, K);
  /* pair map for every permutation */
  int (*pm)[21] = malloc(sizeof(int[21]) * nperm);
  for (int p = 0; p < nperm; p++)
    for (int i = 0; i < K; i++) for (int j = i + 1; j < K; j++)
      pm[p][pidx[i][j]] = pidx[permlist[p][i]][permlist[p][j]];
  *typ = malloc(sizeof(int16_t) << P); memset(*typ, -1, sizeof(int16_t) << P);
  *ntyp = 0;
  for (int m = 0; m < (1 << P); m++) {          /* m ascending: the first mask of an orbit is its least */
    if ((*typ)[m] >= 0) continue;
    int t = (*ntyp)++; code[t] = m;
    for (int p = 0; p < nperm; p++) {
      int m2 = 0;
      for (int b = 0; b < P; b++) if (m >> b & 1) m2 |= 1 << pm[p][b];
      (*typ)[m2] = (int16_t)t;
    }
  }
  free(pm);
}

/* presence bitsets of the types induced by an n-vertex graph */
static void present6(int n, const set *adj, uint64_t *pres) {
  memset(pres, 0, 8 * 3);
  int v[6];
  for (v[0] = 0; v[0] < n; v[0]++) for (v[1] = v[0] + 1; v[1] < n; v[1]++) {
    int m1 = (adj[v[0]] >> v[1] & 1) << pidx6[0][1];
    for (v[2] = v[1] + 1; v[2] < n; v[2]++) {
      int m2 = m1; for (int i = 0; i < 2; i++) m2 |= (adj[v[i]] >> v[2] & 1) << pidx6[i][2];
      for (v[3] = v[2] + 1; v[3] < n; v[3]++) {
        int m3 = m2; for (int i = 0; i < 3; i++) m3 |= (adj[v[i]] >> v[3] & 1) << pidx6[i][3];
        for (v[4] = v[3] + 1; v[4] < n; v[4]++) {
          int m4 = m3; for (int i = 0; i < 4; i++) m4 |= (adj[v[i]] >> v[4] & 1) << pidx6[i][4];
          for (v[5] = v[4] + 1; v[5] < n; v[5]++) {
            int m5 = m4; for (int i = 0; i < 5; i++) m5 |= (adj[v[i]] >> v[5] & 1) << pidx6[i][5];
            int t = typ6[m5]; pres[t >> 6] |= 1ull << (t & 63);
          } } } } }
}
static void present7(int n, const set *adj, uint64_t *pres) {
  memset(pres, 0, 8 * 17);
  int v[7];
  for (v[0] = 0; v[0] < n; v[0]++) for (v[1] = v[0] + 1; v[1] < n; v[1]++) {
    int m1 = (adj[v[0]] >> v[1] & 1) << pidx7[0][1];
    for (v[2] = v[1] + 1; v[2] < n; v[2]++) {
      int m2 = m1; for (int i = 0; i < 2; i++) m2 |= (adj[v[i]] >> v[2] & 1) << pidx7[i][2];
      for (v[3] = v[2] + 1; v[3] < n; v[3]++) {
        int m3 = m2; for (int i = 0; i < 3; i++) m3 |= (adj[v[i]] >> v[3] & 1) << pidx7[i][3];
        for (v[4] = v[3] + 1; v[4] < n; v[4]++) {
          int m4 = m3; for (int i = 0; i < 4; i++) m4 |= (adj[v[i]] >> v[4] & 1) << pidx7[i][4];
          for (v[5] = v[4] + 1; v[5] < n; v[5]++) {
            int m5 = m4; for (int i = 0; i < 5; i++) m5 |= (adj[v[i]] >> v[5] & 1) << pidx7[i][5];
            for (v[6] = v[5] + 1; v[6] < n; v[6]++) {
              int m6 = m5; for (int i = 0; i < 6; i++) m6 |= (adj[v[i]] >> v[6] & 1) << pidx7[i][6];
              int t = typ7[m6]; pres[t >> 6] |= 1ull << (t & 63);
            } } } } } }
}

/* ------------------------------------------------------------------ graph6 */
static void to_g6(int n, const set *adj, char *s) {
  int p = 0, b = 0, c = 0; s[p++] = (char)(63 + n);
  for (int j = 1; j < n; j++) for (int i = 0; i < j; i++) {
    c = (c << 1) | (int)(adj[i] >> j & 1);
    if (++b == 6) { s[p++] = (char)(63 + c); b = 0; c = 0; }
  }
  if (b) { c <<= (6 - b); s[p++] = (char)(63 + c); }
  s[p] = 0;
}
static int from_g6(const char *s, set *adj) {
  int n = s[0] - 63, b = 0; memset(adj, 0, sizeof(set) * MAXN);
  if (n < 1 || n > 17) return -1;
  for (int j = 1; j < n; j++) for (int i = 0; i < j; i++, b++) {
    int c = s[1 + b / 6] - 63;
    if (c >> (5 - b % 6) & 1) { adj[i] |= 1u << j; adj[j] |= 1u << i; }
  }
  return n;
}
static int is44(int n, const set *adj) {
  for (int a = 0; a < n; a++) for (int b = a + 1; b < n; b++) for (int c = b + 1; c < n; c++) {
    set ab = 1u << a | 1u << b | 1u << c; (void)ab;
    int eab = adj[a] >> b & 1, eac = adj[a] >> c & 1, ebc = adj[b] >> c & 1;
    set hi = ~((2u << c) - 1) & ((1u << n) - 1);
    if (eab && eac && ebc && (adj[a] & adj[b] & adj[c] & hi)) return 0;
    if (!eab && !eac && !ebc && (~adj[a] & ~adj[b] & ~adj[c] & hi)) return 0;
  }
  return 1;
}

/* ------------------------------------------------------------------ generation */
static int GN; static const set *GA; static hset *NEXT;
static long long nemit;
static void emit(set N) {
  set a2[MAXN], c[MAXN];
  for (int i = 0; i < GN; i++) a2[i] = GA[i] | ((N >> i & 1u) << GN);
  a2[GN] = N;
  canon(GN + 1, a2, c);
  hs_add(NEXT, pack(GN + 1, c));
  nemit++;
}
static void ext(int u, set N, set M) {
  if (u == GN) { emit(N); return; }
  set b = 1u << u, X = N & GA[u], Y = M & ~GA[u], T; int ok = 1;
  for (T = X; T; T &= T - 1) { int a = ctz(T); if (GA[a] & X) { ok = 0; break; } }
  if (ok) ext(u + 1, N | b, M);
  ok = 1;
  for (T = Y; T; T &= T - 1) { int a = ctz(T); if (Y & ~GA[a] & ~(1u << a)) { ok = 0; break; } }
  if (ok) ext(u + 1, N, M | b);
}

static int keycmp(const void *x, const void *y) { return memcmp(x, y, sizeof(key_t)); }

int main(int argc, char **argv) {
  if (argc < 2) { fprintf(stderr, "usage: gen44 gen [maxn] | gen44 canon < file.g6\n"); return 2; }
  if (!strcmp(argv[1], "cg6")) {               /* canonical graph6 of every input line */
    char line[256], g6[64]; set adj[MAXN], c[MAXN];
    while (fgets(line, sizeof line, stdin)) {
      if (line[0] == '>' || line[0] == '\n') continue;
      int n = from_g6(line, adj); if (n < 0) { printf("?\n"); continue; }
      canon(n, adj, c); to_g6(n, c, g6); printf("%s\n", g6);
    }
    return 0;
  }
  if (!strcmp(argv[1], "canon")) {
    static fp_t f[MAXN]; char line[256]; set adj[MAXN], c[MAXN]; long bad = 0;
    while (fgets(line, sizeof line, stdin)) {
      if (line[0] == '>' || line[0] == '\n') continue;
      int n = from_g6(line, adj); if (n < 0) { bad++; continue; }
      if (!is44(n, adj)) bad++;
      canon(n, adj, c); fp_add(&f[n], n, pack(n, c));
    }
    for (int n = 1; n < MAXN; n++) if (f[n].cnt)
      printf("n=%d count=%llu fp=%016llx:%016llx\n", n, (unsigned long long)f[n].cnt, (unsigned long long)f[n].sum, (unsigned long long)f[n].xr);
    printf("not_(4,4)_or_unreadable=%ld\n", bad);
    return 0;
  }
  build_types(6, pidx6, &typ6, &ntyp6, code6);
  build_types(7, pidx7, &typ7, &ntyp7, code7);
  if (!strcmp(argv[1], "types")) {             /* 6- and 7-vertex types induced by each input graph */
    char line[256]; set adj[MAXN];
    while (fgets(line, sizeof line, stdin)) {
      if (line[0] == '>' || line[0] == '\n') continue;
      line[strcspn(line, "\n")] = 0;
      int n = from_g6(line, adj); if (n < 7) continue;
      uint64_t p6[3], p7[17]; present6(n, adj, p6); present7(n, adj, p7);
      int c6 = 0, c7 = 0;
      for (int t = 0; t < ntyp6; t++) c6 += p6[t >> 6] >> (t & 63) & 1;
      for (int t = 0; t < ntyp7; t++) c7 += p7[t >> 6] >> (t & 63) & 1;
      printf("G %s six %d", line, c6);
      for (int t = 0; t < ntyp6; t++) if (p6[t >> 6] >> (t & 63) & 1) printf(" %04x", code6[t]);
      printf(" seven %d", c7);
      for (int t = 0; t < ntyp7; t++) if (p7[t >> 6] >> (t & 63) & 1) printf(" %06x", code7[t]);
      printf("\n");
    }
    return 0;
  }
  int maxn = argc > 2 ? atoi(argv[2]) : 17;
  printf("types: 6 vertices %d, 7 vertices %d\n", ntyp6, ntyp7);
  /* omitted-by-some-graph-of-order-n, and witnesses at the largest such order */
  static int last6[200], last7[1100]; static key_t wit6[200], wit7[1100];
  static long long om6[MAXN][200], om7[MAXN][1100];   /* number of H-free (4,4)-graphs per order */
  for (int t = 0; t < ntyp6; t++) last6[t] = 5;
  for (int t = 0; t < ntyp7; t++) last7[t] = 6;
  FILE *dump = NULL;
  if (getenv("GEN44_DUMP")) { dump = fopen(getenv("GEN44_DUMP"), "w"); if (!dump) { perror("GEN44_DUMP"); return 1; } }
  key_t *cur = malloc(sizeof(key_t)); size_t ncur = 1;
  { set r[1] = { 0 }; cur[0] = pack(1, r); }
  for (int n = 1; n <= maxn; n++) {
    /* fingerprint, sanity and types for level n */
    fp_t f = { 0, 0, 0 }; long bad = 0;
    for (size_t i = 0; i < ncur; i++) {
      set adj[MAXN]; unpack(n, cur[i], adj);
      fp_add(&f, n, cur[i]);
      if (!is44(n, adj)) bad++;
      if (dump) { char s6[64]; to_g6(n, adj, s6); fputs(s6, dump); fputc('\n', dump); }
      if (n >= 6) {
        uint64_t pr[3]; present6(n, adj, pr);
        for (int t = 0; t < ntyp6; t++) if (!(pr[t >> 6] >> (t & 63) & 1)) { om6[n][t]++; if (last6[t] < n) { last6[t] = n; wit6[t] = cur[i]; } }
      }
      if (n >= 7) {
        uint64_t pr[17]; present7(n, adj, pr);
        for (int t = 0; t < ntyp7; t++) if (!(pr[t >> 6] >> (t & 63) & 1)) { om7[n][t]++; if (last7[t] < n) { last7[t] = n; wit7[t] = cur[i]; } }
      }
    }
    printf("n=%d count=%zu fp=%016llx:%016llx not44=%ld\n", n, ncur, (unsigned long long)f.sum, (unsigned long long)f.xr, bad);
    fflush(stdout);
    if (n == maxn) break;
    hset nx; hs_init(&nx, 1 << 12); NEXT = &nx; nemit = 0;
    for (size_t i = 0; i < ncur; i++) {
      set adj[MAXN]; unpack(n, cur[i], adj);
      GN = n; GA = adj; ext(0, 0, 0);
    }
    free(cur);
    cur = malloc(sizeof(key_t) * (nx.cnt ? nx.cnt : 1)); ncur = 0;
    for (size_t i = 0; i < nx.cap; i++) if (nx.t[i].w[2]) cur[ncur++] = nx.t[i];
    free(nx.t);
    qsort(cur, ncur, sizeof(key_t), keycmp);
    fprintf(stderr, "level %d -> %d: %lld extensions, %zu classes\n", n, n + 1, nemit, ncur);
  }
  if (dump) fclose(dump);
  /* tables */
  int h6[20] = { 0 }, h7[20] = { 0 };
  for (int t = 0; t < ntyp6; t++) h6[last6[t] + 1]++;
  for (int t = 0; t < ntyp7; t++) h7[last7[t] + 1]++;
  printf("histogram6"); for (int T = 0; T < 20; T++) if (h6[T]) printf(" %d:%d", T, h6[T]); printf("\n");
  printf("histogram7"); for (int T = 0; T < 20; T++) if (h7[T]) printf(" %d:%d", T, h7[T]); printf("\n");
  char g6[64];
  for (int t = 0; t < ntyp6; t++) {
    set adj[MAXN]; int n = last6[t];
    if (n >= 6) { unpack(n, wit6[t], adj); to_g6(n, adj, g6); } else strcpy(g6, "-");
    printf("T6 %04x %d witness %s free_by_order", code6[t], n + 1, g6);
    for (int k = 6; k <= maxn; k++) printf(" %lld", om6[k][t]);
    printf("\n");
  }
  for (int t = 0; t < ntyp7; t++) {
    set adj[MAXN]; int n = last7[t];
    if (n >= 7) { unpack(n, wit7[t], adj); to_g6(n, adj, g6); } else strcpy(g6, "-");
    printf("T7 %06x %d witness %s free_at_last_order %lld\n", code7[t], n + 1, g6, n >= 7 ? om7[n][t] : 0LL);
  }
  return 0;
}
