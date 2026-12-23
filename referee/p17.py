# P17 from scratch: no K4, no independent 4-set; the six-vertex classes it realises and omits;
# SHA-256 of the sorted list of the omitted codes (to compare with the report); code of C6.
# Writes realised_p17_6.txt (the 52 realised codes), used by run6.py.
import itertools, hashlib
from classes import classes
Q={1,2,4,8,9,13,15,16}
def adj(x,y): return (x-y)%17 in Q
def types(n,adjf,k,P,cl):
    m2c={}
    for c,orb in cl:
        for r in orb: m2c[r]=c
    found=set()
    for S in itertools.combinations(range(n),k):
        m=0
        for i,(a,b) in enumerate(P):
            if adjf(S[a],S[b]): m|=1<<i
        found.add(m2c[m])
    return found
cl6,P6=classes(6)
k4=sum(1 for S in itertools.combinations(range(17),4) if all(adj(a,b) for a,b in itertools.combinations(S,2)))
i4=sum(1 for S in itertools.combinations(range(17),4) if not any(adj(a,b) for a,b in itertools.combinations(S,2)))
print("P17 K4",k4,"I4",i4)
f=types(17,adj,6,P6,cl6)
omit=sorted(c for c,_ in cl6 if c not in f)
print("realises",len(f),"omits",len(omit))
s=" ".join("%04x"%c for c in omit)
print("sha256 of omitted list",hashlib.sha256(s.encode()).hexdigest())
# C6 = 0-1-2-3-4-5-0
idx={p:i for i,p in enumerate(P6)}
m=0
for a,b in [(0,1),(1,2),(2,3),(3,4),(4,5),(0,5)]: m|=1<<idx[(a,b)]
for c,orb in cl6:
    if m in orb: print("C6 =", "%04x"%c)
open("realised_p17_6.txt","w").write("\n".join("%04x"%c for c in sorted(f))+"\n")
