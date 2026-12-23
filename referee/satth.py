# Independent SAT search: is there a (4,4)-graph on n vertices with no induced H?
# The CNF has one variable per pair; no K4 and no independent 4-set; one clause per labelled copy
# of H on every k-subset; optional symmetry breaking sb_l of Codish, Miller, Prosser and Stuckey.
import itertools, sys, time
import numpy as np
from pysat.solvers import Solver

class Enc:
    def __init__(s,n):
        s.n=n; s.var={}; c=0
        for i in range(n):
            for j in range(i+1,n):
                c+=1; s.var[(i,j)]=c; s.var[(j,i)]=c
        s.top=c; s.cl=[]
    def new(s): s.top+=1; return s.top
    def x(s,i,j): return s.var[(i,j)]

def base(n, sb=True):
    e=Enc(n); cl=[]
    for S in itertools.combinations(range(n),4):
        vs=[e.x(a,b) for a,b in itertools.combinations(S,2)]
        cl.append([-v for v in vs]); cl.append(vs[:])
    if sb:
        # Codish et al. sb_l: for i<j, row A[i] without columns i,j  <=lex  row A[j] without columns i,j
        for i in range(n):
            for j in range(i+1,n):
                cols=[k for k in range(n) if k!=i and k!=j]
                a=[e.x(i,k) for k in cols]; b=[e.x(j,k) for k in cols]
                eq=e.new(); cl.append([eq])
                for t in range(len(cols)):
                    cl.append([-eq,-a[t],b[t]])
                    if t<len(cols)-1:
                        nx=e.new()
                        cl.append([-eq,a[t],b[t],nx]); cl.append([-eq,-a[t],-b[t],nx])
                        eq=nx
    return e,cl

def patterns(k,edges):
    # all labelled masks (over the pairs of 0..k-1) isomorphic to H
    P=[(a,b) for a in range(k) for b in range(a+1,k)]
    E=set(tuple(sorted(p)) for p in edges); pats=set()
    for p in itertools.permutations(range(k)):
        pats.add(tuple(1 if tuple(sorted((p[a],p[b]))) in E else 0 for a,b in P))
    return P,np.array(sorted(pats),dtype=np.int8)

def hfree_clauses(e,k,P,pats,chunk=200000):
    n=e.n
    subs=np.array(list(itertools.combinations(range(n),k)),dtype=np.int32)
    V=np.zeros((len(subs),len(P)),dtype=np.int32)
    for t,(a,b) in enumerate(P):
        V[:,t]=[e.x(i,j) for i,j in zip(subs[:,a],subs[:,b])]
    step=max(1,chunk//len(pats))
    for s0 in range(0,len(V),step):
        Vb=V[s0:s0+step]
        C=np.where(pats[None,:,:]==1,-Vb[:,None,:],Vb[:,None,:]).reshape(-1,len(P))
        yield C.tolist()

def solve(n,k,edges,sb=True,solver='cadical195'):
    t=time.time()
    e,cl=base(n,sb)
    P,pats=patterns(k,edges)
    s=Solver(name=solver,bootstrap_with=cl)
    nc=len(cl)
    for C in hfree_clauses(e,k,P,pats):
        s.append_formula(C); nc+=len(C)
    r=s.solve(); model=s.get_model() if r else None
    s.delete()
    A=None
    if r:
        ms=set(v for v in model if v>0)
        A=[[0]*n for _ in range(n)]
        for i in range(n):
            for j in range(i+1,n):
                if e.x(i,j) in ms: A[i][j]=A[j][i]=1
    return r,A,nc,len(pats),time.time()-t
