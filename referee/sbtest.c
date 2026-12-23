// Empirical check of the symmetry breaking: every class read (graph6, standard input) has a
// labelled copy that satisfies sb_l.  Run on all graphs from geng for n = 5..9 (sbtest.log).
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
int n; int A[32][32], B[32][32]; int p[32], used[32];
int sbok(){
  for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){
    for(int k=0;k<n;k++){ if(k==i||k==j) continue;
      if(B[i][k]<B[j][k]) break; if(B[i][k]>B[j][k]) return 0; }
  }
  return 1;
}
int found;
void rec(int d){
  if(found) return;
  if(d==n){ for(int i=0;i<n;i++)for(int j=0;j<n;j++)B[i][j]=A[p[i]][p[j]]; if(sbok()) found=1; return;}
  for(int v=0;v<n;v++) if(!used[v]){used[v]=1;p[d]=v;rec(d+1);used[v]=0; if(found)return;}
}
int main(){
  char s[256]; long cnt=0,bad=0;
  while(fgets(s,256,stdin)){
    int L=strlen(s); while(L&&(s[L-1]=='\n'))s[--L]=0;
    n=s[0]-63; int bit=0; memset(A,0,sizeof A);
    for(int j=1;j<n;j++)for(int i=0;i<j;i++){ int c=s[1+bit/6]-63; int b=(c>>(5-bit%6))&1; A[i][j]=A[j][i]=b; bit++; }
    found=0; memset(used,0,sizeof used); rec(0); cnt++; if(!found){bad++; printf("FAIL %s\n",s);}
  }
  printf("classes %ld, without an sb representative: %ld\n",cnt,bad);
}
