// HEURISTIC simulated annealing for counterexamples to Salia's conjecture (|A|=n).
// State: m B-vertices (bitmasks over [n]). cost = W*deficiency(dHp) + #rainbow Ham cycles (cycles through 0, one orientation).
// A state with cost 0 is a counterexample (dHp holds, no 2n-cycle); it is printed and must be re-verified independently.
// usage: ./sa n seed iters [mmax]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#define MAXB 64
int n, m, mmax; uint32_t B[MAXB];
int ncyc; int cyc[6000][12]; // edges as masks
uint64_t rng_s;
static inline uint64_t rnd(){ rng_s ^= rng_s<<13; rng_s ^= rng_s>>7; rng_s ^= rng_s<<17; return rng_s; }
int perm[12], used[12];
void gen(int k){ if(k==n){ if(perm[1]<perm[n-1]){ for(int i=0;i<n;i++) cyc[ncyc][i]=(1<<perm[i])|(1<<perm[(i+1)%n]); ncyc++; } return; }
  for(int v=1;v<n;v++) if(!used[v]){ used[v]=1; perm[k]=v; gen(k+1); used[v]=0; } }
int deficiency(){ int D=0; for(int S=0;S<(1<<n);S++){ int k=__builtin_popcount(S); if(k<2) continue; int c=0; for(int i=0;i<m;i++) if(__builtin_popcount(B[i]&S)>=2) c++; if(c<k) D+=k-c; } return D; }
uint64_t cand[12]; int matchB[MAXB]; uint64_t vis;
int aug(int e){ uint64_t c=cand[e]&~vis; while(c){ int b=__builtin_ctzll(c); c&=c-1; vis|=1ULL<<b; if(matchB[b]<0||aug(matchB[b])){ matchB[b]=e; return 1; } } return 0; }
int rainbow(int ci){ for(int i=0;i<n;i++){ uint64_t c=0; for(int b=0;b<m;b++) if((B[b]&cyc[ci][i])==cyc[ci][i]) c|=1ULL<<b; cand[i]=c; if(!c) return 0; }
  for(int b=0;b<m;b++) matchB[b]=-1; for(int i=0;i<n;i++){ vis=0; if(!aug(i)) return 0; } return 1; }
int countR(){ int R=0; for(int c=0;c<ncyc;c++) R+=rainbow(c); return R; }
int main(int argc,char**argv){ n=atoi(argv[1]); rng_s=atoll(argv[2])*2654435761ULL+1; long iters=atol(argv[3]); mmax=argc>4?atoi(argv[4]):3*n;
  perm[0]=0; used[0]=1; gen(1);
  int full=(1<<n)-1; m=n+2; for(int i=0;i<m;i++){ B[i]=0; while(__builtin_popcount(B[i])<2) B[i]=rnd()&full; }
  int W=20; double T=2.0; int D=deficiency(), R=countR(); double cost=W*D+R; double best=1e18;
  for(long it=0; it<iters; it++){
    uint32_t save[MAXB]; int msave=m; memcpy(save,B,sizeof(uint32_t)*m);
    int mv=rnd()%10;
    if(mv<7){ int i=rnd()%m; B[i]^=1u<<(rnd()%n); }
    else if(mv<8 && m<mmax){ B[m]=rnd()&full; m++; }
    else if(mv<9 && m>n){ int i=rnd()%m; B[i]=B[m-1]; m--; }
    else { int i=rnd()%m; B[i]=rnd()&full; }
    int D2=deficiency(); int R2 = (W*D2 > cost+ 30*T) ? 100000 : countR(); double c2=W*D2+R2;
    if(c2<=cost || exp((cost-c2)/T) > (rnd()%1000000)/1e6){ cost=c2; D=D2; R=R2; } else { m=msave; memcpy(B,save,sizeof(uint32_t)*m); }
    if(cost<best){ best=cost; fprintf(stderr,"it %ld best %.0f (D=%d R=%d m=%d)\n",it,best,D,R,m); }
    if(cost==0){ printf("{\"n\":%d,\"B\":[",n); for(int i=0;i<m;i++){ printf("%s[",i?",":""); int f=1; for(int x=0;x<n;x++) if(B[i]>>x&1){ printf("%s%d",f?"":",",x); f=0; } printf("]"); } printf("]}\n"); return 0; }
    T*=0.999995; if(T<0.05) T=1.0;
  }
  fprintf(stderr,"final best %.0f\n",best); return 1; }
