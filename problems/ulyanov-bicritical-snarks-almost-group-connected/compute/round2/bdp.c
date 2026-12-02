/* Exact sets of admissible boundaries for Z2^2 and Z4 on a cubic graph (n <= 16) by DP over edges.
   Values a in {0,1,2,3} encoded a = t + 2*beta (Z2^2: t = first coord, beta = second; Z4: t = a mod 2, beta = bit 1).
   Last vertex dropped (its value is forced by zero sum). Index = (t-vector << (n-1)) | beta-vector.
   Each edge (u<v) oriented u->v: u gets +a, v gets -a.
   Output per graph: counts of non-admissible zero-sum b (including b=0), per-T comparisons, and Z4/Z2^2 relations. */
#include "g6.h"
static uint64_t *S,*S2; static int L; /* L = n-1 */
static uint64_t BW; /* words per block = 2^L/64 (L>=6) */
static inline uint64_t swapbits(uint64_t x,int k){ /* xor index bit k (k<6) within word */
  static const uint64_t Mk[6]={0x5555555555555555ULL,0x3333333333333333ULL,0x0F0F0F0F0F0F0F0FULL,0x00FF00FF00FF00FFULL,0x0000FFFF0000FFFFULL,0x00000000FFFFFFFFULL};
  int s=1<<k; return ((x&Mk[k])<<s)|((x>>s)&Mk[k]); }
static void or_perm(uint64_t *dst,const uint64_t *src,uint64_t m){
  uint64_t hi=m>>6; int lo=(int)(m&63);
  for(uint64_t w=0;w<BW;w++){ uint64_t x=src[w]; if(!x) continue; for(int k=0;k<6;k++) if(lo>>k&1) x=swapbits(x,k); dst[w^hi]|=x; }
}
/* per-vertex add of value a to digit (t,beta): returns (dt, dbeta) given t */
static void addz4(int a,int t,int *dt,int *db){ a&=3; if(a==0){*dt=0;*db=0;} else if(a==2){*dt=0;*db=1;} else if(a==1){*dt=1;*db=t;} else {*dt=1;*db=!t;} }
static void addz22(int a,int t,int *dt,int *db){ (void)t; *dt=a&1; *db=(a>>1)&1; }
static void run(int z4){
  uint64_t nblk=1ULL<<L, tot=nblk*BW;
  memset(S,0,tot*8); S[0]=1;
  for(int e=0;e<M;e++){
    int u=eu[e],v=ev[e]; memset(S2,0,tot*8);
    for(int a=1;a<=3;a++){
      for(uint64_t t=0;t<nblk;t++){
        uint64_t *blk=S+t*BW; int any=0; for(uint64_t w=0;w<BW;w++) if(blk[w]){any=1;break;} if(!any) continue;
        uint64_t dtm=0,bm=0; int dt,db;
        if(u<L){ int tu=(t>>u)&1; if(z4) addz4(a,tu,&dt,&db); else addz22(a,tu,&dt,&db); if(dt) dtm|=1ULL<<u; if(db) bm|=1ULL<<u; }
        if(v<L){ int tv=(t>>v)&1; int ma=z4?((4-a)&3):a; if(z4) addz4(ma,tv,&dt,&db); else addz22(ma,tv,&dt,&db); if(dt) dtm|=1ULL<<v; if(db) bm|=1ULL<<v; }
        or_perm(S2+(t^dtm)*BW,blk,bm);
      }
    }
    uint64_t *tmp=S;S=S2;S2=tmp;
  }
}
int main(int argc,char**argv){
  static char line[4096]; long gi=0;
  uint64_t *A2=NULL; /* saved Z2^2 set */
  while(fgets(line,sizeof line,stdin)){
    line[strcspn(line,"\r\n")]=0; if(!*line) continue;
    if(parse_g6(line)<0) continue;
    L=N-1; if(L<6){fprintf(stderr,"n too small\n");continue;}
    BW=(1ULL<<L)/64; uint64_t nblk=1ULL<<L, tot=nblk*BW;
    S=malloc(tot*8); S2=malloc(tot*8); A2=malloc(tot*8);
    run(0); memcpy(A2,S,tot*8); run(1);
    /* counts */
    long N2=0,N4=0,T_e2=0,T_e4=0,T_diffempty=0,T_2then4=0,T_4then2=0,T_cnt_diff=0,twin_viol=0,twin_tests=0;
    int nonc2pairs=0;
    for(uint64_t t=0;t<nblk;t++){
      long c2=0,c4=0; for(uint64_t w=0;w<BW;w++){ c2+=64-__builtin_popcountll(A2[t*BW+w]); c4+=64-__builtin_popcountll(S[t*BW+w]); }
      N2+=c2; N4+=c4;
      if(c2) T_e2++; if(c4) T_e4++;
      if((c2==0)!=(c4==0)) T_diffempty++;
      if(c2==0 && c4) T_2then4++;   /* Z2^2 all admissible on T but Z4 not */
      if(c4==0 && c2) T_4then2++;
      if(c2!=c4) T_cnt_diff++;
      /* twin test for |T| <= 2: full T = t plus last vertex if |t| odd */
      int pc=__builtin_popcountll(t); int Tsize = pc + (pc&1);
      if(Tsize<=2){
        int a = -1; if(Tsize==2){ for(int i=0;i<L;i++) if(t>>i&1){a=i;break;} } /* a = min T, always < L */
        for(uint64_t beta=0;beta<nblk;beta++){
          int in4 = S[t*BW+(beta>>6)]>>(beta&63)&1;
          uint64_t b2 = (a>=0)? (beta ^ (1ULL<<a)) : beta;
          int in2 = A2[t*BW+(b2>>6)]>>(b2&63)&1;
          twin_tests++; if(in4!=in2) twin_viol++;
        }
      }
    }
    /* bicritical check via Z2^2: b = 2(1_u+1_v) admissible for all pairs (t=0, beta = 1_u+1_v; if v==last, beta=1_u) */
    for(int u=0;u<N;u++) for(int v=u+1;v<N;v++){ uint64_t beta=(1ULL<<u)|(v<L?(1ULL<<v):0); if(!(A2[beta>>6]>>(beta&63)&1)) nonc2pairs++; }
    printf("graph %ld %s n=%d nonadm_Z22=%ld nonadm_Z4=%ld noncolourable_pairs=%d almostZ22=%d almostZ4=%d T_with_nonadm_Z22=%ld T_with_nonadm_Z4=%ld T_emptiness_differs=%ld (Z22-empty-but-Z4-not=%ld, Z4-empty-but-Z22-not=%ld) T_count_differs=%ld twin_tests=%ld twin_violations=%ld\n",
      gi,line,N,N2,N4,nonc2pairs,N2==1,N4==1,T_e2,T_e4,T_diffempty,T_2then4,T_4then2,T_cnt_diff,twin_tests,twin_viol);
    fflush(stdout); free(S);free(S2);free(A2); gi++;
  }
  return 0;
}
