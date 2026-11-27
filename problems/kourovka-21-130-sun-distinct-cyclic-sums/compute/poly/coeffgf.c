/* Coefficient of prod x_i^{t_i} in P'(x) = V(x) * prod_{nonadjacent i<j}(s_j - s_i)  (mode cyc)
   or in the pinned Q (mode cyc0), computed in GF(p^2) via the grid formula, with
   C_i = first t_i+1 elements of L = {0,1,...,p-1, w, w+1, ..., w+p-1, 2w, ...}, w^2 = r a non-residue.
   The coefficient is an integer, so the GF(p^2) result lies in F_p and equals coeff mod p.
   This allows grids larger than p (needed when t_i >= p).
   usage: coeffgf MODE n p t_1 .. t_m      prints coeff mod p                                   */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int p,P2,r;
static int *addt,*subt,*mult;
static int enc(int a,int b){return a+p*b;}
static int fadd(int x,int y){return enc((x%p+y%p)%p,(x/p+y/p)%p);}
static int fsub(int x,int y){return enc((x%p-y%p+p)%p,(x/p-y/p+p)%p);}
static int fmul(int x,int y){long a=x%p,b=x/p,c=y%p,d=y/p; return enc((int)((a*c+r*b%p*d)%p),(int)((a*d+b*c)%p));}
static int mode,n,m,t[64],x[64],used[64],L[64];
static int NP,PI[4096],PJ[4096]; static int invphi[64][64]; static int acc=0;
static void rec(int k){
  if(k==m){
    int X[64],S[64];
    if(mode==0){X[0]=0;for(int i=0;i<m;i++)X[i+1]=L[x[i]];} else for(int i=0;i<n;i++)X[i]=L[x[i]];
    for(int i=0;i<n;i++) S[i]=addt[X[i]*P2+X[(i+1)%n]];
    int v=1;
    for(int i=0;i<m;i++)for(int j=i+1;j<m;j++) v=mult[v*P2+subt[L[x[j]]*P2+L[x[i]]]];
    for(int q=0;q<NP;q++) v=mult[v*P2+subt[S[PJ[q]]*P2+S[PI[q]]]];
    for(int i=0;i<m;i++) v=mult[v*P2+invphi[i][x[i]]];
    acc=addt[acc*P2+v]; return; }
  for(int v=0;v<=t[k];v++) if(!used[v]){used[v]=1;x[k]=v;rec(k+1);used[v]=0;}
}
int main(int argc,char**argv){
  mode=strcmp(argv[1],"cyc0")?1:0; n=atoi(argv[2]); p=atoi(argv[3]); P2=p*p;
  for(r=2;r<p;r++){int sq=0;for(int z=0;z<p;z++) if(z*z%p==r) sq=1; if(!sq) break;}
  addt=malloc(sizeof(int)*P2*P2); subt=malloc(sizeof(int)*P2*P2); mult=malloc(sizeof(int)*P2*P2);
  for(int i=0;i<P2;i++)for(int j=0;j<P2;j++){addt[i*P2+j]=fadd(i,j);subt[i*P2+j]=fsub(i,j);mult[i*P2+j]=fmul(i,j);}
  m=(mode==1)?n:n-1; for(int i=0;i<m;i++) t[i]=atoi(argv[4+i]);
  for(int k=0;k<64 && k<P2;k++) L[k]=k;   /* k = a + p*b  <->  a + b*w */
  NP=0; for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){int d=j-i; if(d!=1&&d!=n-1){PI[NP]=i;PJ[NP]=j;NP++;}}
  for(int i=0;i<m;i++) for(int c=0;c<=t[i];c++){
    int v=1; for(int d=0;d<=t[i];d++) if(d!=c) v=mult[v*P2+subt[L[c]*P2+L[d]]];
    int inv=-1; for(int y=1;y<P2;y++) if(mult[v*P2+y]==1){inv=y;break;}
    invphi[i][c]=inv; }
  rec(0);
  if(acc>=p) printf("ERROR value outside prime field: %d\n",acc); else printf("%d\n",acc);
  return 0;
}
