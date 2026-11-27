// Checker for Sun's conjecture (Kourovka 21.130): rainbow Hamilton cycle in the
// sum-coloured complete graph on A subset of G = Z_m1 x ... x Z_mr, |G| odd, |G| <= 64.
// Every success is certified by an explicit cyclic arrangement that is re-verified
// by an independent routine (verify_cycle). Failure is only declared by an
// unlimited exhaustive DFS.
//
// Modes:
//   sun exh  m1 [m2 ...]               all subsets (0 in A; cyclic: canonical under x->ux+g)
//   sun ksub kmin kmax zp01 m1 [m2..]  all subsets with kmin<=|A|<=kmax containing 0
//                                       (zp01=1: also require 1 in A; valid only for Z_p)
//   sun dsub dmin dmax m1 [m2..]        all A=G\D with 0 in D, dmin<=|D|<=dmax
//   sun rand k count seed m1 [m2..]     random k-subsets containing 0 (k=0: random size 3..N)
//   sun stdin m1 [m2..]                 read hex masks from stdin, one per line
//   sun count m1 [m2..]                 for each subset containing 0 (all of G<=~19)
//                                       count undirected rainbow Ham. cycles; min per k
//   sun one m1 [m2..] < masks           print an arrangement and count per mask
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>
typedef unsigned long long u64;

static int N, R, MOD[8], W[8];
static unsigned char ADD[64][64];
static int NEGE[64];
static int CYCLIC;     // 1 if group is cyclic Z_N (single modulus)

static void setup(int r, int *m) {
  R = r; N = 1;
  for (int i = 0; i < r; i++) { MOD[i] = m[i]; W[i] = N; N *= m[i]; }
  if (N > 63 || (N % 2 == 0 && !getenv("ALLOW_EVEN"))) { fprintf(stderr, "bad N=%d\n", N); exit(1); }
  for (int x = 0; x < N; x++) for (int y = 0; y < N; y++) {
    int z = 0;
    for (int i = 0; i < r; i++) {
      int cx = (x / W[i]) % MOD[i], cy = (y / W[i]) % MOD[i];
      z += ((cx + cy) % MOD[i]) * W[i];
    }
    ADD[x][y] = (unsigned char)z;
  }
  for (int x = 0; x < N; x++) for (int y = 0; y < N; y++) if (ADD[x][y] == 0) NEGE[x] = y;
  CYCLIC = (r == 1);
}

// ---------------- independent certificate verification ----------------
// recompute sums with coordinate arithmetic (not the ADD table)
static int addc(int x, int y) {
  int z = 0;
  for (int i = 0; i < R; i++) z += (((x / W[i]) % MOD[i] + (y / W[i]) % MOD[i]) % MOD[i]) * W[i];
  return z;
}
static int verify_cycle(u64 A, const int *cyc, int n) {
  u64 seenE = 0, seenS = 0;
  for (int i = 0; i < n; i++) {
    int x = cyc[i];
    if (!((A >> x) & 1) || ((seenE >> x) & 1)) return 0;
    seenE |= 1ULL << x;
    int s = addc(cyc[i], cyc[(i + 1) % n]);
    if ((seenS >> s) & 1) return 0;
    seenS |= 1ULL << s;
  }
  return seenE == A;
}

// ---------------- DFS ----------------
typedef struct {
  int n, el[64], path[64], first;
  u64 A, nodes, limit;
  uint32_t rng;
  long long count; // for counting mode
} Ctx;

static inline uint32_t xs(uint32_t *s) { uint32_t x = *s; x ^= x << 13; x ^= x >> 17; x ^= x << 5; return *s = x; }

// returns 1 found, 0 none, -1 limit hit
static int dfs(Ctx *c, int cur, u64 usedE, u64 usedS, int depth) {
  if (++c->nodes > c->limit) return -1;
  if (depth == c->n) {
    int s = ADD[cur][c->first];
    return !((usedS >> s) & 1);
  }
  int hit = 0;
  for (int i = 0; i < c->n; i++) {
    int x = c->el[i];
    if ((usedE >> x) & 1) continue;
    int s = ADD[cur][x];
    if ((usedS >> s) & 1) continue;
    if (depth == c->n - 1) { // last element: check closing sum now
      int t = ADD[x][c->first];
      if (t == s || ((usedS >> t) & 1)) continue;
    }
    c->path[depth] = x;
    int r = dfs(c, x, usedE | (1ULL << x), usedS | (1ULL << s), depth + 1);
    if (r == 1) return 1;
    if (r < 0) hit = 1, c->limit = 0; // propagate
    if (hit) return -1;
  }
  return 0;
}

static void count_dfs(Ctx *c, int cur, u64 usedE, u64 usedS, int depth) {
  if (depth == c->n) { int s = ADD[cur][c->first]; if (!((usedS >> s) & 1)) c->count++; return; }
  for (int i = 0; i < c->n; i++) {
    int x = c->el[i];
    if ((usedE >> x) & 1) continue;
    int s = ADD[cur][x];
    if ((usedS >> s) & 1) continue;
    count_dfs(c, x, usedE | (1ULL << x), usedS | (1ULL << s), depth + 1);
  }
}

// Decide A. Returns 1 if arrangement exists (certified), 0 if none (exhaustive).
// *work = total DFS nodes used.
static u64 FALSE_CERT = 0;
static int check(u64 A, u64 *work, uint32_t seed) {
  Ctx c; c.A = A; c.n = 0; c.rng = seed | 1;
  for (u64 t = A; t; t &= t - 1) c.el[c.n++] = __builtin_ctzll(t);
  *work = 0;
  if (c.n < 3) return 1;
  u64 lim = 64;
  for (int attempt = 0; attempt < 48; attempt++) {
    if (attempt > 0) { // random order, random start
      for (int i = c.n - 1; i > 0; i--) { int j = xs(&c.rng) % (i + 1); int t = c.el[i]; c.el[i] = c.el[j]; c.el[j] = t; }
    }
    c.first = c.el[0]; c.path[0] = c.first; c.nodes = 0; c.limit = lim;
    int r = dfs(&c, c.first, 1ULL << c.first, 0, 1);
    *work += c.nodes > lim ? lim : c.nodes;
    if (r == 1) {
      if (!verify_cycle(A, c.path, c.n)) { __atomic_add_fetch(&FALSE_CERT, 1, __ATOMIC_RELAXED); fprintf(stderr, "CERT FAIL\n"); }
      return 1;
    }
    if (r == 0) return 0; // exhaustive search under this order finished without limit
    lim = lim * 3 / 2;
  }
  // exact unlimited search
  c.first = c.el[0]; c.path[0] = c.first; c.nodes = 0; c.limit = ~0ULL;
  int r = dfs(&c, c.first, 1ULL << c.first, 0, 1);
  *work += c.nodes;
  if (r == 1 && !verify_cycle(A, c.path, c.n)) { __atomic_add_fetch(&FALSE_CERT, 1, __ATOMIC_RELAXED); fprintf(stderr, "CERT FAIL\n"); }
  return r;
}

// ---------------- symmetry (cyclic groups) ----------------
static int NU; static int UNITS[64];
static u64 *MT; // MT[(u*8 + byte)*256 + val] image of byte under multiplication by UNITS[u]
static u64 FULL;
static inline u64 rotdown(u64 m, int a) { // translate by -a in Z_N
  if (!a) return m;
  return ((m >> a) | (m << (N - a))) & FULL;
}
static void setup_sym(void) {
  FULL = (N == 64) ? ~0ULL : ((1ULL << N) - 1);
  NU = 0;
  for (int u = 1; u < N; u++) { int a = u, b = N; while (b) { int t = a % b; a = b; b = t; } if (a == 1) UNITS[NU++] = u; }
  MT = calloc((size_t)NU * 8 * 256, sizeof(u64));
  for (int ui = 0; ui < NU; ui++) for (int by = 0; by < 8; by++) for (int v = 0; v < 256; v++) {
    u64 img = 0;
    for (int b = 0; b < 8; b++) if ((v >> b) & 1) { int x = by * 8 + b; if (x < N) img |= 1ULL << ((long long)UNITS[ui] * x % N); }
    MT[((size_t)ui * 8 + by) * 256 + v] = img;
  }
}
static inline u64 mulmask(int ui, u64 m) {
  const u64 *T = MT + (size_t)ui * 8 * 256;
  u64 r = 0;
  for (int by = 0; by < 8 && (m >> (8 * by)); by++) r |= T[by * 256 + ((m >> (8 * by)) & 255)];
  return r;
}
// is m (which contains 0) minimal over its rotations that bring an element to 0?
// ref has max element M; a rotation bringing a to 0 has max element N - (gap before a), so
// only elements a whose preceding cyclic gap is >= g = N-M can give a value <= ref.
static inline u64 rotup(u64 m, int j) { return ((m << j) | (m >> (N - j))) & FULL; }
static inline int rot_min(u64 m, u64 ref, int g) { // returns 0 if some rotation of m is < ref
  u64 cover = 0;
  for (int j = 1; j < g; j++) cover |= rotup(m, j);
  for (u64 t = m & ~cover; t; t &= t - 1) { int a = __builtin_ctzll(t); if (rotdown(m, a) < ref) return 0; }
  return 1;
}
// canonical under affine group x -> u x + g: m minimal integer in its orbit
static inline int canon_aff(u64 m) {
  int g = N - (63 - __builtin_clzll(m));
  if (!rot_min(m, m, g)) return 0;
  for (int ui = 1; ui < NU; ui++) { u64 im = mulmask(ui, m); if (!rot_min(im, m, g)) return 0; }
  return 1;
}


// ---- generic symmetry (any G): automorphisms x canonical translations, via byte tables
static int NAUT; static u64 *AT; static u64 *TT; // AT[(aut*8+byte)*256+v], TT[(a*8+byte)*256+v] = image of byte under x -> x - a
static int ordr(int x) { int k = 1, y = x; while (y) { y = ADD[y][x]; k++; } return k; }
static void build_tab(u64 *T, const int *perm) {
  for (int by = 0; by < 8; by++) for (int v = 0; v < 256; v++) {
    u64 img = 0;
    for (int b = 0; b < 8; b++) if ((v >> b) & 1) { int x = by * 8 + b; if (x < N) img |= 1ULL << perm[x]; }
    T[by * 256 + v] = img;
  }
}
static inline u64 apply_tab(const u64 *T, u64 m) {
  u64 r = 0;
  for (int by = 0; by < 8 && (m >> (8 * by)); by++) r |= T[by * 256 + ((m >> (8 * by)) & 255)];
  return r;
}
static void setup_gen(void) {
  // automorphisms: images x_i of generators e_i (index W[i]) with ord(x_i) | MOD[i], bijective
  int cand[8][64], nc[8];
  for (int i = 0; i < R; i++) { nc[i] = 0; for (int x = 0; x < N; x++) if (MOD[i] % ordr(x) == 0) cand[i][nc[i]++] = x; }
  int idx[8] = {0}; size_t cap = 64; NAUT = 0; AT = malloc(cap * 8 * 256 * sizeof(u64));
  while (1) {
    int perm[64]; u64 seen = 0; int ok = 1;
    for (int x = 0; x < N && ok; x++) {
      int y = 0;
      for (int i = 0; i < R; i++) { int c = (x / W[i]) % MOD[i]; for (int t = 0; t < c; t++) y = ADD[y][cand[i][idx[i]]]; }
      if ((seen >> y) & 1) ok = 0; seen |= 1ULL << y; perm[x] = y;
    }
    if (ok) {
      if ((size_t)NAUT == cap) { cap *= 2; AT = realloc(AT, cap * 8 * 256 * sizeof(u64)); }
      build_tab(AT + (size_t)NAUT * 2048, perm); NAUT++;
    }
    int i = 0; while (i < R && ++idx[i] == nc[i]) idx[i++] = 0;
    if (i == R) break;
  }
  TT = malloc((size_t)N * 2048 * sizeof(u64));
  for (int a = 0; a < N; a++) { int perm[64]; for (int x = 0; x < N; x++) perm[x] = ADD[x][NEGE[a]]; build_tab(TT + (size_t)a * 2048, perm); }
  fprintf(stderr, "|Aut(G)| = %d\n", NAUT);
}
// m contains 0; canonical iff m = min over sigma in Aut, a in sigma(m) of sigma(m) - a
static int canon_gen(u64 m) {
  for (int s = 0; s < NAUT; s++) {
    u64 im = apply_tab(AT + (size_t)s * 2048, m);
    for (u64 t = im; t; t &= t - 1) { int a = __builtin_ctzll(t); if (apply_tab(TT + (size_t)a * 2048, im) < m) return 0; }
  }
  return 1;
}
static int USEGEN = 0;
static inline int canon_any(u64 m) { return CYCLIC ? canon_aff(m) : (USEGEN ? canon_gen(m) : 1); }


// ---- fast cyclic DFS: candidates as bitmask; x forbidden iff cur + x in usedS iff x in usedS - cur
static int dfs_cyc(Ctx *c, int cur, u64 usedE, u64 usedS, int depth) {
  if (++c->nodes > c->limit) return -1;
  u64 cand = c->A & ~usedE & ~rotdown(usedS, cur);
  if (depth == c->n - 1) {
    for (; cand; cand &= cand - 1) {
      int x = __builtin_ctzll(cand); int s = ADD[cur][x], t = ADD[x][c->first];
      if (t == s || ((usedS >> t) & 1)) continue;
      c->path[depth] = x; return 1;
    }
    return 0;
  }
  for (; cand; cand &= cand - 1) {
    int x = __builtin_ctzll(cand);
    c->path[depth] = x;
    int r = dfs_cyc(c, x, usedE | (1ULL << x), usedS | (1ULL << ADD[cur][x]), depth + 1);
    if (r) return r;
  }
  return 0;
}
// random affine relabelling x -> u x + g per attempt (a symmetry of the problem)
static int check_cyc(u64 A, u64 *work, uint32_t seed) {
  Ctx c; c.n = __builtin_popcountll(A); c.rng = seed | 1;
  *work = 0;
  if (c.n < 3) return 1;
  u64 lim = 64;
  for (int attempt = 0; attempt < 14; attempt++) { // fast phase (~16k nodes), then random-order check()
    int ui = 0, g = 0;
    if (attempt > 0) { ui = xs(&c.rng) % NU; g = xs(&c.rng) % N; }
    u64 Ap = mulmask(ui, A); Ap = g ? rotup(Ap, g) : Ap;
    c.A = Ap; c.first = __builtin_ctzll(Ap); c.path[0] = c.first; c.nodes = 0;
    c.limit = lim;
    int r = dfs_cyc(&c, c.first, 1ULL << c.first, 0, 1);
    *work += c.nodes > c.limit ? c.limit : c.nodes;
    if (r == 1) {
      // map back: x = u^{-1} (x' - g)
      int u = UNITS[ui], uinv = 1; while ((long long)uinv * u % N != 1) uinv++;
      int orig[64];
      for (int i = 0; i < c.n; i++) orig[i] = (int)((long long)uinv * ((c.path[i] - g + N) % N) % N);
      if (!verify_cycle(A, orig, c.n)) { __atomic_add_fetch(&FALSE_CERT, 1, __ATOMIC_RELAXED); fprintf(stderr, "CERT FAIL\n"); }
      return 1;
    }
    if (r == 0) return 0; // complete search (no limit hit) found nothing
    lim = lim * 3 / 2;
  }
  u64 w2; int r2 = check(A, &w2, c.rng);
  *work += w2;
  return r2;
}
static int SLOW = 0;
static int check_any(u64 A, u64 *work, uint32_t seed) { return (CYCLIC && !SLOW) ? check_cyc(A, work, seed) : check(A, work, seed); }

// ---------------- statistics ----------------
typedef struct { u64 cnt, fail, work, maxwork, argmax, exactruns; } Stat;
static Stat ST[65];
static void stat_add(Stat *loc, int k, u64 work, int ok, u64 A) {
  loc[k].cnt++; loc[k].work += work;
  if (work > loc[k].maxwork) { loc[k].maxwork = work; loc[k].argmax = A; }
  if (!ok) loc[k].fail++;
}
static void merge(Stat *loc) {
  #pragma omp critical
  for (int k = 0; k <= 64; k++) {
    ST[k].cnt += loc[k].cnt; ST[k].fail += loc[k].fail; ST[k].work += loc[k].work;
    if (loc[k].maxwork > ST[k].maxwork) { ST[k].maxwork = loc[k].maxwork; ST[k].argmax = loc[k].argmax; }
  }
}
static void report_fail(u64 A) {
  #pragma omp critical
  { printf("FAILURE mask=%llx elems:", A); for (u64 t = A; t; t &= t - 1) printf(" %d", __builtin_ctzll(t)); printf("\n"); fflush(stdout); }
}
static void print_stats(const char *tag) {
  u64 tot = 0, fails = 0;
  printf("# %s  k  count  fails  avg_nodes  max_nodes  argmax_elems\n", tag);
  for (int k = 0; k <= 64; k++) if (ST[k].cnt) {
    tot += ST[k].cnt; fails += ST[k].fail;
    printf("%s k=%d cnt=%llu fail=%llu avg=%.2f max=%llu arg=", tag, k, ST[k].cnt, ST[k].fail, (double)ST[k].work / ST[k].cnt, ST[k].maxwork);
    for (u64 t = ST[k].argmax; t; t &= t - 1) printf("%d,", __builtin_ctzll(t));
    printf("\n");
  }
  printf("%s TOTAL checked=%llu failures=%llu false_cert=%llu\n", tag, tot, fails, FALSE_CERT);
}

// ---------------- modes ----------------
static void mode_exh(void) {
  // masks with bit 0 set; free bits 1..N-1. Parallel over top 'hb' bits.
  int fb = N - 1;
  int hb = fb > 16 ? 16 : fb;
  int lb = fb - hb;
  long long chunks = 1LL << hb;
  #pragma omp parallel
  {
    Stat loc[65]; memset(loc, 0, sizeof loc);
    uint32_t seed = 12345 + 777 * omp_get_thread_num();
    #pragma omp for schedule(dynamic, 1)
    for (long long hi = 0; hi < chunks; hi++) {
      for (u64 lo = 0; lo < (1ULL << lb); lo++) {
        u64 m = 1ULL | (lo << 1) | ((u64)hi << (1 + lb));
        if (CYCLIC && !canon_aff(m)) continue;
        int k = __builtin_popcountll(m);
        if (k < 3) continue;
        u64 w; int ok = check_any(m, &w, seed += 0x9e37);
        stat_add(loc, k, w, ok, m);
        if (!ok) report_fail(m);
      }
    }
    merge(loc);
  }
}


// ---- exh2: cyclic Z_N only. Orbit representative m (min integer, contains 0) must have
// its max element M with N-M >= every other cyclic gap (else rotating to start after the
// larger gap gives a smaller max element, hence a smaller integer). We enumerate
// 0=e0<e1<...<e_{k-1}=M with all consecutive gaps <= g=N-M, then apply canon_aff.
typedef struct { Stat *loc; uint32_t seed; } GenCtx;
static void gen_rec(GenCtx *gc, u64 m, int x, int M, int g) {
  int hi = x + g < M ? x + g : M;
  for (int y = x + 1; y <= hi; y++) {
    u64 mm = m | (1ULL << y);
    if (y == M) {
      if (canon_aff(mm)) {
        int k = __builtin_popcountll(mm);
        if (k >= 3) { u64 w; int ok = check_any(mm, &w, gc->seed += 0x9e37); stat_add(gc->loc, k, w, ok, mm); if (!ok) report_fail(mm); }
      }
    } else gen_rec(gc, mm, y, M, g);
  }
}
static void mode_exh2(void) {
  // build task list: (M, prefix up to depth D)
  typedef struct { u64 m; int x, M; } Task;
  size_t cap = 1 << 16, nt = 0; Task *T = malloc(cap * sizeof(Task));
  for (int M = 2; M < N; M++) {
    int g = N - M;
    // expand prefixes of length up to 3 chosen elements (or until M reached)
    Task st[4096]; int sp = 0; st[sp++] = (Task){1ULL, 0, M};
    while (sp) {
      Task t = st[--sp];
      int depth = __builtin_popcountll(t.m);
      if (depth >= 4 || t.x == M) { if (nt == cap) { cap *= 2; T = realloc(T, cap * sizeof(Task)); } T[nt++] = t; continue; }
      int hi = t.x + g < M ? t.x + g : M;
      for (int y = t.x + 1; y <= hi; y++) st[sp++] = (Task){t.m | (1ULL << y), y, M};
    }
  }
  #pragma omp parallel
  {
    Stat loc[65]; memset(loc, 0, sizeof loc);
    GenCtx gc = { loc, 31337u + 7919u * omp_get_thread_num() };
    #pragma omp for schedule(dynamic, 1)
    for (size_t i = 0; i < nt; i++) {
      Task t = T[i];
      if (t.x == t.M) {
        if (canon_aff(t.m)) { int k = __builtin_popcountll(t.m); if (k >= 3) { u64 w; int ok = check_any(t.m, &w, gc.seed += 0x9e37); stat_add(loc, k, w, ok, t.m); if (!ok) report_fail(t.m); } }
      } else gen_rec(&gc, t.m, t.x, t.M, N - t.M);
    }
    merge(loc);
  }
}

// enumerate k-subsets of positions [lo..N-1] of size r via Gosper, OR'ed with base
static void mode_ksub(int kmin, int kmax, int zp01) {
  u64 base = zp01 ? 3ULL : 1ULL;
  int fixed = zp01 ? 2 : 1, off = fixed;
  int avail = N - off;
  for (int k = kmin; k <= kmax; k++) {
    int r = k - fixed; if (r < 0 || r > avail) continue;
    // parallel: split by the lowest chosen element? Use Gosper with stride partition by index.
    // Partition by position of the highest set bit h (r-1 <= h < avail).
    if (r == 0) { u64 w; int ok = check_any(base, &w, 1); stat_add(ST, k, w, ok, base); if (!ok) report_fail(base); continue; }
    #pragma omp parallel
    {
      Stat loc[65]; memset(loc, 0, sizeof loc);
      uint32_t seed = 999 + 31 * omp_get_thread_num();
      #pragma omp for schedule(dynamic, 1)
      for (int h = avail - 1; h >= r - 1; h--) {
        // choose r-1 bits among [0,h) plus bit h
        int rr = r - 1;
        u64 top = 1ULL << h;
        u64 s = rr ? ((1ULL << rr) - 1) : 0;
        while (1) {
          u64 m = base | ((s | top) << off);
          if (zp01 || canon_any(m)) {
            u64 w; int ok = check_any(m, &w, seed += 0x9e37);
            stat_add(loc, k, w, ok, m);
            if (!ok) report_fail(m);
          }
          if (rr == 0) break;
          u64 c = s & -s, rp = s + c;
          s = (((rp ^ s) >> 2) / c) | rp;
          if (s >= top) break;
        }
      }
      merge(loc);
    }
  }
}

// A = G \ D, 0 in D, |D| in [dmin,dmax]
static void mode_dsub(int dmin, int dmax) {
  for (int d = dmin; d <= dmax; d++) {
    int r = d - 1, avail = N - 1;
    #pragma omp parallel
    {
      Stat loc[65]; memset(loc, 0, sizeof loc);
      uint32_t seed = 4242 + 31 * omp_get_thread_num();
      #pragma omp for schedule(dynamic, 1)
      for (int h = avail - 1; h >= (r ? r - 1 : avail - 1); h--) {
        int rr = r ? r - 1 : 0;
        u64 top = r ? (1ULL << h) : 0;
        u64 s = rr ? ((1ULL << rr) - 1) : 0;
        while (1) {
          u64 D = 1ULL | ((s | top) << 1);
          u64 A = FULL & ~D;
          if (canon_any(D)) {
            int k = __builtin_popcountll(A);
            if (k >= 3) { u64 w; int ok = check_any(A, &w, seed += 0x9e37); stat_add(loc, k, w, ok, A); if (!ok) report_fail(A); }
          }
          if (rr == 0) break;
          u64 c = s & -s, rp = s + c;
          s = (((rp ^ s) >> 2) / c) | rp;
          if (s >= top) break;
        }
      }
      merge(loc);
    }
  }
}

static void mode_rand(int k, long long count, uint64_t seed0) {
  #pragma omp parallel
  {
    Stat loc[65]; memset(loc, 0, sizeof loc);
    uint64_t s = seed0 * 0x9E3779B97F4A7C15ULL + omp_get_thread_num() * 0xBF58476D1CE4E5B9ULL + 1;
    #pragma omp for schedule(static)
    for (long long it = 0; it < count; it++) {
      s ^= s << 13; s ^= s >> 7; s ^= s << 17;
      int kk = k ? k : 3 + (int)(s % (N - 2));
      // random kk-subset containing 0: partial Fisher-Yates over 1..N-1
      int arr[64]; for (int i = 0; i < N - 1; i++) arr[i] = i + 1;
      u64 m = 1;
      for (int i = 0; i < kk - 1; i++) {
        s ^= s << 13; s ^= s >> 7; s ^= s << 17;
        int j = i + (int)(s % (N - 1 - i));
        int t = arr[i]; arr[i] = arr[j]; arr[j] = t; m |= 1ULL << arr[i];
      }
      u64 w; int ok = check_any(m, &w, (uint32_t)s);
      stat_add(loc, kk, w, ok, m);
      if (!ok) report_fail(m);
    }
    merge(loc);
  }
}

static void mode_stdin(void) {
  size_t cap = 1 << 20, n = 0; u64 *ms = malloc(cap * sizeof(u64));
  char line[256];
  while (fgets(line, sizeof line, stdin)) { if (n == cap) { cap *= 2; ms = realloc(ms, cap * sizeof(u64)); } ms[n++] = strtoull(line, 0, 16); }
  #pragma omp parallel
  {
    Stat loc[65]; memset(loc, 0, sizeof loc);
    uint32_t seed = 77 + 31 * omp_get_thread_num();
    #pragma omp for schedule(dynamic, 64)
    for (size_t i = 0; i < n; i++) {
      u64 m = ms[i]; int k = __builtin_popcountll(m); if (k < 3) continue;
      u64 w; int ok = check_any(m, &w, seed += 0x9e37); stat_add(loc, k, w, ok, m); if (!ok) report_fail(m);
    }
    merge(loc);
  }
}

// counting: for every subset containing 0, number of undirected rainbow Ham cycles
static int KMAXC = 64;
static void mode_count(void) {
  if (getenv("KMAX")) KMAXC = atoi(getenv("KMAX"));
  long long mincnt[65]; u64 argmin[65]; double sumcnt[65]; u64 num[65];
  for (int k = 0; k <= 64; k++) { mincnt[k] = -1; sumcnt[k] = 0; num[k] = 0; argmin[k] = 0; }
  u64 lim = 1ULL << (N - 1);
  #pragma omp parallel
  {
    long long lmin[65]; u64 larg[65]; double lsum[65]; u64 lnum[65];
    for (int k = 0; k <= 64; k++) { lmin[k] = -1; lsum[k] = 0; lnum[k] = 0; larg[k] = 0; }
    #pragma omp for schedule(dynamic, 256)
    for (long long x = 0; x < (long long)lim; x++) {
      u64 m = 1ULL | ((u64)x << 1);
      if (CYCLIC && !canon_aff(m)) continue;
      Ctx c; c.n = 0; c.A = m; c.count = 0;
      for (u64 t = m; t; t &= t - 1) c.el[c.n++] = __builtin_ctzll(t);
      if (c.n < 3 || c.n > KMAXC) continue;
      c.first = c.el[0];
      count_dfs(&c, c.first, 1ULL << c.first, 0, 1);
      long long cyc = c.count / 2;
      int k = c.n;
      lnum[k]++; lsum[k] += cyc;
      if (lmin[k] < 0 || cyc < lmin[k]) { lmin[k] = cyc; larg[k] = m; }
    }
    #pragma omp critical
    for (int k = 0; k <= 64; k++) if (lnum[k]) {
      num[k] += lnum[k]; sumcnt[k] += lsum[k];
      if (mincnt[k] < 0 || lmin[k] < mincnt[k]) { mincnt[k] = lmin[k]; argmin[k] = larg[k]; }
    }
  }
  for (int k = 3; k <= N; k++) if (num[k]) {
    printf("COUNT N=%d k=%d nsets=%llu min_cycles=%lld mean_cycles=%.2f argmin=", N, k, num[k], mincnt[k], sumcnt[k] / num[k]);
    for (u64 t = argmin[k]; t; t &= t - 1) printf("%d,", __builtin_ctzll(t));
    printf("\n");
  }
}

static void mode_one(void) {
  char line[256];
  while (fgets(line, sizeof line, stdin)) {
    u64 m = strtoull(line, 0, 16);
    Ctx c; c.n = 0; c.A = m; c.count = 0;
    for (u64 t = m; t; t &= t - 1) c.el[c.n++] = __builtin_ctzll(t);
    c.first = c.el[0];
    long long cyc = 0;
    if (c.n >= 3) { count_dfs(&c, c.first, 1ULL << c.first, 0, 1); cyc = c.count / 2; }
    u64 w; int ok = c.n < 3 ? 1 : check_any(m, &w, 7);
    printf("%llx n=%d dec=%d cycles=%lld\n", m, c.n, ok, cyc);
  }
}

int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage, see source\n"); return 1; }
  const char *mode = argv[1];
  int ai = 2, p1 = 0, p2 = 0, p3 = 0; long long cnt = 0;
  if (!strcmp(mode, "ksub")) { p1 = atoi(argv[2]); p2 = atoi(argv[3]); p3 = atoi(argv[4]); ai = 5; }
  if (!strcmp(mode, "dsub")) { p1 = atoi(argv[2]); p2 = atoi(argv[3]); ai = 4; }
  if (!strcmp(mode, "rand")) { p1 = atoi(argv[2]); cnt = atoll(argv[3]); p3 = atoi(argv[4]); ai = 5; }
  int m[8], r = 0; for (int i = ai; i < argc; i++) m[r++] = atoi(argv[i]);
  setup(r, m); setup_sym(); SLOW = getenv("SLOWCHECK") != 0;
  if (!CYCLIC) FULL = (1ULL << N) - 1;
  if (!CYCLIC && getenv("GENSYM")) { setup_gen(); USEGEN = 1; }
  char tag[64]; snprintf(tag, sizeof tag, "%s[", mode);
  for (int i = 0; i < r; i++) { char b[16]; snprintf(b, sizeof b, i ? "x%d" : "%d", m[i]); strcat(tag, b); }
  strcat(tag, "]");
  double t0 = omp_get_wtime();
  if (!strcmp(mode, "exh")) mode_exh();
  else if (!strcmp(mode, "exh2")) mode_exh2();
  else if (!strcmp(mode, "ksub")) mode_ksub(p1, p2, p3);
  else if (!strcmp(mode, "dsub")) mode_dsub(p1, p2);
  else if (!strcmp(mode, "rand")) mode_rand(p1, cnt, p3);
  else if (!strcmp(mode, "stdin")) mode_stdin();
  else if (!strcmp(mode, "count")) { mode_count(); printf("time %.1fs\n", omp_get_wtime() - t0); return 0; }
  else if (!strcmp(mode, "one")) { mode_one(); return 0; }
  print_stats(tag);
  printf("%s time %.1fs threads %d\n", tag, omp_get_wtime() - t0, omp_get_max_threads());
  return 0;
}
