/* Independent verifier: coefficient of prod z_i^{t_i} in F = prod of linear forms,
   via Alon/Lason/Karasev-Petrov: [z^t]F = sum_{c in prod C_i} F(c)/prod phi_i'(c_i).
   Input on stdin:  p m L
                    for each var i: k_i  c_1 .. c_{k_i}       (grid C_i, k_i = t_i+1)
                    for each of L factors: r  (var coef)*r   (linear form, no constant)
   DFS with incremental products; factor multiplied when its max var is assigned.
   Prints coefficient mod p.                                                     */
#include <stdio.h>
#include <stdlib.h>
typedef unsigned long long u64; typedef __uint128_t u128; typedef long long ll;
static u64 P; static int m,L;
static int K[64]; static ll G[64][64]; static u64 W[64][64];
static int nf[64]; static int fr[64][256]; /* factors ready at level k */
static int fl[4096][16]; static ll fc[4096][16]; static int flen[4096];
static ll val[64];
static u64 mulm(u64 a,u64 b){return (u64)((u128)a*b%P);}
static u64 powm(u64 a,u64 e){u64 r=1;while(e){if(e&1)r=mulm(r,a);a=mulm(a,a);e>>=1;}return r;}
static u64 red(ll v){ll r=v%(ll)P; if(r<0)r+=P; return (u64)r;}
static u64 acc=0;
static void dfs(int k,u64 cur){
  if(k==m){acc+=cur; if(acc>=P)acc-=P; return;}
  for(int a=0;a<K[k];a++){
    val[k]=G[k][a];
    u64 c=mulm(cur,W[k][a]);
    for(int q=0;q<nf[k] && c;q++){int f=fr[k][q]; ll s=0; for(int r=0;r<flen[f];r++) s+=fc[f][r]*val[fl[f][r]]; c=mulm(c,red(s));}
    if(c) dfs(k+1,c);
  }
}
int main(){
  if(scanf("%llu %d %d",&P,&m,&L)!=3) return 1;
  for(int i=0;i<m;i++){scanf("%d",&K[i]); for(int a=0;a<K[i];a++) scanf("%lld",&G[i][a]);
    for(int a=0;a<K[i];a++){u64 d=1; for(int b=0;b<K[i];b++) if(b!=a) d=mulm(d,red(G[i][a]-G[i][b])); if(!d){fprintf(stderr,"grid diff div by p\n");return 2;} W[i][a]=powm(d,P-2);} }
  for(int f=0;f<L;f++){scanf("%d",&flen[f]); int mx=-1; for(int r=0;r<flen[f];r++){scanf("%d %lld",&fl[f][r],&fc[f][r]); if(fl[f][r]>mx)mx=fl[f][r];}
    if(mx<0){fprintf(stderr,"const factor\n");return 3;} fr[mx][nf[mx]++]=f;}
  dfs(0,1); printf("%llu\n",acc); return 0;
}
