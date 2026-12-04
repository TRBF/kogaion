/* minimal graph6 parser for cubic graphs, n <= 64 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define MAXN 64
static int N, M;
static int adj[MAXN][3], deg[MAXN];
static int eu[MAXN*2], ev[MAXN*2];
static int eid[MAXN][MAXN];
static int parse_g6(const char *s){
  int i,j,k; const unsigned char *p=(const unsigned char*)s;
  if(*p=='>') { /* header */ while(*p && *p!='<') p++; if(*p) p+=2; }
  N=*p++-63; M=0;
  for(i=0;i<N;i++){deg[i]=0; for(j=0;j<N;j++) eid[i][j]=-1;}
  k=6; int x=0;
  for(j=1;j<N;j++) for(i=0;i<j;i++){
    if(k==6){ x=*p++-63; k=0; }
    int bit=(x>>(5-k))&1; k++;
    if(bit){ if(deg[i]>=3||deg[j]>=3) return -1; adj[i][deg[i]++]=j; adj[j][deg[j]++]=i; eu[M]=i; ev[M]=j; eid[i][j]=eid[j][i]=M; M++; }
  }
  for(i=0;i<N;i++) if(deg[i]!=3) return -1;
  return N;
}
