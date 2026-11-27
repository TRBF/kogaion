/* fibersearch: find weights w_p in Z_M (p prime <= n) such that
   W(m) = sum_p v_p(m) w_p  (mod M), m = 1..n, hits every residue exactly cap times
   (M*cap == n).  cap==1  <=> cyclic logarithm of length n.
   Normalisation: w_2 in {divisors of M} (unit scaling).  Primes p > n/2 are free singletons.
   Usage: fibersearch n M [maxsol] [verbose]
   Prints number of solutions found (up to maxsol; 0 = count all) and first few solutions. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int n, M, cap; static long long maxsol, nsol=0, nodes=0;
static int primes[400], np=0, w[1000], W[1000], cnt[100000];
static int bigp[1000]; /* largest prime factor */
static int lab[400][300], nlab[400]; /* labels with largest prime = primes[i] */
static int verbose=0;
static int nfree; /* index of first free prime (p > n/2) */
static void print_sol(void){ printf("SOL"); for(int i=0;i<nfree;i++) printf(" %d:%d",primes[i],w[primes[i]]); printf("\n"); fflush(stdout);}
static void rec(int i){
  nodes++;
  if(maxsol && nsol>=maxsol) return;
  if(i==nfree){ nsol++; if(nsol<=5||verbose) print_sol(); return; }
  int p=primes[i];
  int lo=0,hi=M; int d2[64],nd=0;
  if(i==0){ for(int d=1;d<=M;d++) if(M%d==0) d2[nd++]=d%M; }
  int nv = (i==0)? nd : M;
  for(int k=0;k<nv;k++){
    int x = (i==0)? d2[k] : k;
    w[p]=x; int ok=1, j;
    for(j=0;j<nlab[i];j++){ int m=lab[i][j]; int q=m/p; W[m]=(W[q]+x)%M; if(++cnt[W[m]]>cap){ok=0; j++; break;} }
    if(ok) rec(i+1);
    for(int t=0;t<j;t++) cnt[W[lab[i][t]]]--;
    if(maxsol && nsol>=maxsol) return;
  }
}
int main(int argc,char**argv){
  n=atoi(argv[1]); M=atoi(argv[2]); maxsol= argc>3? atoll(argv[3]):1; verbose= argc>4? atoi(argv[4]):0;
  if(n%M){fprintf(stderr,"M must divide n\n");return 1;} cap=n/M;
  for(int m=2;m<=n;m++){int c=1; for(int d=2;d*d<=m;d++) if(m%d==0){c=0;break;} if(c) primes[np++]=m;}
  for(int m=2;m<=n;m++){ int x=m,b=1; for(int d=2;d<=x;d++) while(x%d==0){b=d;x/=d;} bigp[m]=b; }
  for(int i=0;i<np;i++){ nlab[i]=0; for(int m=2;m<=n;m++) if(bigp[m]==primes[i]) lab[i][nlab[i]++]=m; }
  nfree=np; for(int i=0;i<np;i++) if(2*primes[i]>n){nfree=i;break;}
  memset(cnt,0,sizeof cnt); W[1]=0; cnt[0]=1;
  rec(0);
  printf("n=%d M=%d cap=%d solutions=%lld%s nodes=%lld\n",n,M,cap,nsol,(maxsol&&nsol>=maxsol)?" (stopped at maxsol)":" (exhaustive)",nodes);
  return 0;
}
