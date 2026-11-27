/* Exact cover via Knuth's Algorithm X (dancing links), MRV column choice with random tie-break,
   randomized row order, node limit, restarts.
   stdin: N M  then M lines: s p1 ... ps   (points 0..N-1)
   argv: nodelimit restarts seed
   stdout: "SAT r1 r2 ..." (row indices) | "UNSAT" (complete search, only if restarts exhausted on first full run) | "UNKNOWN" */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct { int L,R,U,D,C,row; } Node;
static Node *nd; static int *S; static int N,M,nn;
static long long nodes, limit; static int *sol; static int depth_found=-1;
static unsigned long long rs;
static unsigned rnd(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return (unsigned)(rs>>11); }
static void cover(int c){ nd[nd[c].R].L=nd[c].L; nd[nd[c].L].R=nd[c].R;
  for(int i=nd[c].D;i!=c;i=nd[i].D) for(int j=nd[i].R;j!=i;j=nd[j].R){ nd[nd[j].D].U=nd[j].U; nd[nd[j].U].D=nd[j].D; S[nd[j].C]--; } }
static void uncover(int c){ for(int i=nd[c].U;i!=c;i=nd[i].U) for(int j=nd[i].L;j!=i;j=nd[j].L){ S[nd[j].C]++; nd[nd[j].D].U=j; nd[nd[j].U].D=j; }
  nd[nd[c].R].L=c; nd[nd[c].L].R=c; }
static int maxdepth=0;
static int search(int k){ if(k>maxdepth) maxdepth=k;
  if(nd[0].R==0){ depth_found=k; return 1; }
  if(++nodes>limit) return -1;
  int best=-1,bs=1<<30,cnt=0;
  for(int c=nd[0].R;c!=0;c=nd[c].R){ if(S[c]<bs){bs=S[c];best=c;cnt=1;} else if(S[c]==bs){ cnt++; if(rnd()%cnt==0) best=c; } }
  if(bs==0) return 0;
  int c=best; cover(c);
  /* collect rows, random order */
  int rows[bs]; int r=0; for(int i=nd[c].D;i!=c;i=nd[i].D) rows[r++]=i;
  for(int i=r-1;i>0;i--){ int j=rnd()%(i+1); int t=rows[i]; rows[i]=rows[j]; rows[j]=t; }
  int res=0;
  for(int q=0;q<r;q++){ int i=rows[q]; sol[k]=nd[i].row;
    for(int j=nd[i].R;j!=i;j=nd[j].R) cover(nd[j].C);
    res=search(k+1);
    for(int j=nd[i].L;j!=i;j=nd[j].L) uncover(nd[j].C);
    if(res!=0) break; }
  uncover(c); return res;
}
int main(int argc,char**argv){
  limit=atoll(argv[1]); int restarts=atoi(argv[2]); rs=strtoull(argv[3],0,10)*2654435761ULL+12345;
  if(scanf("%d %d",&N,&M)!=2) return 1;
  int cap=N+1; int **rowsp=malloc(sizeof(int*)*M); int *rs_=malloc(sizeof(int)*M); long tot=0;
  for(int r=0;r<M;r++){ int s; scanf("%d",&s); rs_[r]=s; rowsp[r]=malloc(sizeof(int)*s); for(int t=0;t<s;t++) scanf("%d",&rowsp[r][t]); tot+=s; }
  nd=malloc(sizeof(Node)*(cap+tot)); S=calloc(cap,sizeof(int)); sol=malloc(sizeof(int)*(N+1));
  for(int restart=0;restart<restarts;restart++){
    memset(S,0,sizeof(int)*cap);
    for(int c=0;c<=N;c++){ nd[c].L=(c+N)%(N+1); nd[c].R=(c+1)%(N+1); nd[c].U=nd[c].D=c; nd[c].C=c; }
    nn=N+1;
    for(int r=0;r<M;r++){ int first=-1;
      for(int t=0;t<rs_[r];t++){ int c=rowsp[r][t]+1; int x=nn++; nd[x].C=c; nd[x].row=r;
        nd[x].U=nd[c].U; nd[x].D=c; nd[nd[c].U].D=x; nd[c].U=x; S[c]++;
        if(first<0){ first=x; nd[x].L=nd[x].R=x; } else { nd[x].R=first; nd[x].L=nd[first].L; nd[nd[first].L].R=x; nd[first].L=x; } } }
    nodes=0; int res=search(0);
    if(res==1){ printf("SAT"); for(int k=0;k<depth_found;k++) printf(" %d",sol[k]); printf("\n"); return 0; }
    if(res==0){ printf("UNSAT\n"); return 0; }
  }
  printf("UNKNOWN maxdepth=%d\n", maxdepth); return 0;
}
