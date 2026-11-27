/* Orbit enumeration of closed consistent edge-pair-relation patterns on n labelled points
   (fresh implementation; see report.md).

   Relation r = {{a,b},{c,d}} (disjoint edges) <-> vector e_a+e_b-e_c-e_d in Z^n.
   Pattern P (set of relations) is CLOSED if every relation in the Z[1/2]-span of P lies in P,
   CONSISTENT if no e_i-e_j lies in the Z[1/2]-span.
   Lattice used: L(P) = 2-saturation of span_Z(P) = {v in Z^n : 2^k v in span_Z(P) for some k}
               = Z[1/2]-span(P) cap Z^n.  Maintained as an integer HNF basis; 2-saturated <=> rows
               independent mod 2.
   Generation: every closed consistent pattern T != {} is closure(P + r) for a closed consistent P
   strictly inside T (take P = closure of a proper generating subset).  So BFS from {} over
   "add one relation and close" reaches all.  We store only S_n-orbit representatives
   (canonical form by individualisation-refinement, min image over leaves).
   For each orbit: |Aut| (number of leaves attaining the min), #good Hamilton cycles, maximality.

   usage: enum n outprefix [threads]
*/
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>
#include <time.h>

#define MAXN 10
#define MAXR 630
#define W 10
typedef uint64_t u64;
typedef int64_t i64;
typedef struct { u64 w[W]; } bits;

static int n, R, NW, NE;
static int RA[MAXR][4];           /* relation (a,b | c,d), a<b, c<d, edge(a,b) < edge(c,d) */
static int relvec[MAXR][MAXN];
static int eid[MAXN][MAXN];
static int relid[64][64];          /* by edge ids */
static bits *cycm; static long NC;

static inline void setb(bits *b, int k) { b->w[k >> 6] |= 1ULL << (k & 63); }
static inline int getb(const bits *b, int k) { return (b->w[k >> 6] >> (k & 63)) & 1; }
static inline int cmpbits(const bits *a, const bits *b) {
  for (int i = 0; i < NW; i++) if (a->w[i] != b->w[i]) return a->w[i] < b->w[i] ? -1 : 1;
  return 0;
}
static inline int popc(const bits *a) { int c = 0; for (int i = 0; i < NW; i++) c += __builtin_popcountll(a->w[i]); return c; }

/* ---------------- lattice: HNF over Z, rows with strictly increasing pivots ---------------- */
typedef struct { i64 r[MAXN][MAXN]; int piv[MAXN]; int k; } lat_t;
#define BIG ((i64)1 << 40)
static void chk(i64 x) { if (x > BIG || x < -BIG) { fprintf(stderr, "overflow guard hit\n"); exit(3); } }
static i64 egcd(i64 a, i64 b, i64 *s, i64 *t) { /* g = s a + t b, g>=0 */
  i64 s0 = 1, t0 = 0, s1 = 0, t1 = 1;
  while (b) { i64 q = a / b, r = a - q * b; a = b; b = r; i64 x = s0 - q * s1; s0 = s1; s1 = x; x = t0 - q * t1; t0 = t1; t1 = x; }
  if (a < 0) { a = -a; s0 = -s0; t0 = -t0; }
  *s = s0; *t = t0; return a;
}
static void hnf_reduce(lat_t *L) {
  for (int i = 0; i < L->k; i++) {
    int p = L->piv[i];
    if (L->r[i][p] < 0) for (int j = 0; j < n; j++) L->r[i][j] = -L->r[i][j];
  }
  for (int i = 0; i < L->k; i++) {
    int p = L->piv[i]; i64 h = L->r[i][p];
    for (int j = 0; j < i; j++) {
      i64 x = L->r[j][p]; i64 q = x / h; if (x - q * h < 0) q--; /* floor */
      if (q) for (int c = 0; c < n; c++) { L->r[j][c] -= q * L->r[i][c]; chk(L->r[j][c]); }
    }
  }
}
/* insert integer vector v into lattice (Z-span) */
static void lat_insert(lat_t *L, const i64 *vin) {
  i64 v[MAXN]; memcpy(v, vin, sizeof(i64) * n);
  for (int col = 0; col < n; col++) {
    if (!v[col]) continue;
    int idx = -1, pos = L->k;
    for (int i = 0; i < L->k; i++) { if (L->piv[i] == col) { idx = i; break; } if (L->piv[i] > col) { pos = i; break; } }
    if (idx < 0) { /* new row at position pos */
      for (int i = L->k; i > pos; i--) { memcpy(L->r[i], L->r[i - 1], sizeof(i64) * MAXN); L->piv[i] = L->piv[i - 1]; }
      memcpy(L->r[pos], v, sizeof(i64) * MAXN); L->piv[pos] = col; L->k++;
      hnf_reduce(L); return;
    }
    i64 a = L->r[idx][col], b = v[col], s, t; i64 g = egcd(a, b, &s, &t);
    i64 nr[MAXN], nv[MAXN];
    for (int j = 0; j < n; j++) { nr[j] = s * L->r[idx][j] + t * v[j]; nv[j] = (b / g) * L->r[idx][j] - (a / g) * v[j]; chk(nr[j]); chk(nv[j]); }
    memcpy(L->r[idx], nr, sizeof(i64) * n); memcpy(v, nv, sizeof(i64) * n);
  }
  hnf_reduce(L);
}
static int lat_member(const lat_t *L, const i64 *vin) {
  i64 v[MAXN]; memcpy(v, vin, sizeof(i64) * n);
  int i = 0;
  for (int col = 0; col < n; col++) {
    if (i < L->k && L->piv[i] == col) {
      i64 h = L->r[i][col];
      if (v[col] % h) return 0;
      i64 q = v[col] / h; if (q) for (int j = col; j < n; j++) v[j] -= q * L->r[i][j];
      i++;
    } else if (v[col]) return 0;
  }
  return 1;
}
/* make L 2-saturated */
static void lat_sat2(lat_t *L) {
  for (;;) {
    /* gaussian elimination mod 2 tracking combinations */
    unsigned rowm[MAXN], comb[MAXN]; int k = L->k;
    for (int i = 0; i < k; i++) { rowm[i] = 0; for (int j = 0; j < n; j++) if (L->r[i][j] & 1) rowm[i] |= 1u << j; comb[i] = 1u << i; }
    int dep = -1;
    for (int i = 0, rk = 0; i < k; i++) {
      /* reduce row i by previous pivot rows (stored in 0..rk-1 after swap) */
      (void)rk;
    }
    /* simple elimination */
    unsigned pr[MAXN], pc[MAXN]; int pbit[MAXN], np = 0;
    for (int i = 0; i < k && dep < 0; i++) {
      unsigned m = rowm[i], c = comb[i];
      for (int q = 0; q < np; q++) if ((m >> pbit[q]) & 1) { m ^= pr[q]; c ^= pc[q]; }
      if (!m) { dep = 1; /* combination c is 0 mod 2 */
        i64 v[MAXN] = {0}; int drop = -1;
        for (int t = 0; t < k; t++) if ((c >> t) & 1) { drop = t; for (int j = 0; j < n; j++) v[j] += L->r[t][j]; }
        for (int j = 0; j < n; j++) { if (v[j] & 1) { fprintf(stderr, "sat2 bug\n"); exit(4); } v[j] /= 2; }
        lat_t N; N.k = 0;
        for (int t = 0; t < k; t++) if (t != drop) lat_insert(&N, L->r[t]);
        lat_insert(&N, v);
        *L = N;
        break;
      }
      pr[np] = m; pc[np] = c; pbit[np] = __builtin_ctz(m); np++;
    }
    if (dep < 0) return;
  }
}
static i64 RV[MAXR][MAXN], DV[64][MAXN]; static int ND;
static int lat_consistent(const lat_t *L) { for (int d = 0; d < ND; d++) if (lat_member(L, DV[d])) return 0; return 1; }
static void lat_closure(const lat_t *L, bits *out) { memset(out, 0, sizeof(bits)); for (int k = 0; k < R; k++) if (lat_member(L, RV[k])) setb(out, k); }
static void lat_of_pattern(const bits *P, lat_t *L) {
  L->k = 0;
  for (int k = 0; k < R; k++) if (getb(P, k) && !lat_member(L, RV[k])) { lat_insert(L, RV[k]); lat_sat2(L); }
}

/* ---------------- canonical form ---------------- */
static inline u64 mix(u64 x) { x += 0x9e3779b97f4a7c15ULL; x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL; x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL; return x ^ (x >> 31); }
static inline u64 H2(u64 a, u64 b) { return mix(a * 0x100000001b3ULL ^ mix(b)); }
typedef struct { int m; int (*rl)[4]; } patl_t;
static int ncells(const u64 *c) { u64 t[MAXN]; memcpy(t, c, 8 * n); int k = 0;
  for (int i = 0; i < n; i++) { int s = 1; for (int j = 0; j < i; j++) if (t[j] == t[i]) { s = 0; break; } k += s; } return k; }
static void refine(const patl_t *pl, u64 *col) {
  int nc = ncells(col);
  for (;;) {
    u64 acc[MAXN] = {0};
    for (int i = 0; i < pl->m; i++) {
      int a = pl->rl[i][0], b = pl->rl[i][1], c = pl->rl[i][2], d = pl->rl[i][3];
      u64 ab = col[a] < col[b] ? H2(col[a], col[b]) : H2(col[b], col[a]);
      u64 cd = col[c] < col[d] ? H2(col[c], col[d]) : H2(col[d], col[c]);
      acc[a] += H2(col[b], cd); acc[b] += H2(col[a], cd); acc[c] += H2(col[d], ab); acc[d] += H2(col[c], ab);
    }
    u64 nw[MAXN]; for (int v = 0; v < n; v++) nw[v] = H2(col[v], acc[v]);
    int nn = ncells(nw); memcpy(col, nw, 8 * n);
    if (nn <= nc) return; nc = nn;
  }
}
typedef struct { bits best; long nbest; int have; long leaves; } canon_t;
static void canon_rec(const patl_t *pl, u64 *col, canon_t *cs) {
  refine(pl, col);
  /* find cells */
  u64 t[MAXN]; memcpy(t, col, 8 * n);
  int nc = ncells(col);
  if (nc == n) {
    int lab[MAXN];
    for (int v = 0; v < n; v++) { int r = 0; for (int u = 0; u < n; u++) if (col[u] < col[v]) r++; lab[v] = r; }
    bits img; memset(&img, 0, sizeof img);
    for (int i = 0; i < pl->m; i++) {
      int a = lab[pl->rl[i][0]], b = lab[pl->rl[i][1]], c = lab[pl->rl[i][2]], d = lab[pl->rl[i][3]];
      setb(&img, relid[eid[a][b]][eid[c][d]]);
    }
    cs->leaves++;
    int c = cs->have ? cmpbits(&img, &cs->best) : -1;
    if (c < 0) { cs->best = img; cs->nbest = 1; cs->have = 1; } else if (c == 0) cs->nbest++;
    return;
  }
  /* target cell: smallest size, then smallest colour */
  u64 tc = 0; int ts = 99;
  for (int v = 0; v < n; v++) { int s = 0; for (int u = 0; u < n; u++) if (col[u] == col[v]) s++;
    if (s > 1 && (s < ts || (s == ts && col[v] < tc))) { ts = s; tc = col[v]; } }
  for (int v = 0; v < n; v++) if (col[v] == tc) {
    u64 c2[MAXN]; memcpy(c2, col, 8 * n); c2[v] = H2(c2[v], 0x5bd1e995ULL);
    int before = ncells(col), after = ncells(c2); if (after != before + 1) { fprintf(stderr, "individualisation collision\n"); exit(5); }
    canon_rec(pl, c2, cs);
  }
}
static void canon(const bits *P, bits *out, long *aut, long *leaves) {
  static __thread int rl[MAXR][4];
  patl_t pl; pl.m = 0; pl.rl = rl;
  for (int k = 0; k < R; k++) if (getb(P, k)) { memcpy(rl[pl.m], RA[k], sizeof(int) * 4); pl.m++; }
  u64 col[MAXN]; for (int v = 0; v < n; v++) col[v] = 1;
  canon_t cs; cs.have = 0; cs.nbest = 0; cs.leaves = 0;
  canon_rec(&pl, col, &cs);
  *out = cs.best; *aut = cs.nbest; if (leaves) *leaves = cs.leaves;
}

/* ---------------- hamilton cycles ---------------- */
static int perm[MAXN], used[MAXN];
static long cyccap;
static void gencyc(int d) {
  if (d == n) {
    if (perm[1] > perm[n - 1]) return;
    bits m; memset(&m, 0, sizeof m); int es[MAXN];
    for (int i = 0; i < n; i++) es[i] = eid[perm[i]][perm[(i + 1) % n]];
    for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) { int k = relid[es[i]][es[j]]; if (k >= 0) setb(&m, k); }
    cycm[NC++] = m; return;
  }
  for (int v = 1; v < n; v++) if (!used[v]) { used[v] = 1; perm[d] = v; gencyc(d + 1); used[v] = 0; }
}
static long count_good(const bits *P) {
  long g = 0;
  for (long c = 0; c < NC; c++) { int ok = 1; for (int i = 0; i < NW; i++) if (cycm[c].w[i] & P->w[i]) { ok = 0; break; } g += ok; }
  return g;
}

/* ---------------- orbit store ---------------- */
typedef struct { bits P; int size; int maximal; long aut; long ngood; int nchild; } rec_t;
static rec_t *recs; static long nrec, reccap;
static long *htab; static long hcap;
static u64 hbits(const bits *b) { u64 h = 0; for (int i = 0; i < NW; i++) h = H2(h, b->w[i]); return h; }
static long hfind_insert(const bits *b, int *isnew) { /* caller holds lock */
  u64 h = hbits(b) & (hcap - 1);
  for (;;) {
    long x = htab[h];
    if (x < 0) {
      if (nrec >= reccap) { reccap *= 2; recs = realloc(recs, sizeof(rec_t) * reccap); if (!recs) { fprintf(stderr, "oom\n"); exit(6); } }
      memset(&recs[nrec], 0, sizeof(rec_t)); recs[nrec].P = *b; recs[nrec].size = popc(b); recs[nrec].maximal = -1;
      htab[h] = nrec; *isnew = 1;
      if (2 * (nrec + 1) > hcap) { fprintf(stderr, "hash full\n"); exit(7); }
      return nrec++;
    }
    if (cmpbits(&recs[x].P, b) == 0) { *isnew = 0; return x; }
    h = (h + 1) & (hcap - 1);
  }
}

static void init(int nn) {
  n = nn; NE = 0;
  for (int a = 0; a < n; a++) for (int b = a + 1; b < n; b++) { eid[a][b] = eid[b][a] = NE++; }
  memset(relid, -1, sizeof relid); R = 0;
  int EA[64][2]; int e = 0; for (int a = 0; a < n; a++) for (int b = a + 1; b < n; b++) { EA[e][0] = a; EA[e][1] = b; e++; }
  for (int e1 = 0; e1 < NE; e1++) for (int e2 = e1 + 1; e2 < NE; e2++) {
    int a = EA[e1][0], b = EA[e1][1], c = EA[e2][0], d = EA[e2][1];
    if (a == c || a == d || b == c || b == d) continue;
    RA[R][0] = a; RA[R][1] = b; RA[R][2] = c; RA[R][3] = d;
    memset(RV[R], 0, sizeof RV[R]); RV[R][a]++; RV[R][b]++; RV[R][c]--; RV[R][d]--;
    relid[e1][e2] = relid[e2][e1] = R; R++;
  }
  NW = (R + 63) / 64;
  ND = 0; for (int a = 0; a < n; a++) for (int b = a + 1; b < n; b++) { memset(DV[ND], 0, sizeof DV[ND]); DV[ND][a] = 1; DV[ND][b] = -1; ND++; }
  long f = 1; for (int i = 2; i < n; i++) f *= i; cyccap = f / 2 + 1;
  cycm = malloc(sizeof(bits) * cyccap); NC = 0; perm[0] = 0; used[0] = 1; gencyc(1);
}

static void save(const char *pre, int level) {
  char fn[512], tmp[512]; snprintf(fn, sizeof fn, "%s.ckpt", pre); snprintf(tmp, sizeof tmp, "%s.ckpt.tmp", pre);
  FILE *f = fopen(tmp, "wb"); fwrite(&n, 4, 1, f); fwrite(&level, 4, 1, f); fwrite(&nrec, 8, 1, f); fwrite(recs, sizeof(rec_t), nrec, f); fclose(f);
  rename(tmp, fn);
}
static int load(const char *pre) {
  char fn[512]; snprintf(fn, sizeof fn, "%s.ckpt", pre);
  FILE *f = fopen(fn, "rb"); if (!f) return -1;
  int nn, level; long nr; if (fread(&nn, 4, 1, f) != 1 || nn != n) { fclose(f); return -1; }
  if (fread(&level, 4, 1, f) != 1 || fread(&nr, 8, 1, f) != 1) { fclose(f); return -1; }
  while (reccap < nr + 1) reccap *= 2; recs = realloc(recs, sizeof(rec_t) * reccap);
  if (fread(recs, sizeof(rec_t), nr, f) != (size_t)nr) { fclose(f); return -1; }
  fclose(f); nrec = nr;
  for (long i = 0; i < nrec; i++) { u64 h = hbits(&recs[i].P) & (hcap - 1); while (htab[h] >= 0) h = (h + 1) & (hcap - 1); htab[h] = i; }
  return level;
}

int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage: enum n outprefix [threads]\n"); return 1; }
  init(atoi(argv[1])); const char *pre = argv[2];
  if (argc > 3) omp_set_num_threads(atoi(argv[3]));
  fprintf(stderr, "n=%d R=%d cycles=%ld\n", n, R, NC);
  reccap = 1 << 16; recs = malloc(sizeof(rec_t) * reccap);
  hcap = (n <= 8) ? (1L << 22) : (1L << 25); htab = malloc(sizeof(long) * hcap); for (long i = 0; i < hcap; i++) htab[i] = -1;
  int start = load(pre);
  if (argc > 5 && !strcmp(argv[4], "lookup")) {
    if (start < 0) { fprintf(stderr, "no checkpoint\n"); return 1; }
    FILE *f = fopen(argv[5], "r"); long ln = 0, miss = 0, badg = 0; long ng;
    char *hit = calloc(nrec, 1); long nhit = 0, nhitmax = 0;
    while (fscanf(f, "%ld", &ng) == 1) {
      bits P; memset(&P, 0, sizeof P);
      for (int i = 0; i < NW; i++) { unsigned long long w; if (fscanf(f, "%llx", &w) != 1) { fprintf(stderr, "parse\n"); return 1; } P.w[i] = w; }
      ln++;
      bits cf; long aut; canon(&P, &cf, &aut, NULL);
      u64 h = hbits(&cf) & (hcap - 1); long id = -1;
      while (htab[h] >= 0) { if (!cmpbits(&recs[htab[h]].P, &cf)) { id = htab[h]; break; } h = (h + 1) & (hcap - 1); }
      if (id < 0) { miss++; if (miss < 5) fprintf(stderr, "MISSING pattern line %ld\n", ln); continue; }
      if (recs[id].ngood != ng) { badg++; if (badg < 5) fprintf(stderr, "ngood mismatch line %ld: group %ld vs orbit %ld\n", ln, ng, recs[id].ngood); }
      if (!hit[id]) { hit[id] = 1; nhit++; if (recs[id].maximal) nhitmax++; }
    }
    printf("lookup %s: patterns=%ld missing=%ld ngood_mismatch=%ld distinct_orbits_hit=%ld (maximal: %ld)\n", argv[5], ln, miss, badg, nhit, nhitmax);
    char fn[512]; snprintf(fn, sizeof fn, "%s.hit.%s", pre, strrchr(argv[5], '/') ? strrchr(argv[5], '/') + 1 : argv[5]);
    FILE *fh = fopen(fn, "w"); for (long i = 0; i < nrec; i++) if (hit[i]) fprintf(fh, "%ld\n", i); fclose(fh);
    return (miss || badg) ? 2 : 0;
  }
  if (start < 0) { bits e; memset(&e, 0, sizeof e); int isnew; hfind_insert(&e, &isnew); start = 0; }
  else fprintf(stderr, "resumed at level %d with %ld records\n", start, nrec);
  double t0 = omp_get_wtime();
  for (int level = start; level <= R; level++) {
    long *idx = malloc(sizeof(long) * (nrec + 1)); long m = 0;
    for (long i = 0; i < nrec; i++) if (recs[i].size == level) idx[m++] = i;
    if (m) {
      #pragma omp parallel for schedule(dynamic, 1)
      for (long q = 0; q < m; q++) {
        long id = idx[q];
        bits P; long aut;
        #pragma omp critical(store)
        { P = recs[id].P; }
        lat_t L; lat_of_pattern(&P, &L);
        bits chkP; lat_closure(&L, &chkP);
        if (cmpbits(&chkP, &P) != 0 || !lat_consistent(&L)) { fprintf(stderr, "stored pattern not closed/consistent!\n"); exit(8); }
        int nchild = 0; bits done; memset(&done, 0, sizeof done);
        for (int r = 0; r < R; r++) {
          if (getb(&P, r)) continue;
          lat_t L2 = L; i64 v[MAXN]; memcpy(v, RV[r], sizeof v); lat_insert(&L2, v); lat_sat2(&L2);
          if (!lat_consistent(&L2)) continue;
          nchild++;
          bits C; lat_closure(&L2, &C);
          bits cf; long a2; canon(&C, &cf, &a2, NULL);
          int isnew;
          #pragma omp critical(store)
          { long cid = hfind_insert(&cf, &isnew); (void)cid; }
        }
        bits cf; canon(&P, &cf, &aut, NULL);
        long g = count_good(&P);
        #pragma omp critical(store)
        { recs[id].aut = aut; recs[id].ngood = g; recs[id].nchild = nchild; recs[id].maximal = (nchild == 0); }
      }
    }
    free(idx);
    if (m) { fprintf(stderr, "level %d: %ld orbits processed, total orbits %ld, t=%.1fs\n", level, m, nrec, omp_get_wtime() - t0); save(pre, level + 1); }
  }
  /* summary */
  long double f = 1; for (int i = 2; i <= n; i++) f *= i;
  long double total = 0, totmax = 0; long norb = 0, nmax = 0, fails = 0; long ming = -1, mingmax = -1;
  char fn[512]; snprintf(fn, sizeof fn, "%s.orbits.txt", pre); FILE *fo = fopen(fn, "w");
  fprintf(fo, "# n=%d R=%d cycles=%ld; columns: size aut ngood maximal relations(a b c d; meaning a+b=c+d)\n", n, R, NC);
  for (long i = 0; i < nrec; i++) {
    rec_t *x = &recs[i]; norb++; total += f / x->aut;
    if (x->maximal) { nmax++; totmax += f / x->aut; if (mingmax < 0 || x->ngood < mingmax) mingmax = x->ngood; }
    if (ming < 0 || x->ngood < ming) ming = x->ngood;
    if (x->ngood == 0) fails++;
    fprintf(fo, "%d %ld %ld %d", x->size, x->aut, x->ngood, x->maximal);
    for (int k = 0; k < R; k++) if (getb(&x->P, k)) fprintf(fo, " %d%d%d%d", RA[k][0], RA[k][1], RA[k][2], RA[k][3]);
    fprintf(fo, "\n");
  }
  fclose(fo);
  printf("n=%d relations=%d cycles=%ld orbits=%ld labelled_patterns=%.0Lf maximal_orbits=%ld labelled_maximal=%.0Lf failures=%ld min_good=%ld min_good_maximal=%ld time=%.1fs\n",
         n, R, NC, norb, total, nmax, totmax, fails, ming, mingmax, omp_get_wtime() - t0);
  return 0;
}
