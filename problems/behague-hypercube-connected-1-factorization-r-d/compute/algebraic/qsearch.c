/* Quotient search.  Q_n -> Cay(F_2^k, {g_0..g_{n-1}}), g_j = image of e_j (nonzero).
   A colouring col[t][j] (t in F_2^k) with col[t][j]==col[t^g_j][j], bijective in j,
   lifts to a 1-factorization of Q_n invariant under H=ker.  Lift of colour set T is
   connected iff quotient Gamma_T connected and cycle voltages span H (dim n-rank(g)).
   Simulated annealing over Kempe swaps.  Usage: qsearch k n seed iters gens...  (gens as ints)
   or qsearch k n seed iters bip   (gens = (a,1), a=0..n-1, needs n<=2^(k-1))       */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
typedef unsigned __int128 u128; double TMIN=0.3;
int k,n,V,dimH; int *g; int *col; int *at; /* at[t*n+c]=j */
static uint64_t rs=88172645463325252ULL; static inline uint64_t rnd(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
int ntri; int (*tri)[3]; int *def; int *idx3; /* idx3[(a*n+b)*n+c] */
u128 vol[1<<12]; int seen[1<<12]; int stk[1<<12];
int deficit(int a,int b,int c){
  int i,t,top=0,comps=0; static u128 basis[128];
  memset(seen,0,sizeof(int)*V); memset(basis,0,sizeof(basis));
  int r=0; int cs[3]={a,b,c};
  for(int s=0;s<V;s++){ if(seen[s])continue; comps++; seen[s]=1; vol[s]=0; stk[top++]=s;
   while(top){ t=stk[--top]; for(i=0;i<3;i++){ int j=at[t*n+cs[i]]; int y=t^g[j];
      if(!seen[y]){seen[y]=1;vol[y]=vol[t]^((u128)1<<j);stk[top++]=y;} } } }
  if(comps>1) return 1000*(comps-1);
  for(t=0;t<V;t++) for(i=0;i<3;i++){ int j=at[t*n+cs[i]]; int y=t^g[j]; if(y<t) continue;
      u128 v=vol[t]^vol[y]^((u128)1<<j);
      while(v){ int hb; uint64_t hi=(uint64_t)(v>>64); if(hi) hb=127-__builtin_clzll(hi); else hb=63-__builtin_clzll((uint64_t)v);
        if(basis[hb]) v^=basis[hb]; else {basis[hb]=v; r++; break;} } }
  return dimH-r;
}
void kempe(int t,int c1,int c2){ /* swap along alternating cycle through t */
  int x=t, c=c1; int cnt=0;
  /* collect edges first */
  static int ex[1<<14], ej[1<<14]; int m=0;
  do{ int j=at[x*n+c]; ex[m]=x; ej[m]=j; m++; x^=g[j]; c=(c==c1)?c2:c1; } while(!(x==t && c==c1));
  for(int i=0;i<m;i++){ int x0=ex[i], j=ej[i], y=x0^g[j]; int old=col[x0*n+j]; int nw=(old==c1)?c2:c1;
    col[x0*n+j]=nw; col[y*n+j]=nw; }
  for(int i=0;i<m;i++){ int x0=ex[i], j=ej[i], y=x0^g[j]; at[x0*n+col[x0*n+j]]=j; at[y*n+col[y*n+j]]=j; }
  (void)cnt;
}
int rankg(){ int b[64]={0}; int r=0; for(int j=0;j<n;j++){int v=g[j]; while(v){int hb=31-__builtin_clz(v); if(b[hb]) v^=b[hb]; else {b[hb]=v;r++;break;}}} return r;}
int main(int argc,char**argv){
  k=atoi(argv[1]); n=atoi(argv[2]); rs^=(uint64_t)atoll(argv[3])*2654435761ULL; long iters=atol(argv[4]);
  V=1<<k; g=malloc(sizeof(int)*n); if(getenv("TMIN")) TMIN=atof(getenv("TMIN"));
  if(!strcmp(argv[5],"bip")) for(int j=0;j<n;j++) g[j]=(j<<1)|1; else for(int j=0;j<n;j++) g[j]=atoi(argv[5+j]);
  if(rankg()!=k){fprintf(stderr,"gens do not span\n");return 1;}
  dimH=n-k;
  col=malloc(sizeof(int)*V*n); at=malloc(sizeof(int)*V*n);
  for(int t=0;t<V;t++) for(int j=0;j<n;j++){col[t*n+j]=j; at[t*n+j]=j;}
  for(int t=0;t<V;t++) for(int j=0;j<n;j++) if(g[j]==0){fprintf(stderr,"zero gen\n");return 1;}
  ntri=n*(n-1)*(n-2)/6; tri=malloc(sizeof(int)*3*ntri); def=malloc(sizeof(int)*ntri); idx3=malloc(sizeof(int)*n*n*n);
  int q=0; long S=0;
  for(int a=0;a<n;a++)for(int b=a+1;b<n;b++)for(int c=b+1;c<n;c++){tri[q][0]=a;tri[q][1]=b;tri[q][2]=c;def[q]=deficit(a,b,c);S+=def[q];q++;}
  /* scramble a bit */
  for(int i=0;i<V*n;i++){int t=rnd()%V,c1=rnd()%n,c2=rnd()%n; if(c1!=c2) kempe(t,c1,c2);}
  S=0; for(q=0;q<ntri;q++){def[q]=deficit(tri[q][0],tri[q][1],tri[q][2]);S+=def[q];}
  double T=2.0; int *nd=malloc(sizeof(int)*ntri); int *lst=malloc(sizeof(int)*ntri);
  fprintf(stderr,"start score %ld\n",S);
  for(long it=0;it<iters;it++){
    int t=rnd()%V,c1=rnd()%n,c2=rnd()%n; if(c1==c2) continue;
    kempe(t,c1,c2);
    long S2=S; int L=0;
    for(q=0;q<ntri;q++){ int a=tri[q][0],b=tri[q][1],c=tri[q][2]; int h1=(a==c1||b==c1||c==c1), h2=(a==c2||b==c2||c==c2);
      if(h1!=h2){ nd[L]=deficit(a,b,c); lst[L]=q; S2+=nd[L]-def[q]; L++; } }
    if(S2<=S || (double)(rnd()%1000000)/1e6 < exp(-(S2-S)/T)){ S=S2; for(int i=0;i<L;i++) def[lst[i]]=nd[i]; }
    else kempe(t,c1,c2);
    T*=0.9995; if(T<TMIN)T=TMIN;
    if(it%2000==0) fprintf(stderr,"it %ld score %ld T %.3f\n",it,S,T);
    if(S==0){ fprintf(stderr,"FOUND it %ld\n",it);
      printf("k %d n %d\ngens",k,n); for(int j=0;j<n;j++) printf(" %d",g[j]); printf("\n");
      for(int t=0;t<V;t++){ for(int j=0;j<n;j++) printf("%d ",col[t*n+j]); printf("\n");} return 0; }
  }
  printf("FAIL %ld\n",S); return 2;
}
