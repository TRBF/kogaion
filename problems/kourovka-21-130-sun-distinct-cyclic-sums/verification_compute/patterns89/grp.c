/* brute force: all n-subsets containing 0 of G = Z_m1 x ... x Z_mk. For each: pattern mask (points = elements in
   increasing index order), good-cycle existence (first good cycle found from all (n-1)!/2 cycles).
   writes unique labelled masks (hex) to stdout. usage: grp n m1 [m2 ...] */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#define W 6
int n,NE,NR,eid[16][16],rid[64][64],ea[64],eb[64];
int ncyc=0; uint64_t (*cm)[W]; int perm[16],used[16];
void rec(int k){
  if(k==n){ if(perm[1]>perm[n-1]) return;
    int ed[16]; for(int i=0;i<n;i++) ed[i]=eid[perm[i]][perm[(i+1)%n]];
    memset(cm[ncyc],0,8*W);
    for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){int r=rid[ed[i]][ed[j]]; if(r>=0) cm[ncyc][r>>6]|=1ULL<<(r&63);}
    ncyc++; return;}
  for(int v=1;v<n;v++) if(!used[v]){used[v]=1;perm[k]=v;rec(k+1);used[v]=0;}
}
int k_, mo[8], G; int addt[400][400];
uint64_t (*store)[W]; long ns=0, cap=0;
int cmpm(const void*a,const void*b){return memcmp(a,b,8*W);}
long nsub=0, nfail=0; int sel[16];
void visit(){
  uint64_t P[W]={0}; int s[64];
  for(int e=0;e<NE;e++) s[e]=addt[sel[ea[e]]][sel[eb[e]]];
  for(int i=0;i<NE;i++)for(int j=i+1;j<NE;j++){int r=rid[i][j]; if(r>=0 && s[i]==s[j]) P[r>>6]|=1ULL<<(r&63);}
  /* adjacent-edge collision impossible: check anyway */
  for(int i=0;i<NE;i++)for(int j=i+1;j<NE;j++) if(rid[i][j]<0 && s[i]==s[j]){fprintf(stderr,"adjacent collision!\n");exit(2);}
  int good=0; for(int c=0;c<ncyc;c++){int ok=1; for(int w=0;w<W;w++) if(cm[c][w]&P[w]){ok=0;break;} if(ok){good=1;break;}}
  nsub++; if(!good){nfail++; if(nfail<=5){fprintf(stderr,"FAIL:"); for(int i=0;i<n;i++)fprintf(stderr," %d",sel[i]); fprintf(stderr,"\n");}}
  if(ns==cap){cap=cap?2*cap:1<<16; store=realloc(store,sizeof(*store)*cap);}
  memcpy(store[ns++],P,8*W);
}
void choose(int pos,int start){
  if(pos==n){visit();return;}
  for(int x=start;x<=G-(n-pos);x++){sel[pos]=x;choose(pos+1,x+1);}
}
int main(int argc,char**argv){
  n=atoi(argv[1]); k_=argc-2; G=1; for(int i=0;i<k_;i++){mo[i]=atoi(argv[2+i]);G*=mo[i];}
  for(int x=0;x<G;x++)for(int y=0;y<G;y++){int a=x,b=y,r=0,mul=1; for(int i=k_-1;i>=0;i--){int d=(a%mo[i]+b%mo[i])%mo[i]; r+=d*mul; mul*=mo[i]; a/=mo[i]; b/=mo[i];} addt[x][y]=r;}
  NE=0; for(int a=0;a<n;a++)for(int b=a+1;b<n;b++){eid[a][b]=eid[b][a]=NE;ea[NE]=a;eb[NE]=b;NE++;}
  memset(rid,-1,sizeof rid); NR=0;
  for(int i=0;i<NE;i++)for(int j=i+1;j<NE;j++){ if(ea[i]==ea[j]||ea[i]==eb[j]||eb[i]==ea[j]||eb[i]==eb[j]) continue; rid[i][j]=rid[j][i]=NR++; }
  long nc=1; for(int i=3;i<n;i++) nc*=i; cm=malloc(sizeof(*cm)*nc); perm[0]=0; used[0]=1; rec(1);
  sel[0]=0; choose(1,1);
  qsort(store,ns,sizeof(*store),cmpm); long u=0;
  for(long i=0;i<ns;i++){ if(u&&!memcmp(store[u-1],store[i],8*W)) continue; memcpy(store[u++],store[i],8*W);}
  for(long i=0;i<u;i++){ int started=0; for(int w=W-1;w>=0;w--){ if(!started){ if(store[i][w]||w==0){printf("%lx",store[i][w]);started=1;} } else printf("%016lx",store[i][w]); } printf("\n"); }
  fprintf(stderr,"n=%d G=%d subsets=%ld no_good=%ld unique_labelled_patterns=%ld\n",n,G,nsub,nfail,u);
  return 0;
}
