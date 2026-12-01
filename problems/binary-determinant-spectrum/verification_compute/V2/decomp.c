/*
 * V2 decomposer: decide whether a given n x n integer matrix G equals R R^T for some +-1 matrix R.
 *
 * Normal form (complete): negate columns so row 0 is all +1; sort columns in decreasing
 * lexicographic order of (R[0][c], R[1][c], ..., R[n-1][c]) with +1 > -1.  Then for each row i
 * and each maximal block of columns that agree on rows 0..i-1, row i restricted to the block is
 * (+1,...,+1,-1,...,-1).  Row i is therefore given by the counts x_f in [0,w_f] of +1's per block,
 * subject to sum_f sgn_f(j) (2 x_f - w_f) = G[i][j] for all j < i.
 *
 * input lines: "... | g01 g02 ... (upper triangle row-major)"; first token = v (echoed)
 * output: "<line#> <v> DECOMP|NONE|ABORT nodes" ; for DECOMP the rows of R are printed too.
 * usage: decomp n [maxnodes] < file
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXN 16
#define MAXB 64
static int n;
static int G[MAXN][MAXN];
static long long nodes, maxnodes;
static int aborted;

/* blocks per level: size and sign on each previous row */
static int nb[MAXN + 1];
static int bw[MAXN + 1][MAXB];
static signed char bs[MAXN + 1][MAXB][MAXN];
static int xs[MAXN][MAXB];
static int R[MAXN][MAXN];

static int row(int i);

static int choose(int i, int f, int *part, int wrem) {
    if (aborted) return 0;
    if (++nodes > maxnodes) { aborted = 1; return 0; }
    int B = nb[i];
    if (f == B) {
        for (int j = 0; j < i; j++) if (part[j] != G[i][j]) return 0;
        /* build next level blocks */
        int k = 0;
        for (int g = 0; g < B; g++) {
            int w = bw[i][g], x = xs[i][g];
            if (x > 0) { bw[i + 1][k] = x; memcpy(bs[i + 1][k], bs[i][g], i); bs[i + 1][k][i] = 1; k++; }
            if (w - x > 0) { bw[i + 1][k] = w - x; memcpy(bs[i + 1][k], bs[i][g], i); bs[i + 1][k][i] = -1; k++; }
        }
        nb[i + 1] = k;
        return row(i + 1);
    }
    int w = bw[i][f];
    int wr = wrem - w;
    int np[MAXN];
    for (int x = w; x >= 0; x--) {
        int ok = 1;
        for (int j = 0; j < i; j++) {
            np[j] = part[j] + bs[i][f][j] * (2 * x - w);
            int d = G[i][j] - np[j];
            if (d > wr || d < -wr) { ok = 0; break; }
        }
        if (!ok) continue;
        xs[i][f] = x;
        if (choose(i, f + 1, np, wr)) return 1;
        if (aborted) return 0;
    }
    return 0;
}

static int row(int i) {
    if (i == n) return 1;
    int part[MAXN] = {0};
    return choose(i, 0, part, n);
}

int main(int argc, char **argv) {
    n = atoi(argv[1]);
    maxnodes = argc > 2 ? atoll(argv[2]) : 2000000000LL;
    char line[8192];
    long ln = 0;
    while (fgets(line, sizeof line, stdin)) {
        ln++;
        char *bar = strchr(line, '|');
        if (!bar) continue;
        long v = atol(line);
        char *p = bar + 1;
        for (int i = 0; i < n; i++) G[i][i] = n;
        for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) { G[i][j] = G[j][i] = (int)strtol(p, &p, 10); }
        nodes = 0; aborted = 0;
        nb[0] = 1; bw[0][0] = n;
        /* row 0 all +1: handled as level-0 choice with x forced = n via constraints? do it directly */
        nb[1] = 1; bw[1][0] = n; bs[1][0][0] = 1;
        int found = row(1);
        printf("%ld %ld %s %lld\n", ln, v, found ? "DECOMP" : (aborted ? "ABORT" : "NONE"), nodes);
        if (found) {
            /* reconstruct R from block structure at level n */
            int c = 0;
            for (int g = 0; g < nb[n]; g++)
                for (int t = 0; t < bw[n][g]; t++, c++)
                    for (int i = 0; i < n; i++) R[i][c] = bs[n][g][i];
            printf("R");
            for (int i = 0; i < n; i++) { printf(" "); for (int cc = 0; cc < n; cc++) printf("%c", R[i][cc] > 0 ? '+' : '-'); }
            printf("\n");
        }
        fflush(stdout);
    }
    return 0;
}
