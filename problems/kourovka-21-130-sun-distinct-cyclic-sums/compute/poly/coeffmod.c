/* Coefficient of prod y_i^{t_i} in a polynomial F, computed modulo a prime q via
   coeff = sum_{c in C_1 x...x C_m} F(c) / prod phi_i'(c_i),  C_i = {0..t_i}
   (valid when deg F <= sum t_i).  F contains V(y) so only injective c contribute.
   Modes:
     cyc0 : n = cycle length, m = n-1 vars y_2..y_n, x_1 := 0.
            F = V(y) * prod_{i<j nonadjacent in C_n} (s_j - s_i), s_i = x_i + x_{i+1 mod n}
     cyc  : m = n vars, F = V(x) * prod_{nonadjacent}(s_j - s_i)
     path0: m = n-1 vars, x_1 := 0 (endpoint), s_i = x_i+x_{i+1}, i=1..n-1,
            F = V(y) * prod_{i<j<=n-1, j>i+1}(s_j - s_i)
   usage: coeffmod MODE n q t_1 ... t_m       prints coefficient mod q            */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned long long u64; typedef __uint128_t u128;
static u64 q;
static u64 mulm(u64 a,u64 b){return (u64)((u128)a*b%q);}
static u64 powm(u64 a,u64 e){u64 r=1;while(e){if(e&1)r=mulm(r,a);a=mulm(a,a);e>>=1;}return r;}
static u64 md(long long v){long long r=v%(long long)q; if(r<0) r+=q; return (u64)r;}
static int mode,n,m,t[64],x[64],used[128];
static int NP; static int PI[4096],PJ[4096];
static u64 invphi[64][128];
static u64 acc=0;
static u64 evalF(void){
  int X[64]; int S[64]; int L;
  if(mode==2){ /* path0 */
    X[0]=0; for(int i=0;i<m;i++) X[i+1]=x[i];
    for(int i=0;i<n-1;i++) S[i]=X[i]+X[i+1];
  } else if(mode==0){ X[0]=0; for(int i=0;i<m;i++) X[i+1]=x[i];
    for(int i=0;i<n;i++) S[i]=X[i]+X[(i+1)%n];
  } else { for(int i=0;i<n;i++) X[i]=x[i]; for(int i=0;i<n;i++) S[i]=X[i]+X[(i+1)%n]; }
  u64 r=1;
  for(int i=0;i<m;i++) for(int j=i+1;j<m;j++) r=mulm(r,md(x[j]-x[i]));
  for(int k=0;k<NP;k++) r=mulm(r,md(S[PJ[k]]-S[PI[k]]));
  u64 d=1; for(int i=0;i<m;i++) d=mulm(d,invphi[i][x[i]]);
  return mulm(r,d);
}
static void rec(int k){
  if(k==m){ acc+=evalF(); if(acc>=q) acc-=q; return; }
  for(int v=0;v<=t[k];v++) if(!used[v]){ used[v]=1; x[k]=v; rec(k+1); used[v]=0; }
}
int main(int argc,char**argv){
  if(!strcmp(argv[1],"cyc0")) mode=0; else if(!strcmp(argv[1],"cyc")) mode=1; else mode=2;
  n=atoi(argv[2]); q=strtoull(argv[3],0,10);
  m = (mode==1)? n : n-1;
  for(int i=0;i<m;i++) t[i]=atoi(argv[4+i]);
  NP=0;
  if(mode<2){ for(int i=0;i<n;i++) for(int j=i+1;j<n;j++){int d=j-i; if(d!=1 && d!=n-1){PI[NP]=i;PJ[NP]=j;NP++;}} }
  else { for(int i=0;i<n-1;i++) for(int j=i+2;j<n-1;j++){PI[NP]=i;PJ[NP]=j;NP++;} }
  for(int i=0;i<m;i++) for(int c=0;c<=t[i];c++){ u64 p=1; for(int d=0;d<=t[i];d++) if(d!=c) p=mulm(p,md(c-d)); invphi[i][c]=powm(p,q-2); }
  rec(0);
  printf("%llu\n",acc); return 0;
}
