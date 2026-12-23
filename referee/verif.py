# Own brute-force checker: G is a (4,4)-graph and has no induced H.
import itertools
def g6dec(s):
    s=s.strip(); n=ord(s[0])-63; A=[[0]*n for _ in range(n)]; bit=0
    data=[ord(c)-63 for c in s[1:]]
    for j in range(1,n):
        for i in range(j):
            b=(data[bit//6]>>(5-bit%6))&1; A[i][j]=A[j][i]=b; bit+=1
    return A
def g6enc(A):
    n=len(A); bits=[A[i][j] for j in range(1,n) for i in range(j)]
    while len(bits)%6: bits.append(0)
    return chr(n+63)+"".join(chr(63+int("".join(map(str,bits[t:t+6])),2)) for t in range(0,len(bits),6))
def is44(A):
    n=len(A)
    for S in itertools.combinations(range(n),4):
        s=sum(A[a][b] for a,b in itertools.combinations(S,2))
        if s==0 or s==6: return False
    return True
def signature(k,edges):
    # set of labelled masks of H (pairs in lexicographic order)
    P=[(a,b) for a in range(k) for b in range(a+1,k)]
    E=set(tuple(sorted(e)) for e in edges); pats=set()
    for p in itertools.permutations(range(k)):
        m=0
        for t,(a,b) in enumerate(P):
            if tuple(sorted((p[a],p[b]))) in E: m|=1<<t
        pats.add(m)
    return P,pats
def contains(A,k,edges):
    P,pats=signature(k,edges); n=len(A)
    for S in itertools.combinations(range(n),k):
        m=0
        for t,(a,b) in enumerate(P):
            if A[S[a]][S[b]]: m|=1<<t
        if m in pats: return True
    return False
def edge_list(s):  # "01 03 12" -> [(0,1),(0,3),(1,2)]
    return [(int(t[0]),int(t[1])) for t in s.split()]
