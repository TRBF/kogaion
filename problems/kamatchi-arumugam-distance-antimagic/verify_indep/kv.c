// Independent verifier for Kamatchi-Arumugam distance antimagic conjecture.
// Modes:
//   kv solve SEED      : read graph6/sparse6 lines; classify twin / twin-free; find labelling for twin-free; verify.
//   kv count           : exact count of valid labellings over all n! perms (n<=9), print "g6 count twin?"
//   kv cert            : read "g6 l1,..,ln ..." lines, verify labelling (bijection, distinct open-nbhd sums), twin-free
//                        and "g6 T" lines: verify graph has twins.
// Open neighbourhood: w(u) = sum_{v adj u} f(v).  Twins: u!=v with N(u)==N(v).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef uint64_t u64;
static int n; static uint32_t adj[64];
static u64 rs;
static inline u64 rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }

static int decode(const char *s){
  memset(adj,0,sizeof adj);
  if(s[0]=='>' ) { if(!strncmp(s,">>graph6<<",10)) s+=10; else if(!strncmp(s,">>sparse6<<",11)) s+=11; }
  int sp = (s[0]==':');
  const unsigned char *p=(const unsigned char*)s+sp;
  if(p[0]==126) return -1; // not needed (n<=62)
  n=p[0]-63; p++;
  if(n>32) return -1;
  if(!sp){
    int bit=0; int k=0;
    for(int j=1;j<n;j++) for(int i=0;i<j;i++){
      int byte=k/6, off=5-(k%6); int b=((p[byte]-63)>>off)&1; k++;
      if(b){ adj[i]|=1u<<j; adj[j]|=1u<<i; }
    }
    (void)bit;
    // sanity: length
    int need=(n*(n-1)/2+5)/6; if((int)strlen((const char*)p)<need) return -2;
  } else {
    // sparse6
    int k=0; while((1<<k)<n) k++; if(n==1) k=0; // k = bits for n-1
    int kk=0; while((1<<kk) < n) kk++; // number of bits needed to represent n-1
    k = kk; if(n<=1) k=0;
    int v=0; int len=strlen((const char*)p);
    // bit stream
    long totbits=(long)len*6; long pos=0;
    #define GETBIT() ( ((p[pos/6]-63)>>(5-(pos%6)))&1 )
    while(1){
      if(pos+1+k>totbits) break;
      int b=GETBIT(); pos++;
      int x=0; for(int i=0;i<k;i++){ x=(x<<1)|GETBIT(); pos++; }
      if(b) v++;
      if(x>v) v=x;
      else if(v<n){ adj[x]|=1u<<v; adj[v]|=1u<<x; }
      if(v>=n) break;
    }
    // loops would set adj[x] bit x; reject
    for(int i=0;i<n;i++) if(adj[i]>>i&1) return -3;
  }
  return 0;
}
static int hastwin(void){
  for(int i=0;i<n;i++) for(int j=i+1;j<n;j++) if(adj[i]==adj[j]) return 1;
  return 0;
}
static int lab[64];
static int okperm(const int *f){
  int w[64]; static int seen[4096]; static int stamp=0; stamp++;
  for(int u=0;u<n;u++){ int s=0; uint32_t m=adj[u]; while(m){ int v=__builtin_ctz(m); m&=m-1; s+=f[v]; } w[u]=s; }
  for(int u=0;u<n;u++){ if(seen[w[u]]==stamp) return 0; seen[w[u]]=stamp; }
  return 1;
}
static int collisions(const int *f){
  int w[64]; int c=0; for(int u=0;u<n;u++){ int s=0; uint32_t m=adj[u]; while(m){ int v=__builtin_ctz(m); m&=m-1; s+=f[v]; } w[u]=s; }
  for(int u=0;u<n;u++) for(int v=u+1;v<n;v++) if(w[u]==w[v]) c++;
  return c;
}
static void shuffle(int *f){ for(int i=0;i<n;i++) f[i]=i+1; for(int i=n-1;i>0;i--){ int j=rnd()%(i+1); int t=f[i]; f[i]=f[j]; f[j]=t; } }
// exact DFS
static int dfs_f[64], dfs_used[64];
static int dfs(int i){
  if(i==n) return okperm(dfs_f);
  for(int l=1;l<=n;l++) if(!dfs_used[l]){ dfs_used[l]=1; dfs_f[i]=l;
    // prune: vertices whose all nbrs < = i are determined
    int ok=1; int w[64]; uint32_t done=(i+1>=32)?0xffffffffu:((1u<<(i+1))-1);
    int det[64]; int nd=0;
    for(int u=0;u<n;u++) if((adj[u]&~done)==0){ int s=0; uint32_t m=adj[u]; while(m){int v=__builtin_ctz(m); m&=m-1; s+=dfs_f[v];} w[nd]=s; det[nd++]=u; }
    for(int a=0;a<nd&&ok;a++) for(int b=a+1;b<nd;b++) if(w[a]==w[b]){ok=0;break;}
    if(ok && dfs(i+1)) return 1;
    dfs_used[l]=0; }
  return 0;
}
static int solve(int *f, char *how){
  for(int t=0;t<3000;t++){ shuffle(f); if(okperm(f)){*how='R'; return 1;} }
  for(int rest=0;rest<2000;rest++){
    shuffle(f); int c=collisions(f);
    for(int it=0; it<20000 && c>0; it++){
      int a=rnd()%n, b=rnd()%n; if(a==b) continue;
      int t=f[a]; f[a]=f[b]; f[b]=t; int c2=collisions(f);
      if(c2<=c || (rnd()%50==0)) c=c2; else { t=f[a]; f[a]=f[b]; f[b]=t; }
    }
    if(c==0 && okperm(f)){ *how='L'; return 1; }
  }
  if(n<=13){ memset(dfs_used,0,sizeof dfs_used); if(dfs(0)){ memcpy(f,dfs_f,sizeof(int)*n); *how='E'; return 1; } return 0; }
  *how='?'; return 0;
}
static long long countall(void){
  int f[16]; for(int i=0;i<n;i++) f[i]=i+1; long long c=0;
  // Heap's algorithm iterative
  int cc[16]={0}; if(okperm(f)) c++;
  int i=0; while(i<n){ if(cc[i]<i){ if(i%2==0){int t=f[0];f[0]=f[i];f[i]=t;} else {int t=f[cc[i]];f[cc[i]]=f[i];f[i]=t;} if(okperm(f)) c++; cc[i]++; i=0; } else { cc[i]=0; i++; } }
  return c;
}
int main(int argc,char**argv){
  char line[4096]; const char *mode=argv[1]; rs=argc>2?strtoull(argv[2],0,10)*2654435761ULL+12345:88172645463325252ULL;
  long long ntree=0, ng=0,ntw=0,ntf=0,nR=0,nL=0,nE=0,nfail=0,bad=0,certok=0,tok=0, hist[64]={0};
  while(fgets(line,sizeof line,stdin)){
    line[strcspn(line,"\r\n")]=0; if(!line[0]) continue;
    char g[1024]; char rest[2048]=""; sscanf(line,"%1023s %2047[^\n]",g,rest);
    if(decode(g)){ fprintf(stderr,"DECODE FAIL %s\n",g); bad++; continue; }
    ng++; hist[n]++;
    { int e=0; for(int i=0;i<n;i++) e+=__builtin_popcount(adj[i]); e/=2; uint32_t r=1, fr=1; while(fr){ uint32_t nf=0; uint32_t m=fr; while(m){int v=__builtin_ctz(m); m&=m-1; nf|=adj[v];} nf&=~r; r|=nf; fr=nf; } if(n==0) r=0; int conn=(n>0 && r==((n==32)?0xffffffffu:((1u<<n)-1))); if(conn&&e==n-1) ntree++; }
    int tw=hastwin();
    if(!strcmp(mode,"solve")){
      if(tw){ ntw++; continue; }
      ntf++; int f[64]; char how;
      if(solve(f,&how)){ if(!okperm(f)){printf("BUG %s\n",g);} if(how=='R')nR++; else if(how=='L')nL++; else nE++; }
      else { nfail++; printf("NOTFOUND %s\n",g); fflush(stdout); }
    } else if(!strcmp(mode,"count")){
      printf("%s %lld %d\n",g,countall(),tw);
    } else if(!strcmp(mode,"cert")){
      if(!strcmp(rest,"T")){ if(tw) tok++; else { bad++; printf("BADT %s\n",g);} continue; }
      int f[64]; int k=0; char *s=rest;
      while(k<n){ f[k++]=strtol(s,&s,10); if(*s==',') s++; else break; }
      int used[65]={0}; int okp=(k==n);
      for(int i=0;i<k&&okp;i++){ if(f[i]<1||f[i]>n||used[f[i]]) okp=0; else used[f[i]]=1; }
      if(okp && okperm(f) && !tw) certok++; else { bad++; printf("BADCERT %s %s\n",g,rest); }
    }
  }
  fprintf(stderr,"trees %lld ",ntree); fprintf(stderr,"mode %s graphs %lld twins %lld twinfree %lld R %lld L %lld E %lld NOTFOUND %lld certok %lld Tok %lld bad %lld\n",mode,ng,ntw,ntf,nR,nL,nE,nfail,certok,tok,bad);
  return 0;
}
