/* Brute force: every n-subset A of Z_p^k (containing 0, WLOG by translation) has a cyclic
   ordering with pairwise distinct adjacent sums?  usage: brute p k n part nparts [maxsubsets] */
#include <stdio.h>
#include <stdlib.h>
typedef unsigned long long u64;
static int p,k,N,n; static int ADD[256][256];
static int A[16], ord[16]; static int usedE; static u64 usedS[4];
static int dfs(int d){
  if(d==n){ int s=ADD[A[ord[n-1]]][A[ord[0]]]; return !((usedS[s>>6]>>(s&63))&1); }
  for(int i=1;i<n;i++) if(!(usedE>>i&1)){
    int s=ADD[A[ord[d-1]]][A[i]];
    if((usedS[s>>6]>>(s&63))&1) continue;
    usedE|=1<<i; usedS[s>>6]|=1ULL<<(s&63); ord[d]=i;
    int r=dfs(d+1);
    usedE&=~(1<<i); usedS[s>>6]&=~(1ULL<<(s&63));
    if(r) return 1;
  }
  return 0;
}
int main(int argc,char**argv){
  p=atoi(argv[1]);k=atoi(argv[2]);n=atoi(argv[3]); int part=atoi(argv[4]),np=atoi(argv[5]);
  N=1; for(int i=0;i<k;i++) N*=p;
  for(int a=0;a<N;a++) for(int b=0;b<N;b++){int r=0,m=1,x=a,y=b; for(int i=0;i<k;i++){r+=((x%p+y%p)%p)*m; m*=p; x/=p; y/=p;} ADD[a][b]=r;}
  int c[16]; for(int i=0;i<n-1;i++) c[i]=i+1; /* combination of n-1 from 1..N-1 */
  u64 cnt=0,bad=0,idx=0;
  while(1){
    if(idx++%np==part){
      A[0]=0; for(int i=0;i<n-1;i++) A[i+1]=c[i];
      usedE=1; usedS[0]=usedS[1]=usedS[2]=usedS[3]=0; ord[0]=0;
      if(!dfs(1)){ bad++; printf("BAD:"); for(int i=0;i<n;i++) printf(" %d",A[i]); printf("\n"); }
      cnt++;
    }
    int i=n-2; while(i>=0 && c[i]==N-1-(n-2-i)) i--; if(i<0) break;
    c[i]++; for(int j=i+1;j<n-1;j++) c[j]=c[j-1]+1;
  }
  printf("p=%d k=%d n=%d part=%d checked=%llu bad=%llu\n",p,k,n,part,cnt,bad); return 0;
}
