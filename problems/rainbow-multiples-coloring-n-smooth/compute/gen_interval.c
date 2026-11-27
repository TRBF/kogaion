/* gen_interval n N out.cnf : same model as interval_sat.py (n-smooth integers <= N, every partial
   cascade {a..ka}, k=min(n,N/a), rainbow; colour(i)=i for i<=min(n,N); ALO per vertex;
   per cascade per colour AMO (pairwise k<=6, sequential counter otherwise); ALO per colour for full cascades).
   Variable x(v,c) = idx(v)*n + c + 1.  Also writes out.cnf.map listing the smooth vertices in order. */
#include <stdio.h>
#include <stdlib.h>
int main(int argc,char**argv){
  int n=atoi(argv[1]); long N=atol(argv[2]); FILE*f=fopen(argv[3],"w");
  int *big=calloc(N+1,sizeof(int)); long *idx=malloc((N+1)*sizeof(long));
  for(long m=1;m<=N;m++) big[m]=1;
  for(long p=2;p<=N;p++) if(big[p]==1){ for(long q=p;q<=N;q+=p) big[q]=p; } /* largest prime factor (sieve overwrites with larger p) */
  long ns=0; for(long m=1;m<=N;m++){ if(big[m]<=n) idx[m]=ns++; else idx[m]=-1; }
  char mp[512]; snprintf(mp,512,"%s.map",argv[3]); FILE*g=fopen(mp,"w"); for(long m=1;m<=N;m++) if(idx[m]>=0) fprintf(g,"%ld\n",m); fclose(g);
  long nv=ns*n, ncl=0;
  /* count pass: we write clauses to tmp then prepend header -> simpler: two passes */
  for(int pass=0;pass<2;pass++){
    long v=ns*n, c=0;
    #define X(m,col) (idx[m]*(long)n+(col)+1)
    #define EMIT1(a) do{ if(pass) fprintf(f,"%ld 0\n",(long)(a)); c++; }while(0)
    #define EMIT2(a,b) do{ if(pass) fprintf(f,"%ld %ld 0\n",(long)(a),(long)(b)); c++; }while(0)
    if(pass) fprintf(f,"p cnf %ld %ld\n",nv,ncl);
    for(long m=1;m<=N;m++) if(idx[m]>=0){ if(pass){ for(int col=0;col<n;col++) fprintf(f,"%ld ",X(m,col)); fprintf(f,"0\n"); } c++; }
    for(long i=1;i<=n&&i<=N;i++) EMIT1(X(i,i-1));
    for(long a=1;a<=N;a++){ if(idx[a]<0) continue; long k=N/a; if(k>n) k=n; if(k<2) continue;
      for(int col=0;col<n;col++){
        if(k<=6){ for(long i=1;i<=k;i++) for(long j=i+1;j<=k;j++) EMIT2(-X(a*i,col),-X(a*j,col)); }
        else { long s0=v; v+=k-1; /* s_i = s0+i, i=1..k-1 */
          EMIT2(-X(a,col), s0+1);
          for(long i=2;i<=k-1;i++){ EMIT2(-X(a*i,col), s0+i); EMIT2(-(s0+i-1), s0+i); EMIT2(-X(a*i,col), -(s0+i-1)); }
          EMIT2(-X(a*k,col), -(s0+k-1)); }
        if(k==n){ if(pass){ for(long i=1;i<=k;i++) fprintf(f,"%ld ",X(a*i,col)); fprintf(f,"0\n"); } c++; }
      }
    }
    nv=v; ncl=c;
  }
  fclose(f); fprintf(stderr,"n=%d N=%ld smooth=%ld vars=%ld clauses=%ld\n",n,N,ns,nv,ncl); return 0;
}
