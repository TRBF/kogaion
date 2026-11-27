/* Read graph6 lines from stdin (n<=32); print those that are NOT 5-colourable (chi>=6). */
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include <stdlib.h>
static int n; static uint32_t adj[32]; static int col[32]; static int order[32];
static int K=5;
static int bt(int i,int maxc){
  if(i==n) return 1;
  int v=order[i]; uint32_t used=0;
  for(int j=0;j<i;j++){int u=order[j]; if(adj[v]>>u&1) used|=1u<<col[u];}
  int lim = maxc+1<K? maxc+1 : K-1;
  for(int c=0;c<=lim;c++) if(!(used>>c&1)){col[v]=c; if(bt(i+1, c>maxc?c:maxc)) return 1;}
  return 0;
}
int main(int argc,char**argv){
  if(argc>1) K=atoi(argv[1]);
  char line[1024]; long cnt=0,out=0;
  while(fgets(line,sizeof line,stdin)){
    char*p=line; if(*p=='>'&&p[1]=='>') p+=10;
    n=p[0]-63; memset(adj,0,sizeof adj);
    int k=6,x=0; char*q=p+1;
    for(int j=1;j<n;j++)for(int i=0;i<j;i++){ if(k==6){x=*q++-63;k=0;} if(x&(32>>k)){adj[i]|=1u<<j;adj[j]|=1u<<i;} k++; }
    /* order: greedy by max degree into already-ordered set (smallest-last-ish) */
    int placed[32]={0};
    for(int i=0;i<n;i++){int best=-1,bs=-1,bd=-1;
      for(int v=0;v<n;v++) if(!placed[v]){int s=0; for(int j=0;j<i;j++) if(adj[v]>>order[j]&1) s++;
        int d=__builtin_popcount(adj[v]); if(s>bs||(s==bs&&d>bd)){bs=s;bd=d;best=v;}}
      order[i]=best;placed[best]=1;}
    cnt++;
    if(!bt(0,-1)){fputs(line,stdout);out++;}
  }
  fprintf(stderr,"read %ld, non-%d-colourable %ld\n",cnt,K,out);
  return 0;
}
