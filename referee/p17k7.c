// Seven-vertex classes (code = least mask, bit 0 = pair 01, order 01..06,12..) and the ones
// realised in P17.  Prints the realised codes (realised_p17_7.txt) on standard output.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define K 7
#define NB 21
int pi[K][K]; int perm[5040][K]; int np=0;
unsigned *canon;
void gen(int *a,int d,int *u){ if(d==K){memcpy(perm[np++],a,sizeof(int)*K);return;}
 for(int v=0;v<K;v++) if(!u[v]){u[v]=1;a[d]=v;gen(a,d+1,u);u[v]=0;} }
int main(){
  int t=0; for(int a=0;a<K;a++)for(int b=a+1;b<K;b++){pi[a][b]=pi[b][a]=t++;}
  int a[K],u[K]={0}; gen(a,0,u);
  static int mp[5040][NB];
  for(int p=0;p<np;p++){ for(int x=0;x<K;x++)for(int y=x+1;y<K;y++) mp[p][pi[x][y]]=pi[perm[p][x]][perm[p][y]]; }
  canon=malloc(sizeof(unsigned)<<NB); memset(canon,0xff,sizeof(unsigned)<<NB);
  int ncl=0; static unsigned orb[5040];
  for(unsigned m=0;m<(1u<<NB);m++){ if(canon[m]!=0xffffffffu) continue;
    unsigned mn=m;
    for(int p=0;p<np;p++){unsigned r=0; for(int i=0;i<NB;i++) if(m>>i&1) r|=1u<<mp[p][i]; orb[p]=r; if(r<mn)mn=r;}
    for(int p=0;p<np;p++) canon[orb[p]]=mn; ncl++; }
  fprintf(stderr,"classes %d\n",ncl);
  int Q[17]={0}; int qs[8]={1,2,4,8,9,13,15,16}; for(int i=0;i<8;i++)Q[qs[i]]=1;
  static char real[1u<<NB]; int S[K];
  for(S[0]=0;S[0]<17;S[0]++)for(S[1]=S[0]+1;S[1]<17;S[1]++)for(S[2]=S[1]+1;S[2]<17;S[2]++)for(S[3]=S[2]+1;S[3]<17;S[3]++)
  for(S[4]=S[3]+1;S[4]<17;S[4]++)for(S[5]=S[4]+1;S[5]<17;S[5]++)for(S[6]=S[5]+1;S[6]<17;S[6]++){
    unsigned m=0; for(int x=0;x<K;x++)for(int y=x+1;y<K;y++) if(Q[((S[x]-S[y])%17+17)%17]) m|=1u<<pi[x][y];
    real[canon[m]]=1; }
  int nr=0; for(unsigned m=0;m<(1u<<NB);m++) if(canon[m]==m && real[m]){printf("%06x\n",m);nr++;}
  fprintf(stderr,"realised in P17: %d\n",nr);
  return 0;
}
