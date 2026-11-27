/* frac: Monte Carlo estimate (heuristic) of fraction of uniformly random 2-colourings
   that rainbow-connect all non-adjacent pairs. usage: frac K < g6 ; prints "frac g6" for every graph */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static uint64_t rng=0x9E3779B97F4A7C15ULL;
static inline uint64_t rnd(void){ rng^=rng<<13; rng^=rng>>7; rng^=rng<<17; return rng; }
int main(int argc,char**argv){
  long K=atol(argv[1]); char line[4096]; int adj[64][64],eid[64][64];
  while(fgets(line,sizeof line,stdin)){
    line[strcspn(line,"\r\n")]=0; if(!line[0])continue;
    unsigned char*p=(unsigned char*)line; int n=p[0]-63,k=0; p++; memset(adj,0,sizeof adj);
    for(int j=1;j<n;j++)for(int i=0;i<j;i++){ if(((p[k/6]-63)>>(5-k%6))&1)adj[i][j]=adj[j][i]=1; k++; }
    int ne=0; for(int i=0;i<n;i++)for(int j=i+1;j<n;j++) if(adj[i][j]) eid[i][j]=eid[j][i]=ne++;
    /* pair masks: for each nonadjacent pair, list of (e1,e2) */
    static int A[4096],B[4096],st[2100]; int np=0,t=0;
    for(int u=0;u<n;u++)for(int v=u+1;v<n;v++) if(!adj[u][v]){ st[np++]=t; for(int w=0;w<n;w++) if(adj[u][w]&&adj[w][v]){A[t]=eid[u][w];B[t]=eid[w][v];t++;} }
    st[np]=t; if(np==0) continue;
    long good=0;
    for(long s=0;s<K;s++){
      uint64_t c=rnd(); if(ne>64) {fprintf(stderr,"too many edges\n");return 1;}
      int ok=1; for(int q=0;q<np&&ok;q++){ int r=0; for(int z=st[q];z<st[q+1];z++) if(((c>>A[z])^(c>>B[z]))&1){r=1;break;} ok=r; }
      good+=ok;
    }
    printf("%.6f %s\n",(double)good/K,line);
  }
  return 0;
}
