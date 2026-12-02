/* GKC / GKC0 tester (critic round 1, section 5), Z2^2 = {0,1,2,3} under XOR.
   GKC(b',x,d): b' admissible, x in supp b', d notin {0,b'(x)}: every w notin supp b' lies in
      comp_x(H_d(f')) for some realization f' of b'   (H_d(f') = edges with f' != d).
   GKC0(b'=c 1_S', x notin S'): every w notin S' lies in comp_x(H_c(f')) for some realization f'.
   Covers are S3-equivariant, so b' is taken up to S3 (canonical: values appear first as 1, then 2).
   Usage: gkc exh KMIN KMAX < g6     (all supports of size KMIN..KMAX, all canonical value patterns)
          gkc rand NS SEED KMIN KMAX < g6   (NS random b' per graph, support size uniform in [KMIN,KMAX])
   Enumeration of realizations is complete (no cap); stops early once all covers are full. */
#include "g6.h"
#include <time.h>
static int order[MAXN*2], closing_start[MAXN*2+1], closing_v[MAXN];
static int b[MAXN], f[MAXN*2];
static uint64_t full, need;          /* need = V \ supp b' */
static int sx[MAXN], ns;             /* support list */
static uint64_t cov[MAXN][4];        /* cov[i][d] for x = sx[i] */
static uint64_t cov0[MAXN];          /* GKC0 covers for x notin S' (if constant) */
static int constc; static long nreal; static int alldone;
static int incid[MAXN][3];
static uint64_t compx(int x,int d){
  uint64_t s=1ULL<<x; int st[MAXN],sp=0; st[sp++]=x;
  while(sp){int a=st[--sp]; for(int j=0;j<3;j++){int u=adj[a][j]; if(s>>u&1) continue; if(f[eid[a][u]]!=d){s|=1ULL<<u; st[sp++]=u;}}}
  return s;
}
static void leaf(void){
  nreal++;
  int all=1;
  for(int i=0;i<ns;i++){int x=sx[i]; for(int d=1;d<=3;d++){ if(d==b[x]) continue;
      if((cov[i][d]&need)!=need){ cov[i][d]|=compx(x,d); if((cov[i][d]&need)!=need) all=0; } } }
  if(constc){ for(int x=0;x<N;x++) if(need>>x&1){ if((cov0[x]&need)!=need){ cov0[x]|=compx(x,constc); if((cov0[x]&need)!=need) all=0; } } }
  if(all) alldone=1;
}
static void rec(int p){
  if(alldone) return;
  if(p==M){leaf();return;}
  int e=order[p];
  for(int c=1;c<=3;c++){
    f[e]=c; int ok=1;
    for(int k=closing_start[p];k<closing_start[p+1];k++){int v=closing_v[k]; int s=f[incid[v][0]]^f[incid[v][1]]^f[incid[v][2]]; if(s!=b[v]){ok=0;break;}}
    if(ok) rec(p+1);
    if(alldone) return;
  }
}
static void setup_order(void){
  int seen[MAXN*2]={0},vis[MAXN]={0},q[MAXN],qh=0,qt=0,k=0; q[qt++]=0; vis[0]=1;
  while(qh<qt){int a=q[qh++]; for(int j=0;j<3;j++){int u=adj[a][j],e=eid[a][u]; if(!seen[e]){seen[e]=1;order[k++]=e;} if(!vis[u]){vis[u]=1;q[qt++]=u;}}}
  int lastp[MAXN]; for(int p=0;p<M;p++){lastp[eu[order[p]]]=p; lastp[ev[order[p]]]=p;}
  int cnt=0; for(int p=0;p<M;p++){closing_start[p]=cnt; for(int v=0;v<N;v++) if(lastp[v]==p) closing_v[cnt++]=v;} closing_start[M]=cnt;
  for(int v=0;v<N;v++) for(int j=0;j<3;j++) incid[v][j]=eid[v][adj[v][j]];
}
/* stats */
static long t_b, t_inadm, t_tests, t_fail, t_tests0, t_fail0, t_bfail, t_b0fail;
static const char *gline; static long gidx;
static void test_b(void){
  /* b[] set, sx/ns set */
  need=full; for(int i=0;i<ns;i++) need&=~(1ULL<<sx[i]);
  int c0=b[sx[0]]; constc=c0; for(int i=1;i<ns;i++) if(b[sx[i]]!=c0) constc=0;
  memset(cov,0,sizeof cov); memset(cov0,0,sizeof cov0); nreal=0; alldone=0;
  rec(0);
  t_b++;
  if(nreal==0){t_inadm++; return;}
  int bf=0,bf0=0;
  for(int i=0;i<ns;i++){int x=sx[i]; for(int d=1;d<=3;d++){ if(d==b[x]) continue; t_tests++;
      if((cov[i][d]&need)!=need){ t_fail++; bf=1;
        if(t_fail<=30){ printf("GKC_FAIL g=%ld %s b'={",gidx,gline); for(int j=0;j<ns;j++) printf("%d:%d%s",sx[j],b[sx[j]],j<ns-1?",":""); printf("} x=%d d=%d missing_w=",x,d);
          uint64_t ms=need&~cov[i][d]; for(int w=0;w<N;w++) if(ms>>w&1) printf("%d,",w); printf(" nreal=%ld\n",nreal);} } } }
  if(constc){ for(int x=0;x<N;x++) if(need>>x&1){ t_tests0++; if((cov0[x]&need)!=need){ t_fail0++; bf0=1;
        if(t_fail0<=30){ printf("GKC0_FAIL g=%ld %s S'={",gidx,gline); for(int j=0;j<ns;j++) printf("%d,",sx[j]); printf("} c=%d x=%d missing_w=",constc,x);
          uint64_t ms=need&~cov0[x]; for(int w=0;w<N;w++) if(ms>>w&1) printf("%d,",w); printf(" nreal=%ld\n",nreal);} } } }
  t_bfail+=bf; t_b0fail+=bf0;
}
/* enumerate canonical value patterns on sx[0..ns-1]: zero-sum, values 1..3, first value 1, first non-1 value 2 */
static void pat(int i,int mx,int acc){
  if(i==ns-1){ int v=acc; if(v==0) return; if(v>mx+1) return; /* canonical: last may introduce new value only as mx+1 */
    if(mx==1 && v==3) return; b[sx[i]]=v; test_b(); b[sx[i]]=0; return; }
  for(int v=1; v<=3 && v<=mx+1; v++){ b[sx[i]]=v; pat(i+1, v>mx?v:mx, acc^v); }
  b[sx[i]]=0;
}
static void subsets(int start,int k){
  if(k==0){ pat(0,0,0); return; }
  for(int v=start; v<=N-k; v++){ sx[ns++]=v; subsets(v+1,k-1); ns--; }
}
static uint64_t rng;
static uint64_t rnd(void){ rng^=rng<<13; rng^=rng>>7; rng^=rng<<17; return rng; }
int main(int argc,char**argv){
  static char line[4096]; int mode_exh = strcmp(argv[1],"exh")==0;
  int KMIN,KMAX; long NS=0;
  if(mode_exh){KMIN=atoi(argv[2]);KMAX=atoi(argv[3]);} else {NS=atol(argv[2]); rng=atol(argv[3])*2654435761ULL+12345; KMIN=atoi(argv[4]); KMAX=atoi(argv[5]);}
  clock_t t0=clock(); gidx=0;
  while(fgets(line,sizeof line,stdin)){
    line[strcspn(line,"\r\n")]=0; if(!*line) continue;
    if(parse_g6(line)<0) continue; gline=line;
    full=(N==64)?~0ULL:((1ULL<<N)-1); setup_order(); memset(b,0,sizeof b);
    long sb=t_b, si=t_inadm, st=t_tests, sf=t_fail, st0=t_tests0, sf0=t_fail0;
    if(mode_exh){ for(int k=KMIN;k<=KMAX;k++){ ns=0; subsets(0,k);} }
    else {
      for(long it=0; it<NS; it++){
        int k=KMIN+(int)(rnd()%(uint64_t)(KMAX-KMIN+1)); if(k>N) k=N;
        /* random k-subset */
        int perm[MAXN]; for(int i=0;i<N;i++) perm[i]=i; for(int i=0;i<k;i++){int j=i+(int)(rnd()%(uint64_t)(N-i)); int t=perm[i];perm[i]=perm[j];perm[j]=t;}
        /* sort */
        for(int i=0;i<k;i++) for(int j=i+1;j<k;j++) if(perm[j]<perm[i]){int t=perm[i];perm[i]=perm[j];perm[j]=t;}
        ns=k; for(int i=0;i<k;i++) sx[i]=perm[i];
        int acc; do{ acc=0; for(int i=0;i<k-1;i++){ b[sx[i]]=1+(int)(rnd()%3); acc^=b[sx[i]]; } }while(acc==0);
        b[sx[k-1]]=acc; test_b(); for(int i=0;i<k;i++) b[sx[i]]=0;
      }
    }
    printf("graph %ld n=%d b'=%ld inadmissible=%ld GKC_tests=%ld GKC_fail=%ld GKC0_tests=%ld GKC0_fail=%ld\n",gidx,N,t_b-sb,t_inadm-si,t_tests-st,t_fail-sf,t_tests0-st0,t_fail0-sf0);
    fflush(stdout); gidx++;
  }
  printf("SUMMARY graphs=%ld b'=%ld inadmissible=%ld GKC_tests=%ld GKC_fail=%ld (b' with a fail: %ld) GKC0_tests=%ld GKC0_fail=%ld (b' with a fail: %ld) cpu=%.1fs\n",gidx,t_b,t_inadm,t_tests,t_fail,t_bfail,t_tests0,t_fail0,t_b0fail,(double)(clock()-t0)/CLOCKS_PER_SEC);
  return 0;
}
