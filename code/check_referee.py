"""Compare the referee's SAT results with our tables and check the referee's witnesses
(standard library only).

usage: python3 check_referee.py REFEREE_RES6 REFEREE_RES7 TABLE6 TABLE7 > check_referee.log

REFEREE_RES6/7 are referee/res6.tsv and referee/res7.tsv (code, T, witness on T-1 vertices in
graph6, solver log); TABLE6/7 are tables/table6.tsv and tables/table7.tsv.
Checks:
  * the referee's codes are exactly our codes with T < 18, and the values T agree;
  * every referee witness has T-1 vertices, has no K4 and no independent 4-set (all 4-subsets),
    and has no induced copy of H (every k-subset tested against the orbit of H's code, built
    here from scratch), i.e. the same brute-force test as check_witnesses.py.
"""
import itertools
import sys


def g6_adj(s):
    n = ord(s[0]) - 63
    adj = [[False] * n for _ in range(n)]
    b = 0
    for j in range(1, n):
        for i in range(j):
            if (ord(s[1 + b // 6]) - 63) >> (5 - b % 6) & 1:
                adj[i][j] = adj[j][i] = True
            b += 1
    return adj


def orbit(code, k):
    P = [(i, j) for i in range(k) for j in range(i + 1, k)]
    E = [P[b] for b in range(len(P)) if code >> b & 1]
    idx = {p: b for b, p in enumerate(P)}
    out = set()
    for p in itertools.permutations(range(k)):
        m = 0
        for (i, j) in E:
            m |= 1 << idx[tuple(sorted((p[i], p[j])))]
        out.add(m)
    return out


def witness_ok(k, code, T, wit):
    A = g6_adj(wit)
    n = len(A)
    if n != T - 1:
        return False
    for S in itertools.combinations(range(n), 4):
        e = sum(A[a][b] for a, b in itertools.combinations(S, 2))
        if e in (0, 6):
            return False
    orb = orbit(code, k)
    P = [(i, j) for i in range(k) for j in range(i + 1, k)]
    for S in itertools.combinations(range(n), k):
        m = 0
        for b, (i, j) in enumerate(P):
            if A[S[i]][S[j]]:
                m |= 1 << b
        if m in orb:
            return False
    return True


def main():
    res6, res7, tab6, tab7 = sys.argv[1:5]
    total_bad = 0
    for k, res, tab in ((6, res6, tab6), (7, res7, tab7)):
        ours = {}
        for line in open(tab):
            f = line.rstrip("\n").split("\t")
            if f[0] != "code":
                ours[f[0]] = int(f[1])
        ref = {}
        for line in open(res):
            f = line.rstrip("\n").split("\t")
            ref[f[0]] = (int(f[1]), f[2])
        low = {c for c, T in ours.items() if T < 18}
        same_set = set(ref) == low
        diff = [c for c in ref if ref[c][0] != ours.get(c)]
        ok = sum(witness_ok(k, int(c, 16), T, w) for c, (T, w) in sorted(ref.items()))
        hist = {}
        for T, _ in ref.values():
            hist[T] = hist.get(T, 0) + 1
        print("%d vertices: referee classes %d, our classes with T<18 %d, same set: %s" % (k, len(ref), len(low), same_set))
        print("%d vertices: values that differ: %d; referee histogram %s" % (k, len(diff), dict(sorted(hist.items()))))
        print("%d vertices: referee witnesses accepted by our brute-force check: %d of %d" % (k, ok, len(ref)))
        total_bad += (not same_set) + len(diff) + (len(ref) - ok)
    print("problems: %d" % total_bad)


if __name__ == "__main__":
    main()
