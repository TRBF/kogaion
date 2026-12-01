/*
 * gram.c -- exhaustive enumeration of candidate Gram matrices G = R R^T of
 * n x n (+-1)-matrices R (n even, n <= 12) with det G >= (T * 2^(n-1))^2,
 * for a fixed "parity-class pattern" of the rows.
 *
 * See ../report.md, section "Completeness argument", for the proof that every
 * Gram matrix of a +-1 matrix with |det R| >= T*2^(n-1) has a representative
 * (under simultaneous row permutation + row negation) that this program
 * outputs.  Summary of what is enforced:
 *   (C1) G symmetric, G_ii = n, off-diagonal G_ij in V(cls_i,cls_j), where
 *        V(same)  = { v : v == n   (mod 4), |v| <= n-2 }
 *        V(cross) = { v : v == n+2 (mod 4), |v| <= n-2 }
 *   (C2) every leading principal minor is > 0 (G positive definite);
 *   (C3) pruning: a node (leading block G_m) is discarded only if a proven
 *        upper bound on det G of every completion is < D_T = (T*2^(n-1))^2;
 *   (C4) symmetry breaking: only matrices satisfying necessary conditions
 *        for being the lexicographic maximum (upper triangle read column by
 *        column, entry order key(v) = 2|v| + [v>0]) of their orbit under
 *        class-preserving simultaneous permutations and row/column negations
 *        ("switchings") are produced.
 * Exact integer arithmetic (__int128, fraction-free Bareiss) is used for all
 * determinants; floating point is used only in the pruning comparisons, with
 * a relative safety margin of 1e-10 (rounding errors are < 1e-14).
 *
 * usage: gram n T pattern job njobs splitdepth outfile
 *   pattern: string of length n over {E,O}; E = class 0, O = class 1
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>

typedef __int128 i128;
typedef long long ll;

#define MAXN 12
static int N, T;
static int cls[MAXN + 1];         /* 1-indexed class of position */
static int G[MAXN + 1][MAXN + 1]; /* 1-indexed */
static i128 det_[MAXN + 1];       /* det_[k] = det of leading k x k block, det_[0]=1 */
static i128 LU[MAXN + 1][MAXN + 1]; /* LU[t][k] = a^{(k-1)}_{t,k}, k<=t */
static double DT;                 /* (T*2^(N-1))^2 as double (exact, < 2^53) */
static i128 DTi;
static const int SH = 20;         /* fixed point shift for factor bounds */
static ll Fnum[MAXN + 1][2];      /* Fnum[m][c] factor bound numerator for class c after m placed */
static int nvals[2];              /* index 0: same class, 1: cross */
static int vals[2][16];
static int job, njobs, splitd;
static ll splitcount = 0;
static FILE *out;
static ll nodes[MAXN + 2], finals = 0, finals_sq = 0, cand = 0;
static ll colnodes = 0;

static int forced_same, forced_cross; /* whether 0 is excluded */

#ifdef KEYALT
/* alternative total order (validation build): nonzero entries of SMALLER magnitude rank higher, 0 lowest */
static inline int key(int v) { return v == 0 ? 0 : 2 * (16 - abs(v)) + (v > 0); }
#else
static inline int key(int v) { return 2 * abs(v) + (v > 0); }
#endif

static i128 isqrt128(i128 x) {
    if (x <= 0) return 0;
    i128 r = (i128)sqrtl((long double)x);
    while (r * r > x) r--;
    while ((r + 1) * (r + 1) <= x) r++;
    return r;
}

/* lower bound L (as floor(2^SH * L)) on min over b_P in forced values of b_P^T G_P^{-1} b_P,
   where P = placed positions 1..m whose relation to class c is forced (0 not allowed). */
static ll forced_floor(int m, int c) {
    int P[MAXN], p = 0;
    for (int j = 1; j <= m; j++) {
        int same = (cls[j] == c);
        if (same ? forced_same : forced_cross) P[p++] = j;
    }
    if (p == 0) return 0;
    /* fraction-free Gauss-Jordan on [G_P | I] -> [det I | adj] */
    i128 a[MAXN][2 * MAXN];
    for (int i = 0; i < p; i++) {
        for (int j = 0; j < p; j++) a[i][j] = G[P[i]][P[j]];
        for (int j = 0; j < p; j++) a[i][p + j] = (i == j);
    }
    i128 prev = 1;
    for (int k = 0; k < p; k++) {
        i128 piv = a[k][k];
        if (piv <= 0) { fprintf(stderr, "nonpositive pivot in forced_floor\n"); exit(3); }
        for (int i = 0; i < p; i++) {
            if (i == k) continue;
            i128 aik = a[i][k];
            for (int j = 0; j < 2 * p; j++) {
                if (j == k) continue;
                i128 num = piv * a[i][j] - aik * a[k][j];
                if (num % prev != 0) { fprintf(stderr, "inexact division GJ\n"); exit(3); }
                a[i][j] = num / prev;
            }
            a[i][k] = 0;
        }
        /* row k: scale? In fraction-free GJ, row k entries are kept; previous rows
           are updated with the formula above. */
        prev = piv;
    }
    i128 det = a[0][0];
    for (int i = 1; i < p; i++) if (a[i][i] != det) { fprintf(stderr, "GJ diag mismatch\n"); exit(3); }
#ifdef CHECKADJ
    for (int i = 0; i < p; i++) for (int j = 0; j < p; j++) {
        i128 acc = 0;
        for (int k = 0; k < p; k++) acc += a[i][p + k] * (i128)G[P[k]][P[j]];
        if (acc != (i == j ? det : 0)) { fprintf(stderr, "adj check failed\n"); exit(4); }
    }
#endif
    /* adj = a[.][p..2p-1]; min over s in {+-1}^p, s_0 = +1, of s^T adj s via Gray code */
    i128 A[MAXN][MAXN];
    for (int i = 0; i < p; i++) for (int j = 0; j < p; j++) A[i][j] = a[i][p + j];
    int s[MAXN];
    i128 w[MAXN]; /* w = A s */
    for (int i = 0; i < p; i++) s[i] = 1;
    for (int i = 0; i < p; i++) { w[i] = 0; for (int j = 0; j < p; j++) w[i] += A[i][j]; }
    i128 val = 0;
    for (int i = 0; i < p; i++) val += w[i];
    i128 best = val;
    ll lim = 1LL << (p - 1);
    for (ll g = 1; g < lim; g++) {
        int k = __builtin_ctzll(g) + 1; /* flip s_k, k in 1..p-1 */
        /* new val = val - 4 s_k (w_k - A_kk s_k) */
        i128 d = w[k] - A[k][k] * s[k];
        val = val - 4 * s[k] * d;
        int sk = s[k];
        s[k] = -sk;
        for (int i = 0; i < p; i++) w[i] += A[i][k] * (-2 * sk);
        if (val < best) best = val;
    }
    if (best <= 0) { fprintf(stderr, "nonpositive quadratic form\n"); exit(3); }
#ifdef CHECKADJ
    {   /* brute-force check of the Gray-code minimum */
        i128 bb = -1;
        for (ll msk = 0; msk < (1LL << p); msk++) {
            i128 acc = 0;
            for (int i = 0; i < p; i++) for (int j = 0; j < p; j++) {
                int si = (msk >> i & 1) ? -1 : 1, sj = (msk >> j & 1) ? -1 : 1;
                acc += A[i][j] * si * sj;
            }
            if (bb < 0 || acc < bb) bb = acc;
        }
        if (bb != best) { fprintf(stderr, "gray min mismatch\n"); exit(4); }
    }
#endif
    /* candidate 1: all |b_j| = 2 : q = 4*best/det */
    i128 f1 = ((i128)4 * best << SH) / det;
    /* candidate 2: some |b_j| >= 6 : q >= (4p+32)/Lambda, Lambda Gershgorin bound */
    ll Lam = 0;
    for (int i = 0; i < p; i++) {
        ll r = 0;
        for (int j = 0; j < p; j++) r += abs(G[P[i]][P[j]]);
        if (r > Lam) Lam = r;
    }
    i128 f2 = ((i128)(4 * p + 32) << SH) / Lam;
    return (ll)(f1 < f2 ? f1 : f2);
}

static void compute_F(int m) {
    for (int c = 0; c < 2; c++) {
        ll fl = forced_floor(m, c);
        ll F = ((ll)N << SH) - fl;
        if (F < 0) F = 0;
        Fnum[m][c] = F;
    }
}

/* product of factor bounds for positions from..N given F at level m, as double (exact ints) */
static double Fprod(int m, int from) {
    double pr = 1.0;
    for (int i = from; i <= N; i++) pr *= (double)Fnum[m][cls[i]];
    return pr;
}

static void dfs(int m);

/* column enumeration state for position x = m+1 */
static int bcolL[MAXN + 1][MAXN + 1];
static i128 colL[MAXN + 1][MAXN + 1][MAXN + 1]; /* colL[m][t][k] = a^{(k)}_{t,x}, x=m+1 */
static i128 dxL[MAXN + 1][MAXN + 1];
static double needd; /* need for det G_{m+1} : det_{m+1} * Fprod >= DT*2^(SH*r) */
static int curm;
static int lexst[MAXN + 1][2]; /* per depth copy handled via stack arrays */

static void coldfs(int t, int m, int (*st)[2], int seen_nz) {
    int x = m + 1;
    int *bcol = bcolL[m];
    i128 (*col)[MAXN + 1] = colL[m];
    i128 *dx = dxL[m];
    if (t > m) {
        /* full column chosen; det_{m+1} = dx[m] */
        for (int i = 1; i <= m; i++) { G[i][x] = G[x][i] = bcol[i]; }
        for (int k = 1; k <= m; k++) LU[x][k] = col[k][k - 1];
        LU[x][x] = dx[m];
        det_[x] = dx[m];
#ifdef CHECKADJ
        {   /* independent full Bareiss of the leading (m+1) block */
            i128 a[MAXN + 1][MAXN + 1]; int K = x;
            for (int i = 0; i < K; i++) for (int j = 0; j < K; j++) a[i][j] = G[i + 1][j + 1];
            i128 prev = 1;
            for (int k = 0; k < K - 1; k++) {
                for (int i = k + 1; i < K; i++) for (int j = k + 1; j < K; j++) {
                    i128 num = a[k][k] * a[i][j] - a[i][k] * a[k][j];
                    if (num % prev) { fprintf(stderr, "inexact chk\n"); exit(5); }
                    a[i][j] = num / prev;
                }
                prev = a[k][k];
            }
            if (a[K - 1][K - 1] != dx[m]) { fprintf(stderr, "det mismatch chk\n"); exit(5); }
        }
#endif
        dfs(x);
        return;
    }
    int rel = (cls[t] == cls[x]) ? 0 : 1;
    for (int vi = 0; vi < nvals[rel]; vi++) {
        int v = vals[rel][vi];
        colnodes++;
        /* switching condition: first nonzero entry positive */
        if (!seen_nz && v < 0) continue;
        /* lex conditions: for j in (t, m], same class as x, state 0 => compare at row t */
        int nst[MAXN + 1][2];
        int ok = 1;
        for (int j = 1; j <= m; j++) {
            nst[j][0] = st[j][0]; nst[j][1] = st[j][1];
#ifdef NOLEX
            continue;
#endif
            if (cls[j] != cls[x] || j <= t) continue; /* rows 1..j-1 only */
            for (int e = 0; e < 2; e++) {
                if (nst[j][e]) continue;
                int ev = e ? -v : v;
                int k1 = key(ev), k2 = key(G[t][j]);
                if (k1 > k2) { ok = 0; break; }
                if (k1 < k2) nst[j][e] = 1;
            }
            if (!ok) break;
        }
        if (!ok) continue;
        bcol[t] = v;
        /* Bareiss column update */
        col[t][0] = v;
        for (int k = 1; k <= t - 1; k++) {
            i128 num = det_[k] * col[t][k - 1] - LU[t][k] * col[k][k - 1];
#ifdef CHECKADJ
            if (num % det_[k - 1]) { fprintf(stderr, "inexact col\n"); exit(5); }
#endif
            col[t][k] = num / det_[k - 1];
        }
        i128 num = det_[t] * dx[t - 1] - col[t][t - 1] * col[t][t - 1];
#ifdef CHECKADJ
        if (num % det_[t - 1]) { fprintf(stderr, "inexact dx\n"); exit(5); }
#endif
        dx[t] = num / det_[t - 1];
        if (dx[t] <= 0) continue;
        /* bound: det_{m+1} <= det_m * dx[t] / det_t */
        double lhs = (double)det_[m] * (double)dx[t];
        double rhs = needd * (double)det_[t];
        if (lhs < rhs * (1.0 - 1e-10)) continue;
        coldfs(t + 1, m, nst, seen_nz || v != 0);
    }
}

static void output_final(void) {
    i128 d = det_[N];
    finals++;
    i128 s = isqrt128(d);
    if (s * s != d) return;
    finals_sq++;
    i128 unit = (i128)1 << (N - 1);
    if (s % unit != 0) return;
    ll v = (ll)(s / unit);
    if (v < T) return;
    cand++;
    fprintf(out, "%lld", v);
    for (int j = 2; j <= N; j++) for (int i = 1; i < j; i++) fprintf(out, " %d", G[i][j]);
    fprintf(out, "\n");
}

static void dfs(int m) {
    nodes[m]++;
    if (m == splitd) {
        ll idx = splitcount++;
        if (idx % njobs != job) return;
    }
    if (m == N) { output_final(); return; }
    compute_F(m);
    /* node bound */
    double pr = Fprod(m, m + 1);
    double lhs = (double)det_[m] * pr;
    double rhs = DT * ldexp(1.0, SH * (N - m));
    if (lhs < rhs * (1.0 - 1e-10)) return;
    /* need for det_{m+1}: det_{m+1} * Fprod(m, m+2) >= DT * 2^(SH*(N-m-1)) */
    double pr2 = Fprod(m, m + 2);
    double saved = needd;
    needd = DT * ldexp(1.0, SH * (N - m - 1)) / pr2; /* only used with 1e-10 margin */
    /* note: division adds <= 1 ulp; covered by margin */
    int st[MAXN + 1][2];
    memset(st, 0, sizeof st);
    dxL[m][0] = N;
    coldfs(1, m, st, 0);
    needd = saved;
}

int main(int argc, char **argv) {
    if (argc < 8) { fprintf(stderr, "usage: gram n T pattern job njobs splitdepth outfile\n"); return 1; }
    N = atoi(argv[1]); T = atoi(argv[2]);
    const char *pat = argv[3];
    job = atoi(argv[4]); njobs = atoi(argv[5]); splitd = atoi(argv[6]);
    if ((int)strlen(pat) != N || N > MAXN || N % 2) { fprintf(stderr, "bad pattern/n\n"); return 1; }
    for (int i = 1; i <= N; i++) cls[i] = (pat[i - 1] == 'O');
    out = fopen(argv[7], "w");
    if (!out) { perror("out"); return 1; }
    /* value sets, in decreasing key order (any order is fine for correctness) */
    for (int rel = 0; rel < 2; rel++) {
        int r = (rel == 0) ? (N % 4) : ((N + 2) % 4);
        int c = 0;
        for (int v = N - 2; v >= -(N - 2); v--) {
            if (((v % 4) + 4) % 4 == r) vals[rel][c++] = v;
        }
        /* sort by key descending */
        for (int i = 0; i < c; i++) for (int j = i + 1; j < c; j++)
            if (key(vals[rel][j]) > key(vals[rel][i])) { int tmp = vals[rel][i]; vals[rel][i] = vals[rel][j]; vals[rel][j] = tmp; }
        nvals[rel] = c;
    }
    forced_same = (N % 4 != 0);
    forced_cross = ((N + 2) % 4 != 0);
    i128 u = (i128)T << (N - 1);
    DTi = u * u;
    DT = (double)DTi;
    if (DTi >= ((i128)1 << 53)) { fprintf(stderr, "DT too large for exact double\n"); return 1; }
    clock_t c0 = clock();
    G[1][1] = N; for (int i = 1; i <= N; i++) G[i][i] = N;
    det_[0] = 1; det_[1] = N; LU[1][1] = N;
    dfs(1);
    double secs = (double)(clock() - c0) / CLOCKS_PER_SEC;
    fprintf(out, "# done n=%d T=%d pattern=%s job=%d/%d split=%d finals=%lld finals_sq=%lld cand=%lld colnodes=%lld secs=%.2f nodes=",
            N, T, pat, job, njobs, splitd, finals, finals_sq, cand, colnodes, secs);
    for (int m = 1; m <= N; m++) fprintf(out, "%lld%s", nodes[m], m < N ? "," : "\n");
    fclose(out);
    return 0;
}
