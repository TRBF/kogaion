// Incremental tabu search (TabuCol-style) for rectangle-free C-colouring of an n x m grid.
// f = sum_k sum_{i<i'} C(cnt_k(i,i'),2).  Moves restricted to cells in conflict.
// usage: tabu2 n m C seed maxsteps outfile [tenure_base] [init_file]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXN 48
#define MAXC 6
int n,m,C; int g[MAXN][MAXN]; int cnt[MAXC][MAXN][MAXN]; int S[MAXN][MAXN][MAXC]; int cc[MAXN][MAXC];
long tabu[MAXN][MAXN][MAXC];
static unsigned long long rs; static inline unsigned long long rnd(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
static void cntchg(int c,int p,int q,int d){ // cnt[c][p][q]+=d, maintain S
  cnt[c][p][q]+=d; cnt[c][q][p]+=d;
  for(int j=0;j<m;j++){ if(g[q][j]==c) S[p][j][c]+=d; if(g[p][j]==c) S[q][j][c]+=d; }
}
static void setcell(int p,int j0,int b){
  int a=g[p][j0];
  for(int i=0;i<n;i++) if(i!=p) S[i][j0][a]-=cnt[a][i][p];
  g[p][j0]=-1; cc[j0][a]--;
  for(int q=0;q<n;q++) if(q!=p && g[q][j0]==a) cntchg(a,p,q,-1);
  for(int i=0;i<n;i++) if(i!=p) S[i][j0][b]+=cnt[b][i][p];
  g[p][j0]=b; cc[j0][b]++;
  for(int q=0;q<n;q++) if(q!=p && g[q][j0]==b) cntchg(b,p,q,+1);
}
int main(int argc,char**argv){
  n=atoi(argv[1]);m=atoi(argv[2]);C=atoi(argv[3]);rs=atoll(argv[4])*2654435761ULL+12345;long maxs=atol(argv[5]);
  int tb = argc>7? atoi(argv[7]) : 10;
  for(int i=0;i<n;i++)for(int j=0;j<m;j++)g[i][j]=rnd()%C;
  if(argc>8){FILE*in=fopen(argv[8],"r");char buf[256];for(int i=0;i<n;i++){if(!fgets(buf,256,in))break;for(int j=0;j<m;j++)g[i][j]=buf[j]-'0';}fclose(in);}
  for(int j=0;j<m;j++)for(int i=0;i<n;i++){cc[j][g[i][j]]++;for(int i2=i+1;i2<n;i2++)if(g[i][j]==g[i2][j]){cnt[g[i][j]][i][i2]++;cnt[g[i][j]][i2][i]++;}}
  for(int i=0;i<n;i++)for(int j=0;j<m;j++)for(int i2=0;i2<n;i2++)if(i2!=i){int c=g[i2][j];S[i][j][c]+=cnt[c][i][i2];}
  long f=0;for(int k=0;k<C;k++)for(int i=0;i<n;i++)for(int i2=i+1;i2<n;i2++)f+=cnt[k][i][i2]*(cnt[k][i][i2]-1)/2;
  long best=f;
  for(long step=0;step<maxs;step++){
    long bd=1<<30;int bi=-1,bj=-1,bk=-1,nb=0;
    for(int i=0;i<n;i++)for(int j=0;j<m;j++){int a=g[i][j];
      long rem=S[i][j][a]-(cc[j][a]-1); if(rem<=0) continue;
      for(int k=0;k<C;k++){if(k==a)continue;long d=S[i][j][k]-rem;
        if(tabu[i][j][k]>step && f+d>=best)continue;
        if(d<bd){bd=d;bi=i;bj=j;bk=k;nb=1;} else if(d==bd){nb++; if(rnd()%nb==0){bi=i;bj=j;bk=k;}}}}
    if(bi<0)continue;
    int a=g[bi][bj]; setcell(bi,bj,bk); f+=bd;
    tabu[bi][bj][a]=step+ tb + rnd()% (tb+1) + f/2;
    if(f<best){best=f; if(best<=2){fprintf(stderr,"step %ld best %ld\n",step,best);}}
    if(f==0){FILE*o=fopen(argv[6],"w");for(int i=0;i<n;i++){for(int j=0;j<m;j++)fputc('0'+g[i][j],o);fputc('\n',o);}fclose(o);printf("FOUND step %ld\n",step);return 0;}
    if(step%5000000==0){printf("step %ld f %ld best %ld\n",step,f,best);fflush(stdout);}
  }
  printf("NOTFOUND best %ld\n",best);return 1;
}
