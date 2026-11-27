/* Search for a 1-factorization of the base graph Gamma = Cay(F_2^m, A), A = {a_0..a_{d-1}},
   whose lift to Q_d (via L: e_i -> a_i) has every union of 3 colour classes connected.
   Lift criterion (Lemma 1 in attempt file): for colour triple S, Gamma_S connected and the
   label vectors of the fundamental cycles of Gamma_S span ker L (dim d - rank A).
   usage: quot m d seed maxiters [Amode]  Amode=0: odd vectors (bipartite base), 1: any nonzero */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
typedef uint64_t u64;
int m,d,N,K; int *A; int *C,*P; /* C[y*d+i]=colour of edge {y,y^A[i]}, P[y*d+c]=i */
static u64 rng=88172645463325252ULL;
static inline u64 xr(){rng^=rng<<13;rng^=rng>>7;rng^=rng<<17;return rng;}
int rankA;
int *uf,*stk,*seen; u64 *pot; u64 basis[64];
int find(int x){while(uf[x]!=x){uf[x]=uf[uf[x]];x=uf[x];}return x;}
int insert(u64 v){ while(v){ int b=63-__builtin_clzll(v); if(!basis[b]){basis[b]=v;return 1;} v^=basis[b]; } return 0; }
/* score of triple: 4*(ncomp-1) + (target - rank) */
int tscore(int a,int b,int c){
  int S[3]={a,b,c};
  for(int y=0;y<N;y++){seen[y]=0;}
  memset(basis,0,sizeof basis); int rk=0, nc=0;
  for(int s=0;s<N;s++){ if(seen[s])continue; nc++;
    int sp=0; stk[sp++]=s; seen[s]=1; pot[s]=0;
    while(sp){ int y=stk[--sp];
      for(int t=0;t<3;t++){ int i=P[y*d+S[t]]; int z=y^A[i];
        if(!seen[z]){seen[z]=1;pot[z]=pot[y]^(1ULL<<i);stk[sp++]=z;}
      }
    }
  }
  /* non-tree edges: every edge gives cycle vector pot[y]^pot[z]^e_i (tree edges give 0) */
  for(int y=0;y<N;y++) for(int t=0;t<3;t++){ int i=P[y*d+S[t]]; int z=y^A[i]; if(y<z){ u64 v=pot[y]^pot[z]^(1ULL<<i); if(v) rk+=insert(v);} if(rk==d-rankA) break; }
  return 4*(nc-1) + (d-rankA-rk);
}
int *tsc; int tidx(int a,int b,int c){return (a*d+b)*d+c;}
long total(){ long s=0; for(int a=0;a<d;a++)for(int b=a+1;b<d;b++)for(int c=b+1;c<d;c++){int v=tscore(a,b,c);tsc[tidx(a,b,c)]=v;s+=v;} return s;}
long delta_recompute(int a,int b,int commit,long *newsum){ /* recompute triples containing a or b */
  long diff=0;
  for(int x=0;x<d;x++)for(int y=x+1;y<d;y++)for(int z=y+1;z<d;z++){
    if(x!=a&&y!=a&&z!=a&&x!=b&&y!=b&&z!=b) continue;
    int v=tscore(x,y,z); diff+=v-tsc[tidx(x,y,z)]; if(commit) tsc[tidx(x,y,z)]=v; }
  return diff;
}
int kempe(int y,int a,int b,int *buf){ /* swap colours a,b on alternating cycle through y; returns length */
  int n=0; int x=y; int c=a;
  do{ int i=P[x*d+c]; buf[n++]=x; buf[n++]=i; x^=A[i]; c=(c==a)?b:a; }while(!(x==y&&c==a));
  for(int k=0;k<n;k+=2){ int x0=buf[k],i=buf[k+1],z=x0^A[i]; int old=C[x0*d+i]; int nw=(old==a)?b:a;
     C[x0*d+i]=nw; C[z*d+i]=nw; }
  for(int k=0;k<n;k+=2){ int x0=buf[k],i=buf[k+1],z=x0^A[i]; P[x0*d+C[x0*d+i]]=i; P[z*d+C[z*d+i]]=i; }
  return n/2;
}
int main(int argc,char**argv){
  m=atoi(argv[1]); d=atoi(argv[2]); int seed=atoi(argv[3]); long iters=atol(argv[4]); int amode=argc>5?atoi(argv[5]):0; double scramble=argc>6?atof(argv[6]):0; double T0=argc>7?atof(argv[7]):0.5;
  rng^=seed*2654435761ULL; for(int i=0;i<10;i++)xr();
  N=1<<m; A=malloc(d*sizeof(int));
  /* choose A: random distinct (odd-weight if amode==0) vectors spanning F_2^m */
  for(;;){ int cnt=0; int *pool=malloc(N*sizeof(int)); int np=0;
    for(int v=1;v<N;v++) if(amode==1 || (__builtin_popcount(v)&1)) pool[np++]=v;
    if(np<d){fprintf(stderr,"not enough vectors\n");return 1;}
    for(int i=0;i<np;i++){int j=i+xr()%(np-i);int t=pool[i];pool[i]=pool[j];pool[j]=t;}
    for(int i=0;i<d;i++)A[cnt++]=pool[i]; free(pool);
    memset(basis,0,sizeof basis); rankA=0; for(int i=0;i<d;i++) rankA+=insert(A[i]);
    if(rankA==m)break; }
  C=malloc(N*d*sizeof(int));P=malloc(N*d*sizeof(int));
  for(int y=0;y<N;y++)for(int i=0;i<d;i++){C[y*d+i]=i;P[y*d+i]=i;}
  uf=malloc(N*sizeof(int));stk=malloc(N*sizeof(int));seen=malloc(N*sizeof(int));pot=malloc(N*sizeof(u64));
  tsc=malloc(d*d*d*sizeof(int)); int *buf=malloc(4*N*sizeof(int)+64);
  for(long k=0;k<(long)scramble;k++){int y=xr()%N,a=xr()%d,b=xr()%d; if(a!=b) kempe(y,a,b,buf);}
  long s=total(); double T=T0;
  fprintf(stderr,"m=%d d=%d N=%d initial score %ld\n",m,d,N,s);
  for(long it=0;it<iters && s>0;it++){
    int y=xr()%N,a=xr()%d,b=xr()%d;
    if(xr()%10<8){ int tries=0; for(;;){ int x0=xr()%d,y0=xr()%d,z0=xr()%d; if(x0<y0&&y0<z0&&tsc[tidx(x0,y0,z0)]>0){int r=xr()%3; a=r==0?x0:(r==1?y0:z0); break;} if(++tries>200000)break; } }
    if(a==b)continue;
    kempe(y,a,b,buf);
    long df=delta_recompute(a,b,0,NULL);
    if(df<=0 || exp(-df/T) > (xr()%1000000)/1e6){ delta_recompute(a,b,1,NULL); s+=df; }
    else kempe(y,a,b,buf);
    T*=0.9998; if(T<0.05)T=0.05;
    if(it%200==0) fprintf(stderr,"it %ld score %ld T %.3f\n",it,s,T);
  }
  if(s==0){ printf("m %d d %d\nA",m,d); for(int i=0;i<d;i++)printf(" %d",A[i]); printf("\n");
    for(int y=0;y<N;y++){for(int i=0;i<d;i++)printf("%d ",C[y*d+i]);printf("\n");} fprintf(stderr,"FOUND\n"); return 0;}
  fprintf(stderr,"final score %ld\n",s); return 2;
}
