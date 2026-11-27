/* Find a non-nested n-matching in graph on ordered vertices 0..m-1 (adj[i] = bitmask of neighbours).
   Scan left to right; open lefts form a FIFO queue = bitmask (open lefts are increasing). Memoize failures. */
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#define HBITS 22
#define HSIZE (1u<<HBITS)
static uint64_t *tab = 0; static uint32_t *gen = 0; static uint32_t curgen = 0; static uint32_t ninserted = 0;
static int M, N; static const uint32_t *ADJ; static int path[64][2]; static int plen;
static inline uint64_t key(int v, uint32_t mask, int closed){ return ((uint64_t)mask<<10) | ((uint64_t)v<<4) | (uint64_t)closed; }
static int lookup(uint64_t k){ uint64_t h=(k*0x9E3779B97F4A7C15ull)>>(64-HBITS); while(gen[h]==curgen){ if(tab[h]==k) return 1; h=(h+1)&(HSIZE-1);} return 0; }
static void insert(uint64_t k){ if(ninserted > HSIZE/2) return; ninserted++; uint64_t h=(k*0x9E3779B97F4A7C15ull)>>(64-HBITS); while(gen[h]==curgen){ if(tab[h]==k) return; h=(h+1)&(HSIZE-1);} gen[h]=curgen; tab[h]=k; }
static int dfs(int v, uint32_t mask, int closed){
  if(closed==N) return 1;
  int q = __builtin_popcount(mask);
  if(q > N-closed) return 0;
  int neednew = N-closed-q; int rem = M-v;
  if(rem < q + 2*neednew) return 0;
  uint64_t k = key(v,mask,closed);
  if(lookup(k)) return 0;
  if(mask){ int h = __builtin_ctz(mask);
    if((ADJ[h]>>v)&1){ path[plen][0]=h; path[plen][1]=v; plen++;
      if(dfs(v+1, mask&~(1u<<h), closed+1)) return 1; plen--; } }
  if(neednew>0 && (ADJ[v]>>v)>1){ if(dfs(v+1, mask|(1u<<v), closed)) return 1; }
  if(dfs(v+1, mask, closed)) return 1;
  insert(k); return 0;
}
int nn_find(int m, int n, const uint32_t *adj, int *out){
  if(!tab){ tab=malloc(sizeof(uint64_t)*HSIZE); gen=calloc(HSIZE,sizeof(uint32_t)); }
  curgen++; ninserted=0; M=m; N=n; ADJ=adj; plen=0;
  if(dfs(0,0,0)){ for(int i=0;i<n;i++){ out[2*i]=path[i][0]; out[2*i+1]=path[i][1]; } return 1; }
  return 0;
}

/* Variant: matching using edges of A plus at most one edge of U (for unit-propagation detection). */
static const uint32_t *ADJU;
static int dfs2(int v, uint32_t mask, int closed, int used){
  if(closed==N) return 1;
  int q = __builtin_popcount(mask);
  if(q > N-closed) return 0;
  int neednew = N-closed-q; int rem = M-v;
  if(rem < q + 2*neednew) return 0;
  uint64_t k = key(v,mask,closed) | ((uint64_t)used<<9);
  if(lookup(k)) return 0;
  if(mask){ int h = __builtin_ctz(mask);
    if((ADJ[h]>>v)&1){ path[plen][0]=h; path[plen][1]=v; plen++;
      if(dfs2(v+1, mask&~(1u<<h), closed+1, used)) return 1; plen--; }
    else if(!used && ((ADJU[h]>>v)&1)){ path[plen][0]=h; path[plen][1]=v; plen++;
      if(dfs2(v+1, mask&~(1u<<h), closed+1, 1)) return 1; plen--; } }
  if(neednew>0 && ((ADJ[v]|(used?0:ADJU[v]))>>v)>1){ if(dfs2(v+1, mask|(1u<<v), closed, used)) return 1; }
  if(dfs2(v+1, mask, closed, used)) return 1;
  insert(k); return 0;
}
int nn_find2(int m, int n, const uint32_t *adj, const uint32_t *adju, int *out){
  if(!tab){ tab=malloc(sizeof(uint64_t)*HSIZE); gen=calloc(HSIZE,sizeof(uint32_t)); }
  curgen++; ninserted=0; M=m; N=n; ADJ=adj; ADJU=adju; plen=0;
  if(dfs2(0,0,0,0)){ for(int i=0;i<n;i++){ out[2*i]=path[i][0]; out[2*i+1]=path[i][1]; } return 1; }
  return 0;
}
