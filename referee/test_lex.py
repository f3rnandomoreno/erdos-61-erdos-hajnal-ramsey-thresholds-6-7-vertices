# Validation of the sb_l constraint. For n = 5 and 6, the number of SAT models of base(n) equals the
# number of labelled (4,4)-graphs that satisfy sb_l, counted by brute force.
import itertools
from satth import base
from pysat.solvers import Solver
from verif import is44
for n in (5,6):
    e,cl=base(n,True); xs=sorted(set(e.var.values()))
    s=Solver(name='cadical195',bootstrap_with=cl); cnt=0
    while s.solve():
        m=s.get_model(); cnt+=1
        s.add_clause([-v if m[v-1]>0 else v for v in xs])
    P=[(i,j) for i in range(n) for j in range(i+1,n)]; br=0
    for mask in range(1<<len(P)):
        A=[[0]*n for _ in range(n)]
        for t,(i,j) in enumerate(P):
            if mask>>t&1: A[i][j]=A[j][i]=1
        if not is44(A): continue
        ok=all(next((A[i][k]<A[j][k] for k in range(n) if k not in(i,j) and A[i][k]!=A[j][k]),True) for i in range(n) for j in range(i+1,n))
        br+=ok
    print(n,"SAT models",cnt,"brute force",br)
