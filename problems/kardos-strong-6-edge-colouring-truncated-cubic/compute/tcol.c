/* Fast strong-6-edge-colourability test for T(G), G simple cubic (graph6 on stdin).
   DSATUR backtracking on the conflict graph L(T)^2 with node limit.
   Output lines:  "<status> <g6> nodes=<k> bridges=<b> bip=<0/1> clawfree=<0/1>"
     status = OK (colourable), FAIL (proved not 6-colourable), HARD (node limit hit)
   Only bridged graphs, FAIL and HARD lines are printed (unless -a). Totals to stderr at end.
   Every colouring found is re-verified against an independently computed distance
   (via T adjacency matrix: edges ab, cd conflict iff some endpoint pair equal or adjacent). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include "ccadical.h"
static long long satcalls=0;
#define MAXN 32
#define MAXT (3*MAXN)
#define MAXE (9*MAXN/2)
typedef struct { uint64_t w[3]; } bs;
static int n, nb[MAXN][3];
static int ne, TEa[MAXE], TEb[MAXE];
static bs conf[MAXE];
static int col[MAXE], forbidcnt[MAXE][6];
static long long nodes, limit = 2000000;
static int K = 6; static int piece = 0; static int countmode = 0; static long long nsol;
static int deg[MAXE];

static int parse(char *s) {
  int len = strlen(s); while (len && (s[len-1]=='\n'||s[len-1]=='\r')) s[--len]=0;
  n = s[0]-63; int d[MAXN]; memset(d,0,sizeof d);
  int k=0; char *p=s+1; int bit=0; int val=0;
  for (int j=1;j<n;j++) for (int i=0;i<j;i++) {
    if (bit==0) { val = (*p++)-63; bit=6; }
    bit--; if ((val>>bit)&1) { if (d[i]>=3||d[j]>=3) return -1; nb[i][d[i]++]=j; nb[j][d[j]++]=i; }
  }
  (void)k;
  if (piece) { /* exactly one degree-2 vertex x: attach Z = K4 with one edge subdivided via a bridge x-w */
    int x=-1; for(int i=0;i<n;i++){ if(d[i]==2){ if(x>=0) return -1; x=i; } else if(d[i]!=3) return -1; }
    if(x<0) return -1;
    int w=n, z1=n+1, z2=n+2, z3=n+3, z4=n+4; n+=5; for(int i=w;i<n;i++) d[i]=0;
    int E[8][2]={{x,w},{w,z1},{w,z2},{z1,z3},{z1,z4},{z2,z3},{z2,z4},{z3,z4}};
    for(int t=0;t<8;t++){ int a=E[t][0], b=E[t][1]; nb[a][d[a]++]=b; nb[b][d[b]++]=a; }
  }
  for (int i=0;i<n;i++) if (d[i]!=3) return -1;
  return 0;
}
static int tv(int v,int u){ for(int i=0;i<3;i++) if(nb[v][i]==u) return 3*v+i; return -1; }
static void build(void) {
  ne=0;
  for (int v=0;v<n;v++){ int a=3*v; TEa[ne]=a;TEb[ne++]=a+1; TEa[ne]=a;TEb[ne++]=a+2; TEa[ne]=a+1;TEb[ne++]=a+2; }
  for (int v=0;v<n;v++) for(int i=0;i<3;i++){ int u=nb[v][i]; if(u>v){ TEa[ne]=3*v+i; TEb[ne++]=tv(u,v);} }
  /* T adjacency */
  static int tadj[MAXT][MAXT]; int NT=3*n;
  for(int i=0;i<NT;i++) for(int j=0;j<NT;j++) tadj[i][j]=0;
  for(int e=0;e<ne;e++){ tadj[TEa[e]][TEb[e]]=tadj[TEb[e]][TEa[e]]=1; }
  for(int e=0;e<ne;e++){ memset(&conf[e],0,sizeof(bs)); deg[e]=0; }
  for(int e=0;e<ne;e++) for(int f=0;f<ne;f++) if(e!=f){
    int x[2]={TEa[e],TEb[e]}, y[2]={TEa[f],TEb[f]}, c=0;
    for(int i=0;i<2;i++) for(int j=0;j<2;j++) if(x[i]==y[j]||tadj[x[i]][y[j]]) c=1;
    if(c){ conf[e].w[f>>6]|=1ULL<<(f&63); deg[e]++; }
  }
}
static int verify(void){
  /* independent: conflict iff T-distance between some endpoints <=1, computed by BFS-free direct check of shared/adjacent via neighbour lists of G */
  for(int e=0;e<ne;e++) if(col[e]<0||col[e]>=K) return 0;
  for(int e=0;e<ne;e++) for(int f=e+1;f<ne;f++){
    int x[2]={TEa[e],TEb[e]}, y[2]={TEa[f],TEb[f]}, c=0;
    for(int i=0;i<2;i++) for(int j=0;j<2;j++){
      int a=x[i],b=y[j];
      if(a==b) c=1;
      else if(a/3==b/3) c=1;  /* same triangle */
      else { int va=a/3, vb=b/3; if(nb[va][a%3]==vb && nb[vb][b%3]==va) c=1; } /* pendant edge */
    }
    if(c && col[e]==col[f]) return 0;
  }
  return 1;
}
static void setc(int e,int c,int d){ col[e]= d>0?c:-1; for(int w=0;w<3;w++){ uint64_t m=conf[e].w[w]; while(m){ int f=(w<<6)+__builtin_ctzll(m); m&=m-1; forbidcnt[f][c]+=d; } } }
static int rec(void){
  if(++nodes>limit) return -1;
  int best=-1,bs_=-1,bd=-1;
  for(int e=0;e<ne;e++) if(col[e]<0){
    int s=0; for(int c=0;c<K;c++) if(forbidcnt[e][c]) s++;
    if(s==K) return 0;
    if(s>bs_||(s==bs_&&deg[e]>bd)){best=e;bs_=s;bd=deg[e];}
  }
  if(best<0){ if(countmode){ nsol++; return 0; } return 1; }
  for(int c=0;c<K;c++) if(!forbidcnt[best][c]){
    setc(best,c,1); int r=rec(); if(r!=0) return r; setc(best,c,-1);
  }
  return 0;
}
/* CaDiCaL fallback: returns 1 sat (fills col), 0 unsat */
static int sat_solve(int *cl){
  CCaDiCaL *S=ccadical_init(); satcalls++;
  #define V(e,c) ((e)*K+(c)+1)
  for(int e=0;e<ne;e++){ for(int c=0;c<K;c++) ccadical_add(S,V(e,c)); ccadical_add(S,0); }
  for(int e=0;e<ne;e++) for(int w=0;w<3;w++){ uint64_t m=conf[e].w[w]; while(m){ int f=(w<<6)+__builtin_ctzll(m); m&=m-1; if(f>e) for(int c=0;c<K;c++){ ccadical_add(S,-V(e,c)); ccadical_add(S,-V(f,c)); ccadical_add(S,0);} } }
  for(int i=0;i<6&&i<K;i++){ ccadical_add(S,V(cl[i],i)); ccadical_add(S,0); }
  int r=ccadical_solve(S);
  if(r==10){ for(int e=0;e<ne;e++){ col[e]=-1; for(int c=0;c<K;c++) if(ccadical_val(S,V(e,c))>0){ col[e]=c; break; } } }
  ccadical_release(S);
  return r==10;
}
static int props_bridges(void){
  int cnt=0;
  for(int v=0;v<n;v++) for(int i=0;i<3;i++){ int u=nb[v][i]; if(u<v) continue;
    int seen[MAXN]={0}, st[MAXN], sp=0; seen[v]=1; st[sp++]=v;
    while(sp){ int x=st[--sp]; for(int j=0;j<3;j++){ int y=nb[x][j]; if((x==v&&y==u)||(x==u&&y==v)) continue; if(!seen[y]){seen[y]=1;st[sp++]=y;} } }
    if(!seen[u]) cnt++; }
  return cnt;
}
static int props_bip(void){ int c[MAXN]; for(int i=0;i<n;i++)c[i]=-1; int st[MAXN],sp=0; c[0]=0; st[sp++]=0;
  while(sp){int x=st[--sp]; for(int j=0;j<3;j++){int y=nb[x][j]; if(c[y]<0){c[y]=1-c[x];st[sp++]=y;} else if(c[y]==c[x]) return 0;}} return 1; }
static int adjG(int a,int b){ for(int i=0;i<3;i++) if(nb[a][i]==b) return 1; return 0; }
static int props_claw(void){ for(int v=0;v<n;v++){ int a=nb[v][0],b=nb[v][1],c=nb[v][2]; if(!adjG(a,b)&&!adjG(a,c)&&!adjG(b,c)) return 0;} return 1; }
int main(int argc,char**argv){
  int all=0; for(int i=1;i<argc;i++){ if(!strcmp(argv[i],"-a")) all=1; else if(!strncmp(argv[i],"-l",2)) limit=atoll(argv[i]+2); else if(!strncmp(argv[i],"-k",2)) K=atoi(argv[i]+2); else if(!strcmp(argv[i],"-p")) piece=1; else if(!strcmp(argv[i],"-c")) countmode=1; }
  char line[256]; long long tot=0, ok=0, fail=0, hard=0;
  long long cnt[2][2][2][3]; memset(cnt,0,sizeof cnt); long long maxnodes[2]={0,0};
  while(fgets(line,sizeof line,stdin)){
    if(parse(line)<0){ fprintf(stderr,"parse error %s\n",line); return 2; }
    build(); tot++;
    for(int e=0;e<ne;e++){ col[e]=-1; for(int c=0;c<K;c++) forbidcnt[e][c]=0; }
    /* fix 6-clique: triangle at vertex 0 and its pendant edges */
    int cl[6]={0,1,2,-1,-1,-1}, q=3;
    for(int e=3*n;e<ne;e++) if(TEa[e]/3==0||TEb[e]/3==0) cl[q++]=e;
    for(int i=0;i<6&&i<K;i++) setc(cl[i],i,1);
    if(countmode){ nsol=0; nodes=0; int r=rec(); printf("%s %lld %s\n", r<0?"CAPPED":"COUNT", nsol, line); fflush(stdout); continue; }
    nodes=0; int r=rec(); int st= r==1?0: r==0?1:2; int viasat=0;
    if(st==2){ viasat=1; st = sat_solve(cl)?0:1; }
    if(st==0 && !verify()){ fprintf(stderr,"VERIFY FAILED %s\n",line); return 3; }
    int b=props_bridges(), bp=props_bip(), cf=props_claw();
    cnt[b>0][bp][cf][st]++; if(nodes>maxnodes[b>0]) maxnodes[b>0]=nodes;
    if(st==0) ok++; else if(st==1) fail++; else hard++;
    if(all||b>0||st) printf("%s %s nodes=%lld sat=%d bridges=%d bip=%d clawfree=%d\n", st==0?"OK":"FAIL", line, nodes, viasat, b, bp, cf);
  }
  fprintf(stderr,"SATCALLS %lld\n",satcalls); fprintf(stderr,"TOTAL %lld OK %lld FAIL %lld HARD %lld maxnodes_bridgeless %lld maxnodes_bridged %lld\n",tot,ok,fail,hard,maxnodes[0],maxnodes[1]);
  for(int a=0;a<2;a++)for(int b=0;b<2;b++)for(int c=0;c<2;c++) if(cnt[a][b][c][0]+cnt[a][b][c][1]+cnt[a][b][c][2])
    fprintf(stderr,"CLASS bridged=%d bip=%d clawfree=%d OK=%lld FAIL=%lld HARD=%lld\n",a,b,c,cnt[a][b][c][0],cnt[a][b][c][1],cnt[a][b][c][2]);
  return 0;
}
