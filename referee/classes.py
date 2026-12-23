# Isomorphism classes of graphs on k vertices, encoded as in the report:
# pairs in the order 01,02,..,0(k-1),12,..; bit 0 = pair 01 (least significant bit);
# the code of a class is its least mask.
import itertools, sys
def pairs(k): return [(a,b) for a in range(k) for b in range(a+1,k)]
def classes(k):
    P=pairs(k); idx={p:i for i,p in enumerate(P)}
    perms=list(itertools.permutations(range(k)))
    # for every permutation, the induced map on bits
    maps=[[idx[tuple(sorted((p[a],p[b])))] for (a,b) in P] for p in perms]
    seen=bytearray(1<<len(P)); out=[]
    for m in range(1<<len(P)):
        if seen[m]: continue
        orb=set()
        for mp in maps:
            r=0
            for i in range(len(P)):
                if m>>i&1: r|=1<<mp[i]
            orb.add(r)
        for r in orb: seen[r]=1
        out.append((min(orb),sorted(orb)))
    return out,P
if __name__=="__main__":
    k=int(sys.argv[1]); cl,P=classes(k)
    print(len(cl))
