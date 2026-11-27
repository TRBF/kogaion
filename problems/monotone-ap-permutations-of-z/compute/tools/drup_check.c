/* Minimal forward DRUP checker (written for this project; independent of the solvers).
 * usage: drup_check formula.cnf proof.drup
 * Every added lemma must be RUP w.r.t. the current clause DB; deletions are applied
 * (deletion of a clause that is the reason of a top-level unit is ignored, like drat-trim).
 * Prints "VERIFIED" iff the empty clause (or a top-level conflict) is derived.
 * Exit code 0 on VERIFIED, 1 otherwise.  No RAT support (prints the failing lemma).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { int *a; int n, cap; } vec;
static void vpush(vec *v, int x) { if (v->n == v->cap) { v->cap = v->cap ? 2 * v->cap : 4; v->a = realloc(v->a, sizeof(int) * v->cap); } v->a[v->n++] = x; }

static int nvars;
static int *mem; static long memn, memcap;   /* clause store: [size][deleted][lits...] */
static vec *watches;                          /* index by lit2idx */
static signed char *val;                      /* per var: 0 unassigned, 1 true, -1 false */
static int *trail; static int trailn, qhead;
static int *reason;                           /* clause offset of top-level reason, -1 */
static int conflict_top = 0;

#define L2I(l) ((l) > 0 ? 2 * (l) : 2 * (-(l)) + 1)
static inline int litval(int l) { int v = val[abs(l)]; return l > 0 ? v : -v; }

/* hash table of clauses for deletion */
#define HBITS 22
static vec htab[1 << HBITS];
static unsigned hashc(int *l, int n) { unsigned s = 0, x = 0, p = 1; for (int i = 0; i < n; i++) { s += (unsigned)l[i]; x ^= (unsigned)l[i] * 2654435761u; p *= (unsigned)(l[i] * 2 + 1); } return (s * 31 + x * 17 + p) & ((1u << HBITS) - 1); }
static int cmpint(const void *a, const void *b) { int x = *(int *)a, y = *(int *)b; return (x > y) - (x < y); }

static void assign(int l, int r) { val[abs(l)] = l > 0 ? 1 : -1; trail[trailn++] = l; reason[abs(l)] = r; }

/* propagate from qhead; return 1 on conflict */
static int propagate(void) {
  while (qhead < trailn) {
    int fl = -trail[qhead++];  /* literal that became false */
    vec *w = &watches[L2I(fl)];
    int i = 0, j = 0;
    while (i < w->n) {
      int c = w->a[i++];
      int *cl = mem + c; int sz = cl[0]; int *lits = cl + 2;
      if (cl[1]) continue; /* deleted: drop watch */
      if (lits[0] == fl) { lits[0] = lits[1]; lits[1] = fl; }
      if (litval(lits[0]) == 1) { w->a[j++] = c; continue; }
      int found = 0;
      for (int k = 2; k < sz; k++) if (litval(lits[k]) != -1) {
        int t = lits[1]; lits[1] = lits[k]; lits[k] = t;
        vpush(&watches[L2I(lits[1])], c); found = 1; break; }
      if (found) continue;
      w->a[j++] = c;
      if (litval(lits[0]) == -1) { while (i < w->n) w->a[j++] = w->a[i++]; w->n = j; return 1; }
      assign(lits[0], c);
    }
    w->n = j;
  }
  return 0;
}

static void backtrack(int to) { while (trailn > to) { int l = trail[--trailn]; val[abs(l)] = 0; reason[abs(l)] = -1; } qhead = to; }

static int add_clause(int *l, int n) {  /* returns 1 if top-level conflict */
  qsort(l, n, sizeof(int), cmpint);
  int m = 0; for (int i = 0; i < n; i++) if (m == 0 || l[i] != l[m - 1]) l[m++] = l[i];
  n = m;
  for (int i = 0; i + 1 < n; i++) if (l[i] == -l[i + 1]) return 0; /* tautology */
  if (memn + n + 2 > memcap) { memcap = (memn + n + 2) * 2; mem = realloc(mem, sizeof(int) * memcap); }
  long c = memn; mem[c] = n; mem[c + 1] = 0; memcpy(mem + c + 2, l, sizeof(int) * n); memn += n + 2;
  int *lits = mem + c + 2;
  vpush(&htab[hashc(lits, n)], (int)c);
  if (n == 0) return 1;
  /* move non-false literals to the front */
  int k = 0; for (int i = 0; i < n; i++) if (litval(lits[i]) != -1) { int t = lits[k]; lits[k] = lits[i]; lits[i] = t; k++; }
  if (k == 0) return 1;
  if (n == 1 || k == 1) {
    if (n >= 2) { vpush(&watches[L2I(lits[0])], (int)c); vpush(&watches[L2I(lits[1])], (int)c); }
    if (litval(lits[0]) == 0) { assign(lits[0], (int)c); if (propagate()) return 1; }
    return 0;
  }
  vpush(&watches[L2I(lits[0])], (int)c); vpush(&watches[L2I(lits[1])], (int)c);
  return 0;
}

static void del_clause(int *l, int n) {
  qsort(l, n, sizeof(int), cmpint);
  int m = 0; for (int i = 0; i < n; i++) if (m == 0 || l[i] != l[m - 1]) l[m++] = l[i];
  n = m;
  /* clause literals are permuted in storage, so compare as sorted copies */
  vec *b = &htab[hashc(l, n)];
  static int tmp[1 << 16];
  for (int i = 0; i < b->n; i++) {
    int c = b->a[i]; int *cl = mem + c;
    if (cl[0] != n || cl[1]) continue;
    memcpy(tmp, cl + 2, sizeof(int) * n); qsort(tmp, n, sizeof(int), cmpint);
    if (memcmp(tmp, l, sizeof(int) * n)) continue;
    /* is it a reason? */
    for (int k = 0; k < n; k++) if (litval(cl[2 + k]) == 1 && reason[abs(cl[2 + k])] == c) return;
    cl[1] = 1; b->a[i] = b->a[--b->n]; return;
  }
}

static int read_clause(FILE *f, vec *v, int *isdel) {
  int ch; v->n = 0; *isdel = 0;
  for (;;) {
    ch = fgetc(f);
    if (ch == EOF) return 0;
    if (ch == 'c' || ch == 'p') { while (ch != '\n' && ch != EOF) ch = fgetc(f); continue; }
    if (ch == 'd') { *isdel = 1; continue; }
    if (ch == ' ' || ch == '\n' || ch == '\t' || ch == '\r') continue;
    ungetc(ch, f); break;
  }
  int x;
  while (fscanf(f, "%d", &x) == 1) { if (x == 0) return 1; vpush(v, x); }
  return 0;
}

int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage\n"); return 2; }
  FILE *f = fopen(argv[1], "r"); if (!f) return 2;
  char line[256]; int ncl = 0;
  while (fgets(line, sizeof line, f)) if (line[0] == 'p') { sscanf(line, "p cnf %d %d", &nvars, &ncl); break; }
  int maxv = nvars + 1000000; /* allow proof variables beyond formula */
  watches = calloc(2 * (size_t)maxv + 2, sizeof(vec));
  val = calloc(maxv + 1, 1); trail = malloc(sizeof(int) * (maxv + 1)); reason = malloc(sizeof(int) * (maxv + 1));
  for (int i = 0; i <= maxv; i++) reason[i] = -1;
  vec v = {0}; int isdel; long nin = 0;
  while (read_clause(f, &v, &isdel)) {
    for (int i = 0; i < v.n; i++) if (abs(v.a[i]) > maxv) { fprintf(stderr, "var too large\n"); return 2; }
    nin++; if (add_clause(v.a, v.n)) { conflict_top = 1; }
  }
  fclose(f);
  fprintf(stderr, "read %ld clauses (header says %d), %d vars\n", nin, ncl, nvars);
  if (nin != ncl) { printf("HEADER MISMATCH\n"); return 1; }
  if (conflict_top) { printf("VERIFIED (formula refuted by unit propagation)\n"); return 0; }
  FILE *p = fopen(argv[2], "r"); if (!p) return 2;
  long nl = 0, nd = 0;
  while (read_clause(p, &v, &isdel)) {
    for (int i = 0; i < v.n; i++) if (abs(v.a[i]) > maxv) { fprintf(stderr, "var too large\n"); return 2; }
    if (isdel) { nd++; del_clause(v.a, v.n); continue; }
    nl++;
    int save = trailn; int conf = 0;
    for (int i = 0; i < v.n && !conf; i++) {
      int lv = litval(v.a[i]);
      if (lv == 1) { conf = 1; break; }       /* lemma satisfied -> trivially implied */
      if (lv == 0) assign(-v.a[i], -1);
    }
    if (!conf) conf = propagate();
    backtrack(save);
    if (!conf) { printf("FAILED at lemma %ld:", nl); for (int i = 0; i < v.n; i++) printf(" %d", v.a[i]); printf("\n"); return 1; }
    if (add_clause(v.a, v.n)) { printf("VERIFIED (%ld lemmas, %ld deletions)\n", nl, nd); return 0; }
    if (v.n == 0) { printf("VERIFIED (%ld lemmas, %ld deletions)\n", nl, nd); return 0; }
  }
  printf("NOT VERIFIED: no empty clause (%ld lemmas)\n", nl);
  return 1;
}
