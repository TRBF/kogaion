/* read graph6 cubic graphs on stdin, print those that are NOT 3-edge-colourable */
#include "g6.h"
static int col[MAXN*2]; static int used[MAXN]; static int order[MAXN*2];
static int rec(int i){
  if(i==M) return 1;
  int e=order[i],u=eu[e],v=ev[e];
  for(int c=0;c<3;c++){ if(i==0&&c) break; int b=1<<c; if((used[u]|used[v])&b) continue;
    used[u]|=b; used[v]|=b; col[e]=c; if(rec(i+1)) return 1; used[u]&=~b; used[v]&=~b; }
  return 0;
}
int main(){
  static char line[4096]; long tot=0,c2=0;
  while(fgets(line,sizeof line,stdin)){
    line[strcspn(line,"\r\n")]=0; if(!*line) continue;
    if(parse_g6(line)<0){fprintf(stderr,"bad %s\n",line);continue;}
    tot++;
    /* BFS edge order */
    int seen[MAXN*2]; memset(seen,0,sizeof seen); int q[MAXN],qh=0,qt=0,vis[MAXN]; memset(vis,0,sizeof vis);
    int k=0; q[qt++]=0; vis[0]=1;
    while(qh<qt){int a=q[qh++]; for(int j=0;j<3;j++){int b=adj[a][j],e=eid[a][b]; if(!seen[e]){seen[e]=1;order[k++]=e;} if(!vis[b]){vis[b]=1;q[qt++]=b;}}}
    if(k!=M){fprintf(stderr,"disconnected\n");}
    memset(used,0,sizeof used);
    if(!rec(0)){ c2++; puts(line); }
  }
  fprintf(stderr,"total %ld class2 %ld\n",tot,c2);
  return 0;
}
