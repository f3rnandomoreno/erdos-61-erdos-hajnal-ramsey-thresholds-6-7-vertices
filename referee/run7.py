# For each of the 116 seven-vertex classes realised by P17 (realised_p17_7.txt, written by p17k7):
# lazy SAT from n = 13, going up to the first UNSAT (or down to the last SAT). Output line:
# code, T, witness on T-1 vertices (graph6), and the log "n:result:iterations:time".
import sys
from lazy import lazy
from verif import g6enc
k=7; P=[(a,b) for a in range(k) for b in range(a+1,k)]
codes=[l.strip() for l in open("realised_p17_7.txt")]
done=set()
try:
    done=set(l.split("\t")[0] for l in open("res7.tsv"))
except FileNotFoundError: pass
out=open("res7.tsv","a")
for c in codes:
    if c in done: continue
    code=int(c,16); edges=[P[t] for t in range(21) if code>>t&1]
    n=13; log=[]; last=None
    r,A,it,ad,dt=lazy(n,k,edges); log.append("%d:%s:%d:%.1fs"%(n,"SAT" if r else "UNSAT",it,dt))
    if r:
        last=(n,A)
        while True:
            n+=1; r,A,it,ad,dt=lazy(n,k,edges); log.append("%d:%s:%d:%.1fs"%(n,"SAT" if r else "UNSAT",it,dt))
            if not r: break
            last=(n,A)
        T=n
    else:
        while not r:
            n-=1; r,A,it,ad,dt=lazy(n,k,edges); log.append("%d:%s:%d:%.1fs"%(n,"SAT" if r else "UNSAT",it,dt))
        last=(n,A); T=n+1
    line="%s\t%d\t%s\t%s"%(c,T,g6enc(last[1])," ".join(log))
    print(line,flush=True); out.write(line+"\n"); out.flush()
