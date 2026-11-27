/* dal.c -- distance antimagic labelling finder.
 * Reads graph6 from stdin (n <= 32).  For each graph:
 *   - tests open-neighbourhood twin-freeness;
 *   - twin-free: K random labellings sampled (hardness estimate = #successes),
 *     then random tries, then local search, then exact backtracking (n<=14).
 * Output (stdout): one line per graph:  "<g6> T" (has twins)  or
 *    "<g6> <l0>,<l1>,...  <K-successes> <method>"   method in R(random) L(local) E(exact)
 *    or "<g6> NONE" if exact search proves no labelling exists (COUNTEREXAMPLE).
 * Stats on stderr.
 * usage: dal K [seed] [quiet]   quiet=1 -> only print twin-free certificates for hard ones?  (no: quiet prints nothing for T lines)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static int n; static uint32_t adj[32];
static uint64_t rs = 88172645463325252ULL;
static inline uint64_t rnd(void){ rs ^= rs<<13; rs ^= rs>>7; rs ^= rs<<17; return rs; }

static int parse_g6(const char *s){
  const unsigned char *p=(const unsigned char*)s;
  if(*p=='>' ) return -1;
  n = p[0]-63; p++;
  memset(adj,0,sizeof adj);
  int k=0, bitsleft=0, x=0;
  for(int j=1;j<n;j++) for(int i=0;i<j;i++){
    if(bitsleft==0){ x=*p++-63; bitsleft=6; }
    bitsleft--; if((x>>bitsleft)&1){ adj[i]|=1u<<j; adj[j]|=1u<<i; }
    k++;
  }
  return n;
}
static int twinfree(void){
  for(int i=0;i<n;i++) for(int j=i+1;j<n;j++) if(adj[i]==adj[j]) return 0;
  return 1;
}
static int lab[32];
static int nbr[32][32], deg[32];
static int seen[1024]; static int stamp=1;
static int check(void){ /* 1 if all weights distinct */
  stamp++;
  for(int v=0;v<n;v++){ int w=0; for(int k=0;k<deg[v];k++) w+=lab[nbr[v][k]];
    if(seen[w]==stamp) return 0; seen[w]=stamp; }
  return 1;
}
static void shuffle(void){ for(int i=n-1;i>0;i--){ int j=rnd()%(i+1); int t=lab[i]; lab[i]=lab[j]; lab[j]=t; } }
static int cnt[1024];
static int collisions(void){ int w[32]; int c=0; memset(cnt,0,sizeof(int)*(n*(n+1)/2+2));
  for(int v=0;v<n;v++){ w[v]=0; for(int k=0;k<deg[v];k++) w[v]+=lab[nbr[v][k]]; c+=cnt[w[v]]; cnt[w[v]]++; }
  return c; }
static int localsearch(long iters){
  for(int i=0;i<n;i++) lab[i]=i+1; shuffle();
  int c=collisions();
  for(long it=0; it<iters && c>0; it++){
    int a=rnd()%n, b=rnd()%n; if(a==b) continue;
    int t=lab[a]; lab[a]=lab[b]; lab[b]=t;
    int c2=collisions();
    if(c2<=c || (rnd()%100)==0) c=c2; else { t=lab[a]; lab[a]=lab[b]; lab[b]=t; }
  }
  return c==0;
}
/* exact backtracking: assign labels to vertices in order 0..n-1. Vertex v's weight is
   complete once all its neighbours assigned: lastn[v] = max neighbour index. */
static int lastn[32]; static int done_at[33][32], ndone[33];
static long long nsol; static int countmode;
static int wv[32]; static int wused[1024];
static int bt(int pos, uint32_t used){
  if(pos==n){ nsol++; return !countmode; }
  for(int L=1; L<=n; L++){ if(used>>(L-1)&1) continue;
    lab[pos]=L; int ok=1, k;
    for(k=0;k<ndone[pos];k++){ int v=done_at[pos][k]; int w=0; for(int t=0;t<deg[v];t++) w+=lab[nbr[v][t]];
      if(wused[w]){ ok=0; break; } wused[w]=1; wv[v]=w; }
    if(ok && bt(pos+1, used|(1u<<(L-1)))) { for(int t=0;t<k;t++) wused[wv[done_at[pos][t]]]=0; return 1; }
    for(int t=0;t<k;t++) wused[wv[done_at[pos][t]]]=0;
  }
  return 0;
}
static long long exact(int cm){
  countmode=cm; nsol=0; memset(wused,0,sizeof wused); memset(ndone,0,sizeof ndone);
  for(int v=0;v<n;v++){ int m=-1; for(int k=0;k<deg[v];k++) if(nbr[v][k]>m) m=nbr[v][k];
    if(m<0){ /* isolated: weight 0, register at pos 0 */ m=0; }
    done_at[m][ndone[m]++]=v; }
  /* isolated vertex weight 0: handled since w=0 computed as empty sum */
  int r=bt(0,0); (void)r; return nsol;
}
int main(int argc,char**argv){
  int K = argc>1?atoi(argv[1]):0; if(argc>2) rs ^= strtoull(argv[2],0,10)*0x9E3779B97F4A7C15ULL;
  int printT = argc>3?atoi(argv[3]):1; int countall = argc>4?atoi(argv[4]):0;
  char line[256]; long long ng=0, ntw=0, ntf=0, nR=0, nL=0, nE=0, nNone=0; long long hist[1025]={0};
  while(fgets(line,sizeof line,stdin)){
    size_t l=strlen(line); while(l&&(line[l-1]=='\n'||line[l-1]=='\r')) line[--l]=0;
    if(parse_g6(line)<0) continue; ng++;
    if(!twinfree()){ ntw++; if(printT) printf("%s T\n",line); continue; }
    ntf++;
    for(int v=0;v<n;v++){ deg[v]=0; for(int u=0;u<n;u++) if(adj[v]>>u&1) nbr[v][deg[v]++]=u; }
    int succ=0, found=0; int best[32];
    for(int i=0;i<n;i++) lab[i]=i+1;
    for(int s=0;s<K;s++){ shuffle(); if(check()){ succ++; if(!found){found=1; memcpy(best,lab,sizeof lab);} } }
    hist[succ>1024?1024:succ]++;
    char m='R';
    if(!found){ for(int s=0;s<2000 && !found;s++){ shuffle(); if(check()){found=1; memcpy(best,lab,sizeof lab);} } }
    if(!found){ m='L'; for(int r=0;r<20 && !found;r++) if(localsearch(20000)){found=1; memcpy(best,lab,sizeof lab);} }
    if(!found && n<=14){ m='E'; if(exact(0)){ found=1; memcpy(best,lab,sizeof lab);} }
    if(countall){ long long c=exact(1); printf("%s COUNT %lld\n",line,c); fflush(stdout); }
    if(!found){ nNone++; printf("%s NONE\n",line); fflush(stdout); continue; }
    if(m=='R') nR++; else if(m=='L') nL++; else nE++;
    printf("%s ",line); for(int i=0;i<n;i++) printf(i?",%d":"%d",best[i]); printf(" %d %c\n",succ,m);
  }
  fprintf(stderr,"graphs %lld twins %lld twinfree %lld random %lld local %lld exact %lld NONE %lld\n",ng,ntw,ntf,nR,nL,nE,nNone);
  fprintf(stderr,"hist_successes_of_%d:",K); for(int i=0;i<=1024;i++) if(hist[i]) fprintf(stderr," %d:%lld",i,hist[i]); fprintf(stderr,"\n");
  return 0;
}
