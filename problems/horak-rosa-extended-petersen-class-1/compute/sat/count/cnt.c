// count proper D-edge-colourings of a D-regular graph with edges at vertex 0 fixed to 0..D-1
// (= number of colourings up to colour permutation). input: nv ne D then edges (ordered).
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
int nv,ne,D,eu[4000],ev[4000];unsigned used[200];int deg_left[200];
long long cnt=0,nodes=0;double tlim;clock_t t0;int timedout=0;
// forward check: every vertex w must have |free colours| == deg_left and each uncoloured edge must have an option
int adj_e[200][32],adjn[200];int col[4000];
static int fc(int w){ unsigned fr=((1u<<D)-1)&~used[w];
  for(int j=0;j<adjn[w];j++){int e=adj_e[w][j]; if(col[e]>=0)continue; int o=eu[e]==w?ev[e]:eu[e]; if(!(fr&~used[o]))return 0;} return 1;}
void rec(int i){
  if(timedout)return;
  if(i==ne){cnt++;return;}
  if((++nodes&0xfffff)==0 && (double)(clock()-t0)/CLOCKS_PER_SEC>tlim){timedout=1;return;}
  if(col[i]>=0){rec(i+1);return;}
  int u=eu[i],v=ev[i];unsigned av=((1u<<D)-1)&~(used[u]|used[v]);
  while(av){int c=__builtin_ctz(av);av&=av-1;
    col[i]=c;used[u]|=1u<<c;used[v]|=1u<<c;
    int ok=1; for(int j=0;j<adjn[u]&&ok;j++){int e=adj_e[u][j];if(col[e]<0){int o=eu[e]==u?ev[e]:eu[e]; ok=fc(o);}}
    for(int j=0;j<adjn[v]&&ok;j++){int e=adj_e[v][j];if(col[e]<0){int o=eu[e]==v?ev[e]:eu[e]; ok=fc(o);}}
    if(ok && fc(u) && fc(v)) rec(i+1);
    col[i]=-1;used[u]&=~(1u<<c);used[v]&=~(1u<<c);}
}
int main(int argc,char**argv){tlim=atof(argv[1]);scanf("%d %d %d",&nv,&ne,&D);
  for(int i=0;i<ne;i++){scanf("%d %d",&eu[i],&ev[i]);col[i]=-1;adj_e[eu[i]][adjn[eu[i]]++]=i;adj_e[ev[i]][adjn[ev[i]]++]=i;}
  for(int j=0;j<adjn[0];j++){int e=adj_e[0][j];col[e]=j;used[eu[e]]|=1u<<j;used[ev[e]]|=1u<<j;}
  t0=clock();rec(0);
  printf("%s %lld %.2f\n",timedout?"TIMEOUT_lowerbound":"EXACT",cnt,(double)(clock()-t0)/CLOCKS_PER_SEC);return 0;}
