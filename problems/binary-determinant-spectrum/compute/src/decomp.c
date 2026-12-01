/*
 * decomp.c -- decide whether a given n x n integer matrix G equals R R^T for some
 * n x n (+-1)-matrix R.  Exhaustive "frame" backtracking (cf. Orrick 2005,
 * Brent-Orrick-Osborn-Zimmermann 2011 Sec. 4).
 *
 * Completeness: R R^T is invariant under (i) negating columns of R and
 * (ii) permuting columns of R.  By (i) we may assume row 1 of R is all +1.
 * Rows are fixed one at a time (in a static order).  After rows r_1..r_{k-1}
 * are fixed, the columns are partitioned into "frames" = maximal sets of
 * columns that are identical on the fixed rows.  Any permutation of columns
 * inside a frame leaves the fixed rows unchanged, so for the next row we may
 * assume that inside every frame the +1 entries come first; the row is then
 * determined by the vector (x_f) = number of +1's in frame f, 0 <= x_f <= w_f.
 * The constraints r_i . r_k = G_ik (i < k) are linear in x:
 *      sum_f c_i(f) (2 x_f - w_f) = G_ik .
 * We enumerate ALL integer solutions x (interval pruning only discards x that
 * violate some constraint), so every R (up to the column symmetries above,
 * which do not change R R^T) is reached.  Hence "no solution found" is a proof
 * that G is not the Gram matrix of a +-1 matrix.
 *
 * input lines: v g12 g13 g23 g14 ... (upper triangle column by column, n given on cmdline)
 * output lines: idx v result nodes [R as n strings of +/-]
 * usage: decomp n infile outfile [maxnodes]   (maxnodes = 0 -> unlimited)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXN 12
typedef long long ll;
static int N;
static int G[MAXN][MAXN];
static int R[MAXN][MAXN];
static int order[MAXN];
static ll nodes, maxnodes;
static int found, aborted;

/* frames for current level: stored per level */
static int fstart[MAXN + 1][MAXN + 1], fwid[MAXN + 1][MAXN + 1], nfr[MAXN + 1];

static void rowsearch(int k);

void xdfs_level(int k, int f, int *s, int (*cf)[MAXN + 1], int *tg, int (*sp)[MAXN + 2], int (*sn)[MAXN + 2], int *xsl);

static void rowsearch(int k) {
    if (found || aborted) return;
    if (k == N) { found = 1; return; }
    int r = order[k];
    int F = nfr[k];
    /* set up constraints */
    int tg[MAXN], cf[MAXN][MAXN + 1], sp[MAXN][MAXN + 2], sn[MAXN][MAXN + 2];
    for (int i = 0; i < k; i++) {
        int ri = order[i];
        int sumcw = 0;
        for (int g = 0; g < F; g++) {
            cf[i][g] = R[ri][fstart[k][g]];
            sumcw += cf[i][g] * fwid[k][g];
        }
        int num = G[ri][r] + sumcw;
        if (num & 1) return; /* parity impossible */
        tg[i] = num / 2;
        sp[i][F] = 0; sn[i][F] = 0;
        for (int g = F - 1; g >= 0; g--) {
            sp[i][g] = sp[i][g + 1] + (cf[i][g] > 0 ? fwid[k][g] : 0);
            sn[i][g] = sn[i][g + 1] + (cf[i][g] < 0 ? fwid[k][g] : 0);
        }
        if (tg[i] > sp[i][0] || tg[i] < -sn[i][0]) return;
    }
    int s[MAXN] = {0};
    int xsl[MAXN + 1];
    xdfs_level(k, 0, s, cf, tg, sp, sn, xsl);
}

/* per-level version (all state passed explicitly) */
void xdfs_level(int k, int f, int *s, int (*cf)[MAXN + 1], int *tg, int (*sp)[MAXN + 2], int (*sn)[MAXN + 2], int *xsl) {
    if (found || aborted) return;
    int F = nfr[k];
    if (f == F) {
        for (int i = 0; i < k; i++) if (s[i] != tg[i]) return;
        int r = order[k];
        for (int g = 0; g < F; g++)
            for (int c = 0; c < fwid[k][g]; c++) R[r][fstart[k][g] + c] = (c < xsl[g]) ? 1 : -1;
        int nf = 0;
        for (int g = 0; g < F; g++) {
            if (xsl[g] > 0) { fstart[k + 1][nf] = fstart[k][g]; fwid[k + 1][nf] = xsl[g]; nf++; }
            if (xsl[g] < fwid[k][g]) { fstart[k + 1][nf] = fstart[k][g] + xsl[g]; fwid[k + 1][nf] = fwid[k][g] - xsl[g]; nf++; }
        }
        nfr[k + 1] = nf;
        rowsearch(k + 1);
        return;
    }
    int w = fwid[k][f];
    for (int x = 0; x <= w; x++) {
        nodes++;
        if (maxnodes && nodes > maxnodes) { aborted = 1; return; }
        int ns[MAXN];
        int ok = 1;
        for (int i = 0; i < k; i++) {
            ns[i] = s[i] + cf[i][f] * x;
            int rem = tg[i] - ns[i];
            if (rem > sp[i][f + 1] || rem < -sn[i][f + 1]) { ok = 0; break; }
        }
        if (!ok) continue;
        xsl[f] = x;
        xdfs_level(k, f + 1, ns, cf, tg, sp, sn, xsl);
        if (found || aborted) return;
    }
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: decomp n infile outfile [maxnodes]\n"); return 1; }
    N = atoi(argv[1]);
    FILE *in = fopen(argv[2], "r"), *out = fopen(argv[3], "w");
    if (!in || !out) { perror("open"); return 1; }
    maxnodes = (argc > 4) ? atoll(argv[4]) : 0;
    char line[4096];
    ll idx = 0;
    while (fgets(line, sizeof line, in)) {
        if (line[0] == '#' || line[0] == '\n') continue;
        char *p = line;
        long v = strtol(p, &p, 10);
        for (int i = 0; i < N; i++) G[i][i] = N;
        for (int j = 1; j < N; j++) for (int i = 0; i < j; i++) { G[i][j] = G[j][i] = (int)strtol(p, &p, 10); }
        for (int i = 0; i < N; i++) order[i] = i;
        /* row 0 all +1 */
        for (int c = 0; c < N; c++) R[order[0]][c] = 1;
        nfr[1] = 1; fstart[1][0] = 0; fwid[1][0] = N;
        nodes = 0; found = 0; aborted = 0;
        rowsearch(1);
        fprintf(out, "%lld %ld %s %lld", idx, v, found ? "DECOMP" : (aborted ? "ABORT" : "NONE"), nodes);
        if (found) {
            fprintf(out, " ");
            for (int i = 0; i < N; i++) { for (int c = 0; c < N; c++) fputc(R[i][c] > 0 ? '+' : '-', out); if (i < N - 1) fputc('/', out); }
        }
        fputc('\n', out);
        fflush(out);
        idx++;
    }
    fclose(out);
    return 0;
}
