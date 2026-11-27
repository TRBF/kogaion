/* fiber4: "coset-fibre" search (analogue of Wang-Wang Lemma 4.2(i)).
   Find a homomorphism (u,v): Z^d -> Z_Q x Z_R  (Q = p^a, R = n/p) such that for every b in Z_R the
   labels m in [n] with v(t(m)) = b are exactly p in number, their u-values agree modulo p^(a-1) and are
   pairwise distinct modulo p^a.  Equivalently  A = image of T  tiles  Z_Q x Z_R  with the box complement
   {0..p^(a-1)-1} x {0}.  (a = 1 is the cyclic-logarithm case Z_p x Z_R = Z_n when gcd(p,R)=1.)
   Normalisation: independent unit scalings of the two coordinates => w_2 in Div(Q) x Div(R).
   Primes > n/2 are singleton labels: once all other labels are placed, the remaining slots
   (p - count per fibre, any free top digit, forced low residue) are always fillable, so a completed
   block search is a solution.
   Usage: fiber4 n p a    env MAXSOL (default 1) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int n,p,a,Q,R,L; static long long maxsol=1,nsol=0,nodes=0,cores=0;
static int primes[400],np=0,bigp[1000],lab[400][300],nlab[400],ncore,nblock_end,assigned[400];
static int wu[1000],wv[1000],U[1000],V[1000];
static int fcnt[4096], fres[4096]; static unsigned char ftop[4096][16];
static inline int can(int u,int v){ if(fcnt[v]>=p) return 0; if(fcnt[v]==0) return 1; if(u%L!=fres[v]) return 0; if(ftop[v][u/L]) return 0; return 1; }
static inline void put(int u,int v){ if(fcnt[v]==0) fres[v]=u%L; fcnt[v]++; ftop[v][u/L]=1; }
static inline void rem(int u,int v){ fcnt[v]--; ftop[v][u/L]=0; }
static int place(int i,int x,int y,int*cnt){ int q=primes[i]; wu[q]=x; wv[q]=y;
  for(int j=0;j<nlab[i];j++){ int m=lab[i][j]; int u=(U[m/q]+x)%Q, v=(V[m/q]+y)%R; U[m]=u; V[m]=v; if(!can(u,v)){*cnt=j;return 0;} put(u,v);} *cnt=nlab[i]; return 1; }
static void unplace(int i,int c){ for(int t=c-1;t>=0;t--){int m=lab[i][t]; rem(U[m],V[m]);} }
static void print_sol(void){ printf("SOL"); for(int i=0;i<nblock_end;i++) printf(" %d:%d,%d",primes[i],wu[primes[i]],wv[primes[i]]); printf("\n"); fflush(stdout); }
static int divQ[64],ndQ=0,divR[64],ndR=0;
static void rec(int i){
  nodes++; if(maxsol&&nsol>=maxsol) return;
  if(i<ncore){
    if(i==0){ for(int s=0;s<ndQ;s++) for(int t=0;t<ndR;t++){int c; if(place(0,divQ[s],divR[t],&c)) rec(1); unplace(0,c); if(maxsol&&nsol>=maxsol) return;} return; }
    for(int x=0;x<Q;x++) for(int y=0;y<R;y++){int c; if(place(i,x,y,&c)) rec(i+1); unplace(i,c); if(maxsol&&nsol>=maxsol) return;}
    return; }
  { int any=0; for(int b=ncore;b<nblock_end;b++) any|=assigned[b]; if(!any) cores++; }
  int best=-1,bestc=1<<30;
  for(int b=ncore;b<nblock_end;b++){ if(assigned[b]) continue; int c=0;
    for(int x=0;x<Q;x++) for(int y=0;y<R;y++){int cc; if(place(b,x,y,&cc)) c++; unplace(b,cc);}
    if(c<bestc){bestc=c;best=b;} if(c==0) return; }
  if(best<0){ nsol++; if(nsol<=3) print_sol(); return; }
  assigned[best]=1;
  for(int x=0;x<Q;x++) for(int y=0;y<R;y++){int c; if(place(best,x,y,&c)) rec(i); unplace(best,c); if(maxsol&&nsol>=maxsol) break;}
  assigned[best]=0;
}
int main(int argc,char**argv){
  n=atoi(argv[1]); p=atoi(argv[2]); a=atoi(argv[3]); Q=1; for(int i=0;i<a;i++) Q*=p; L=Q/p; R=n/p;
  if(n%p||R>4096||p>16){fprintf(stderr,"bad params\n");return 1;}
  if(getenv("MAXSOL")) maxsol=atoll(getenv("MAXSOL"));
  for(int d=1;d<=Q;d++) if(Q%d==0) divQ[ndQ++]=d%Q;
  for(int d=1;d<=R;d++) if(R%d==0) divR[ndR++]=d%R;
  for(int m=2;m<=n;m++){int c=1; for(int d=2;d*d<=m;d++) if(m%d==0){c=0;break;} if(c) primes[np++]=m;}
  for(int m=2;m<=n;m++){int x=m,b=1; for(int d=2;d<=x;d++) while(x%d==0){b=d;x/=d;} bigp[m]=b;}
  for(int i=0;i<np;i++){nlab[i]=0; for(int m=2;m<=n;m++) if(bigp[m]==primes[i]) lab[i][nlab[i]++]=m;}
  ncore=0; while(ncore<np&&primes[ncore]*primes[ncore]<=n) ncore++;
  nblock_end=np; for(int i=0;i<np;i++) if(2*primes[i]>n){nblock_end=i;break;}
  U[1]=0; V[1]=0; put(0,0);
  rec(0);
  printf("n=%d p=%d a=%d G=Z%dxZ%d solutions=%lld%s nodes=%lld complete_cores=%lld\n",n,p,a,Q,R,nsol,(maxsol&&nsol>=maxsol)?" (stopped)":" (exhaustive)",nodes,cores);
  return 0;
}
