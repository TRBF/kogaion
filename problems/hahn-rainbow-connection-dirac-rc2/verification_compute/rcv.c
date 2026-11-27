/* Independent exact decider for "rc(G) <= 2" (verifier's own code).
   Reads graph6 lines on stdin. Per graph:
     COMPLETE  : K_n
     DIAM3     : some nonadjacent pair has no common neighbour
     RC2       : exact DPLL found a valid red/blue colouring (re-verified from scratch)
     RC3       : exact DPLL exhausted the search space (no valid colouring)
   Valid colouring: every nonadjacent pair u,v has a common nbr w with col(uw)!=col(wv).
   Prints non-RC2 graphs (with tag) on stdout; with argv[1]=="-v" prints all. Stats on stderr. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXN 16
#define MAXE 128
#define MAXC 128
#define MAXW 16
static int n, ne, eid[MAXN][MAXN], adj[MAXN][MAXN], eu[MAXE], ev[MAXE];
static int nc, cw[MAXC], ca[MAXC][MAXW], cb[MAXC][MAXW];
static int occ[MAXE][MAXC], nocc[MAXE];
static int val[MAXE];
static int trail[MAXE], tl;
static long long nodes;

static int parse(const char *s){
  const unsigned char *p=(const unsigned char*)s;
  if(*p<63||*p>126) return 0;
  n=*p++-63; if(n>MAXN){fprintf(stderr,"n too big\n");exit(1);}
  memset(adj,0,sizeof adj);
  int bitpos=0, x=0;
  for(int j=1;j<n;j++) for(int i=0;i<j;i++){
    if(bitpos==0){ if(*p<63||*p>126){fprintf(stderr,"bad g6 %s\n",s);exit(1);} x=*p++-63; bitpos=6; }
    bitpos--;
    int b=(x>>bitpos)&1;
    adj[i][j]=adj[j][i]=b;
  }
  return 1;
}

/* constraint status: returns 1 satisfied, 0 open, -1 conflict; may force */
static int prop_c(int c){
  int open=0, lastw=-1;
  for(int k=0;k<cw[c];k++){
    int a=val[ca[c][k]], b=val[cb[c][k]];
    if(a>=0&&b>=0){ if(a!=b) return 1; }
    else { open++; lastw=k; }
  }
  if(open==0) return -1;
  if(open==1){
    int ea=ca[c][lastw], eb=cb[c][lastw];
    if(val[ea]>=0 && val[eb]<0) return 2+ (eb<<1) + (1-val[ea]) ; /* encode force */
    if(val[eb]>=0 && val[ea]<0) return 2+ (ea<<1) + (1-val[eb]);
  }
  return 0;
}
static int assign(int e,int v);
static int propagate_edge(int e){
  for(int k=0;k<nocc[e];k++){
    int r=prop_c(occ[e][k]);
    if(r==-1) return 0;
    if(r>=2){ r-=2; int f=r>>1, v=r&1; if(val[f]<0){ if(!assign(f,v)) return 0; } else if(val[f]!=v) return 0; }
  }
  return 1;
}
static int assign(int e,int v){ val[e]=v; trail[tl++]=e; return propagate_edge(e); }
static void undo(int mark){ while(tl>mark){ val[trail[--tl]]=-1; } }

static int pick(void){
  /* choose unassigned edge in an unsatisfied constraint with fewest open witnesses */
  int best=-1,bo=1000;
  for(int c=0;c<nc;c++){
    int open=0, sat=0, cand=-1;
    for(int k=0;k<cw[c];k++){
      int a=val[ca[c][k]], b=val[cb[c][k]];
      if(a>=0&&b>=0){ if(a!=b){sat=1;break;} }
      else { open++; if(cand<0) cand = (a<0)?ca[c][k]:cb[c][k]; }
    }
    if(sat) continue;
    if(open<bo){ bo=open; best=cand; }
  }
  return best; /* -1: all constraints satisfied */
}
static int dpll(void){
  nodes++;
  int e=pick();
  if(e<0) return 1;
  for(int v=0;v<2;v++){
    int m=tl;
    if(assign(e,v) && dpll()) return 1;
    undo(m);
  }
  return 0;
}
/* independent check from scratch using adjacency + colour matrix */
static int check(void){
  int col[MAXN][MAXN];
  for(int i=0;i<n;i++)for(int j=0;j<n;j++) col[i][j]=-1;
  for(int e=0;e<ne;e++){ int c = val[e]<0?0:val[e]; col[eu[e]][ev[e]]=col[ev[e]][eu[e]]=c; }
  for(int u=0;u<n;u++)for(int v=u+1;v<n;v++){
    if(adj[u][v]) continue;
    int ok=0;
    for(int w=0;w<n&&!ok;w++) if(w!=u&&w!=v&&adj[u][w]&&adj[w][v]&&col[u][w]!=col[w][v]) ok=1;
    if(!ok) return 0;
  }
  return 1;
}
int main(int argc,char**argv){
  int verbose = argc>1 && !strcmp(argv[1],"-v");
  char line[256];
  long long cnt=0,ccomp=0,cd3=0,crc2=0,crc3=0,bad=0, mind=1000;
  while(fgets(line,sizeof line,stdin)){
    line[strcspn(line,"\r\n")]=0; if(!line[0]||line[0]=='>') continue;
    parse(line); cnt++;
    ne=0; for(int i=0;i<n;i++)for(int j=i+1;j<n;j++) if(adj[i][j]){eid[i][j]=eid[j][i]=ne; eu[ne]=i; ev[ne]=j; ne++;}
    int dmin=n; for(int i=0;i<n;i++){int d=0; for(int j=0;j<n;j++) d+=adj[i][j]; if(d<dmin)dmin=d;}
    if(ne==n*(n-1)/2){ ccomp++; if(verbose) printf("%s COMPLETE\n",line); continue; }
    nc=0; int d3=0;
    for(int e=0;e<ne;e++) nocc[e]=0;
    for(int u=0;u<n;u++)for(int v=u+1;v<n;v++){
      if(adj[u][v]) continue;
      cw[nc]=0;
      for(int w=0;w<n;w++) if(adj[u][w]&&adj[w][v]){ ca[nc][cw[nc]]=eid[u][w]; cb[nc][cw[nc]]=eid[w][v]; cw[nc]++; }
      if(cw[nc]==0) d3=1;
      for(int k=0;k<cw[nc];k++){ int a=ca[nc][k],b=cb[nc][k];
        if(!nocc[a]||occ[a][nocc[a]-1]!=nc) occ[a][nocc[a]++]=nc;
        if(!nocc[b]||occ[b][nocc[b]-1]!=nc) occ[b][nocc[b]++]=nc; }
      nc++;
    }
    if(d3){ cd3++; printf("%s DIAM3 delta=%d\n",line,dmin); continue; }
    for(int e=0;e<ne;e++) val[e]=-1; tl=0;
    int ok = assign(0,0) && dpll();   /* colour symmetry: fix edge 0 red */
    if(ok){
      if(!check()){ bad++; printf("%s BUG\n",line); }
      else { crc2++; if(verbose) printf("%s RC2\n",line); }
    } else { crc3++; printf("%s RC3 delta=%d\n",line,dmin); }
  }
  fprintf(stderr,"graphs=%lld complete=%lld diam3=%lld rc2=%lld rc3=%lld bug=%lld nodes=%lld\n",cnt,ccomp,cd3,crc2,crc3,bad,nodes);
  return 0;
}
