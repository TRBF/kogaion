// Tabu search for rectangle-free C-colouring of n x m grid.
// Objective: sum over colours k and row pairs (i,i') of C(cnt_k(i,i'),2), cnt = #columns where both rows have colour k.
// usage: tabu n m C seed maxsteps outfile
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXN 64
#define MAXC 8
int n,m,C; int g[MAXN][MAXN]; int cnt[MAXC][MAXN][MAXN]; long tabu[MAXN][MAXN][MAXC];
static unsigned long long rs; static inline unsigned long long rnd(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
int main(int argc,char**argv){
  n=atoi(argv[1]);m=atoi(argv[2]);C=atoi(argv[3]);rs=atoll(argv[4])*2654435761ULL+1;long maxs=atol(argv[5]);
  for(int i=0;i<n;i++)for(int j=0;j<m;j++)g[i][j]=rnd()%C;
  memset(cnt,0,sizeof cnt);
  for(int j=0;j<m;j++)for(int i=0;i<n;i++)for(int i2=i+1;i2<n;i2++)if(g[i][j]==g[i2][j]){cnt[g[i][j]][i][i2]++;cnt[g[i][j]][i2][i]++;}
  long f=0;for(int k=0;k<C;k++)for(int i=0;i<n;i++)for(int i2=i+1;i2<n;i2++)f+=cnt[k][i][i2]*(cnt[k][i][i2]-1)/2;
  long best=f;
  for(long step=0;step<maxs;step++){
    long bd=1<<30;int bi=-1,bj=-1,bk=-1,nb=0;
    for(int i=0;i<n;i++)for(int j=0;j<m;j++){int a=g[i][j];
      long rem=0; long add[MAXC]; for(int k=0;k<C;k++)add[k]=0;
      for(int i2=0;i2<n;i2++){if(i2==i)continue;int c=g[i2][j]; if(c==a)rem+=cnt[a][i][i2]-1; else add[c]+=cnt[c][i][i2];}
      for(int k=0;k<C;k++){if(k==a)continue;long d=add[k]-rem;
        if(tabu[i][j][k]>step && f+d>=best)continue;
        if(d<bd){bd=d;bi=i;bj=j;bk=k;nb=1;} else if(d==bd){nb++; if(rnd()%nb==0){bi=i;bj=j;bk=k;}}}}
    if(bi<0)continue;
    int a=g[bi][bj];
    for(int i2=0;i2<n;i2++){if(i2==bi)continue;int c=g[i2][bj]; if(c==a){cnt[a][bi][i2]--;cnt[a][i2][bi]--;} if(c==bk){cnt[bk][bi][i2]++;cnt[bk][i2][bi]++;}}
    g[bi][bj]=bk; f+=bd; tabu[bi][bj][a]=step+ 10 + rnd()% (n*m/10+1);
    if(f<best){best=f; if(best<=3) fprintf(stderr,"step %ld best %ld\n",step,best);}
    if(f==0){FILE*o=fopen(argv[6],"w");for(int i=0;i<n;i++){for(int j=0;j<m;j++)fputc('0'+g[i][j],o);fputc('\n',o);}fclose(o);printf("FOUND step %ld\n",step);return 0;}
    if(step%1000000==0){printf("step %ld f %ld best %ld\n",step,f,best);fflush(stdout);}
  }
  printf("NOTFOUND best %ld\n",best);return 1;
}
