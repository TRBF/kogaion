/* Verifier's own closure code (no code shared with enum.c / realise.py).
   Z[1/2]-span membership via integer echelon form + dyadic back-substitution. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXN 10
#define W 6           /* 64*6 = 384 >= 378 */
typedef int64_t i64;
static int N, NE, NR;
static int EA[64], EB[64];
static int RA[400], RB[400], RC[400], RD[400];
static void die(const char*s){fprintf(stderr,"FATAL %s\n",s);exit(3);}
static i64 mul(i64 a,i64 b){i64 r; if(__builtin_mul_overflow(a,b,&r)) die("ovf"); return r;}
static i64 sub(i64 a,i64 b){i64 r; if(__builtin_sub_overflow(a,b,&r)) die("ovf"); return r;}
int setup(int n){
  N=n; NE=0; for(int a=0;a<n;a++)for(int b=a+1;b<n;b++){EA[NE]=a;EB[NE]=b;NE++;}
  NR=0; for(int i=0;i<NE;i++)for(int j=i+1;j<NE;j++){
    int a=EA[i],b=EB[i],c=EA[j],d=EB[j];
    if(a==c||a==d||b==c||b==d) continue;
    RA[NR]=a;RB[NR]=b;RC[NR]=c;RD[NR]=d;NR++;}
  return NR;
}
int relinfo(int i,int*out){out[0]=RA[i];out[1]=RB[i];out[2]=RC[i];out[3]=RD[i];return 0;}
static void relvec(int r,i64*v){memset(v,0,sizeof(i64)*MAXN);v[RA[r]]++;v[RB[r]]++;v[RC[r]]--;v[RD[r]]--;}
/* echelon: rows[k][N]; returns rank, rows reordered so row i has pivot col piv[i], increasing, zeros left */
static int echelon(i64 (*R)[MAXN], int m, int *piv){
  int r=0;
  for(int c=0;c<N && r<m;c++){
    for(;;){ /* Euclid on column c among rows r..m-1 */
      int best=-1;
      for(int i=r;i<m;i++) if(R[i][c] && (best<0 || llabs(R[i][c])<llabs(R[best][c]))) best=i;
      if(best<0) goto nextcol;
      if(best!=r){ for(int j=0;j<N;j++){i64 t=R[r][j];R[r][j]=R[best][j];R[best][j]=t;} }
      int done=1;
      for(int i=r+1;i<m;i++) if(R[i][c]){ i64 q=R[i][c]/R[r][c];
        for(int j=0;j<N;j++) R[i][j]=sub(R[i][j],mul(q,R[r][j]));
        if(R[i][c]) done=0; }
      if(done) break;
    }
    piv[r]=c; r++;
    nextcol:;
  }
  /* drop zero rows (rows r..m-1 are zero now) */
  for(int i=r;i<m;i++)for(int j=0;j<N;j++) if(R[i][j]) die("echelon");
  return r;
}
/* is x in Z[1/2]-span of echelon rows? */
static int member(i64 (*B)[MAXN], int k, int *piv, const i64 *x0){
  i64 x[MAXN]; memcpy(x,x0,sizeof(i64)*MAXN);
  int i=0;
  for(int c=0;c<N;c++){
    if(i<k && piv[i]==c){
      i64 g=B[i][c]; if(g<0) g=-g; i64 go=g; int s=0; while(!(go&1)){go>>=1;s++;}
      if(x[c]%go) return 0;
      /* need g | 2^t x[c] */
      int vx=0; i64 xc=x[c];
      if(xc){ while(!(xc&1)){xc>>=1;vx++;} int t=s-vx; if(t<0)t=0;
        for(int j=0;j<N;j++) x[j]=mul(x[j],(i64)1<<t);
        i64 q=x[c]/B[i][c]; if(x[c]%B[i][c]) die("div");
        for(int j=0;j<N;j++) x[j]=sub(x[j],mul(q,B[i][j]));
        if(x[c]) die("red");
      }
      /* keep x small: divide out common power of 2 (unit in Z[1/2]) */
      int allz=1; for(int j=0;j<N;j++) if(x[j]) allz=0;
      if(allz) return 1;
      for(;;){int ev=1; for(int j=0;j<N;j++) if(x[j]&1) ev=0; if(!ev)break; for(int j=0;j<N;j++) x[j]/=2;}
      i++;
    } else if(x[c]) return 0;
  }
  for(int j=0;j<N;j++) if(x[j]) return 0;
  return 1;
}
/* closure of the relations listed in mask (W words) plus extra relation ex (-1 none).
   returns 1 consistent (out = closure mask), 0 inconsistent */
static int closure_basis(i64 (*B)[MAXN], int k, int *piv, uint64_t *out){
  i64 v[MAXN];
  for(int a=0;a<N;a++)for(int b=a+1;b<N;b++){ memset(v,0,sizeof v); v[a]=1; v[b]=-1; if(member(B,k,piv,v)) return 0; }
  memset(out,0,8*W);
  for(int r=0;r<NR;r++){ relvec(r,v); if(member(B,k,piv,v)) out[r>>6]|=1ULL<<(r&63); }
  return 1;
}
static int basis_of(const uint64_t *mask, i64 (*B)[MAXN], int *piv){
  static __thread i64 R[400][MAXN]; int m=0;
  for(int r=0;r<NR;r++) if(mask[r>>6]>>(r&63)&1){ relvec(r,R[m]); m++; }
  int k=echelon(R,m,piv); for(int i=0;i<k;i++) memcpy(B[i],R[i],sizeof(i64)*MAXN); return k;
}
int closure(const uint64_t *mask, uint64_t *out){
  i64 B[MAXN][MAXN]; int piv[MAXN]; int k=basis_of(mask,B,piv); return closure_basis(B,k,piv,out);
}
/* all distinct consistent closures of P+r, r not in P. out has room for NR*W words. returns count */
int children(const uint64_t *P, uint64_t *out){
  i64 B[MAXN][MAXN]; int piv[MAXN]; int k=basis_of(P,B,piv);
  int cnt=0;
  for(int r=0;r<NR;r++){
    if(P[r>>6]>>(r&63)&1) continue;
    i64 R[MAXN+1][MAXN]; int pv[MAXN];
    for(int i=0;i<k;i++) memcpy(R[i],B[i],sizeof(i64)*MAXN);
    relvec(r,R[k]); int kk=echelon(R,k+1,pv);
    uint64_t C[W];
    if(!closure_basis(R,kk,pv,C)) continue;
    /* sanity: C contains P and r */
    for(int w=0;w<W;w++) if((C[w]&P[w])!=P[w]) die("notsuper");
    if(!(C[r>>6]>>(r&63)&1)) die("noR");
    int dup=0;
    for(int j=0;j<cnt && !dup;j++) if(!memcmp(out+j*W,C,8*W)) dup=1;
    if(!dup){ memcpy(out+cnt*W,C,8*W); cnt++; }
  }
  return cnt;
}
