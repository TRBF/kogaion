/* Brute force over actual groups (independent of the lattice/closure code in enum.c).
   usage: bf k m1 [m2 ...]   (group Z_m1 x Z_m2 x ..., all m_i odd)
   Enumerates all k-subsets A containing 0 (translation invariance: A+t has the same pattern
   and the same good cycles), elements labelled in increasing index order.
   For each A: (i) its relation pattern (bit r set iff x_a+x_b = x_c+x_d for relation r=(a,b|c,d),
   same relation indexing as enum.c: edges lexicographic, relations = pairs e1<e2 of disjoint edges),
   computed by group arithmetic; (ii) the exact number of good Hamilton cycles, computed by
   backtracking over orderings with a used-sums table.
   Output (stdout): one line per DISTINCT labelled pattern: "<ngood> <hex words>" ; stderr: summary.
*/
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef uint64_t u64;
#define W 10
static int k, ng, mod[4], G;
static int addt[1024][1024];
static int R, eidx[16][16], relid[128][128], RA[700][4];
static void decode(int x, int *c) { for (int i = ng - 1; i >= 0; i--) { c[i] = x % mod[i]; x /= mod[i]; } }
static int encode(const int *c) { int x = 0; for (int i = 0; i < ng; i++) x = x * mod[i] + c[i]; return x; }
/* hash set of patterns */
typedef struct { u64 w[W]; long ng; int used; } ent;
static ent *hs; static long hcap = 1L << 22, hcount = 0;
static long mingood = -1, nsets = 0, nfail = 0;
static int x[16];
static int seq[16], usedv[16], sumcnt[1024]; static long goodcnt;
static void bt(int d) {
  if (d == k) {
    int s = addt[x[seq[k - 1]]][x[seq[0]]];
    if (!sumcnt[s]) goodcnt++;
    return;
  }
  for (int v = 1; v < k; v++) if (!usedv[v]) {
    int s = addt[x[seq[d - 1]]][x[v]];
    if (sumcnt[s]) continue;
    usedv[v] = 1; seq[d] = v; sumcnt[s] = 1; bt(d + 1); sumcnt[s] = 0; usedv[v] = 0;
  }
}
static void process(void) {
  u64 w[W]; memset(w, 0, sizeof w);
  for (int r = 0; r < R; r++) {
    int a = RA[r][0], b = RA[r][1], c = RA[r][2], d = RA[r][3];
    if (addt[x[a]][x[b]] == addt[x[c]][x[d]]) w[r >> 6] |= 1ULL << (r & 63);
  }
  goodcnt = 0; memset(usedv, 0, sizeof usedv); seq[0] = 0; usedv[0] = 1; bt(1);
  long g = goodcnt / 2; /* each undirected cycle counted twice (two directions) */
  if (goodcnt % 2) { fprintf(stderr, "odd directed count?!\n"); exit(2); }
  nsets++; if (mingood < 0 || g < mingood) mingood = g; if (g == 0) nfail++;
  u64 h = 1469598103934665603ULL; for (int i = 0; i < W; i++) { h ^= w[i]; h *= 1099511628211ULL; h ^= h >> 29; }
  long p = h & (hcap - 1);
  while (hs[p].used) {
    if (!memcmp(hs[p].w, w, sizeof w)) { if (hs[p].ng != g) { fprintf(stderr, "same pattern, different #good!\n"); exit(3); } return; }
    p = (p + 1) & (hcap - 1);
  }
  hs[p].used = 1; memcpy(hs[p].w, w, sizeof w); hs[p].ng = g; hcount++;
  if (2 * hcount > hcap) { fprintf(stderr, "hash full\n"); exit(4); }
}
static long bfmod = 1, bfres = 0, ctr = 0; /* optional: process only subsets with index = bfres mod bfmod */
static void rec(int start, int d) {
  if (d == k) { if (ctr++ % bfmod == bfres) process(); return; }
  for (int e = start; e < G; e++) { x[d] = e; rec(e + 1, d + 1); }
}
int main(int argc, char **argv) {
  k = atoi(argv[1]); ng = argc - 2; G = 1;
  for (int i = 0; i < ng; i++) { mod[i] = atoi(argv[2 + i]); G *= mod[i]; }
  for (int a = 0; a < G; a++) for (int b = 0; b < G; b++) { int ca[4], cb[4], cc[4]; decode(a, ca); decode(b, cb);
    for (int i = 0; i < ng; i++) cc[i] = (ca[i] + cb[i]) % mod[i]; addt[a][b] = encode(cc); }
  int NE = 0, EA[128][2];
  for (int a = 0; a < k; a++) for (int b = a + 1; b < k; b++) { eidx[a][b] = NE; EA[NE][0] = a; EA[NE][1] = b; NE++; }
  R = 0;
  for (int e1 = 0; e1 < NE; e1++) for (int e2 = e1 + 1; e2 < NE; e2++) {
    int a = EA[e1][0], b = EA[e1][1], c = EA[e2][0], d = EA[e2][1];
    if (a == c || a == d || b == c || b == d) continue;
    RA[R][0] = a; RA[R][1] = b; RA[R][2] = c; RA[R][3] = d; R++; }
  hs = calloc(hcap, sizeof(ent));
  if (getenv("BF_MOD")) { bfmod = atol(getenv("BF_MOD")); bfres = getenv("BF_RES") ? atol(getenv("BF_RES")) : 0; }
  x[0] = 0; rec(1, 1);
  int NWd = (R + 63) / 64;
  for (long p = 0; p < hcap; p++) if (hs[p].used) { printf("%ld", hs[p].ng); for (int i = 0; i < NWd; i++) printf(" %016llx", (unsigned long long)hs[p].w[i]); printf("\n"); }
  fprintf(stderr, "group");
  for (int i = 0; i < ng; i++) fprintf(stderr, " Z%d", mod[i]);
  if (bfmod > 1) fprintf(stderr, " [every %ld-th subset, residue %ld]", bfmod, bfres);
  fprintf(stderr, " k=%d subsets(containing 0)=%ld distinct_labelled_patterns=%ld min_good=%ld no_good_cycle=%ld\n", k, nsets, hcount, mingood, nfail);
  return 0;
}
