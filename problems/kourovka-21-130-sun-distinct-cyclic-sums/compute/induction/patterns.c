/* C port of patterns.py: enumerate all sets S of edge-pair relations (e_a+e_b-e_c-e_d) on n points
   that are closed under Z[1/2]-span and consistent (no e_i-e_j in the Z[1/2]-span);
   check each admits a Hamilton cycle containing no relation of S.
   usage: patterns n prune(0/1).  prune=1: prune branch when some cycle has all its relations excluded
   (only failures are then reported; leaf count is not the number of patterns). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef long long ll;
#define MAXN 8
#define MAXR 210
#define W 4
typedef struct { unsigned long long w[W]; } bits;
static int n, R, NC, prune;
static int rel[MAXR][MAXN], dif[64][MAXN], ND;
static bits cyc[2600];
static ll leaves=0, fails=0, nodes=0;
static ll gcdll(ll a, ll b){ if(a<0)a=-a; if(b<0)b=-b; while(b){ll t=a%b;a=b;b=t;} return a; }
static int setb(bits*b,int k){ b->w[k>>6]|=1ULL<<(k&63); return 0; }
static int getb(const bits*b,int k){ return (b->w[k>>6]>>(k&63))&1; }
/* basis: rows in echelon form, nb rows */
typedef struct { ll r[MAXN][MAXN]; int nb; } basis_t;
static void add_row(const basis_t*in, const int*v, basis_t*out){
  ll rows[MAXN+1][MAXN]; int nr=0;
  for(int i=0;i<in->nb;i++){ memcpy(rows[nr++], in->r[i], sizeof(ll)*MAXN); }
  for(int j=0;j<MAXN;j++) rows[nr][j]= j<n? v[j]:0; nr++;
  out->nb=0;
  int col=0;
  while(nr>0 && col<n){
    /* euclid on column col */
    for(;;){
      int piv=-1; ll best=0; int cnt=0;
      for(int i=0;i<nr;i++) if(rows[i][col]){ cnt++; ll a=llabs(rows[i][col]); if(piv<0||a<best){piv=i;best=a;} }
      if(cnt==0){ col++; break; }
      if(cnt==1){
        if(rows[piv][col]<0) for(int j=0;j<n;j++) rows[piv][j]=-rows[piv][j];
        memcpy(out->r[out->nb++], rows[piv], sizeof(ll)*MAXN);
        /* remove piv */
        memcpy(rows[piv], rows[nr-1], sizeof(ll)*MAXN); nr--;
        /* drop zero rows */
        for(int i=0;i<nr;){ int z=1; for(int j=0;j<n;j++) if(rows[i][j]){z=0;break;}
          if(z){ memcpy(rows[i], rows[nr-1], sizeof(ll)*MAXN); nr--; } else i++; }
        col++; break;
      }
      for(int i=0;i<nr;i++) if(i!=piv && rows[i][col]){ ll q=rows[i][col]/rows[piv][col]; for(int j=0;j<n;j++) rows[i][j]-=q*rows[piv][j]; }
    }
  }
}
/* r in Z[1/2]-span of basis? rational solve with (num,den) */
static int in_span(const basis_t*b, const int*v){
  ll num[MAXN], den[MAXN]; for(int j=0;j<n;j++){num[j]=v[j];den[j]=1;}
  for(int k=0;k<b->nb;k++){
    int p=0; while(b->r[k][p]==0)p++;
    /* c = res[p]/b[p] */
    ll cn=num[p], cd=den[p]*b->r[k][p]; if(cd<0){cn=-cn;cd=-cd;} ll g=gcdll(cn,cd); if(g){cn/=g;cd/=g;}
    if(cn==0) continue;
    { ll d=cd; while(d%2==0) d/=2; if(d!=1) { /* coefficient has odd denominator: could still be fine? no: coefficients unique */ return 0; } }
    for(int j=0;j<n;j++){ if(!b->r[k][j]) continue;
      /* num/den - cn*b/cd */
      ll a=num[j]*cd - cn*b->r[k][j]*den[j]; ll d=den[j]*cd; ll g2=gcdll(a,d); if(g2){a/=g2;d/=g2;} else {d=1;}
      if(d<0){a=-a;d=-d;} num[j]=a; den[j]=d; }
  }
  for(int j=0;j<n;j++) if(num[j]) return 0;
  return 1;
}
static int disjoint(const bits*a,const bits*b){ for(int i=0;i<W;i++) if(a->w[i]&b->w[i]) return 0; return 1; }
static int subset(const bits*a,const bits*b){ for(int i=0;i<W;i++) if(a->w[i]&~b->w[i]) return 0; return 1; }
static void dfs(int i, const basis_t*B, bits S, bits X){
  nodes++;
  if(prune) for(int c=0;c<NC;c++) if(subset(&cyc[c],&X)) return;
  while(i<R && getb(&S,i)) i++;
  if(i==R){
    leaves++; int ok=0; for(int c=0;c<NC;c++) if(disjoint(&cyc[c],&S)){ok=1;break;}
    if(!ok){ fails++; if(fails<=5){ printf("FAIL:"); for(int k=0;k<R;k++) if(getb(&S,k)){printf(" [");for(int j=0;j<n;j++)printf("%d,",rel[k][j]);printf("]");} printf("\n"); } }
    return;
  }
  basis_t nb; add_row(B, rel[i], &nb);
  int cons=1; for(int d=0;d<ND;d++) if(in_span(&nb,dif[d])){cons=0;break;}
  if(cons){
    bits cl=S; int okx=1;
    for(int k=0;k<R;k++) if(!getb(&cl,k) && in_span(&nb,rel[k])){ if(getb(&X,k)){okx=0;break;} setb(&cl,k); }
    if(okx) dfs(i+1,&nb,cl,X);
  }
  bits X2=X; setb(&X2,i); dfs(i+1,B,S,X2);
}
static int E[64][2], NE; static int eid[MAXN][MAXN];
static int relid[64][64];
static int perm[MAXN], used[MAXN];
static void gencyc(int d){
  if(d==n){ if(perm[1]>perm[n-1]) return; bits m; memset(&m,0,sizeof m);
    int es[MAXN]; for(int i=0;i<n;i++){int a=perm[i],b=perm[(i+1)%n]; es[i]=eid[a][b];}
    for(int i=0;i<n;i++) for(int j=i+1;j<n;j++){ int k=relid[es[i]][es[j]]; if(k>=0) setb(&m,k);} cyc[NC++]=m; return; }
  for(int v=1;v<n;v++) if(!used[v]){used[v]=1;perm[d]=v;gencyc(d+1);used[v]=0;}
}
int main(int argc,char**argv){
  n=atoi(argv[1]); prune=argc>2?atoi(argv[2]):0;
  NE=0; for(int a=0;a<n;a++) for(int b=a+1;b<n;b++){E[NE][0]=a;E[NE][1]=b;eid[a][b]=eid[b][a]=NE;NE++;}
  memset(relid,-1,sizeof relid); R=0;
  for(int e=0;e<NE;e++) for(int f=e+1;f<NE;f++){
    int a=E[e][0],b=E[e][1],c=E[f][0],d=E[f][1]; if(a==c||a==d||b==c||b==d) continue;
    memset(rel[R],0,sizeof rel[R]); rel[R][a]++;rel[R][b]++;rel[R][c]--;rel[R][d]--; relid[e][f]=relid[f][e]=R; R++; }
  ND=0; for(int a=0;a<n;a++) for(int b=a+1;b<n;b++){ memset(dif[ND],0,sizeof dif[ND]); dif[ND][a]=1; dif[ND][b]=-1; ND++; }
  perm[0]=0; used[0]=1; NC=0; gencyc(1);
  basis_t B0; B0.nb=0; bits S0,X0; memset(&S0,0,sizeof S0); memset(&X0,0,sizeof X0);
  dfs(0,&B0,S0,X0);
  printf("n=%d relations=%d cycles=%d prune=%d nodes=%lld leaves=%lld failures=%lld\n",n,R,NC,prune,nodes,leaves,fails);
  return 0;
}
