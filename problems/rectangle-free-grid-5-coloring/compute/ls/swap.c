// Tabu search with column-composition-preserving swap moves (swap colours of two cells in one column).
// Each column initialised with a prescribed colour multiset (types given as argv), so the search stays inside
// the ansatz "column j has composition comp[j]".  Objective = #monochromatic rectangles (as tabu2).
// usage: swap n m seed maxsteps outfile tenure  comp  where comp is e.g. "32222" or a comma-separated list cycled over columns (counts for colours 0..4
// before a per-column random rotation that balances which colour gets the large class).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXN 48
#define C 5
int n,m; int g[MAXN][MAXN]; int cnt[C][MAXN][MAXN]; int S[MAXN][MAXN][C]; int cc[MAXN][C];
long tabu[MAXN][MAXN][C];
static unsigned long long rs; static inline unsigned long long rnd(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
static void cntchg(int c,int p,int q,int d){cnt[c][p][q]+=d; cnt[c][q][p]+=d;
  for(int j=0;j<m;j++){ if(g[q][j]==c) S[p][j][c]+=d; if(g[p][j]==c) S[q][j][c]+=d; }}
static void setcell(int p,int j0,int b){int a=g[p][j0];
  for(int i=0;i<n;i++) if(i!=p) S[i][j0][a]-=cnt[a][i][p];
  g[p][j0]=-1; cc[j0][a]--;
  for(int q=0;q<n;q++) if(q!=p && g[q][j0]==a) cntchg(a,p,q,-1);
  for(int i=0;i<n;i++) if(i!=p) S[i][j0][b]+=cnt[b][i][p];
  g[p][j0]=b; cc[j0][b]++;
  for(int q=0;q<n;q++) if(q!=p && g[q][j0]==b) cntchg(b,p,q,+1);}
long fval(){long f=0;for(int k=0;k<C;k++)for(int i=0;i<n;i++)for(int i2=i+1;i2<n;i2++)f+=cnt[k][i][i2]*(cnt[k][i][i2]-1)/2;return f;}
int main(int argc,char**argv){
  n=atoi(argv[1]);m=atoi(argv[2]);rs=atoll(argv[3])*2654435761ULL+777;long maxs=atol(argv[4]);int tb=atoi(argv[6]);
  char comps[64][8]; int ncomp=0; {char buf[512]; strncpy(buf,argv[7],511); char*tok=strtok(buf,","); while(tok){strcpy(comps[ncomp++],tok); tok=strtok(NULL,",");}}
  for(int j=0;j<m;j++){int col[MAXN],t=0;int rot=j%C; const char*comp=comps[j%ncomp]; // rotate composition so big classes are spread over colours
    for(int k=0;k<C;k++)for(int c=0;c<comp[k]-'0';c++)col[t++]=(k+rot)%C;
    if(t!=n){fprintf(stderr,"bad comp\n");return 2;}
    for(int i=n-1;i>0;i--){int r=rnd()%(i+1);int x=col[i];col[i]=col[r];col[r]=x;}
    for(int i=0;i<n;i++)g[i][j]=col[i];}
  for(int j=0;j<m;j++)for(int i=0;i<n;i++){cc[j][g[i][j]]++;for(int i2=i+1;i2<n;i2++)if(g[i][j]==g[i2][j]){cnt[g[i][j]][i][i2]++;cnt[g[i][j]][i2][i]++;}}
  for(int i=0;i<n;i++)for(int j=0;j<m;j++)for(int i2=0;i2<n;i2++)if(i2!=i){int c=g[i2][j];S[i][j][c]+=cnt[c][i][i2];}
  long f=fval(), best=f;
  for(long step=0;step<maxs;step++){
    long bd=1<<30;int b1=-1,b2=-1,bj=-1,nb=0;
    for(int j=0;j<m;j++)for(int i1=0;i1<n;i1++){int a=g[i1][j]; long rem1=S[i1][j][a]-(cc[j][a]-1);
      for(int i2=i1+1;i2<n;i2++){int b=g[i2][j]; if(b==a)continue; long rem2=S[i2][j][b]-(cc[j][b]-1);
        if(rem1<=0&&rem2<=0)continue;
        long d = S[i1][j][b]-S[i1][j][a]+cc[j][a]-1 + S[i2][j][a]-cnt[a][i1][i2]-S[i2][j][b]+cc[j][b]-1-cnt[b][i1][i2];
        if((tabu[i1][j][b]>step||tabu[i2][j][a]>step) && f+d>=best)continue;
        if(d<bd){bd=d;b1=i1;b2=i2;bj=j;nb=1;} else if(d==bd){nb++; if(rnd()%nb==0){b1=i1;b2=i2;bj=j;}}}}
    if(b1<0)continue;
    int a=g[b1][bj],b=g[b2][bj]; setcell(b1,bj,b); setcell(b2,bj,a); f+=bd;
    long t=step+tb+rnd()%(tb+1); tabu[b1][bj][a]=t; tabu[b2][bj][b]=t;
    if(step%1000000==0){long ff=fval(); if(ff!=f){fprintf(stderr,"MISMATCH %ld %ld\n",f,ff);return 3;} printf("step %ld f %ld best %ld\n",step,f,best);fflush(stdout);}
    if(f<best){best=f; if(best<=2)fprintf(stderr,"step %ld best %ld\n",step,best);}
    if(f==0){if(fval()!=0)return 4;FILE*o=fopen(argv[5],"w");for(int i=0;i<n;i++){for(int j=0;j<m;j++)fputc('0'+g[i][j],o);fputc('\n',o);}fclose(o);printf("FOUND step %ld\n",step);return 0;}
  }
  printf("NOTFOUND best %ld\n",best);return 1;
}
