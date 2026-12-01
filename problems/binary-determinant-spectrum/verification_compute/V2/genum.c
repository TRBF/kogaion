/*
 * V2 independent Gram enumerator (greedy max-residual vertex ordering).
 *
 * Enumerates (up to switching and the greedy-order symmetry breaking described
 * in verification_V2.md) every n x n integer symmetric positive definite matrix G with
 *   - diagonal n,
 *   - a 2-class partition of the vertices (class of vertex 0 := 0) such that
 *     G_ij == n (mod 4) for same class and G_ij == n+2 (mod 4) for different class,
 *     |G_ij| <= n-2,
 *   - det G >= DT := (T * 2^(n-1))^2,
 *   - vertices ordered greedily: for every k, det G[0..k-1, x] <= det G[0..k] for all x>k
 *     (equivalently vertex k maximises the Schur residual at stage k),
 *   - switching normal form: the first nonzero entry of column x above the diagonal is > 0.
 * Every Gram matrix R R^T of an n x n +-1 matrix R with |det R| >= T 2^(n-1) has such a form.
 *
 * Exact integer arithmetic: fraction-free Bareiss on the bordered matrix (__int128).
 * Pruning bound (greedy Hadamard): det G <= D_m * s^(n-m) where s is an upper bound on the
 * residual of vertex m at stage m; compared in double logs with a 1e-9 safety margin.
 *
 * usage: genum n T job njobs splitdepth outfile [check]
 * output lines: v a d1..? : "v a tr2 tr3 tr4 tr5 tr6 tr7 tr8 | upper-triangle (row-major)"
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

typedef __int128 i128;
typedef long long ll;

#define MAXN 16
static int n;
static ll T;
static ll DT;          /* (T*2^(n-1))^2 */
static double logDT;
static int job, njobs, splitdepth;
static long long splitctr = 0;
static int check = 0;
static FILE *out;

static int G[MAXN][MAXN];
static int cls[MAXN];
static ll D[MAXN + 1];             /* D[k] = det G[0..k-1] */
static ll A[MAXN][MAXN][MAXN];     /* A[x][k][l] = a^{(k)}_{l,x} = det G[{0..k-1,l},{0..k-1,x}], l>=k, l<x */
static ll S[MAXN][MAXN + 1];       /* S[x][k] = det G[{0..k-1,x}] */
static double logD[MAXN + 1];
static double logU[MAXN + 1];   /* log of parity upper bound on residuals of all future vertices at stage m */

static long long nodes[MAXN + 1];
static long long leaves = 0, cands = 0;

static int same_vals[8], nsame;
static int cross_vals[8], ncross;

static ll exactdiv(i128 num, ll den) {
    if (check) {
        if (den == 0 || num % den != 0) { fprintf(stderr, "INEXACT DIVISION\n"); exit(3); }
    }
    i128 q = num / den;
    if (check && (q > (i128)4000000000000000000LL || q < -(i128)4000000000000000000LL)) {
        fprintf(stderr, "OVERFLOW\n"); exit(3);
    }
    return (ll)q;
}

static ll isqrt_ll(ll x) {
    ll r = (ll)sqrt((double)x);
    while (r * r > x) r--;
    while ((r + 1) * (r + 1) <= x) r++;
    return r;
}

/* exact determinant by Bareiss of full matrix for check mode */
static ll fulldet(int m) {
    i128 M[MAXN][MAXN];
    for (int i = 0; i < m; i++) for (int j = 0; j < m; j++) M[i][j] = G[i][j];
    i128 prev = 1; int sign = 1;
    for (int k = 0; k < m - 1; k++) {
        if (M[k][k] == 0) {
            int p = -1;
            for (int i = k + 1; i < m; i++) if (M[i][k] != 0) { p = i; break; }
            if (p < 0) return 0;
            for (int j = 0; j < m; j++) { i128 t = M[k][j]; M[k][j] = M[p][j]; M[p][j] = t; }
            sign = -sign;
        }
        for (int i = k + 1; i < m; i++)
            for (int j = k + 1; j < m; j++) {
                i128 num = M[k][k] * M[i][j] - M[i][k] * M[k][j];
                if (num % prev != 0) { fprintf(stderr, "fulldet inexact\n"); exit(3); }
                M[i][j] = num / prev;
            }
        prev = M[k][k];
    }
    return (ll)(sign * M[m - 1][m - 1]);
}

static unsigned char conjset[1 << 16];
/* invariant hash table: keys (v,a,tr2..tr8) */
#define HSIZE (1 << 18)
typedef struct { ll k[9]; ll cnt; int used; } hent;
static hent *htab;
static long long hused = 0;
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
static FILE *invout;

static void emit(void) {
    ll d = D[n];
    if (d < DT) return;
    ll r = isqrt_ll(d);
    if (r * r != d) return;
    ll p2 = 1LL << (n - 1);
    if (r % p2 != 0) return;
    ll v = r / p2;
    cands++;
    int a = 0; for (int i = 0; i < n; i++) a += cls[i];
    if (a > n - a) a = n - a;
    /* traces of powers 2..8 */
    i128 P[MAXN][MAXN], Q[MAXN][MAXN];
    for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) P[i][j] = G[i][j];
    i128 tr[9];
    for (int e = 2; e <= 8; e++) {
        for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) {
            i128 s = 0; for (int k = 0; k < n; k++) s += P[i][k] * G[k][j];
            Q[i][j] = s;
        }
        memcpy(P, Q, sizeof(P));
        i128 t = 0; for (int i = 0; i < n; i++) t += P[i][i];
        tr[e] = t;
    }
    ll key[9]; key[0] = v; key[1] = a; for (int e = 2; e <= 8; e++) key[e] = (ll)tr[e];
    inv_add(key);
    if (!(v < (1 << 16) && conjset[v])) {
        fprintf(out, "%lld %d", v, a);
        for (int e = 2; e <= 8; e++) fprintf(out, " %lld", (ll)tr[e]);
        fprintf(out, " |");
        for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) fprintf(out, " %d", G[i][j]);
        fprintf(out, "\n");
    }
    if (check) {
        ll fd = fulldet(n);
        if (fd != d) { fprintf(stderr, "DET MISMATCH %lld %lld\n", fd, d); exit(3); }
    }
}

static void place(int m);

/* choose entry l of column x=m (G[l][m]); firstnz: whether a nonzero entry already chosen */
static long long ecount[MAXN][MAXN+1];
static void entry(int m, int l, int firstnz) {
    ecount[m][l]++;
    if (l == m) {
        /* column complete: D[m+1] = S[m][m] */
        D[m + 1] = S[m][m];
        logD[m + 1] = log((double)D[m + 1]);
        G[m][m] = n;
        if (check) {
            ll fd = fulldet(m + 1);
            if (fd != D[m + 1]) { fprintf(stderr, "LEADING MINOR MISMATCH\n"); exit(3); }
        }
        place(m + 1);
        return;
    }
    int *vals; int nv;
    if (cls[l] == cls[m]) { vals = same_vals; nv = nsame; } else { vals = cross_vals; nv = ncross; }
    for (int t = 0; t < nv; t++) {
        int b = vals[t];
        if (!firstnz && b < 0) continue;      /* switching normal form */
        G[l][m] = G[m][l] = b;
        /* compute A[m][k][l] for k = 0..l */
        A[m][0][l] = b;
        for (int k = 0; k < l; k++) {
            /* a^{(k+1)}_{l,x} = (D[k+1] a^{(k)}_{l,x} - a^{(k)}_{l,k} a^{(k)}_{k,x}) / D[k] ;
               a^{(k)}_{l,k} = a^{(k)}_{k,l} = A[l][k][k] (stored when vertex l placed) */
            i128 num = (i128)D[k + 1] * A[m][k][l] - (i128)A[l][k][k] * A[m][k][k];
            A[m][k + 1][l] = exactdiv(num, D[k]);
        }
        /* S[m][l+1] = (D[l+1] S[m][l] - (a^{(l)}_{l,x})^2) / D[l] */
        i128 num = (i128)D[l + 1] * S[m][l] - (i128)A[m][l][l] * A[m][l][l];
        ll s = exactdiv(num, D[l]);
        if (s <= 0) continue;                       /* not positive definite */
        if (l + 1 < m && s > D[l + 2]) continue;    /* greedy order violated at stage l+1 */
#ifdef TIE
        if (l + 1 < m && l + 1 >= 1 && s == D[l + 2]) {
            /* tie at stage k=l+1 between x=m and vertex k: require key(x) <= key(k),
               key(y) = (-cls[y], G[0..k-1][y] lexicographically) */
            int k = l + 1, cmp = 0;
            if (cls[m] != cls[k]) cmp = (cls[m] > cls[k]) ? -1 : 1;
            else for (int j = 0; j < k; j++) {
                if (G[j][m] != G[j][k]) { cmp = (G[j][m] < G[j][k]) ? -1 : 1; break; }
            }
            if (cmp > 0) continue;
        }
#endif
        S[m][l + 1] = s;
        /* bound: det G <= D[m] * (s / D[l+1])^(n-m) */
        double ls = log((double)s) - logD[l + 1];
#ifdef PAR
        double lf = ls < logU[m] ? ls : logU[m];
        double lb = logD[m] + ls + (double)(n - m - 1) * lf;
#else
        double lb = logD[m] + (double)(n - m) * ls;
#endif
        if (lb < logDT - 1e-9) continue;
        entry(m, l + 1, firstnz || b != 0);
    }
    G[l][m] = G[m][l] = 0;
}

static void place(int m) {
    nodes[m]++;
    if (m == splitdepth) {
        long long c = splitctr++;
        if (c % njobs != job) return;
    }
    if (m == n) { leaves++; emit(); return; }
    /* greedy bound before choosing: all future residuals <= D[m]/D[m-1] */
    if (m >= 1) {
        double lr = logD[m] - logD[m - 1];
#ifdef PAR
        /* parity bound: future vertex y of class c has |G_jy| >= 2 for placed j of class 1-c;
           residual_y <= n - 4p/lambda_max(G_PP) <= n - 4p/Gershgorin(G_PP) */
        double U = 0;
        for (int c = 0; c <= 1; c++) {
            int P[MAXN], p = 0;
            for (int i = 0; i < m; i++) if (cls[i] != c) P[p++] = i;
            double u = (double)n;
            if (p > 0) {
                int gmax = 0;
                for (int i = 0; i < p; i++) {
                    int rs = 0; for (int j = 0; j < p; j++) rs += abs(G[P[i]][P[j]]);
                    if (rs > gmax) gmax = rs;
                }
                u = (double)n - 4.0 * p / (double)gmax;
            }
            if (u > U) U = u;
        }
        logU[m] = log(U) + 1e-9;
        if (logU[m] < lr) lr = logU[m];
#endif
        double lb = logD[m] + (double)(n - m) * lr;
        if (lb < logDT - 1e-9) return;
    }
    for (int c = 0; c <= 1; c++) {
        if (m == 0 && c == 1) continue;
        cls[m] = c;
        S[m][0] = n;
        G[m][m] = n;
        if (m == 0) {
            D[1] = n; logD[1] = log((double)n);
            place(1);
        } else {
            entry(m, 0, 0);
        }
    }
}

int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "usage: genum n T job njobs splitdepth outfile [check]\n"); return 1; }
    n = atoi(argv[1]); T = atoll(argv[2]); job = atoi(argv[3]); njobs = atoi(argv[4]);
    splitdepth = atoi(argv[5]);
    out = fopen(argv[6], "w");
    if (!out) { perror("open"); return 1; }
    if (argc > 7) check = atoi(argv[7]);
    /* argv[8]: file of conjectured values (whitespace separated); argv[9]: invariant output */
    if (argc > 9) {
        FILE *cf = fopen(argv[8], "r"); if (!cf) { perror("conj"); return 1; }
        long x; while (fscanf(cf, "%ld", &x) == 1) if (x >= 0 && x < (1 << 16)) conjset[x] = 1;
        fclose(cf);
        invout = fopen(argv[9], "w"); if (!invout) { perror("inv"); return 1; }
    }
    htab = calloc(HSIZE, sizeof(hent));
    ll p = T << (n - 1);
    DT = p * p;
    logDT = log((double)DT);
    /* allowed off-diagonal values */
    nsame = ncross = 0;
    for (int v = -(n - 1); v <= n - 1; v++) {
        int r = ((v - n) % 4 + 4) % 4;
        if (r == 0) same_vals[nsame++] = v;
        else if (r == 2) cross_vals[ncross++] = v;
    }
    D[0] = 1; logD[0] = 0;
    place(0);
    fclose(out);
    if (invout) {
        for (long i = 0; i < HSIZE; i++) if (htab[i].used) {
            for (int e = 0; e < 9; e++) fprintf(invout, "%lld ", htab[i].k[e]);
            fprintf(invout, "%lld\n", htab[i].cnt);
        }
        fclose(invout);
    }
    fprintf(stderr, "n=%d T=%lld job=%d/%d leaves=%lld cands=%lld nodes:", n, T, job, njobs, leaves, cands);
    for (int m = 0; m <= n; m++) fprintf(stderr, " %lld", nodes[m]);
    fprintf(stderr, "\n");
    if (getenv("PROF")) for (int m = 1; m < n; m++) { fprintf(stderr, "m=%d:", m); for (int l = 0; l <= m; l++) fprintf(stderr, " %lld", ecount[m][l]); fprintf(stderr, "\n"); }
    return 0;
}
