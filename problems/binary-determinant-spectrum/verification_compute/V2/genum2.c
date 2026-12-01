/*
 * V2 independent Gram enumerator, version 2: fixed class pattern + greedy order inside classes.
 *
 * For a fixed a (size of the smaller weight-parity class, 0..n/2) the slot classes are
 *   slot(k) = 1 for k = 1,3,...,2a-1 (0-indexed), 0 otherwise   (pattern O E O E ... O O O)
 * i.e. the larger class "0" occupies slot 0, the smaller class "1" occupies slots 1,3,..,2a-1.
 *
 * Normal form of an orbit representative (see verification_V2.md, Lemma B):
 *   at each slot k of class c the vertex placed is, among remaining vertices of class c,
 *   one maximising the Schur residual s_y(k) = det G[{0..k-1,y}] / det G[0..k-1];
 *   ties broken by maximal key (G[0][y],...,G[k-1][y]) (lexicographic, integers);
 *   then every vertex is switched so the first nonzero entry of its column above the diagonal is > 0.
 * Hence for every later vertex y of class c (= class of slot k):
 *   det G[{0..k-1,y}] <= det G[0..k]  and, on equality, (G[0..k-1][y]) <=lex (G[0..k-1][k]).
 *
 * Pruning bound at stage m (vertices 0..m-1 placed, D_m = det G[0..m-1]):
 *   det G <= D_m * prod_{future y} min( R_{c(y)}, U_{c(y)} )
 *   R_c = residual of the most recently placed vertex of class c (12 if none): greedy;
 *   U_c = n - 4 p_c / Lambda_c, p_c = #placed vertices of the other class,
 *         Lambda_c >= lambda_max(G_PP) (min of Gershgorin, sqrt(tr G_PP^2), (tr G_PP^4)^(1/4)).
 *
 * Exact integer arithmetic for all minors (fraction-free Bareiss, __int128 intermediates).
 * Bound comparisons in double logs with a safety margin of 1e-9 (absolute, in log).
 *
 * usage: genum2 n T a job njobs splitdepth outfile check conjfile invfile
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

typedef __int128 i128;
typedef long long ll;
#define MAXN 16

static int n, A_SMALL;
static ll T, DT;
static double logDT;
static int job, njobs, splitdepth;
static long long splitctr = 0;
static int check = 0;
static FILE *out, *invout;
static int slotcls[MAXN];

static int G[MAXN][MAXN];
static ll D[MAXN + 1];
static ll AA[MAXN][MAXN][MAXN];   /* AA[x][k][l] = det G[{0..k-1,l},{0..k-1,x}] */
static ll S[MAXN][MAXN + 1];      /* S[x][k] = det G[{0..k-1,x}] */
static double logD[MAXN + 1];
static double logRc[MAXN + 1][2]; /* log R_c at stage m */
static double logUc[MAXN + 1][2]; /* log U_c at stage m */
static int futcnt[MAXN + 1][2];   /* number of future slots of class c at stage m (slots >= m) */
static int lastslot[MAXN + 1][2]; /* most recent slot k < m of class c, -1 if none */

static long long nodes[MAXN + 1], leaves = 0, cands = 0;
static int vals[2][8], nvals[2];   /* [0] same class, [1] cross class */

static ll exactdiv(i128 num, ll den) {
    if (check && (den == 0 || num % den != 0)) { fprintf(stderr, "INEXACT\n"); exit(3); }
    i128 q = num / den;
    if (check && (q > (i128)4000000000000000000LL || q < -(i128)4000000000000000000LL)) { fprintf(stderr, "OVF\n"); exit(3); }
    return (ll)q;
}
static ll isqrt_ll(ll x) { ll r = (ll)sqrt((double)x); while (r * r > x) r--; while ((r + 1) * (r + 1) <= x) r++; return r; }

static ll fulldet(int m) {
    i128 M[MAXN][MAXN];
    for (int i = 0; i < m; i++) for (int j = 0; j < m; j++) M[i][j] = G[i][j];
    i128 prev = 1; int sign = 1;
    for (int k = 0; k < m - 1; k++) {
        if (M[k][k] == 0) {
            int p = -1; for (int i = k + 1; i < m; i++) if (M[i][k] != 0) { p = i; break; }
            if (p < 0) return 0;
            for (int j = 0; j < m; j++) { i128 t = M[k][j]; M[k][j] = M[p][j]; M[p][j] = t; }
            sign = -sign;
        }
        for (int i = k + 1; i < m; i++) for (int j = k + 1; j < m; j++) {
            i128 num = M[k][k] * M[i][j] - M[i][k] * M[k][j];
            if (num % prev != 0) { fprintf(stderr, "fulldet inexact\n"); exit(3); }
            M[i][j] = num / prev;
        }
        prev = M[k][k];
    }
    return (ll)(sign * M[m - 1][m - 1]);
}

static unsigned char conjset[1 << 16];
#define HSIZE (1 << 18)
typedef struct { ll k[9]; ll cnt; int used; } hent;
static hent *htab; static long long hused = 0;
static void inv_add(ll *k) {
    unsigned long long h = 1469598103934665603ULL;
    for (int i = 0; i < 9; i++) { h ^= (unsigned long long)k[i]; h *= 1099511628211ULL; h ^= h >> 29; }
    unsigned long long pos = h & (HSIZE - 1);
    while (htab[pos].used) {
        if (memcmp(htab[pos].k, k, sizeof(ll) * 9) == 0) { htab[pos].cnt++; return; }
        pos = (pos + 1) & (HSIZE - 1);
    }
    if (hused > HSIZE / 2) { fprintf(stderr, "hash full\n"); exit(4); }
    htab[pos].used = 1; memcpy(htab[pos].k, k, sizeof(ll) * 9); htab[pos].cnt = 1; hused++;
}

static void emit(void) {
    ll d = D[n];
    if (d < DT) return;
    ll r = isqrt_ll(d);
    if (r * r != d) return;
    ll p2 = 1LL << (n - 1);
    if (r % p2 != 0) return;
    ll v = r / p2;
    cands++;
    i128 P[MAXN][MAXN], Q[MAXN][MAXN], tr[9];
    for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) P[i][j] = G[i][j];
    for (int e = 2; e <= 8; e++) {
        for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) { i128 s = 0; for (int k = 0; k < n; k++) s += P[i][k] * G[k][j]; Q[i][j] = s; }
        memcpy(P, Q, sizeof(P));
        i128 t = 0; for (int i = 0; i < n; i++) t += P[i][i]; tr[e] = t;
    }
    ll key[9]; key[0] = v; key[1] = A_SMALL; for (int e = 2; e <= 8; e++) key[e] = (ll)tr[e];
    inv_add(key);
    if (!(v < (1 << 16) && conjset[v])) {
        fprintf(out, "%lld %d", v, A_SMALL);
        for (int e = 2; e <= 8; e++) fprintf(out, " %lld", (ll)tr[e]);
        fprintf(out, " |");
        for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) fprintf(out, " %d", G[i][j]);
        fprintf(out, "\n");
    }
    if (check) { ll fd = fulldet(n); if (fd != d) { fprintf(stderr, "DET MISMATCH\n"); exit(3); } }
}

/* upper bound on lambda_max of G restricted to index set P */
static double lam_ub(int *P, int p) {
    int gmax = 0; ll t2 = 0, t4 = 0;
    ll Sq[MAXN][MAXN];
    for (int i = 0; i < p; i++) {
        int rs = 0; for (int j = 0; j < p; j++) { rs += abs(G[P[i]][P[j]]); t2 += (ll)G[P[i]][P[j]] * G[P[i]][P[j]]; }
        if (rs > gmax) gmax = rs;
    }
    for (int i = 0; i < p; i++) for (int j = 0; j < p; j++) { ll s = 0; for (int k = 0; k < p; k++) s += (ll)G[P[i]][P[k]] * G[P[k]][P[j]]; Sq[i][j] = s; }
    for (int i = 0; i < p; i++) for (int j = 0; j < p; j++) t4 += Sq[i][j] * Sq[i][j];
    double L = (double)gmax, a2 = sqrt((double)t2), a4 = sqrt(sqrt((double)t4));
    if (a2 < L) L = a2; if (a4 < L) L = a4;
    return L * (1 + 1e-12) + 1e-9;   /* rounded up */
}

static void place(int m);

/* future-vertex bound at stage m given the (upper bound of the) residual s of vertex m */
static double future_log(int m, double logs) {
    double tot = 0;
    int cm = slotcls[m];
    for (int c = 0; c <= 1; c++) {
        int f = futcnt[m][c] - (c == cm ? 1 : 0);   /* future slots > m of class c */
        if (f <= 0) continue;
#ifdef MINGREEDY
        double lr = logRc[m][c];
#else
        double lr = (c == cm) ? logs : logRc[m][c];
#endif
        double lu = logUc[m][c];
        tot += f * (lr < lu ? lr : lu);
    }
    return tot;
}

static void entry(int m, int l, int firstnz) {
    if (l == m) {
        D[m + 1] = S[m][m];
        logD[m + 1] = log((double)D[m + 1]);
        G[m][m] = n;
        if (check) { ll fd = fulldet(m + 1); if (fd != D[m + 1]) { fprintf(stderr, "LEADING MINOR MISMATCH\n"); exit(3); } }
        place(m + 1);
        return;
    }
    int cross = slotcls[l] != slotcls[m];
    int k = l + 1;   /* stage after this entry */
    for (int t = 0; t < nvals[cross]; t++) {
        int b = vals[cross][t];
        if (!firstnz && b < 0) continue;
        G[l][m] = G[m][l] = b;
        AA[m][0][l] = b;
        for (int q = 0; q < l; q++) {
            i128 num = (i128)D[q + 1] * AA[m][q][l] - (i128)AA[l][q][q] * AA[m][q][q];
            AA[m][q + 1][l] = exactdiv(num, D[q]);
        }
        i128 num = (i128)D[l + 1] * S[m][l] - (i128)AA[m][l][l] * AA[m][l][l];
        ll s = exactdiv(num, D[l]);
        if (s <= 0) continue;
        /* greedy-in-class constraint at stage k (k < m) if slot k has the class of m */
        if (k < m && slotcls[k] == slotcls[m]) {
#ifdef MINGREEDY
            if (s < D[k + 1]) continue;
#else
            if (s > D[k + 1]) continue;
#endif
            if (s == D[k + 1]) {
                int cmp = 0;
                for (int j = 0; j < k; j++) if (G[j][m] != G[j][k]) { cmp = G[j][m] < G[j][k] ? -1 : 1; break; }
                if (cmp > 0) continue;
            }
        }
        S[m][k] = s;
        double ls = log((double)s) - logD[k];
        double lb = logD[m] + ls + future_log(m, ls);
        if (lb < logDT - 1e-9) continue;
        entry(m, k, firstnz || b != 0);
    }
    G[l][m] = G[m][l] = 0;
}

static void place(int m) {
    nodes[m]++;
    if (m == splitdepth) { long long c = splitctr++; if (c % njobs != job) return; }
    if (m == n) { leaves++; emit(); return; }
    /* stage-m data */
    for (int c = 0; c <= 1; c++) {
        futcnt[m][c] = 0;
        for (int k = m; k < n; k++) if (slotcls[k] == c) futcnt[m][c]++;
        lastslot[m][c] = -1;
        for (int k = 0; k < m; k++) if (slotcls[k] == c) lastslot[m][c] = k;
        int ks = lastslot[m][c];
#ifdef MINGREEDY
        logRc[m][c] = log((double)n);   /* no greedy upper bound in min-greedy mode */
#else
        logRc[m][c] = (ks < 0) ? log((double)n) : (logD[ks + 1] - logD[ks]) + 1e-12;
#endif
        int P[MAXN], p = 0;
        for (int i = 0; i < m; i++) if (slotcls[i] != c) P[p++] = i;
        double u = (double)n;
        if (p > 0) u = (double)n - 4.0 * p / lam_ub(P, p);
        logUc[m][c] = log(u) + 1e-12;
    }
    if (m >= 1) {
        double tot = 0;
        for (int c = 0; c <= 1; c++) {
            double lr = logRc[m][c], lu = logUc[m][c];
            tot += futcnt[m][c] * (lr < lu ? lr : lu);
        }
        if (logD[m] + tot < logDT - 1e-9) return;
    }
    S[m][0] = n; G[m][m] = n;
    if (m == 0) { D[1] = n; logD[1] = log((double)n); place(1); }
    else entry(m, 0, 0);
}

int main(int argc, char **argv) {
    if (argc < 11) { fprintf(stderr, "usage: genum2 n T a job njobs splitdepth outfile check conjfile invfile\n"); return 1; }
    n = atoi(argv[1]); T = atoll(argv[2]); A_SMALL = atoi(argv[3]);
    job = atoi(argv[4]); njobs = atoi(argv[5]); splitdepth = atoi(argv[6]);
    out = fopen(argv[7], "w"); check = atoi(argv[8]);
    FILE *cf = fopen(argv[9], "r"); if (!cf || !out) { perror("open"); return 1; }
    long x; while (fscanf(cf, "%ld", &x) == 1) if (x >= 0 && x < (1 << 16)) conjset[x] = 1;
    fclose(cf);
    invout = fopen(argv[10], "w");
    htab = calloc(HSIZE, sizeof(hent));
    for (int k = 0; k < n; k++) slotcls[k] = 0;
    for (int i = 0; i < A_SMALL; i++) slotcls[2 * i + 1] = 1;
    ll p = T << (n - 1); DT = p * p; logDT = log((double)DT);
    nvals[0] = nvals[1] = 0;
    for (int v = -(n - 1); v <= n - 1; v++) {
        int r = ((v - n) % 4 + 4) % 4;
        if (r == 0) vals[0][nvals[0]++] = v; else if (r == 2) vals[1][nvals[1]++] = v;
    }
    D[0] = 1; logD[0] = 0;
    place(0);
    fclose(out);
    for (long i = 0; i < HSIZE; i++) if (htab[i].used) {
        for (int e = 0; e < 9; e++) fprintf(invout, "%lld ", htab[i].k[e]);
        fprintf(invout, "%lld\n", htab[i].cnt);
    }
    fclose(invout);
    fprintf(stderr, "n=%d T=%lld a=%d job=%d/%d leaves=%lld cands=%lld nodes:", n, T, A_SMALL, job, njobs, leaves, cands);
    for (int m = 0; m <= n; m++) fprintf(stderr, " %lld", nodes[m]);
    fprintf(stderr, "\n");
    return 0;
}
