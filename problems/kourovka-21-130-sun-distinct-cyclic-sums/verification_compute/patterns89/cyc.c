/* count good Hamilton cycles for each pattern (hex mask per line, first token). Own relation indexing
   identical to clos.c (edges lex, disjoint edge pairs i<j). prints ngood per line. */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#define W 6
int n, NE, NR, eid[16][16], rid[64][64];
int ncyc=0; uint64_t (*cm)[W];
int perm[16], used[16];
void rec(int k){
  if(k==n){ if(perm[1]>perm[n-1]) return; /* each undirected cycle once */
    int ed[16]; for(int i=0;i<n;i++){int a=perm[i],b=perm[(i+1)%n]; ed[i]=eid[a][b];}
    memset(cm[ncyc],0,8*W);
    for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){int r=rid[ed[i]][ed[j]]; if(r>=0) cm[ncyc][r>>6]|=1ULL<<(r&63);}
    ncyc++; return;}
  for(int v=1;v<n;v++) if(!used[v]){used[v]=1;perm[k]=v;rec(k+1);used[v]=0;}
}
int hexval(char c){return c<='9'?c-'0':c-'a'+10;}
int main(int argc,char**argv){
  n=atoi(argv[1]); int ea[64],eb[64]; NE=0;
  for(int a=0;a<n;a++)for(int b=a+1;b<n;b++){eid[a][b]=eid[b][a]=NE;ea[NE]=a;eb[NE]=b;NE++;}
  memset(rid,-1,sizeof rid); NR=0;
  for(int i=0;i<NE;i++)for(int j=i+1;j<NE;j++){ if(ea[i]==ea[j]||ea[i]==eb[j]||eb[i]==ea[j]||eb[i]==eb[j]) continue; rid[i][j]=rid[j][i]=NR++; }
  long nc=1; for(int i=3;i<n;i++) nc*=i; /* (n-1)!/2 */
  cm=malloc(sizeof(*cm)*nc); perm[0]=0; used[0]=1; rec(1);
  if(ncyc!=nc){fprintf(stderr,"cyc count %d vs %ld\n",ncyc,nc);return 1;}
  fprintf(stderr,"n=%d NR=%d cycles=%d\n",n,NR,ncyc);
  char line[1<<16]; long cnt=0, fail=0, mn=1L<<60;
  while(fgets(line,sizeof line,stdin)){
    uint64_t P[W]={0}; char *s=line; int L=0; while(s[L]&&s[L]!=' '&&s[L]!='\n')L++;
    for(int i=0;i<L;i++){int bit=(L-1-i)*4; int v=hexval(s[i]); for(int t=0;t<4;t++) if(v>>t&1){int b=bit+t; P[b>>6]|=1ULL<<(b&63);} }
    long g=0; for(int c=0;c<ncyc;c++){int ok=1; for(int w=0;w<W;w++) if(cm[c][w]&P[w]){ok=0;break;} g+=ok;}
    printf("%ld\n",g); cnt++; if(!g)fail++; if(g<mn)mn=g;
  }
  fprintf(stderr,"patterns=%ld no_good_cycle=%ld min_good=%ld\n",cnt,fail,mn);
}
