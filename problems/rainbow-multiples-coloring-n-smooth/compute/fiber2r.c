/* fiber2: weights w_p in G = Z_{m1} x ... x Z_{mk} (p prime <= n) such that
   W(m) = sum_p v_p(m) w_p, m = 1..n, hits every element of G exactly cap times (|G|*cap == n).
   Core primes (p with p^2 <= n) assigned in increasing order; block primes (sqrt n < p <= n/2,
   label block {p*c : c <= n/p}) assigned with MRV (fewest feasible shifts first).
   Primes > n/2 are free singletons (fill remaining capacity automatically).
   Normalisation: none except optional (w_2 restricted to canonical reps under Aut(G) when G cyclic).
   Usage: fiber2 n cap m1 [m2 ...]   env MAXSOL (default 1), VERB */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int gcd(int a,int b){while(b){int t=a%b;a=b;b=t;}return a;}
static int RS=0, RT=1; /* random value order: x -> (RS + t*RT) mod G */
static int n, cap, k, mod[8], G=1; static long long maxsol=1,nsol=0,nodes=0,cores=0; static int verb=0;
static int primes[400],np=0,w[1000],W[1000],cnt[200000],bigp[1000];
static int lab[400][300],nlab[400]; static int ncore, nblock_end; static int assigned[400];
static inline int add(int a,int b){ int r=0,mul=1; for(int i=0;i<k;i++){int x=a%mod[i],y=b%mod[i]; a/=mod[i]; b/=mod[i]; r+=((x+y)%mod[i])*mul; mul*=mod[i];} return r;}
static int cyclic_w2_reps[256], nreps=0;
static void print_sol(void){ printf("SOL"); for(int i=0;i<nblock_end;i++){ int p=primes[i]; printf(" %d:",p); int a=w[p]; for(int j=0;j<k;j++){printf("%s%d",j?",":"",a%mod[j]); a/=mod[j];} } printf("\n"); fflush(stdout);}
static int place(int i,int x,int *undo){ /* returns #placed ok or -(placed) on fail */
  int p=primes[i]; w[p]=x;
  for(int j=0;j<nlab[i];j++){ int m=lab[i][j]; int q=m/p; W[m]=add(W[q],x); if(++cnt[W[m]]>cap){ *undo=j+1; return 0;} }
  *undo=nlab[i]; return 1;
}
static void unplace(int i,int u){ for(int t=0;t<u;t++) cnt[W[lab[i][t]]]--; }
static void rec(int i){
  nodes++;
  if(maxsol && nsol>=maxsol) return;
  if(i<ncore){
    int nv = (i==0 && nreps)? nreps : G;
    for(int t=0;t<nv;t++){ int x=(i==0&&nreps)? cyclic_w2_reps[(t+RS)%nreps]: (RS+t*RT)%G; int u; int ok=place(i,x,&u); if(ok) rec(i+1); unplace(i,u); if(maxsol&&nsol>=maxsol) return; }
    return;
  }
  { int any=0; for(int b=ncore;b<nblock_end;b++) any|=assigned[b]; if(!any) cores++; }
  /* MRV over block primes */
  int best=-1,bestc=1<<30;
  for(int b=ncore;b<nblock_end;b++){ if(assigned[b]) continue; int p=primes[b]; int c=0;
    for(int x=0;x<G;x++){ int ok=1; int tmp[300]; int nt=0;
      for(int j=0;j<nlab[b];j++){ int m=lab[b][j]; int v=add(W[m/p],x); /* m/p<p so known */ tmp[nt++]=v; cnt[v]++; if(cnt[v]>cap){ok=0;break;} }
      for(int t=0;t<nt;t++) cnt[tmp[t]]--;
      if(ok) c++; }
    if(c<bestc){bestc=c;best=b;} if(c==0) return; }
  if(best<0){ nsol++; if(nsol<=3||verb) print_sol(); return; }
  assigned[best]=1;
  for(int t=0;t<G;t++){ int x=(RS*7+t*RT)%G; int u; int ok=place(best,x,&u); if(ok) rec(i); unplace(best,u); if(maxsol&&nsol>=maxsol) break; }
  assigned[best]=0;
}
int main(int argc,char**argv){
  n=atoi(argv[1]); cap=atoi(argv[2]); k=argc-3; for(int i=0;i<k;i++){mod[i]=atoi(argv[3+i]); G*=mod[i];}
  if(getenv("MAXSOL")) maxsol=atoll(getenv("MAXSOL"));
  if(getenv("SEED")){ srand(atoi(getenv("SEED"))); RS=rand()%G; do{RT=1+rand()%G;}while(gcd(RT,G)!=1); } if(getenv("VERB")) verb=atoi(getenv("VERB"));
  if(G*cap!=n){fprintf(stderr,"|G|*cap != n\n");return 1;}
  for(int m=2;m<=n;m++){int c=1; for(int d=2;d*d<=m;d++) if(m%d==0){c=0;break;} if(c) primes[np++]=m;}
  for(int m=2;m<=n;m++){ int x=m,b=1; for(int d=2;d<=x;d++) while(x%d==0){b=d;x/=d;} bigp[m]=b; }
  for(int i=0;i<np;i++){ nlab[i]=0; for(int m=2;m<=n;m++) if(bigp[m]==primes[i]) lab[i][nlab[i]++]=m; }
  ncore=0; while(ncore<np && primes[ncore]*primes[ncore]<=n) ncore++;
  nblock_end=np; for(int i=0;i<np;i++) if(2*primes[i]>n){nblock_end=i;break;}
  if(k==1){ for(int d=1;d<=G;d++) if(G%d==0) cyclic_w2_reps[nreps++]=d%G; }
  memset(cnt,0,sizeof cnt); W[1]=0; cnt[0]=1;
  rec(0);
  printf("n=%d cap=%d G=",n,cap); for(int i=0;i<k;i++) printf("%sZ%d",i?"x":"",mod[i]);
  printf(" solutions=%lld%s nodes=%lld complete_cores=%lld\n",nsol,(maxsol&&nsol>=maxsol)?" (stopped)":" (exhaustive)",nodes,cores);
}
