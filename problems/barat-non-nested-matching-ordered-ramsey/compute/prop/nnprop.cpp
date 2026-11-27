// Lazy clause generation for: 2-colouring of E(K_m) with no monochromatic non-nested n-matching.
// var(i,j) (1<=i<j<=m, lex order from 1) true = blue, false = red. Unit: edge (1,m) red (colour-swap symmetry).
// An IPASIR-UP propagator checks partial assignments: if red-assigned (resp. blue-assigned) edges contain a
// non-nested n-matching M, it adds the clause "not all of M red" (resp. blue) -- a clause of the full formula.
// All added clauses (and their reversal/colour-swap images, optional) are logged to a DIMACS file so the final
// UNSAT result can be re-certified by plain cadical+DRAT on (unit + logged clauses).
// usage: nnprop n m logfile.cnf [symx=1] [seed_cnf]
#include "../../../../tools/cadical/src/cadical.hpp"
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <deque>
#include <set>
#include <algorithm>
#include <chrono>
extern "C" int nn_find(int m, int n, const uint32_t *adj, int *out);
extern "C" int nn_find2(int m, int n, const uint32_t *adj, const uint32_t *adju, int *out);
static int UNITMODE = 0; // env NNPROP_UNIT=1: also detect matchings with exactly one unassigned edge (=> unit clause)
static int M, N, E;
static int vid[32][32]; static int vi[1024], vj[1024];
struct Prop : CaDiCaL::ExternalPropagator {
  std::vector<int> val; // 0 unassigned, 1 blue(true), -1 red(false)
  std::vector<int> trail; std::vector<size_t> lim;
  uint32_t adj[2][32]; // [0]=red,[1]=blue, bitmask over 0-based vertices
  bool dirty = true; std::deque<std::vector<int>> pending; std::vector<int> cur; size_t curpos = 0; bool inclause=false;
  std::set<std::vector<int>> seen; FILE *log; int symx; long nadded=0, nchecks=0;
  Prop(FILE *f, int s): log(f), symx(s) { val.assign(E+1,0); for(int c=0;c<2;c++) for(int i=0;i<32;i++) adj[c][i]=0; }
  void setv(int lit){ int v=abs(lit); int c = lit>0; val[v]= lit>0?1:-1; adj[c][vi[v]-1] |= 1u<<(vj[v]-1); adj[c][vj[v]-1] |= 1u<<(vi[v]-1); }
  void unsetv(int v){ int c = val[v]>0; adj[c][vi[v]-1] &= ~(1u<<(vj[v]-1)); adj[c][vj[v]-1] &= ~(1u<<(vi[v]-1)); val[v]=0; }
  void notify_assignment(const std::vector<int> &lits) override { for(int l: lits){ if(val[abs(l)]) continue; setv(l); trail.push_back(abs(l)); } dirty=true; }
  void notify_new_decision_level() override { lim.push_back(trail.size()); }
  void notify_backtrack(size_t nl) override { size_t t = lim[nl]; while(trail.size()>t){ unsetv(trail.back()); trail.pop_back(); } lim.resize(nl); dirty=true; }
  void queue_matching(const std::vector<std::pair<int,int>> &edges, int c){
    // c=0 red: clause OR(var) ; c=1 blue: clause OR(-var)
    std::vector<std::vector<std::pair<int,int>>> ms = {edges};
    if(symx){ std::vector<std::pair<int,int>> r; for(auto &e: edges){ int a=M+1-e.second, b=M+1-e.first; r.push_back({a,b}); } std::sort(r.begin(), r.end()); ms.push_back(r); }
    for(auto &mm: ms) for(int cc=0; cc<2; cc++){ if(!symx && cc!=c) continue;
      std::vector<int> cl; for(auto &e: mm) cl.push_back(cc==0 ? vid[e.first][e.second] : -vid[e.first][e.second]);
      std::sort(cl.begin(), cl.end()); if(seen.count(cl)) continue; seen.insert(cl);
      for(int l: cl) fprintf(log, "%d ", l); fprintf(log, "0\n"); nadded++;
      // deliver the one relevant to current conflict first
      if(cc==c && &mm==&ms[0]) pending.push_front(cl); else pending.push_back(cl);
    }
  }
  bool find_and_queue(const uint32_t *A, int c){
    int out[64]; nchecks++;
    if(!nn_find(M, N, A, out)) return false;
    std::vector<std::pair<int,int>> ed; for(int k=0;k<N;k++) ed.push_back({out[2*k]+1, out[2*k+1]+1});
    std::sort(ed.begin(), ed.end()); queue_matching(ed, c); return true;
  }
  bool cb_check_found_model(const std::vector<int> &model) override {
    uint32_t A[2][32] = {{0}}; for(int l: model){ int v=abs(l); if(v<1||v>E) continue; int c = l>0; A[c][vi[v]-1] |= 1u<<(vj[v]-1); A[c][vj[v]-1] |= 1u<<(vi[v]-1); }
    bool bad=false; for(int c=0;c<2;c++) bad |= find_and_queue(A[c], c);
    return !bad;
  }
  bool cb_has_external_clause(bool &forget) override {
    forget = false;
    if(pending.empty() && dirty){ dirty=false; for(int c=0;c<2;c++) find_and_queue(adj[c], c);
      if(UNITMODE && pending.empty()){
        uint32_t U[32]; for(int i=0;i<M;i++) U[i] = ((M<32?((1u<<M)-1):0xffffffffu) & ~(1u<<i)) & ~adj[0][i] & ~adj[1][i];
        for(int c=0;c<2 && pending.empty();c++){ int out[64]; nchecks++;
          if(nn_find2(M, N, adj[c], U, out)){ std::vector<std::pair<int,int>> ed; for(int k=0;k<N;k++) ed.push_back({out[2*k]+1, out[2*k+1]+1});
            std::sort(ed.begin(), ed.end()); queue_matching(ed, c); } } } }
    return !pending.empty();
  }
  int cb_add_external_clause_lit() override {
    if(!inclause){ cur = pending.front(); pending.pop_front(); curpos=0; inclause=true; }
    if(curpos < cur.size()) return cur[curpos++];
    inclause=false; return 0;
  }
  int cb_decide() override { return 0; }
  int cb_propagate() override { return 0; }
  int cb_add_reason_clause_lit(int) override { return 0; }
};
int main(int argc, char **argv){
  N=atoi(argv[1]); M=atoi(argv[2]); FILE *log=fopen(argv[3],"w"); int symx = argc>4 ? atoi(argv[4]) : 1;
  E=0; for(int i=1;i<=M;i++) for(int j=i+1;j<=M;j++){ E++; vid[i][j]=E; vi[E]=i; vj[E]=j; }
  if(getenv("NNPROP_UNIT")) UNITMODE = atoi(getenv("NNPROP_UNIT"));
  CaDiCaL::Solver s; s.set("chrono",0);
  Prop p(log, symx);
  s.connect_external_propagator(&p);
  for(int v=1; v<=E; v++) s.add_observed_var(v);
  s.add(-vid[1][M]); s.add(0);
  if(argc>5){ FILE *f=fopen(argv[5],"r"); char line[4096]; while(fgets(line,sizeof line,f)){ if(line[0]=='p'||line[0]=='c') continue; char *q=line; int l; int nread;
      while(sscanf(q,"%d%n",&l,&nread)==1){ q+=nread; s.add(l); } } fclose(f); }
  auto t0=std::chrono::steady_clock::now();
  int r = s.solve();
  double dt = std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count();
  fflush(log); fclose(log);
  printf("n=%d m=%d result=%d (10=SAT,20=UNSAT) clauses_logged=%ld checks=%ld time=%.1fs\n", N, M, r, p.nadded, p.nchecks, dt);
  if(r==10){ printf("BLUE"); for(int v=1;v<=E;v++) if(s.val(v)>0) printf(" %d-%d", vi[v], vj[v]); printf("\n"); }
  return 0;
}
