/* classify7.c -- second, separately written classifier for Erdos #61.
   Reads (4,4)-graphs in graph6 on standard input (any mixture of orders), and for every
   isomorphism type H on 7 vertices reports
       T_H(4) = 1 + max{ n : some input graph on n vertices has no induced copy of H }.
   Run on the complete list of (4,4)-graphs (all orders) this is the threshold table.
   Type code: bits of the adjacency of H in the order 01,02,...,12,... (bit 0 = pair 01);
   the code of a type is the least such integer over all 7! labellings (printed in decimal).
   Originally written for the pilot computation over McKay's catalogue.  No dependencies.  */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static int pidx[7][7]; static short typ[1<<21]; static int ntyp=0; static int canonrep[1100];
static int perm[5040][7]; static int np=0;
static void gp(int*a,int k){ if(k==7){memcpy(perm[np++],a,sizeof(int)*7);return;}
  for(int i=k;i<7;i++){int t=a[k];a[k]=a[i];a[i]=t;gp(a,k+1);t=a[k];a[k]=a[i];a[i]=t;}}
int main(){
  int k=0; for(int i=0;i<7;i++)for(int j=i+1;j<7;j++){pidx[i][j]=pidx[j][i]=k++;}
  int a[7]; for(int i=0;i<7;i++) a[i]=i; gp(a,0);
  memset(typ,-1,sizeof typ);
  /* orbit enumeration: masks in increasing order, so the first mask of an orbit is its least */
  for(int m=0;m<(1<<21);m++){ if(typ[m]>=0) continue;
    int t=ntyp++; canonrep[t]=m;
    for(int p=0;p<np;p++){ int m2=0;
      for(int i=0;i<7;i++)for(int j=i+1;j<7;j++) if(m>>pidx[i][j]&1) m2|=1<<pidx[perm[p][i]][perm[p][j]];
      typ[m2]=t; } }
  fprintf(stderr,"types=%d\n",ntyp);
  static uint64_t omit[20][17]; static long cnt[20];
  char line[512]; static int adj[32][32];
  while(fgets(line,sizeof line,stdin)){
    int n=line[0]-63; if(n<7||n>17) continue; cnt[n]++;
    int bitpos=0; memset(adj,0,sizeof adj);
    for(int j=1;j<n;j++)for(int i=0;i<j;i++){ int c=line[1+bitpos/6]-63; int b=(c>>(5-bitpos%6))&1; adj[i][j]=adj[j][i]=b; bitpos++; }
    uint64_t pres[17]={0};
    int v[7];
    for(v[0]=0;v[0]<n;v[0]++)for(v[1]=v[0]+1;v[1]<n;v[1]++){
     int m1=adj[v[0]][v[1]]<<pidx[0][1];
     for(v[2]=v[1]+1;v[2]<n;v[2]++){ int m2=m1; for(int i=0;i<2;i++) m2|=adj[v[i]][v[2]]<<pidx[i][2];
     for(v[3]=v[2]+1;v[3]<n;v[3]++){ int m3=m2; for(int i=0;i<3;i++) m3|=adj[v[i]][v[3]]<<pidx[i][3];
     for(v[4]=v[3]+1;v[4]<n;v[4]++){ int m4=m3; for(int i=0;i<4;i++) m4|=adj[v[i]][v[4]]<<pidx[i][4];
     for(v[5]=v[4]+1;v[5]<n;v[5]++){ int m5=m4; for(int i=0;i<5;i++) m5|=adj[v[i]][v[5]]<<pidx[i][5];
     for(v[6]=v[5]+1;v[6]<n;v[6]++){ int m6=m5; for(int i=0;i<6;i++) m6|=adj[v[i]][v[6]]<<pidx[i][6];
       int t=typ[m6]; pres[t>>6]|=1ULL<<(t&63);
     }}}}}}
    for(int w=0;w<17;w++) omit[n][w]|=~pres[w];
  }
  for(int n=7;n<=17;n++){ if(!cnt[n]) continue; int c=0; for(int t=0;t<ntyp;t++) if(omit[n][t>>6]>>(t&63)&1) c++;
    printf("n=%d graphs=%ld types_omitted_by_some_graph=%d\n",n,cnt[n],c); }
  printf("type(mask21) T_H(4)\n");
  for(int t=0;t<ntyp;t++){ int mx=6; for(int n=7;n<=17;n++) if(cnt[n] && (omit[n][t>>6]>>(t&63)&1)) mx=n; printf("%d %d\n",canonrep[t],mx+1); }
  return 0;
}
