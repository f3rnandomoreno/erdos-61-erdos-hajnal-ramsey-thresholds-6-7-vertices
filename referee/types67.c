// For every graph6 line on standard input: the number of six- and seven-vertex classes it
// induces, and a sum-hash of their codes (used to compare the referee's 16-vertex witness with b16).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static unsigned *cn[8]; static int PI[8][8][8];
#define pi PI[K]
void build(int K){ int NB=K*(K-1)/2,t=0; for(int a=0;a<K;a++)for(int b=a+1;b<K;b++)pi[a][b]=pi[b][a]=t++;
  static int perm[5040][7]; int np=0;
  // all permutations, by Heap's algorithm (iterative)
  int idx[7]; for(int i=0;i<K;i++)idx[i]=i;
  int c[7]={0}; memcpy(perm[np++],idx,sizeof(int)*K); int i=0;
  while(i<K){ if(c[i]<i){ int j=(i%2==0)?0:c[i]; int tmp=idx[j];idx[j]=idx[i];idx[i]=tmp; memcpy(perm[np++],idx,sizeof(int)*K); c[i]++; i=0;} else {c[i]=0;i++;} }
  cn[K]=malloc(sizeof(unsigned)<<NB); memset(cn[K],0xff,sizeof(unsigned)<<NB);
  static unsigned orb[5040]; static int mp[5040][21];
  for(int p=0;p<np;p++) for(int x=0;x<K;x++)for(int y=x+1;y<K;y++) mp[p][pi[x][y]]=pi[perm[p][x]][perm[p][y]];
  for(unsigned m=0;m<(1u<<NB);m++){ if(cn[K][m]!=0xffffffffu)continue; unsigned mn=m;
    for(int p=0;p<np;p++){unsigned r=0; for(int q=0;q<NB;q++) if(m>>q&1) r|=1u<<mp[p][q]; orb[p]=r; if(r<mn)mn=r;}
    for(int p=0;p<np;p++) cn[K][orb[p]]=mn; }
}
int A[32][32],n;
int main(){ char s[512]; build(6); build(7);
  while(fgets(s,512,stdin)){ int L=strlen(s); while(L&&s[L-1]=='\n')s[--L]=0; n=s[0]-63; int bit=0;
    for(int j=1;j<n;j++)for(int i=0;i<j;i++){int c=s[1+bit/6]-63; A[i][j]=A[j][i]=(c>>(5-bit%6))&1; bit++;}
    for(int K=6;K<=7;K++){ int NB=K*(K-1)/2; static char seen[1<<21]; memset(seen,0,1u<<NB); int cnt=0; unsigned long long h=0;
      int S[7]; for(int i=0;i<K;i++)S[i]=i;
      while(1){ unsigned m=0; for(int x=0;x<K;x++)for(int y=x+1;y<K;y++) if(A[S[x]][S[y]]) m|=1u<<pi[x][y];
        unsigned cc=cn[K][m]; if(!seen[cc]){seen[cc]=1;cnt++; h+= (unsigned long long)cc*2654435761ull;}
        int i=K-1; while(i>=0 && S[i]==n-K+i) i--; if(i<0)break; S[i]++; for(int j=i+1;j<K;j++)S[j]=S[j-1]+1; }
      printf("k=%d classes=%d h=%llx  ",K,cnt,h); }
    printf(" %s\n",s); }
}
