/* KC test (critic round 1 statement):
   for class-2 cubic G, pair {x,y} with G-x-y 3-edge-colourable, z not in {x,y}:
   exists realization f0 of c(1_x+1_y) (Z2^2, colours 0,1,2 = nonzero elements) and d != c
   with z in the component of x in the subgraph of edges with f0(e) != d.
   Realizations = colourings of G-x-y extended (Lemma 5 of solver A); all extensions enumerated.
   Usage: kc < file.g6   ; prints one summary line per graph, and FAIL lines. */
#include "g6.h"
#include <time.h>
static int X,Y; static int col[MAXN*2]; static int used[MAXN]; static int order[MAXN*2]; static int K;
static uint64_t cover, full; static long ncol; static int done;
static int ext_e[8][2], ext_m[8][2], next_; /* common neighbour choices */
static void bfs_cover(int *f, int p, int t){
  uint64_t s=1ULL<<X; int st[MAXN], sp=0; st[sp++]=X;
  while(sp){int a=st[--sp]; for(int j=0;j<3;j++){int b=adj[a][j]; if(s>>b&1) continue; int c=f[eid[a][b]]; if(c==p||c==t){s|=1ULL<<b; st[sp++]=b;}}}
  cover|=s;
}
static void process(void){
  ncol++;
  int f[MAXN*2]; memcpy(f,col,sizeof(int)*M);
  next_=0;
  for(int w=0;w<N;w++){ if(w==X||w==Y) continue;
    int nb[3],k=0; for(int j=0;j<3;j++){int u=adj[w][j]; if(u==X||u==Y) nb[k++]=u;}
    if(!k) continue;
    int miss[3],mk=0; for(int c=0;c<3;c++) if(!(used[w]>>c&1)) miss[mk++]=c;
    if(mk!=k){fprintf(stderr,"internal mk\n");exit(1);}
    if(k==1) f[eid[w][nb[0]]]=miss[0];
    else { ext_e[next_][0]=eid[w][nb[0]]; ext_e[next_][1]=eid[w][nb[1]]; ext_m[next_][0]=miss[0]; ext_m[next_][1]=miss[1]; next_++; }
  }
  int exy = eid[X][Y];
  for(int msk=0;msk<(1<<next_);msk++){
    for(int i=0;i<next_;i++){int b=msk>>i&1; f[ext_e[i][0]]=ext_m[i][b]; f[ext_e[i][1]]=ext_m[i][1-b];}
    int nc = exy>=0 ? 3 : 1;
    for(int c=0;c<nc;c++){
      if(exy>=0) f[exy]=c;
      int cnt[3]={0,0,0}; for(int j=0;j<3;j++) cnt[f[eid[X][adj[X][j]]]]++;
      int p=-1,no=0; for(int a=0;a<3;a++) if(cnt[a]&1){p=a;no++;}
      int cnty[3]={0,0,0}; for(int j=0;j<3;j++) cnty[f[eid[Y][adj[Y][j]]]]++;
      int py=-1,noy=0; for(int a=0;a<3;a++) if(cnty[a]&1){py=a;noy++;}
      if(no!=1||noy!=1||p!=py){fprintf(stderr,"not a realization of c(1x+1y) (graph colourable?) no=%d noy=%d p=%d py=%d\n",no,noy,p,py); exit(2);}
      for(int t=0;t<3;t++) if(t!=p) bfs_cover(f,p,t);
      if(cover==full){done=1;return;}
    }
  }
}
static void rec(int i){
  if(done) return;
  if(i==K){process();return;}
  int e=order[i],u=eu[e],v=ev[e];
  for(int c=0;c<3;c++){ if(i==0&&c) break; int b=1<<c; if((used[u]|used[v])&b) continue;
    used[u]|=b; used[v]|=b; col[e]=c; rec(i+1); used[u]&=~b; used[v]&=~b; if(done) return; }
}
int main(int argc,char**argv){
  static char line[4096]; long gi=0; long tot_pairs=0,tot_colp=0,tot_fail_pairs=0,tot_fail_trip=0,graphs_fail=0;
  clock_t t0=clock();
  while(fgets(line,sizeof line,stdin)){
    line[strcspn(line,"\r\n")]=0; if(!*line) continue;
    if(parse_g6(line)<0){fprintf(stderr,"bad\n");continue;}
    full = (N==64)?~0ULL:((1ULL<<N)-1);
    int colp=0, failp=0, failt=0;
    for(X=0;X<N;X++) for(Y=X+1;Y<N;Y++){
      /* edge order: BFS over G-x-y, all components */
      int seen[MAXN*2]={0}, vis[MAXN]={0}, q[MAXN]; K=0;
      vis[X]=vis[Y]=1;
      for(int s=0;s<N;s++){ if(vis[s]) continue; int qh=0,qt=0; q[qt++]=s; vis[s]=1;
        while(qh<qt){int a=q[qh++]; for(int j=0;j<3;j++){int b=adj[a][j]; if(b==X||b==Y) continue; int e=eid[a][b]; if(!seen[e]){seen[e]=1;order[K++]=e;} if(!vis[b]){vis[b]=1;q[qt++]=b;}}}}
      memset(used,0,sizeof used); cover=(1ULL<<X)|(1ULL<<Y); ncol=0; done=0;
      rec(0);
      tot_pairs++;
      if(ncol>0){ colp++;
        if(cover!=full){ failp++; uint64_t miss=full&~cover; int z;
          for(z=0;z<N;z++) if(miss>>z&1){ failt++; printf("FAIL g=%ld %s x=%d y=%d z=%d ncol=%ld\n",gi,line,X,Y,z,ncol);} }
      }
    }
    tot_colp+=colp; tot_fail_pairs+=failp; tot_fail_trip+=failt; if(failp) graphs_fail++;
    if(argc>1) printf("graph %ld n=%d colourable_pairs=%d fail_pairs=%d fail_triples=%d\n",gi,N,colp,failp,failt);
    gi++; fflush(stdout);
  }
  printf("SUMMARY graphs=%ld pairs=%ld colourable_pairs=%ld KC_fail_pairs=%ld KC_fail_triples=%ld graphs_with_fail=%ld cpu=%.1fs\n",gi,tot_pairs,tot_colp,tot_fail_pairs,tot_fail_trip,graphs_fail,(double)(clock()-t0)/CLOCKS_PER_SEC);
  return 0;
}
