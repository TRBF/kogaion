/* Boundary-state sets of 2-poles for strong 6-edge-colourings of truncations.
   Input: graph6 of connected D with exactly two degree-2 vertices u<v (the poles), rest cubic, simple.
   T(D): triangle per vertex; at a pole the triangle has a free corner (port) u0.
   For a strong 6-colouring of T(D) define the state (a,A,b,B):
     A = {colours of the two triangle edges at port u0}, a = the unique colour missing from the
     5-clique {3 triangle edges at u, 2 T(D)-edges leaving the non-port corners of u}; same for v.
   (In a glued graph the cut edge at u must get colour a.)  We fix a=0, A={1,2} (colour symmetry)
   and test, with incremental CaDiCaL, each of the 60 choices (b,B), B a 2-subset of colours != b.
   Output: "<g6> <mask as 60-char 0/1 string>"  (index = b*10 + rank of B among pairs of {0..5}\{b}). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "ccadical.h"
#define MAXN 40
static int n, nb[MAXN][3], d[MAXN];
static int ne, TEa[200], TEb[200];
static int parse(char *s){
  int len=strlen(s); while(len&&(s[len-1]=='\n'||s[len-1]=='\r')) s[--len]=0;
  n=s[0]-63; memset(d,0,sizeof d); char *p=s+1; int bit=0,val=0;
  for(int j=1;j<n;j++) for(int i=0;i<j;i++){ if(!bit){val=(*p++)-63;bit=6;} bit--; if((val>>bit)&1){ if(d[i]>=3||d[j]>=3) return -1; nb[i][d[i]++]=j; nb[j][d[j]++]=i; } }
  return 0;
}
/* T-vertex id: 3*v+slot; slot<d[v] => corner toward nb[v][slot]; slot==2 at a pole => port */
static int slot(int v,int u){ for(int i=0;i<d[v];i++) if(nb[v][i]==u) return i; return -1; }
int main(void){
  char line[256];
  while(fgets(line,sizeof line,stdin)){
    if(parse(line)<0){ fprintf(stderr,"parse\n"); return 2; }
    int pole[2], np=0; for(int i=0;i<n;i++){ if(d[i]==2){ if(np<2) pole[np]=i; np++; } else if(d[i]!=3){ fprintf(stderr,"deg\n"); return 2; } }
    if(np!=2){ fprintf(stderr,"poles %d\n",np); return 2; }
    ne=0;
    for(int v=0;v<n;v++){ int a=3*v; TEa[ne]=a;TEb[ne++]=a+1; TEa[ne]=a;TEb[ne++]=a+2; TEa[ne]=a+1;TEb[ne++]=a+2; }
    for(int v=0;v<n;v++) for(int i=0;i<d[v];i++){ int u=nb[v][i]; if(u>v){ TEa[ne]=3*v+i; TEb[ne++]=3*u+slot(u,v);} }
    int NT=3*n; static char tadj[3*MAXN][3*MAXN]; memset(tadj,0,sizeof tadj);
    for(int e=0;e<ne;e++) tadj[TEa[e]][TEb[e]]=tadj[TEb[e]][TEa[e]]=1;
    (void)NT;
    CCaDiCaL *S=ccadical_init();
    #define V(e,c) ((e)*6+(c)+1)
    for(int e=0;e<ne;e++){ for(int c=0;c<6;c++) ccadical_add(S,V(e,c)); ccadical_add(S,0); }
    for(int e=0;e<ne;e++) for(int f=e+1;f<ne;f++){
      int x[2]={TEa[e],TEb[e]}, y[2]={TEa[f],TEb[f]}, c=0;
      for(int i=0;i<2;i++) for(int j=0;j<2;j++) if(x[i]==y[j]||tadj[x[i]][y[j]]) c=1;
      if(c) for(int k=0;k<6;k++){ ccadical_add(S,-V(e,k)); ccadical_add(S,-V(f,k)); ccadical_add(S,0); }
    }
    /* at pole p (vertex w): triangle edges t0=(w0,w1) idx 3w, t1=(w0,w2) idx 3w+1 [w0 = corner slot0? no]: */
    /* corners: slot0 -> nb[w][0], slot1 -> nb[w][1], slot2 = port. Triangle edges: (s0,s1)=3w, (s0,s2)=3w+1, (s1,s2)=3w+2.
       Port edges: 3w+1 (s0-port), 3w+2 (s1-port). Non-port: 3w (s0-s1) plus pendant edges at s0, s1. */
    int portE[2][2], fiveE[2][5];
    for(int p=0;p<2;p++){ int w=pole[p]; portE[p][0]=3*w+1; portE[p][1]=3*w+2;
      fiveE[p][0]=3*w; fiveE[p][1]=3*w+1; fiveE[p][2]=3*w+2; int q=3;
      for(int e=3*n;e<ne;e++) if(TEa[e]/3==w||TEb[e]/3==w) fiveE[p][q++]=e;
      if(q!=5){ fprintf(stderr,"five\n"); return 2; } }
    /* auxiliary var m(p,c): colour c missing from the 5-clique at pole p  <=>  c not used on any of the five.
       We assert missing colour via: for all five edges, not colour c. */
    char mask[61]; mask[60]=0;
    for(int b=0;b<6;b++){ int r=0;
      for(int x=0;x<6;x++) for(int y=x+1;y<6;y++){ if(x==b||y==b) continue;
        /* assumptions */
        for(int k=0;k<5;k++) ccadical_assume(S,-V(fiveE[0][k],0));          /* a = 0 */
        /* A = {1,2}: port edges at u coloured 1,2 in some order -> use clause-free trick: assume port0 in {1,2} via constrain */
        ccadical_constrain(S,V(portE[0][0],1)); ccadical_constrain(S,V(portE[0][0],2)); ccadical_constrain(S,0);
        ccadical_assume(S,-V(portE[0][1],0)); ccadical_assume(S,-V(portE[0][1],3)); ccadical_assume(S,-V(portE[0][1],4)); ccadical_assume(S,-V(portE[0][1],5));
        for(int k=0;k<5;k++) ccadical_assume(S,-V(fiveE[1][k],b));
        for(int c=0;c<6;c++) if(c!=x&&c!=y){ ccadical_assume(S,-V(portE[1][0],c)); ccadical_assume(S,-V(portE[1][1],c)); }
        int res=ccadical_solve(S);
        mask[b*10+r]= res==10?'1':(res==20?'0':'?'); r++;
      }
    }
    ccadical_release(S);
    printf("%s %d %d %s\n", line, pole[0], pole[1], mask); fflush(stdout);
  }
  return 0;
}
