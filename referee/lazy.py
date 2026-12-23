# Lazy SAT (CEGAR): base = (4,4) + sb_l; anti-H clauses are added only for the copies of H that
# appear in the models. Every added clause belongs to the full encoding, so a verified SAT model
# is a witness and UNSAT means that no such graph exists.
import itertools, time, sys
from pysat.solvers import Solver
from satth import base
from verif import g6enc
def pats_set(k,edges):
    P=[(a,b) for a in range(k) for b in range(a+1,k)]
    E=set(tuple(sorted(e)) for e in edges); S=set()
    for p in itertools.permutations(range(k)):
        m=0
        for t,(a,b) in enumerate(P):
            if tuple(sorted((p[a],p[b]))) in E: m|=1<<t
        S.add(m)
    return P,S
def lazy(n,k,edges,sb=True,maxit=10**6):
    t0=time.time(); e,cl=base(n,sb); P,PS=pats_set(k,edges)
    s=Solver(name='cadical195',bootstrap_with=cl)
    subs=list(itertools.combinations(range(n),k))
    V=[[e.x(S[a],S[b]) for (a,b) in P] for S in subs]
    it=0; added=0
    while True:
        it+=1
        if not s.solve(): s.delete(); return False,None,it,added,time.time()-t0
        m=s.get_model(); val=lambda v: m[v-1]>0
        found=0
        for vs in V:
            mk=0
            for t,v in enumerate(vs):
                if val(v): mk|=1<<t
            if mk in PS:
                s.add_clause([-v if (mk>>t&1) else v for t,v in enumerate(vs)]); found+=1
        added+=found
        if found==0:
            A=[[0]*n for _ in range(n)]
            for i in range(n):
                for j in range(i+1,n):
                    if val(e.x(i,j)): A[i][j]=A[j][i]=1
            s.delete(); return True,A,it,added,time.time()-t0
if __name__=="__main__":
    k=int(sys.argv[1]); code=int(sys.argv[2],16); n0=int(sys.argv[3]); n1=int(sys.argv[4])
    P=[(a,b) for a in range(k) for b in range(a+1,k)]
    edges=[P[t] for t in range(len(P)) if code>>t&1]
    for n in range(n0,n1+1):
        r,A,it,added,dt=lazy(n,k,edges)
        print("%0*x n=%d %s it=%d clauses=%d %.1fs %s"%(6 if k==7 else 4,code,n,"SAT" if r else "UNSAT",it,added,dt,g6enc(A) if r else ""),flush=True)
