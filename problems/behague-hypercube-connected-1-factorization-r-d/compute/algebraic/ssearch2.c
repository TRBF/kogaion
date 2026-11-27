/* Given a 1-factorization of Q_n (file: n then 2^n lines of n colours: colour of edge x--x^e_i),
   search a matching S with
   (1) F_a u F_b u S connected for all pairs a<b
   (2) F_abc - S connected and S meets F_abc for all triples.
   Output S as lines "x i" (edge x--x^e_i, x<x^e_i). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
int n,N; int *col; int *inS; int *forced; int restrictTop=0; /* inS[x] = direction i if x matched by S via i, else -1 */
int *par;
static uint64_t rs=88172645463325252ULL; static inline uint64_t rnd(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
int fnd(int x){ while(par[x]!=x){par[x]=par[par[x]];x=par[x];} return x;}
int comps;
void uni(int a,int b){a=fnd(a);b=fnd(b); if(a!=b){par[a]=b;comps--;}}
long score(int verbose){
  long s=0;
  for(int a=0;a<n;a++)for(int b=a+1;b<n;b++){
    for(int x=0;x<N;x++)par[x]=x; comps=N;
    for(int x=0;x<N;x++)for(int i=0;i<n;i++){int y=x^(1<<i); if(y<x)continue; int c=col[x*n+i];
      if(c==a||c==b||inS[x]==i) uni(x,y);}
    s+=comps-1; if(verbose&&comps>1)fprintf(stderr,"pair %d %d comps %d\n",a,b,comps);
  }
  for(int a=0;a<n;a++)for(int b=a+1;b<n;b++)for(int c3=b+1;c3<n;c3++){
    for(int x=0;x<N;x++)par[x]=x; comps=N; int meet=0;
    for(int x=0;x<N;x++)for(int i=0;i<n;i++){int y=x^(1<<i); if(y<x)continue; int c=col[x*n+i];
      if(c==a||c==b||c==c3){ if(inS[x]==i) meet=1; else uni(x,y);} }
    s+=comps-1+(meet?0:1); if(verbose&&(comps>1||!meet))fprintf(stderr,"triple %d %d %d comps %d meet %d\n",a,b,c3,comps,meet);
  }
  return s;
}
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"r"); rs^=(uint64_t)atoll(argv[2])*2654435761ULL; long iters=atol(argv[3]);
  if(fscanf(f,"%d",&n)!=1)return 1; N=1<<n; col=malloc(sizeof(int)*N*n);
  for(int i=0;i<N*n;i++) if(fscanf(f,"%d",&col[i])!=1) return 1;
  inS=malloc(sizeof(int)*N); par=malloc(sizeof(int)*N); for(int x=0;x<N;x++)inS[x]=-1;
  forced=calloc(N,sizeof(int));
  if(argc>4){ restrictTop=1; FILE*g=fopen(argv[4],"r"); int x,i; while(fscanf(g,"%d %d",&x,&i)==2){inS[x]=i;inS[x^(1<<i)]=i;forced[x]=forced[x^(1<<i)]=1;} }
  long S=score(0); double T=1.0; int *bk=malloc(sizeof(int)*N);
  for(long it=0;it<iters && S>0;it++){
    int x=rnd()%N, i=rnd()%n, y=x^(1<<i);
    if(restrictTop){ x|=(1<<(n-1)); if(i==n-1) continue; y=x^(1<<i);} 
    if(forced[x]||forced[y]) continue;
    /* record changes */
    int ch[6],chv[6],m=0;
    #define SET(v,val) {ch[m]=v;chv[m]=inS[v];m++;inS[v]=val;}
    if(inS[x]==i){ SET(x,-1); SET(y,-1); }
    else { if(inS[x]>=0){int z=x^(1<<inS[x]); SET(z,-1); SET(x,-1);} if(inS[y]>=0){int z=y^(1<<inS[y]); SET(z,-1); SET(y,-1);} SET(x,i); SET(y,i); }
    long S2=score(0);
    if(S2<=S || (double)(rnd()%1000000)/1e6<exp(-(S2-S)/T)) S=S2;
    else for(int q=m-1;q>=0;q--) inS[ch[q]]=chv[q];
    T*=0.999; if(T<0.05)T=0.05;
    if(it%500==0)fprintf(stderr,"it %ld S %ld\n",it,S);
  }
  if(S>0){ score(1); printf("FAIL %ld\n",S); return 2;}
  int cnt=0; for(int x=0;x<N;x++) if(inS[x]>=0 && x<(x^(1<<inS[x]))){printf("%d %d\n",x,inS[x]);cnt++;}
  fprintf(stderr,"FOUND |S|=%d\n",cnt); return 0;
}
