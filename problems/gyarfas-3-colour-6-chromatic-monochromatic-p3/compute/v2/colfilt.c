/* Independent filter (v2). Reads graph6 from stdin (n<=32). Prints graphs that are
   (a) NOT 5-colourable (DSATUR branch-and-bound style exact search), and
   (b) K6-free  (a K6 is never 3-edge-colourable without monochromatic P3, since R(P4,P4,P4)=6;
                 we only drop K6-containing graphs if argv[1]=="k6").
   stderr: counts.  Written independently of ../mixed/chi6filter.c. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef uint32_t W;
static int n; static W adj[32]; static int col[32]; static W sat[32]; /* sat[v]: bitmask of colours seen in nbhd */
#define K 5
static long nodes;
static int dsat(int ncol){ /* returns 1 if extendable to proper K-colouring */
  int best=-1, bs=-1, bd=-1;
  for(int v=0;v<n;v++) if(col[v]<0){
    int s=__builtin_popcount(sat[v]);
    if(s>=K) return 0;
    int d=0; W a=adj[v]; for(int u=0;u<n;u++) if((a>>u&1)&&col[u]<0) d++;
    if(s>bs||(s==bs&&d>bd)){bs=s;bd=d;best=v;}
  }
  if(best<0) return 1;
  nodes++;
  int v=best; int lim = ncol<K? ncol+1 : K; /* new colour only = ncol (symmetry) */
  for(int c=0;c<lim;c++){
    if(sat[v]>>c&1) continue;
    W saved[32]; memcpy(saved,sat,sizeof saved);
    col[v]=c; for(int u=0;u<n;u++) if(adj[v]>>u&1) sat[u]|=1u<<c;
    if(dsat(c==ncol? ncol+1: ncol)) return 1;
    col[v]=-1; memcpy(sat,saved,sizeof saved);
  }
  return 0;
}
static int hasK6(void){ /* simple clique search */
  for(int a=0;a<n;a++){W A=adj[a]&~((2u<<a)-1);
   for(int b=0;b<n;b++) if(A>>b&1){W B=A&adj[b]&~((2u<<b)-1);
    for(int c=0;c<n;c++) if(B>>c&1){W C=B&adj[c]&~((2u<<c)-1);
     for(int d=0;d<n;d++) if(C>>d&1){W D=C&adj[d]&~((2u<<d)-1);
      for(int e=0;e<n;e++) if(D>>e&1){ if(D&adj[e]&~((2u<<e)-1)) return 1; }}}}}
  return 0;
}
int main(int argc,char**argv){
  int dropk6 = (argc>1 && !strcmp(argv[1],"k6"));
  char line[256]; long rd=0, nc=0, out=0;
  while(fgets(line,sizeof line,stdin)){
    char*p=line; if(p[0]=='>') continue;
    n=p[0]-63; for(int i=0;i<n;i++){adj[i]=0;col[i]=-1;sat[i]=0;}
    int bit=0; char*q=p+1; int x=0;
    for(int j=1;j<n;j++) for(int i=0;i<j;i++){
      if(bit%6==0) x=(*q++)-63;
      if((x>>(5-bit%6))&1){adj[i]|=1u<<j; adj[j]|=1u<<i;}
      bit++;
    }
    rd++;
    if(dsat(0)) continue;
    nc++;
    if(dropk6 && hasK6()) continue;
    out++; fputs(line,stdout);
  }
  fprintf(stderr,"read %ld nonK5col %ld output %ld\n",rd,nc,out);
  return 0;
}
