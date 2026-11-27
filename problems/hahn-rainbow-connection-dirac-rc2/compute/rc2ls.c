/* rc2ls: for each graph6 graph on stdin, search for a red/blue edge colouring
   such that every non-adjacent pair has a common neighbour w with c(uw)!=c(wv).
   WalkSAT-style local search. Each found colouring is re-checked by an
   independent routine that works from the adjacency matrix only.
   Output: "FAIL <g6>" for graphs where no colouring was found within budget,
            "HARD <flips> <g6>" for graphs needing > hardthr flips,
            "DIAM3 <g6>" if diameter>2 (should never happen with delta>=n/2).
   Final stats on stderr.
   usage: rc2ls [maxflips] [hardthr] [seed]  */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define MAXN 64
#define MAXE (MAXN*(MAXN-1)/2)
#define MAXP (MAXN*(MAXN-1)/2)
static int n, adj[MAXN][MAXN], eid[MAXN][MAXN], ne, np;
static int pu[MAXP], pv[MAXP];
static int pathc[MAXP]; /* number of paths per pair */
static int *pathe1[MAXP], *pathe2[MAXP];
static int poolbuf[2*MAXN*MAXP];
/* occurrences: for each edge, list of (pair, other edge) */
static int *occp[MAXE], *occo[MAXE], occn[MAXE];
static int occbuf[2*2*MAXN*MAXP];
static int col[MAXE], cnt[MAXP];
static int unsat[MAXP], upos[MAXP], nun;
static uint64_t rng;
static inline uint64_t rnd(void){ rng^=rng<<13; rng^=rng>>7; rng^=rng<<17; return rng; }
static int eu[MAXE], ev[MAXE];

static int parse_g6(const char *s){
  int i,j,k=0,bit; const unsigned char *p=(const unsigned char*)s;
  n=p[0]-63; p++;
  memset(adj,0,sizeof adj);
  for(j=1;j<n;j++) for(i=0;i<j;i++){
    int byte=k/6; bit=5-(k%6);
    if(((p[byte]-63)>>bit)&1){adj[i][j]=adj[j][i]=1;}
    k++;
  }
  return n;
}
static void addun(int p){ upos[p]=nun; unsat[nun++]=p; }
static void delun(int p){ int q=unsat[--nun]; unsat[upos[p]]=q; upos[q]=upos[p]; }

/* independent check: from adjacency matrix and colour matrix */
static int indep_check(void){
  int C[MAXN][MAXN];
  for(int i=0;i<n;i++)for(int j=0;j<n;j++)C[i][j]=-1;
  for(int e=0;e<ne;e++){C[eu[e]][ev[e]]=C[ev[e]][eu[e]]=col[e];}
  for(int u=0;u<n;u++)for(int v=u+1;v<n;v++){
    if(adj[u][v])continue;
    int ok=0;
    for(int w=0;w<n&&!ok;w++) if(adj[u][w]&&adj[w][v]&&C[u][w]!=C[w][v]) ok=1;
    if(!ok) return 0;
  }
  return 1;
}

int main(int argc,char**argv){
  long maxflips = argc>1? atol(argv[1]) : 2000000;
  long hardthr = argc>2? atol(argv[2]) : 1000;
  rng = argc>3? strtoull(argv[3],0,10)*0x9E3779B97F4A7C15ULL + 88172645463325252ULL : 88172645463325252ULL;
  if(!rng) rng=88172645463325252ULL; /* xorshift state must be nonzero (bug fix: seed 0 gave a constant RNG) */
  char line[4096];
  long ngraphs=0, nfail=0, ncomplete=0, nhard=0; long double totflips=0; long maxseen=0;
  while(fgets(line,sizeof line,stdin)){
    line[strcspn(line,"\r\n")]=0; if(!line[0])continue;
    parse_g6(line); ngraphs++;
    ne=0; for(int i=0;i<n;i++)for(int j=i+1;j<n;j++) if(adj[i][j]){eid[i][j]=eid[j][i]=ne;eu[ne]=i;ev[ne]=j;ne++;}
    np=0; int *pp=poolbuf; int diam3=0;
    for(int u=0;u<n;u++)for(int v=u+1;v<n;v++) if(!adj[u][v]){
      pu[np]=u;pv[np]=v; pathe1[np]=pp; int c=0;
      for(int w=0;w<n;w++) if(adj[u][w]&&adj[w][v]) pp[c++]=eid[u][w];
      pathe2[np]=pp+c; int c2=0;
      for(int w=0;w<n;w++) if(adj[u][w]&&adj[w][v]) pp[c+(c2++)]=eid[w][v];
      pathc[np]=c; pp+=2*c; if(c==0) diam3=1; np++;
    }
    if(np==0){ncomplete++;continue;}
    if(diam3){printf("DIAM3 %s\n",line); continue;}
    memset(occn,0,sizeof(int)*ne);
    for(int p=0;p<np;p++)for(int k=0;k<pathc[p];k++){occn[pathe1[p][k]]++;occn[pathe2[p][k]]++;}
    int *ob=occbuf; for(int e=0;e<ne;e++){occp[e]=ob; ob+=occn[e]; occo[e]=ob; ob+=occn[e]; occn[e]=0;}
    for(int p=0;p<np;p++)for(int k=0;k<pathc[p];k++){
      int a=pathe1[p][k], b=pathe2[p][k];
      occp[a][occn[a]]=p; occo[a][occn[a]++]=b;
      occp[b][occn[b]]=p; occo[b][occn[b]++]=a;
    }
    int solved=0; long flips=0;
    while(!solved && flips<maxflips){
      for(int e=0;e<ne;e++) col[e]=rnd()&1;
      nun=0;
      for(int p=0;p<np;p++){ int c=0; for(int k=0;k<pathc[p];k++) c+= col[pathe1[p][k]]!=col[pathe2[p][k]]; cnt[p]=c; if(!c) addun(p);}
      long lim = flips + 100L*ne + 1000;
      while(nun>0 && flips<lim && flips<maxflips){
        int p=unsat[rnd()%nun];
        int best=-1, bestb=1<<30, ties=0;
        int pick_random = (rnd()%100) < 30;
        if(pick_random){ int k=rnd()%(2*pathc[p]); best = k<pathc[p]? pathe1[p][k] : pathe2[p][k-pathc[p]]; }
        else for(int k=0;k<2*pathc[p];k++){
          int e = k<pathc[p]? pathe1[p][k] : pathe2[p][k-pathc[p]];
          int br=0;
          for(int t=0;t<occn[e];t++){ int q=occp[e][t]; if(cnt[q]==1 && col[e]!=col[occo[e][t]]) br++; }
          if(br<bestb){bestb=br;best=e;ties=1;} else if(br==bestb){ ties++; if(rnd()%ties==0) best=e; }
        }
        int e=best;
        for(int t=0;t<occn[e];t++){ int q=occp[e][t]; int was = col[e]!=col[occo[e][t]];
          if(was){ cnt[q]--; if(cnt[q]==0) addun(q);} else { if(cnt[q]==0) delun(q); cnt[q]++; } }
        col[e]^=1; flips++;
      }
      if(nun==0) solved=1;
    }
    totflips+=flips; if(flips>maxseen)maxseen=flips;
    if(solved){
      if(!indep_check()){ fprintf(stderr,"INTERNAL ERROR %s\n",line); printf("BUG %s\n",line); }
      if(flips>hardthr){nhard++; printf("HARD %ld %s\n",flips,line);}
    } else { nfail++; printf("FAIL %s\n",line); }
    fflush(stdout);
  }
  fprintf(stderr,"graphs=%ld complete=%ld failed=%ld hard=%ld avgflips=%.3Lf maxflips=%ld\n",ngraphs,ncomplete,nfail,nhard,ngraphs?totflips/ngraphs:0,maxseen);
  return 0;
}
