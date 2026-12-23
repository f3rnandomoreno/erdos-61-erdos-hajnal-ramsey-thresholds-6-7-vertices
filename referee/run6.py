# For each of the 52 six-vertex classes realised by P17 (realised_p17_6.txt, written by p17.py):
# full CNF encoding, n = 12, 13, ... until the first UNSAT. Output line:
# code, T (= first UNSAT order), witness on T-1 vertices (graph6), and the log "n:result:time".
import sys, time
from classes import classes
from satth import solve
from verif import g6enc
cl,P=classes(6)
real=set(int(l,16) for l in open("realised_p17_6.txt"))
todo=[c for c,_ in cl if c in real]
sb = (sys.argv[1]!="nosb") if len(sys.argv)>1 else True
sel = [int(x,16) for x in sys.argv[2:]] or todo
out=open("res6%s.tsv"%("" if sb else "_nosb"),"a")
for c in sel:
    edges=[P[t] for t in range(15) if c>>t&1]
    n=12; last=None; log=[]
    while True:
        r,A,nc,npat,dt=solve(n,6,edges,sb=sb)
        log.append("%d:%s:%.1fs"%(n,"SAT" if r else "UNSAT",dt))
        if not r: break
        last=(n,A); n+=1
    assert last is not None and last[0]==n-1
    line="%04x\t%d\t%s\t%s"%(c,n,g6enc(last[1])," ".join(log))
    print(line,flush=True); out.write(line+"\n"); out.flush()
