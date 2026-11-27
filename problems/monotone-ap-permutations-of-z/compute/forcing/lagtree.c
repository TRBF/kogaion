/* DFS over finite prefixes of lists of Z with no monotone 4-AP, subject to lag constraints:
     for i<j with f(i), f(j) of OPPOSITE sign (nonneg vs neg):  q_c*|f(i)| <= p_c*|f(j)| + q_c*K
     for i<j with f(i), f(j) of the SAME sign:                   q_s*|f(i)| <= p_s*|f(j)| + q_s*K
   (p_s = 0 means: no same-sign constraint).
   Under these constraints the tree is finitely branching and every infinite branch is a
   bijection N -> Z (see 02-forcing.md).  If the DFS exhausts, no such list exists.
   Usage: lagtree p_c q_c p_s q_s K maxdepth   */
#include <stdio.h>
#include <stdlib.h>
#define OFF 4000
static int pos[2*OFF+1];
static int seq[4000];
static long long nodes=0; static int best=0; static int bestseq[4000];
static int pc,qc,ps,qs,K,maxdepth;
#define P(x) pos[(x)+OFF]
static int creates4(int x,int n){
  for(int j=0;j<n;j++){ int c=seq[j]; int b=2*c-x, a=3*c-2*x;
    if(b<-OFF||b>OFF||a<-OFF||a>OFF) continue;
    int pb=P(b), pa=P(a);
    if(pb>=0 && pa>=0 && pa<pb && pb<j) return 1; }
  return 0;
}
static int mag(int x){return x>=0?x:-x;}
static int dfs(int n){
  nodes++;
  if(n>best){best=n; for(int i=0;i<n;i++) bestseq[i]=seq[i];}
  if(n>=maxdepth) return 1;
  int mp=0; while(P(mp)>=0) mp++;          /* smallest unplaced nonneg */
  int mn=1; while(P(-mn)>=0) mn++;         /* smallest unplaced negative magnitude */
  /* bounds on |x| for candidate x */
  long long bpos = ((long long)pc*mn)/qc + K;              /* x>=0 must not kill -mn */
  long long bneg = ((long long)pc*mp)/qc + K;              /* -y must not kill mp */
  if(ps>0){ long long t=((long long)ps*mp)/qs+K; if(t<bpos) bpos=t;
            t=((long long)ps*mn)/qs+K; if(t<bneg) bneg=t; }
  if(bpos>OFF-10||bneg>OFF-10){fprintf(stderr,"range\n"); exit(1);}
  /* enumerate candidates by increasing magnitude, alternating sign */
  long long B = bpos>bneg?bpos:bneg;
  for(int m=0;m<=B;m++){
    for(int sg=0;sg<2;sg++){
      int x = sg==0? m : -m;
      if(sg==1 && m==0) continue;
      if(sg==0 && m>bpos) continue;
      if(sg==1 && m>bneg) continue;
      if(P(x)>=0) continue;
      if(creates4(x,n)) continue;
      P(x)=n; seq[n]=x;
      int r=dfs(n+1);
      P(x)=-1;
      if(r) return 1;
    }
  }
  return 0;
}
int main(int argc,char**argv){ setvbuf(stdout,NULL,_IONBF,0);
  pc=atoi(argv[1]); qc=atoi(argv[2]); ps=atoi(argv[3]); qs=atoi(argv[4]); K=atoi(argv[5]); maxdepth=atoi(argv[6]);
  for(int i=0;i<2*OFF+1;i++) pos[i]=-1;
  int r=dfs(0);
  printf("cross=%d/%d same=%d/%d K=%d maxdepth=%d : %s  nodes=%lld  deepest=%d\n",pc,qc,ps,qs,K,maxdepth,
     r?"REACHED maxdepth (no refutation)":"TREE EXHAUSTED (no such list)",nodes,best);
  printf("deepest prefix:"); for(int i=0;i<best && i<80;i++) printf(" %d",bestseq[i]); printf("\n");
  return 0;
}
